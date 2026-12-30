'use strict';
// Host only. All layers, movement, occlusion and ASCII are shared Blood.
let wasm, stack, layers, current, localArt, screen;
let broken = false;
// This release uses an uncompressed ZIP for bounded random access.
// Only its small, pinned directory is decoded. Never extract paths.
// Blood checks each payload's full header, edition and CRC before use.
let groundFile, groundIndex;
async function terrainIndex(file) {
  if (file.size !== 766526506 || typeof FileReaderSync !== 'function') throw Error();
  const raw = await file.slice(766517142).arrayBuffer();
  const digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),
    n => n.toString(16).padStart(2,'0')).join('');
  if (digest !== '9e3dc63b7133c399b28c0f058c91677850ac1cde32f7a8d53327ba3f2da2b8e7') throw Error();
  const entries = new Map(), data = new DataView(raw);
  let at = 0;
  for (let i=0;i<150;i++) {
    const n = data.getUint16(at+28,true);
    const name = new TextDecoder().decode(new Uint8Array(raw,at+46,n));
    const part = i ? 24+Number(/^la-detail-(\d+)\.bin$/.exec(name)[1]) : 23;
    const offset = data.getUint32(at+42,true)+30+n;
    const size = data.getUint32(at+24,true);
    if (size !== (i ? 4500068 : 96000068) || offset+size>766517142) throw Error();
    entries.set(part,{offset,size});
    at += 46+n;
  }
  return entries;
}

function readTerrain(part, ptr, len) {
  const span = groundIndex?.get(part);
  if (!groundFile || !span || span.size !== len) return 0;
  try {
    // FileReaderSync runs only in this dedicated worker. Never retain
    // a second set of decoded tiles in JS or transfer the full ZIP.
    const raw = new FileReaderSync().readAsArrayBuffer(groundFile.slice(span.offset,span.offset+len));
    if (raw.byteLength !== len) return 0;
    new Uint8Array(wasm.memory.buffer, ptr, len).set(new Uint8Array(raw));
    return 1;
  } catch { return 0; }
}

const env = {
  la_web_read(part, ptr, len) {
    // A selected local file has its own slot outside the survey and terrain ranges.
    if (part === -1) {
      if (!current?.grades || len !== current.grades.length) return 0;
      new Uint8Array(wasm.memory.buffer, ptr, len).set(current.grades);
      current.grades = undefined;
      return 1;
    }
    if (part >= 23) return readTerrain(part, ptr, len);
    const data = layers[part];
    if (!data || len !== data.length) return 0;
    new Uint8Array(wasm.memory.buffer, ptr, len).set(data);
    layers[part] = null;
    return 1;
  },
  la_web_plates(p, n, q, m) {
    if (!localArt || n !== 3840*2160 || n !== m) return 0;
    for (const [i, offset] of [p, q].entries()) {
      if (localArt[i].length !== n) return 0;
      new Uint32Array(wasm.memory.buffer, offset, n).set(localArt[i]);
    }
    localArt = null;
    return 1;
  },
  la_web_step(pointer, length, weather, limit, grid, gridLimit) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (length !== 15 || !current) return 0;
    const [size,scan] = RegionWire.write(wasm.memory,current,weather,limit,grid,gridLimit);
    const {ms, camera, art} = current;
    new Int32Array(wasm.memory.buffer, pointer, length).set([
      Math.floor(ms / 86400000), ms % 86400000, ...camera, art, size, scan, current.groundAction || 0,
      current.grades === null ? -1 : current.grades ? 1 : 0
    ]);
    return 1;
  },
  la_web_show(pointer, length, east, north, zoom, day, lat, lon, at, words, temp, size, material, gradeChange) {
    if (length !== 2560*1664) throw new Error('Invalid projection size.');
    const rgba = new Uint8ClampedArray(wasm.memory.buffer, pointer, length*4);
    if (words !== 15) throw new Error('Invalid report summary.');
    const weather = Array.from(new Int32Array(wasm.memory.buffer,at,words));
    if (size !== 4) throw new Error('Invalid station temperature.');
    const temperature = Array.from(new Int32Array(wasm.memory.buffer,temp,size));
    const info = {kind:'frame', ms:current.ms, east, north, zoom, day, lat, lon, weather, temperature,
      version:current.version,material,gradeChange,groundError:current.groundError};
    if (material<0) groundFile = groundIndex = undefined;
    if (screen) {
      screen.putImageData(new ImageData(rgba, 2560, 1664), 0, 0);
      postMessage(info);
    } else {
      info.bytes = rgba.slice();
      postMessage(info, [info.bytes.buffer]);
    }
  }
};

function resume() {
  const result = wasm.la_web_run();
  if (wasm.asyncify_get_state() !== 1) {
    throw new Error(result === 1 ? 'Survey verification failed.' :
      result === 3 ? 'Cannot open personal wallpapers.' : 'Cannot render this view.');
  }
  wasm.asyncify_stop_unwind();
}

