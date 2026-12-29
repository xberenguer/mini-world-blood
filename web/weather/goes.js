// NOAA GOES-18 CONUS clear-sky mask. No requests on load.
// Usable from a classic worker and Node without DOM or image APIs.
(() => {
  'use strict';

  const WIDTH = 205, HEIGHT = 125, LEFT = 2005, TOP = 491;
  const SITES = 384 * 320;
  const H = 35786023, A = 6378137;
  const XS = Math.fround(0.000056), X0 = Math.fround(-0.069972), Y0 = Math.fround(0.128212);

  function check(ok, why) {
    if (!ok) throw new Error('GOES-18: ' + why);
  }

  // Inverse Krueger series for EPSG:32611 site centres, then geostationary
  // sweep x on GRS80. Index the small ACM window, including its one-cell halo.
  function cells() {
    const out = new Uint16Array(SITES);
    const f = 1 / 298.257223563, n = f / (2 - f), e = Math.sqrt(f * (2 - f));
    const n2 = n*n, n3 = n2*n, n4 = n2*n2;
    const factor = 0.9996 * A / (1 + n) * (1 + n2/4 + n4/64);
    const beta = [0, n/2 - 2*n2/3 + 37*n3/96 - n4/360,
      n2/48 + n3/15 - 437*n4/1440, 17*n3/480 - 37*n4/840, 4397*n4/161280];
    const eg = (2 - 1 / 298.257222101) / 298.257222101;
    const east = new Float64Array(384 * 9);
    for (let col = 0; col < 384; col++) {
      const eta = (320500 + 1000*col - 500000) / factor, i = col * 9;
      east[i] = eta;
      for (let j = 1; j <= 4; j++) {
        east[i+j] = Math.cosh(2*j*eta);
        east[i+4+j] = Math.sinh(2*j*eta);
      }
    }
    const s = new Float64Array(5), c = new Float64Array(5);
    for (let row = 0; row < 320; row++) {
      const xi = (4031500 - 1000*row) / factor;
      for (let j = 1; j <= 4; j++) {
        s[j] = beta[j] * Math.sin(2*j*xi);
        c[j] = beta[j] * Math.cos(2*j*xi);
      }
      for (let col = 0; col < 384; col++) {
        const i = col * 9;
        let x = xi, y = east[i];
        for (let j = 1; j <= 4; j++) {
          x -= s[j] * east[i+j];
          y -= c[j] * east[i+4+j];
        }
        const chi = Math.sin(x) / Math.cosh(y);
        const psi = Math.atanh(chi);
        let sinLat = chi;
        for (let j = 0; j < 5; j++) sinLat = Math.tanh(psi + e*Math.atanh(e*sinLat));
        const lon = Math.atan2(Math.sinh(y), Math.cos(x)) + 20*Math.PI/180;
        const r = A / Math.sqrt(1 - eg*sinLat*sinLat);
        const radius = r * Math.sqrt(1 - sinLat*sinLat);
        const dx = H + A - radius*Math.cos(lon);
        const dy = radius * Math.sin(lon), dz = r * (1 - eg) * sinLat;
        const gx = Math.floor((Math.atan2(dy, Math.hypot(dx, dz)) - X0) / XS + 0.5) - LEFT;
        const gy = Math.floor((Y0 - Math.atan2(dz, dx)) / XS + 0.5) - TOP;
        check(gx >= 1 && gx < WIDTH-1 && gy >= 1 && gy < HEIGHT-1, 'outside mask grid');
        out[row * 384 + col] = gy * WIDTH + gx;
      }
    }
    return out;
  }

  const NO_DATA = 0xffffffff;
  const u16 = (b, i) => b[i] + 256*b[i+1];
  const u32 = (b, i) => u16(b, i) + 65536*u16(b, i+2);
  const ascii = b => String.fromCharCode(...b);
  const hex = b => Array.from(b, x => x.toString(16).padStart(2, '0')).join('');
  const tag = (b, s) => ascii(b.subarray(0, s.length)) === s;
  function u64(b, i) {
    const high = u32(b, i+4), low = u32(b, i);
    if (high === NO_DATA && low === NO_DATA) return -1;
    check(high === 0, 'address outside supported object');
    return low;
  }

  function scanTime(stamp) {
    const year = +stamp.slice(0, 4), day = +stamp.slice(4, 7), h = +stamp.slice(7, 9);
    const m = +stamp.slice(9, 11), s = +stamp.slice(11, 13);
    const t = Date.UTC(year, 0, day, h, m, s, 100*stamp[13]);
    check(day > 0 && h < 24 && m < 60 && s < 60 && new Date(t).getUTCFullYear() === year,
      'invalid scan time');
    return t;
  }

  function sourceInfo({key, size, arrival, observed}) {
    const m = typeof key === 'string' && key.length < 160 &&
      /^ABI-L2-ACMC\/(\d{4})\/(\d{3})\/(\d\d)\/OR_ABI-L2-ACMC-M6_G18_s(\d{14})_e(\d{14})_c(\d{14})\.nc$/.exec(key);
    check(m && m[4].startsWith(m[1] + m[2] + m[3]), 'invalid mask key');
    const start = scanTime(m[4]), end = scanTime(m[5]), created = scanTime(m[6]);
    check(start >= Date.UTC(2023, 0, 4, 18) && start < end && end-start <= 300000 &&
      end <= created && Number.isInteger(arrival) && arrival >= Math.floor(created/1000) &&
      arrival < 2**32 && (observed === undefined || observed === Math.floor(end/1000)),
      'inconsistent mask time');
    check(Number.isInteger(size) && size >= 131072 && size <= 16*1024*1024, 'invalid object size');
    return {key, size, arrival, start, end};
  }

  // Cap the body even if the server or deflate stream supplies more than promised.
  async function exactly(stream, length, signal) {
    const out = new Uint8Array(length);
    const reader = stream.getReader();
    let used = 0;
    try {
      for (;;) {
        signal?.throwIfAborted();
        const {done, value} = await reader.read();
        if (done) break;
        check(value.length && value.length <= length-used, 'oversized stream');
        out.set(value, used);
        used += value.length;
      }
      check(used === length, 'short stream');
      return out;
    } finally {
      await reader.cancel().catch(() => {});
    }
  }

  function ranges(source, signal) {
    const {key, size, arrival} = source;
    const chunks = [];
    const stats = {requests:0, bytes:0};
    async function get(at, n, prefetch = n) {
      signal?.throwIfAborted();
      check(Number.isInteger(at) && Number.isInteger(n) && at >= 0 && n > 0 &&
        n <= 131072 && at+n <= size, 'invalid byte range');
      for (const {start, data} of chunks) {
        if (start <= at && at+n <= start+data.length)
          return data.subarray(at-start, at-start+n);
      }
      const len = Math.min(size-at, Math.max(n, prefetch)), last = at+len-1;
      check(++stats.requests <= 12 && len <= 131072 && (stats.bytes += len) <= 220000,
        'range budget exceeded');
      const res = await fetch('https://noaa-goes18.s3.amazonaws.com/' + key, {
        signal, credentials:'omit', redirect:'error', referrerPolicy:'no-referrer', cache:'no-store',
        headers:{Range:'bytes=' + at + '-' + last}
      });
      const h = res.headers, range = h.get('Content-Range');
      if (res.status !== 206 || !res.body || h.get('Content-Length') !== String(len) ||
          Date.parse(h.get('Last-Modified')) !== arrival*1000 ||
          (range !== null && range !== 'bytes ' + at + '-' + last + '/' + size) ||
          ![null, 'identity'].includes(h.get('Content-Encoding'))) {
        await res.body?.cancel().catch(() => {});
        throw new Error('GOES-18: response does not match the selected object range');
      }
      const data = await exactly(res.body, len, signal);
      chunks.push({start:at, data});
      return data.subarray(0, n);
    }
    return {get, stats};
  }

  // HDF5 metadata uses the little-endian Jenkins lookup3 checksum.
  const rot = (x, n) => (x << n) | (x >>> (32-n));
  function hash(b) {
    let a = (0xdeadbeef + b.length)|0, c = a, d = a;
    let p = 0;
    while (b.length-p > 12) {
      a = (a + u32(b, p))|0; c = (c + u32(b, p+4))|0; d = (d + u32(b, p+8))|0;
      a = (a-d)^rot(d,4);  d = (d+c)|0;
      c = (c-a)^rot(a,6);  a = (a+d)|0;
      d = (d-c)^rot(c,8);  c = (c+a)|0;
      a = (a-d)^rot(d,16); d = (d+c)|0;
      c = (c-a)^rot(a,19); a = (a+d)|0;
      d = (d-c)^rot(c,4);  c = (c+a)|0;
      p += 12;
    }
    if (p === b.length) return d >>> 0;
    for (let i = 0; p+i < b.length; i++) {
      const byte = b[p+i] << (8*(i%4));
      if (i < 4) a += byte;
      else if (i < 8) c += byte;
      else d += byte;
    }
    d = (d^c)-rot(c,14); a = (a^d)-rot(d,11); c = (c^a)-rot(a,25);
    d = (d^c)-rot(c,16); a = (a^d)-rot(d,4); c = (c^a)-rot(a,14);
    return ((d^c)-rot(c,24)) >>> 0;
  }

  function verified(b, signature) {
    check(tag(b, signature) && hash(b.subarray(0,-4)) === u32(b,b.length-4),
      'invalid ' + signature + ' signature or checksum');
    return b;
  }

  // The two observed netCDF writers use HDF5 v2 object headers with small
  // continuation blocks. Read only the allowed message set and chunk types.
  async function header(get, at) {
    const start = await get(at, 28, 4096);
    const flags = start[5], width = 1 << (flags & 3);
    check(tag(start, 'OHDR') && start[4] === 2 && [12,13,44,45].includes(flags),
      'unsupported object header');
    const prefix = 6 + ((flags & 32) ? 16 : 0);
    const first = prefix + width;
    const len = first + (width === 1 ? start[prefix] : u16(start, prefix)) + 4;
    const list = [[at, len, first]];
    const fields = new Map(), attrs = [];
    for (let i = 0; i < list.length; i++) {
      const [offset, size, begin] = list[i];
      check(size >= begin+4 && size <= 4096, 'unsupported metadata length');
      const b = verified(await get(offset, size), i ? 'OCHK' : 'OHDR');
      let p = begin;
      while (p+6 <= size-4) {
        const id = b[p], count = u16(b,p+1);
        check([0,1,4].includes(b[p+3]) && p+6+count <= size-4, 'invalid object message');
        p += 6;
        const part = b.subarray(p,p+count);
        p += count;
        if (id === 0) continue; // unused space
        if (id === 12) attrs.push(part);
        else if (id === 16) {
          check(count === 16 && list.length < 8, 'unsupported object continuation');
          list.push([u64(part,0), u64(part,8), 4]);
        } else {
          check([1,2,3,5,8,10,11,21].includes(id) && !fields.has(id), 'unsupported object message');
          fields.set(id, part);
        }
      }
    }
    return {fields, attrs, flags};
  }

  // The dense names index is a v2 B-tree with at most one internal level.
  // Visit its records only, so stale bytes in a freed heap cannot be names.
  async function records(get, at, links, total) {
    const b = verified(await get(at, 38), 'BTHD');
    const kind = links ? 5 : 8, stride = links ? 11 : 17;
    const depth = u16(b,12), out = [];
    check(b[4] === 0 && b[5] === kind && u32(b,6) === 512 && u16(b,10) === stride &&
      depth <= 1 && u64(b,26) === total, 'unsupported name index');
    async function node(offset, count, internal) {
      const end = 6+count*stride, size = end+4+(internal ? 9*(count+1) : 0);
      check(count && size <= 512 && count <= total-out.length && (!internal || count <= 3),
        'invalid index count');
      const data = verified(await get(offset, size), internal ? 'BTIN' : 'BTLF');
      check(data[4] === 0 && data[5] === kind, 'invalid name index node');
      for (let p = 6; p < end; p += stride) out.push(data.subarray(p,p+stride));
      if (internal) {
        for (let p = end; p < size-4; p += 9) await node(u64(data,p), data[p+8], false);
      }
    }
    await node(u64(b,16), u16(b,24), depth === 1);
    check(out.length === total, 'incomplete name index');
    return out;
  }

  // Only managed records in direct blocks, with a bounded two-row heap.
  async function dense(get, info, links) {
    const pos = links ? 10 : 4;
    check(info?.length === pos+24 && info[0] === 0 && info[1] === 3, 'invalid heap descriptor');
    const at = u64(info,pos), index = u64(info,pos+8);
    if (at === -1 && index === -1 && !links) return [];
    const b = verified(await get(at,146), 'FRHP');
    const width = links ? 4 : 5, size = links ? 512 : 1024, head = 13+width;
    const total = u64(b,70), rows = u16(b,140), root = u64(b,132);
    check(b[4] === 0 && u16(b,5) === width+3 && u16(b,7) === 0 && b[9] === 2 &&
      u16(b,110) === 4 && u64(b,112) === size && u64(b,120) === 65536 &&
      u16(b,128) === width*8 && total >= 1 && total <= 96 && rows <= 2,
      'unsupported name heap');
    const addresses = [];
    if (rows === 0) addresses.push(root);
    else {
      const page = verified(await get(root, head+32*rows+4), 'FHIB');
      check(page[4] === 0 && u64(page,5) === at && page.subarray(13,head).every(x => x === 0),
        'invalid heap directory');
      for (let i = 0; i < 4*rows; i++) addresses.push(u64(page,head+8*i));
    }
    const blocks = [], out = [];
    for (const record of await records(get, index, links, total)) {
      const p = links ? 4 : 0;
      const offset = u32(record,p+1), len = u16(record,p+1+width);
      const num = Math.floor(offset/size), begin = offset % size;
      check(record[p] === 0 && (links || (record[5] === 0 && record[8] === 0)) &&
        num < addresses.length && begin >= head+4 && len > 0 && begin+len <= size,
        'invalid name record');
      if (!blocks[num]) {
        const block = await get(addresses[num],size);
        const clean = new Uint8Array(block);
        clean.fill(0,head,head+4);
        check(tag(block,'FHDB') && block[4] === 0 && u64(block,5) === at &&
          u32(block,13) === num*size && (links || block[17] === 0) &&
          hash(clean) === u32(block,head), 'invalid heap data');
        blocks[num] = block;
      }
      const item = blocks[num].subarray(begin,begin+len);
      const name = links ? item.subarray(11,11+item[10]) : item.subarray(9,8+u16(item,2));
      check(name.length > 0 && hash(name) === u32(record,links ? 0 : 13), 'name hash mismatch');
      out.push(item);
    }
    return out;
  }

  async function attributes(get, object) {
    const out = new Map();
    const more = await dense(get, object.fields.get(21), false);
    for (const b of object.attrs.concat(more)) {
      const len = u16(b,2), start = 9+len, mid = start+u16(b,4), end = mid+u16(b,6);
      check(b[0] === 3 && b[1] === 0 && b[8] === 0 && len > 1 && len < 128 &&
        b[start-1] === 0 && start < mid && mid < end && end <= b.length, 'invalid attribute');
      const name = ascii(b.subarray(9,start-1));
      check(!out.has(name), 'duplicate attribute');
      out.set(name, {type:b.subarray(start,mid), shape:b.subarray(mid,end), value:b.subarray(end)});
    }
    return out;
  }

  async function directory(get, source) {
    // Prefetch hints only. The older writer placed dense indexes at the tail.
    const first = 18000;
    const sb = verified(await get(0,48,first), '\x89HDF\r\n\x1a\n');
    check(u32(sb,8) === 0x00080802 && u64(sb,12) === 0 && u64(sb,20) === -1 &&
      u64(sb,28) === source.size, 'unsupported HDF5 superblock');
    const group = await header(get, u64(sb,36));
    // The observed writer with OHDR timestamps has its second group of
    // metadata near EOF. The newer one keeps its metadata near the start.
    if (group.flags & 32) await get(source.size-81000,81000);
    else await get(first,131072-first);
    const out = new Map();
    for (const link of await dense(get, group.fields.get(2), true)) {
      const n = link[10];
      check(link[0] === 1 && link[1] === 4 && n > 0 && link.length === 11+n+8,
        'invalid dataset link');
      const key = ascii(link.subarray(11,11+n));
      check(!out.has(key), 'duplicate dataset');
      out.set(key, u64(link,11+n));
    }
    return {out, global:await attributes(get,group)};
  }

  const BYTE_TYPE = '100000000100000000000800';
  const F32 = '11201f000400000000002000170800177f000000';
  const F64 = '11203f000800000000004000340b0034ff030000';

  function dims(data, ...counts) {
    check(data?.length === 4+16*counts.length && data[0] === 2 &&
      data[1] === counts.length && data[2] === 1 && data[3] === 1 &&
      counts.every((n,i) => u64(data,4+i*8) === n && u64(data,4+8*(counts.length+i)) === n),
      'invalid dataset dimensions');
  }

  function expect(attrs, key, wanted) {
    const field = attrs.get(key);
    check(field, 'missing ' + key);
    const {type,shape,value} = field;
    if (typeof wanted === 'string') {
      check(type.length === 8 && u32(type,0) === 19 && u32(type,4) === value.length &&
        hex(shape) === '02000000' && ascii(value) === wanted, 'unexpected ' + key);
    } else if (Array.isArray(wanted)) {
      dims(shape, wanted.length);
      check(hex(type) === BYTE_TYPE && value.length === wanted.length &&
        wanted.every((x,i) => value[i] === x), 'unexpected ' + key);
    } else {
      dims(shape,1);
      const f = new DataView(value.buffer, value.byteOffset, value.length);
      const narrow = key === 'add_offset' || key === 'scale_factor';
      check(hex(type) === (narrow ? F32 : F64) && value.length === (narrow ? 4 : 8) &&
        (narrow ? f.getFloat32(0,true) : f.getFloat64(0,true)) === wanted, 'unexpected ' + key);
    }
  }

  async function fixedGrid(get, links) {
    const projection = await header(get, links.get('goes_imager_projection'));
    const attrs = await attributes(get, projection);
    expect(attrs, 'grid_mapping_name', 'geostationary');
    expect(attrs, 'sweep_angle_axis', 'x');
    expect(attrs, 'longitude_of_projection_origin', -137);
    expect(attrs, 'latitude_of_projection_origin', 0);
    expect(attrs, 'perspective_point_height', H);
    expect(attrs, 'semi_major_axis', A);
    expect(attrs, 'semi_minor_axis', 6356752.31414);
    expect(attrs, 'inverse_flattening', 298.2572221);
    for (const [name, n, step, base] of [['x',2500,XS,X0], ['y',1500,-XS,Y0]]) {
      const obj = await header(get, links.get(name));
      const axis = await attributes(get, obj);
      expect(axis, 'units', 'rad');
      expect(axis, 'axis', name.toUpperCase());
      expect(axis, 'scale_factor', step);
      expect(axis, 'add_offset', base);
      dims(obj.fields.get(1), n);
      const layout = obj.fields.get(8);
      check(hex(obj.fields.get(3)) === '100800000200000000001000' && layout?.length === 18 &&
        u16(layout,0) === 0x103 && u64(layout,10) === n*2, 'unsupported grid coordinates');
      const values = await get(u64(layout,2), n*2);
      for (let i = 0; i < n; i++) check(u16(values,i*2) === i, 'shifted grid coordinates');
    }
  }

  async function chunkIndex(get, links, name, size) {
    const obj = await header(get, links.get(name));
    const attrs = await attributes(get, obj);
    expect(attrs, '_FillValue', [255]);
    expect(attrs, 'grid_mapping', 'goes_imager_projection');
    if (name === 'ACM') {
      expect(attrs, 'coordinates', 'y x');
      expect(attrs, 'flag_values', [0,1,2,3]);
      expect(attrs, 'flag_meanings', 'clear probably_clear probably_cloudy cloudy');
    } else {
      expect(attrs, 'units', '1');
      expect(attrs, 'flag_values', [0,1,2,3,4,5,6]);
      expect(attrs, 'flag_meanings',
        'good_quality_qf bad_quality_qf space_qf spare spare spare degraded_quality_qf');
      check(!attrs.has('flag_masks'), 'unsupported quality bits');
    }
    dims(obj.fields.get(1), 1500, 2500);
    const layout = obj.fields.get(8), pipeline = obj.fields.get(11);
    // Earlier writers used DEFLATE alone. A preceding one-byte shuffle
    // leaves this type unchanged. The last word is the compression level.
    const deflate = pipeline?.length === 12 && hex(pipeline.subarray(0,8)) === '0201010001000100';
    const shuffled = pipeline?.length === 22 &&
      hex(pipeline.subarray(0,18)) === '020202000100010001000000010001000100';
    check(hex(obj.fields.get(3)) === BYTE_TYPE && hex(obj.fields.get(5)) === '032b01000000ff' &&
      (deflate || shuffled) && u32(pipeline,pipeline.length-4) <= 9 &&
      layout?.length === 23 && layout[0] === 3 && layout[1] === 2 && layout[2] === 3 &&
      u32(layout,11) === 250 && u32(layout,15) === 250 && u32(layout,19) === 1,
      'unsupported mask storage');
    // Only the complete single-leaf v1 chunk tree for this exact 6 x 10 grid.
    const tree = await get(u64(layout,3), 24+60*40);
    check(tag(tree,'TREE') && tree[4] === 1 && tree[5] === 0 && u16(tree,6) === 60 &&
      u64(tree,8) === -1 && u64(tree,16) === -1, 'unsupported chunk tree');
    const found = [];
    for (let i = 0; i < 60; i++) {
      const p = 24+i*40;
      const n = u32(tree,p), row = u64(tree,p+8), col = u64(tree,p+16), at = u64(tree,p+32);
      check(n > 0 && n <= 65536 && at >= 48 && at+n <= size && u32(tree,p+4) === 0 &&
        row === 250*Math.floor(i/10) && col === 250*(i%10) && u64(tree,p+24) === 0,
        'invalid chunk index');
      if ((row === 250 || row === 500) && col === 2000) found.push({row, col, at, n});
    }
    return found;
  }

  async function plane(get, parts, signal) {
    const out = new Uint8Array(WIDTH*HEIGHT);
    for (const {row, col, at, n} of parts) {
      const raw = await get(at,n);
      // Do not feed a whole oversized compressed run before checking output.
      // Backpressure limits the input in flight even for pathological streams.
      let pos = 0;
      const z = new ReadableStream({
        pull(controller) {
          if (pos >= n) return controller.close();
          controller.enqueue(raw.subarray(pos, pos+512));
          pos += 512;
        }
      }, {highWaterMark:0}).pipeThrough(new DecompressionStream('deflate'));
      const tile = await exactly(z, 250*250, signal);
      for (let y = Math.max(row,TOP); y < Math.min(row+250,TOP+HEIGHT); y++) {
        const start = (y-row)*250+LEFT-col;
        out.set(tile.subarray(start,start+WIDTH),(y-TOP)*WIDTH);
      }
    }
    return out;
  }

  // Match mask_codes in tools/weather/mojave_observation.py. A missing
  // centre stays unknown even when every neighbouring site has good data.
  function grid(acm, dqf, sites) {
    const percentages = new Uint8Array(acm.length).fill(255);
    const ordinal = new Uint8Array(acm.length);
    for (let y = 1; y < HEIGHT-1; y++) {
      for (let x = 1; x < WIDTH-1; x++) {
        const i = y*WIDTH+x;
        if (dqf[i] !== 0 || acm[i] > 3) continue;
        let valid = 0, cloudy = 0;
        for (let j = i-WIDTH; j <= i+WIDTH; j += WIDTH) {
          for (let k = j-1; k <= j+1; k++) {
            if (dqf[k] === 0 && acm[k] <= 3) {
              valid++;
              if (acm[k] >= 2) cloudy++;
            }
          }
        }
        percentages[i] = Math.round(100*cloudy/valid);
        ordinal[i] = acm[i];
      }
    }
    const cloud = new Uint8Array(SITES), center = new Uint8Array(SITES);
    for (let i = 0; i < SITES; i++) {
      cloud[i] = percentages[sites[i]];
      center[i] = ordinal[sites[i]];
    }
    return {cloud, center};
  }

  async function read(input, sites, {signal} = {}) {
    const source = sourceInfo(input);
    if (!signal) signal = globalThis.AbortSignal?.timeout?.(30000);
    signal?.throwIfAborted();
    check(typeof DecompressionStream === 'function', 'deflate unavailable');
    check(sites instanceof Uint16Array && sites.length === SITES, 'invalid site count');
    const positions = new Uint16Array(sites);
    check(positions.every(i => i >= WIDTH && i < WIDTH*(HEIGHT-1) && i%WIDTH > 0 &&
      i%WIDTH < WIDTH-1), 'site outside mask window');
    const {get, stats} = ranges(source, signal);
    const {out:links, global} = await directory(get,source);
    expect(global,'dataset_name', source.key.split('/').pop());
    expect(global,'platform_ID', 'G18');
    expect(global,'scene_id', 'CONUS');
    const iso = ms => new Date(ms).toISOString().replace(/00Z$/, 'Z');
    expect(global,'time_coverage_start', iso(source.start));
    expect(global,'time_coverage_end', iso(source.end));
    await fixedGrid(get, links);
    const mask = await chunkIndex(get,links,'ACM',source.size);
    const quality = await chunkIndex(get,links,'DQF',source.size);
    const data = mask.concat(quality).sort((a,b) => a.at-b.at);
    for (let i = 1; i < data.length; i++)
      check(data[i-1].at+data[i-1].n <= data[i].at, 'overlapping mask chunks');
    const acm = await plane(get,mask,signal);
    const dqf = await plane(get,quality,signal);
    signal?.throwIfAborted();
    return {...grid(acm,dqf,positions), ...stats};
  }

  globalThis.GoesMask = Object.freeze({read,cells});
})();
