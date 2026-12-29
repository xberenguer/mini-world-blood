// NOAA MRMS PrecipRate_00.00 only. Stream the packed GRIB2 observations
// directly as unsigned numbers. No canvas, image decoder or location query.
(() => {
  'use strict';
  const COLS = 7000, ROWS = 3500, STRIDE = 2*COLS+1;
  const LEFT = 1099, TOP = 1857, RIGHT = 1527, BOTTOM = 2147;
  const WIDTH = RIGHT-LEFT, HEIGHT = BOTTOM-TOP;
  let sites;

  function check(ok, why) {
    if (!ok) throw new Error('MRMS: ' + why);
  }

  // Derive spacing from the first and last encoded cell centres. Nominal
  // 0.01 degree steps move 17 of the 122,880 sites to a different cell.
  function indices() {
    const out = new Uint32Array(384*320);
    const dx = (299994998-230005000) / 1e6 / (COLS-1);
    const dy = (54995000-20005001) / 1e6 / (ROWS-1);
    RegionGrid.each((i,lon,lat) => {
      const x = Math.floor((lon*180/Math.PI + 129.995)/dx + 0.5);
      const y = Math.floor((54.995 - lat*180/Math.PI)/dy + 0.5);
      check(x >= LEFT && x < RIGHT && y >= TOP && y < BOTTOM, 'outside radar window');
      out[i] = (y-TOP)*WIDTH + x-LEFT;
    });
    return out;
  }

  function identity({key, size, arrival, observed}) {
    const match = typeof key === 'string' && key.length < 128 &&
      /^(?:CONUS\/PrecipRate_00\.00\/(\d{8})\/)?(MRMS_PrecipRate_00\.00_(\d{8})-(\d{6})\.grib2\.gz)$/.exec(key);
    check(match && (!match[1] || match[1] === match[3]), 'invalid product key');
    const [, , name, day, hour] = match;
    const date = new Date(Date.UTC(+day.slice(0,4), +day.slice(4,6)-1, +day.slice(6),
      +hour.slice(0,2), +hour.slice(2,4), +hour.slice(4)));
    const time = date.getTime()/1000;
    check(date.toISOString().replace(/\D/g,'').slice(0,14) === day+hour &&
      time >= Date.UTC(2020,9,14)/1000 && Number.isInteger(arrival) &&
      arrival >= time && arrival < 2**32 && (observed === undefined || observed === time),
      'invalid observation time');
    check(Number.isInteger(size) && size >= 18 && size <= 3*1024*1024, 'unexpected gzip size');
    return {key:'CONUS/PrecipRate_00.00/'+day+'/'+name, size, arrival, date};
  }

  async function object({key, size, arrival}, signal) {
    const res = await fetch('https://noaa-mrms-pds.s3.amazonaws.com/'+key, {
      signal, credentials:'omit', redirect:'error', referrerPolicy:'no-referrer', cache:'no-store'
    });
    const h = res.headers;
    if (res.status !== 200 || !res.body || h.get('Content-Length') !== String(size) ||
        Date.parse(h.get('Last-Modified')) !== arrival*1000 ||
        ![null,'identity'].includes(h.get('Content-Encoding'))) {
      await res.body?.cancel().catch(() => {});
      throw new Error('MRMS: changed or incomplete object');
    }
    const gz = await RegionGrid.exactly(res.body,size,signal);
    check(gz[0] === 31 && gz[1] === 139 && gz[2] === 8 && !(gz[3] & 224), 'not gzip');
    const length = new DataView(gz.buffer).getUint32(gz.length-4,true);
    check(length >= 236 && length <= 4*1024*1024, 'invalid GRIB2 size');
    return RegionGrid.exactly(RegionGrid.inflate(gz,'gzip'),length,signal);
  }

  function payload(b, d) {
    const v = new DataView(b.buffer, b.byteOffset, b.length);
    const u16 = i => v.getUint16(i);
    const u32 = i => v.getUint32(i);
    check(u32(0) === 0x47524942 && u16(4) === 0 && b[6] === 209 && b[7] === 2 &&
      u32(8) === 0 && u32(12) === b.length && u32(b.length-4) === 0x37373737, 'not one MRMS GRIB2');
    for (const [at, id, size] of [[16,1,21],[37,3,72],[109,4,34],[143,5,21],
                                  [164,6,6],[170,7,b.length-174]]) {
      check(u32(at) === size && b[at+4] === id, 'unexpected GRIB section');
    }
    check(u16(21) === 161 && u16(23) === 0 && b[25] === 255 && b[26] === 1 && b[27] === 3 &&
      u16(28) === d.getUTCFullYear() && b[30] === d.getUTCMonth()+1 && b[31] === d.getUTCDate() &&
      b[32] === d.getUTCHours() && b[33] === d.getUTCMinutes() && b[34] === d.getUTCSeconds() &&
      b[35] === 2 && b[36] === 7, 'mismatched observation or timestamp');

    // Regular lat/lon grid 3.0, north to south. Reject a shifted grid.
    check(b[42] === 0 && u32(43) === COLS*ROWS && u32(47) === 0 && b[51] === 2 &&
      b[52] === 1 && u32(53) === 6367470 && b[57] === 1 && u32(58) === 6378160 &&
      b[62] === 1 && u32(63) === 6356775 && u32(67) === COLS && u32(71) === ROWS &&
      u32(75) === 1 && u32(79) === 1000000 && u32(83) === 54995000 && u32(87) === 230005000 &&
      b[91] === 48 && u32(92) === 20005001 && u32(96) === 299994998 && u32(100) === 10000 &&
      u32(104) === 10000 && b[108] === 0, 'unsupported radar grid');

    // Product 209/6/1 at ground level, zero forecast time, then template
    // 5.41. Reference -30, binary scale 0, decimal scale 1, no bitmap.
    check(u32(114) === 0 && b[118] === 6 && b[119] === 1 && b[120] === 8 &&
      b[121] === 0 && b[122] === 97 && u32(123) === 0 && u32(127) === 0 &&
      b[131] === 102 && b[132] === 0 && u32(133) === 0 && b[137] === 255 &&
      b[138] === 1 && u32(139) === 0, 'not observed surface rain rate');
    check(u32(148) === COLS*ROWS && u16(152) === 41 && v.getFloat32(154) === -30 &&
      u16(158) === 0 && u16(160) === 1 && b[162] === 16 && b[163] === 0 && b[169] === 255,
      'unsupported rate packing');
    return b.subarray(175,b.length-4);
  }

  const crc = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let x = i;
    for (let j = 0; j < 8; j++) x = (x >>> 1) ^ ((x & 1) ? 0xedb88320 : 0);
    crc[i] = x;
  }

  // Verify the chunk CRCs before packing adjacent IDAT bytes in place.
  function idat(png) {
    const v = new DataView(png.buffer,png.byteOffset,png.length);
    const u32 = i => v.getUint32(i);
    check(u32(0) === 0x89504e47 && u32(4) === 0x0d0a1a0a, 'bad PNG signature');
    let written = 0;
    for (let i = 8, count = 0; i+12 <= png.length && count < 1024; count++) {
      const n = u32(i), kind = u32(i+4), end = i+8+n;
      check(end+4 <= png.length, 'truncated PNG');
      let value = 0xffffffff;
      for (let j = i+4; j < end; j++) value = (value >>> 8) ^ crc[(value ^ png[j]) & 255];
      check((~value >>> 0) === u32(end), 'invalid PNG checksum');
      if (count === 0) {
        check(kind === 0x49484452 && n === 13 && u32(i+8) === COLS && u32(i+12) === ROWS &&
          png[i+16] === 16 && u32(i+17) === 0, 'unsupported sample format');
      } else if (kind === 0x49444154) {
        png.copyWithin(written,i+8,end);
        written += n;
      } else {
        check(kind === 0x49454e44 && !n && end+4 === png.length && written, 'invalid PNG end');
        return png.subarray(0,written);
      }
      i = end+4;
    }
    throw new Error('MRMS: incomplete PNG');
  }

  // Predictor stride is two bytes. Preserve both lanes, including carries
  // across 255/256, until the complete big-endian value can be read.
  function reconstruct(row, prior) {
    switch (row[0]) {
      case 0: return;
      case 1:
        for (let x = 3; x < row.length; x++) row[x] += row[x-2];
        return;
      case 2:
        for (let x = 1; x < row.length; x++) row[x] += prior[x];
        return;
      case 3:
        for (let x = 1; x < row.length; x++) row[x] += ((x > 2 ? row[x-2] : 0)+prior[x]) >> 1;
        return;
      case 4:
        for (let x = 1; x < row.length; x++) {
          const a = x > 2 ? row[x-2] : 0, b = prior[x], c = x > 2 ? prior[x-2] : 0;
          const pa = Math.abs(b-c), pb = Math.abs(a-c), pc = Math.abs(a+b-2*c);
          row[x] += pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
        }
    }
  }

  // Consume the entire stream for zlib integrity. The predictors depend
  // only on the left and preceding row, never on pixels farther right.
  // Keep two prefixes through the last needed column and one local window.
  async function samples(raw, signal) {
    const window = new Uint16Array(WIDTH*HEIGHT);
    const reader = RegionGrid.inflate(raw,'deflate').getReader();
    let row = new Uint8Array(1+2*RIGHT), prior = new Uint8Array(row.length);
    let x = 0, y = 0;
    try {
      for (;;) {
        signal?.throwIfAborted();
        const {done, value} = await reader.read();
        if (done) break;
        check(value.length && value.length <= (ROWS-y)*STRIDE-x, 'oversized radar stream');
        for (let p = 0; p < value.length;) {
          if (x === 0) check(value[p] <= 4, 'unknown row predictor');
          const n = Math.min(STRIDE-x,value.length-p);
          if (y < BOTTOM && x < row.length) {
            row.set(value.subarray(p,p+Math.min(n,row.length-x)),x);
          }
          p += n;
          x += n;
          if (x < STRIDE) continue;
          if (y < BOTTOM) {
            reconstruct(row,prior);
            if (y >= TOP) {
              const base = (y-TOP)*WIDTH;
              for (let i = 0; i < WIDTH; i++) {
                const j = 1+2*(LEFT+i), packed = row[j]*256+row[j+1];
                // -3 and -1 represent outside coverage and missing. A
                // measured zero is packed as 30. Reserve 65535 for unknown.
                window[base+i] = packed < 30 ? 65535 : Math.min(65534,(packed-30)*10);
              }
            }
            const previous = prior;
            prior = row;
            row = previous;
          }
          x = 0;
          y++;
        }
      }
      check(y === ROWS && x === 0, 'short radar stream');
      return window;
    } finally {
      await reader.cancel().catch(() => {});
    }
  }

  async function read(input, {signal} = {}) {
    const source = identity(input);
    if (!signal) signal = globalThis.AbortSignal?.timeout?.(30000);
    signal?.throwIfAborted();
    check(typeof DecompressionStream === 'function', 'decompression unavailable');
    const grib = await object(source,signal);
    const window = await samples(idat(payload(grib,source.date)),signal);
    signal?.throwIfAborted();
    if (!sites) sites = indices();
    const rate = new Uint16Array(sites.length);
    for (let i = 0; i < sites.length; i++) rate[i] = window[sites[i]];
    return {rate, bytes:source.size, requests:1};
  }

  globalThis.MrmsRate = Object.freeze({read});
})();