// Reverse hosted layouts after bounded decompression. Older outline and
// surface archives remain readable. Blood always receives the original data.
function unpackBuildings(bytes, edges = false) {
  if (bytes.length < 64) throw new Error('Partial outline header.');
  const meta = new DataView(bytes.buffer, bytes.byteOffset, 64);
  const u32 = at => meta.getUint32(at,true);
  const tiles = u32(40)*u32(44), count = u32(52);
  const start = 64+16*tiles, tail = start+10*count, pairs = (bytes.length-tail)/2;
  if (u32(0) !== 0x3148414c || u32(4) !== bytes.length || u32(48) !== 2 ||
      !tiles || !Number.isInteger(pairs) || pairs < 3*count) {
    throw new Error('Invalid outline directory.');
  }
  const out = new Uint8Array(bytes.length);
  out.set(bytes.subarray(0,64));
  for (let lane = 0; lane < 16; lane++) {
    let source = 64+lane*tiles;
    for (let at = 64+lane; at < start; at += 16) out[at] = bytes[source++];
  }
  // The edges layout puts the first pair of every record together.
  // For an ordinary small ring this pair is its slope and first axis.
  let at = start, i = edges ? count : 0;
  const pair = index => {
    if (index >= pairs) throw new Error('Missing outline ring.');
    const low = bytes[tail+index], high = bytes[tail+pairs+index];
    out[at++] = low;
    out[at++] = high;
    return low+256*high;
  };
  for (let record = 0; record < count; record++) {
    for (let lane = 0; lane < 10; lane++) out[at++] = bytes[start+lane*count+record];
    let n = out[at-9];
    const stride = out[at-7]&128 ? 2 : 1;
    if (edges && (out[at-7]&16)) {
      const span = out[at-10], code = bytes[tail+record], slope = (code<<24)>>25;
      if (n < 3 || stride !== 1 || !span || span > 63 || i+n-1 > pairs ||
          bytes[tail+pairs+record] || Math.abs(slope) > 16) throw new Error('Invalid outline steps.');
      out[at-7] ^= 16;
      const begin = at;
      let x = 0, y = 0, west = 0, south = 0, east = 0, north = 0;
      at += 2;
      for (let k = 1; k < n; k++,i++) {
        const u = (bytes[tail+i]<<24)>>24;
        const v = ((bytes[tail+pairs+i]+((slope*u+8)>>4))<<24)>>24;
        if ((code^k)&1) { x -= v; y += u; }
        else { x += u; y += v; }
        if (x < west) west = x;
        if (x > east) east = x;
        if (y < south) south = y;
        if (y > north) north = y;
        out[at++] = x;
        out[at++] = y;
      }
      if (east-west > 2*span || north-south > 2*span) throw new Error('Invalid outline span.');
      // Each axis attains zero somewhere in the original ring. Translation
      // in the byte array also restores a first vertex away from the origin.
      for (let p = begin; p < at; p += 2) {
        out[p] -= west;
        out[p+1] -= south;
      }
      continue;
    }
    const simple = n !== 0;
    if (!n) {
      const rings = pair(edges ? record : i++);
      if (rings < 1 || rings > 213) throw new Error('Invalid outline rings.');
      for (let r = 0; r < rings; r++) {
        const corners = pair(i++);
        if (corners < 3) throw new Error('Short outline ring.');
        n += corners;
      }
    } else if (edges) pair(record);
    const next = i + stride*n - (edges && simple ? 1 : 0);
    if (n < 3 || n > 640 || next > pairs) throw new Error('Invalid outline length.');
    while (i < next) {
      out[at++] = bytes[tail+i];
      out[at++] = bytes[tail+pairs+i++];
    }
  }
  if (at !== bytes.length || i !== pairs) throw new Error('Trailing outline data.');
  return out;
}

function unpackSurface(bytes, relief = false) {
  if (bytes.length !== 58372868 || new DataView(bytes.buffer,bytes.byteOffset,4)
      .getUint32(0,true) !== 0x3147414c) throw new Error('Invalid ground survey.');
  let start = 64;
  for (const [w,h] of [[4000,3000],[1000,750]]) {
    const n = w*h, lanes = bytes.slice(start,start+2*n);
    if (relief) {
      for (let row = 0; row < n; row += w) {
        for (let x = row+1; x < row+w; x++) lanes[x] += lanes[x-1];
      }
    }
    for (let k = 0; k < 2; k++) {
      let pos = start+k, i = k*n;
      for (let x = 0; x < w; x++,pos+=2) bytes[pos] = lanes[i++];
      for (let x = w; x < n; x++,pos+=2) bytes[pos] = lanes[i++]+bytes[pos-2*w];
    }
    if (relief) {
      // Reuse the height scratch space to reconstruct all sixteen RGB bits.
      const color = start+2*n;
      lanes.set(bytes.subarray(color,color+2*n));
      for (let j = 0; j < n; j++) {
        if (j >= w) lanes[j] += lanes[j-w];
        const high = lanes[j], low = lanes[n+j], g = high&63;
        const r = ((low&15)+((high&64)>>2)+(g>>1)-5)&31;
        const b = ((low>>4)+((high&128)>>3)+(g>>1)-10)&31;
        const word = (r<<11) | (g<<5) | b;
        bytes[color+2*j] = word;
        bytes[color+2*j+1] = word>>8;
      }
    }
    start += 4*n;
  }
  if (relief) {
    const climate = bytes.slice(start,-4), cells = 640*480;
    for (let k = 0; k < 24; k++) {
      const monthly = k >= 7 && k < 18;
      for (let j = 0, pos = start+k; j < cells; j++,pos+=24) {
        bytes[pos] = climate[k*cells+j] + (monthly ? bytes[pos-1] : 0);
      }
    }
  }
  return bytes;
}

