// One explicit NOAA request in a classic worker. The camera never enters the query.
(() => {
  'use strict';
  const HOUR = 3600000, SITES = 384*320, SIZE = 128+8*SITES+4, LIMIT = 32768;
  const RADAR = {bucket:'noaa-mrms-pds', start:Date.UTC(2020,9,14), age:600000, slot:0};
  const CLOUD = {bucket:'noaa-goes18', start:Date.UTC(2023,0,4,18), age:1200000, slot:2};
  let sites;

  function check(ok) {
    if (!ok) throw new Error('Invalid NOAA observation or catalogue.');
  }

  function prefixFor(product, hour) {
    const date = new Date(hour), iso = date.toISOString(), hh = iso.slice(11,13);
    if (product === RADAR) {
      const ymd = iso.slice(0,10).replaceAll('-','');
      return 'CONUS/PrecipRate_00.00/'+ymd+'/MRMS_PrecipRate_00.00_'+ymd+'-'+hh;
    }
    const year = date.getUTCFullYear();
    const day = Math.floor((hour-Date.UTC(year,0,1))/86400000)+1;
    return 'ABI-L2-ACMC/'+year+'/'+String(day).padStart(3,'0')+'/'+hh+'/';
  }

  function scan(s) {
    const year = +s.slice(0,4), day = +s.slice(4,7), hour = +s.slice(7,9);
    const min = +s.slice(9,11), sec = +s.slice(11,13);
    const t = Date.UTC(year,0,day,hour,min,sec,100*s[13]);
    check(day > 0 && hour < 24 && min < 60 && sec < 60 && new Date(t).getUTCFullYear() === year);
    return t;
  }

  function entry(product, hour, prefix, row) {
    const key = row.Key, size = +row.Size, posted = Date.parse(row.LastModified);
    check(key.startsWith(prefix) && /^[1-9]\d{0,7}$/.test(row.Size) &&
      Number.isInteger(posted/1000) && posted/1000 < 2**32 &&
      new Date(posted).toISOString() === row.LastModified);
    const tail = key.slice(prefix.length);
    let observationMs;
    if (product === RADAR) {
      const m = /^(\d\d)(\d\d)\.grib2\.gz$/.exec(tail);
      check(m && +m[1] < 60 && +m[2] < 60 && size >= 18 && size <= 3*1024*1024);
      observationMs = hour + m[1]*60000 + m[2]*1000;
    } else {
      const m = /^OR_ABI-L2-ACMC-M([46])_G18_s(\d{14})_e(\d{14})_c(\d{14})\.nc$/.exec(tail);
      check(m);
      if (m[1] === '4') return null; // Only mode 6 has a supported ABI decoder.
      const start = scan(m[2]), end = scan(m[3]), created = scan(m[4]);
      check(start >= hour && start < hour+HOUR && end > start && end-start <= 300000 &&
        end <= created && Math.floor(created/1000) <= posted/1000 &&
        size >= 131072 && size <= 16*1024*1024);
      observationMs = end;
    }
    const observed = Math.floor(observationMs/1000);
    check(observationMs >= product.start && observed <= posted/1000);
    return {key,size,arrival:posted/1000,observationMs,observed};
  }

  // Worker-safe subset of ListObjectsV2. Only flat fields and one level
  // of Contents are allowed. Never expand entities or follow pagination.
  function parse(text, product, hour, prefix) {
    const root = '<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">';
    const end = '</ListBucketResult>';
    text = text.trim().replace(/^<\?xml version="1\.0" encoding="UTF-8"\?>\s*/,'');
    check(text.startsWith(root) && text.endsWith(end));
    const body = text.slice(root.length,-end.length).trim();
    const token = /\s*(<Contents>|<\/Contents>|<([A-Za-z]+)>([^<>]*)<\/\2>)/y;
    const head = Object.create(null), rows = [];
    let row = null;
    while (token.lastIndex < body.length) {
      const m = token.exec(body);
      check(m);
      if (m[1] === '<Contents>') {
        check(!row && rows.length < 32);
        row = Object.create(null);
      } else if (m[1] === '</Contents>') {
        check(row && row.Key && (!rows.length || rows.at(-1).Key < row.Key));
        rows.push(row);
        row = null;
      } else {
        const fields = row || head;
        check(fields[m[2]] === undefined);
        fields[m[2]] = m[3];
      }
    }
    check(!row && head.Name === product.bucket && head.Prefix === prefix && head.MaxKeys === '32' &&
      head.IsTruncated === 'false' && head.KeyCount === String(rows.length));
    return rows.map(r => entry(product,hour,prefix,r)).filter(Boolean);
  }

  async function catalogue(product, hour, ctx) {
    const prefix = prefixFor(product,hour);
    const query = new URLSearchParams({'list-type':'2',prefix,'max-keys':'32'});
    const res = await fetch('https://'+product.bucket+'.s3.amazonaws.com/?'+query, {
      signal:ctx.signal, credentials:'omit', redirect:'error', referrerPolicy:'no-referrer', cache:'no-store'
    });
    const reader = res.body?.getReader(), length = res.headers.get('Content-Length');
    const buffer = new Uint8Array(LIMIT);
    let used = 0;
    try {
      check(res.status === 200 && reader && [null,'identity'].includes(res.headers.get('Content-Encoding')) &&
        (length === null || (/^[1-9]\d{0,4}$/.test(length) && +length <= LIMIT)));
      for (;;) {
        ctx.signal.throwIfAborted();
        const {done,value} = await reader.read();
        if (done) break;
        check(value.length > 0 && value.length <= LIMIT-used);
        buffer.set(value,used);
        used += value.length;
      }
      check(length === null || +length === used);
    } finally {
      await reader?.cancel().catch(() => {});
    }
    ctx.bytes += used;
    ctx.requests++;
    return parse(new TextDecoder('utf-8',{fatal:true}).decode(buffer.subarray(0,used)),product,hour,prefix);
  }

  // A valid central pixel participates in the 3 by 3 mask fraction.
  // Bit 0 allows a clear centre and bit 1 allows a cloudy centre.
  const fractions = new Uint8Array(101);
  for (let n=1; n<=9; n++) for (let k=0; k<=n; k++)
    fractions[Math.round(100*k/n)] |= (k<n ? 1 : 0) | (k>0 ? 2 : 0);

  function validCount(product, raw) {
    let valid = 0;
    if (product === RADAR) {
      check(raw.rate instanceof Uint16Array && raw.rate.length === SITES);
      for (let i=0; i<SITES; i++) if (raw.rate[i] !== 65535) valid++;
    } else {
      check(raw.cloud instanceof Uint8Array && raw.cloud.length === SITES &&
        raw.center instanceof Uint8Array && raw.center.length === SITES);
      for (let i=0; i<SITES; i++) {
        const x = raw.cloud[i], c = raw.center[i];
        if (x === 255) check(c === 0);
        else {
          check(c <= 3 && (fractions[x] & (c >= 2 ? 2 : 1)));
          valid++;
        }
      }
    }
    return valid;
  }

  async function sample(product, ctx) {
    const {ms,when,live,signal} = ctx;
    if (ms < product.start) return null;
    // GOES directories are named by start hour. Compare by scan end.
    const start = Math.max(product.start,ms-product.age-(product === CLOUD ? 300000 : 0));
    const pages = [];
    for (let hour = start-start%HOUR; hour <= ms; hour += HOUR)
      pages.push(catalogue(product,hour,ctx));
    let best = null;
    for (const page of await Promise.allSettled(pages)) {
      if (page.status === 'rejected') throw page.reason;
      for (const item of page.value) {
        // MWX1 stores whole seconds. Never admit even a fractionally future
        // scan at its encoded instant. The renderer expires at millisecond precision.
        if (item.observationMs > when*1000 || ms-item.observed*1000 > product.age ||
          (live && item.arrival > when)) continue;
        if (!best || item.observationMs > best.observationMs ||
          (item.observationMs === best.observationMs && item.arrival > best.arrival)) best = item;
      }
    }
    signal.throwIfAborted();
    if (!best) return null;
    const raw = product === RADAR ?
      await MrmsRate.read(best,{signal}) :
      await GoesMask.read(best,sites ??= GoesMask.cells(),{signal,west:ctx.west});
    const valid = validCount(product,raw);
    ctx.bytes += raw.bytes;
    ctx.requests += raw.requests;
    return valid ? {product,raw,source:{...best,valid}} : null;
  }

  const table = new Uint32Array(256);
  for (let i=0; i<256; i++) {
    let c = i;
    for (let j=0; j<8; j++) c = (c>>>1) ^ ((c&1) ? 0x82f63b78 : 0);
    table[i] = c;
  }

  function encode(when,live,mask,radar,cloud) {
    const data = new Uint8Array(SIZE), view = new DataView(data.buffer);
    const word = (n,v) => view.setUint32(n*4,v,true);
    [0x3158574d,SIZE,32611,320000,4032000,384,320,1000,8,when,mask,+live,600,1200,18]
      .forEach((v,i) => word(i,v));
    for (const field of [radar,cloud]) {
      if (!field) continue;
      const {product:{slot},source} = field;
      word(16+slot,source.observed);
      word(21+slot,source.arrival);
      word(26+slot,source.valid);
    }
    data.fill(255,128,SIZE-4);
    for (let i=0, p=128; i<SITES; i++, p+=8) {
      let flags = 0;
      if (radar && radar.raw.rate[i] !== 65535) {
        view.setUint16(p,radar.raw.rate[i],true);
        flags = 1;
      }
      if (cloud && cloud.raw.cloud[i] !== 255) {
        data[p+3] = cloud.raw.cloud[i];
        flags |= 4 | (cloud.raw.center[i]<<5);
      }
      data[p+7] = flags;
    }
    let crc = 0xffffffff;
    for (let i=0; i<SIZE-4; i++) crc = (crc>>>8) ^ table[(crc^data[i])&255];
    view.setUint32(SIZE-4,~crc,true);
    return data;
  }

  async function read(ms,{signal,live=false,west}={}) {
    signal?.throwIfAborted();
    const wall = Date.now(), started = performance.now();
    if (!Number.isSafeInteger(ms) || ms < RADAR.start || ms > wall ||
      ms >= 2**32*1000 || typeof live !== 'boolean' || (live && wall-ms > CLOUD.age))
      throw new RangeError('Time outside the supported NOAA observation window.');
    const when = Math.floor(ms/1000), controller = new AbortController();
    const cancel = () => controller.abort(signal.reason);
    signal?.addEventListener('abort',cancel,{once:true});
    const timer = setTimeout(() => controller.abort(new DOMException('NOAA timeout','TimeoutError')),30000);
    const cloudsOnly = typeof west === 'function';
    const ctx = {ms,when,live,west,signal:controller.signal,bytes:0,requests:0};
    try {
      // One opt-in Earth request. Never fetch radar when only the satellite
      // measurement and its regional projection have been requested.
      const results = await Promise.allSettled([cloudsOnly ? null : sample(RADAR,ctx),sample(CLOUD,ctx)]);
      signal?.throwIfAborted();
      const receipt = Math.max(Date.now(),wall+Math.floor(performance.now()-started));
      const [radar,cloud] = results.map(({value}) => {
        if (!value || (live && receipt-value.source.observed*1000 > value.product.age)) return null;
        return value;
      });
      const mask = (radar ? 1 : 0) | (cloud ? 4 : 0);
      if (!mask) {
        controller.signal.throwIfAborted();
        throw new Error(results.some(r => r.status === 'rejected') ?
          'Could not verify NOAA observations.' : 'No usable NOAA observations at this time.');
      }
      const result = {data:encode(when,live,mask,radar,cloud),mask,when,live,partial:mask !== (cloudsOnly ? 4 : 5),
        radar:radar?.source ?? null,cloud:cloud?.source ?? null,bytes:ctx.bytes,requests:ctx.requests};
      if (cloudsOnly) result.west = cloud.raw.west;
      return result;
    } finally {
      clearTimeout(timer);
      signal?.removeEventListener('abort',cancel);
    }
  }

  globalThis.WeatherArchive = Object.freeze({read});
})();