function unpackLinks(bytes) {
  const count = 883534, start = 18500;
  if (bytes.length !== start+6*count) throw new Error('Partial road survey.');
  const data = new DataView(bytes.buffer,bytes.byteOffset,bytes.length);
  if (data.getUint32(0,true) !== 0x3153524c || data.getUint32(52,true) !== count ||
      data.getUint32(56,true) !== start) throw new Error('Invalid road survey.');
  const lanes = bytes.slice(start);
  let east = 0, north = 0;
  for (let i = 0, pos = start; i < count; i++,pos+=6) {
    const a = lanes[4*count+i], b = lanes[5*count+i];
    const x = (east+lanes[i]+((a&7)<<8)-128)&2047;
    const y = (north+lanes[count+i]+((a&56)<<5)-128)&2047;
    east = (x+lanes[2*count+i]+((b&7)<<8)-128)&2047;
    north = (y+lanes[3*count+i]+((b&56)<<5)-128)&2047;
    data.setUint32(pos,x | (y<<11) | (east<<22),true);
    data.setUint16(pos+4,(east>>10) | (north<<1) | ((a&192)<<8) | ((b&192)<<6),true);
  }
  return bytes;
}

async function decode({size,bytes,href,codec,digest}) {
  let stream;
  if (!Number.isSafeInteger(size) || size < 1 || size > 96*1024*1024) {
    throw new Error('Invalid layer size.');
  }
  if (href) {
    const url = new URL(href);
    if (bytes || !/^https?:$/.test(url.protocol) || !/\/[0-9a-f]{64}\.gz$/.test(url.pathname) ||
        !['raw','outline','surface','edges','relief','links'].includes(codec) ||
        !/^[0-9a-f]{64}$/.test(digest)) {
      throw new Error('Invalid survey request.');
    }
    const response = await fetch(url, {mode:'same-origin',credentials:'omit',redirect:'error'});
    if (!response.ok || !response.body) throw new Error('Could not download a map layer.');
    stream = response.body;
    if (!response.headers.get('Content-Encoding')?.includes('gzip')) {
      stream = stream.pipeThrough(new DecompressionStream('gzip'));
    }
  } else {
    stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  }
  const reader = stream.getReader();
  const out = new Uint8Array(size);
  let at = 0;
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    if (at + value.length > size) {
      await reader.cancel();
      throw new Error('Invalid file length.');
    }
    out.set(value, at);
    at += value.length;
  }
  if (at !== size) throw new Error('Incomplete survey.');
  if (!href) return out;
  let raw = out;
  if (codec === 'outline' || codec === 'edges') raw = unpackBuildings(out,codec === 'edges');
  if (codec === 'surface' || codec === 'relief') raw = unpackSurface(out,codec === 'relief');
  if (codec === 'links') raw = unpackLinks(out);
  const sha = await crypto.subtle.digest('SHA-256',raw);
  const check = Array.from(new Uint8Array(sha),v => v.toString(16).padStart(2,'0')).join('');
  if (check !== digest) throw new Error('Map layer verification failed.');
  return raw;
}

self.onmessage = async ({data}) => {
  if (broken) return;
  try {
    if (data.kind === 'start') {
      if (wasm) throw new Error('Already loaded.');
      if (data.canvas) screen = data.canvas.getContext('2d', {alpha:false});
      const [module, ...surveys] = await Promise.all(data.files.map(decode));
      layers = surveys;
      const init = await WebAssembly.instantiate(module, {env});
      wasm = init.instance.exports;
      wasm.__wasm_call_ctors?.();
      const bytes = 512*1024;
      stack = wasm.blood_alloc(bytes, 16) >>> 0;
      if (!stack) throw new Error('Cannot allocate the view.');
      new Uint32Array(wasm.memory.buffer, stack, 2).set([stack+8, stack+bytes]);
      resume();
      postMessage({kind:'ready'});
    } else if (data.kind === 'view' && wasm) {
      current = data;
      localArt = data.plates;
      if (data.ground === null) {
        groundFile = groundIndex = undefined;
        current.groundAction = -1;
      } else if (data.ground) {
        try {
          groundIndex = await terrainIndex(data.ground);
          groundFile = data.ground;
          current.groundAction = 1;
        } catch { current.groundError = true; }
      }
      current.ground = undefined;
      wasm.asyncify_start_rewind(stack);
      resume();
    }
  } catch (e) {
    broken = true;
    postMessage({kind:'error', message:e.message});
  }
};
