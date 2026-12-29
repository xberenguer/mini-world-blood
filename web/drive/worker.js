'use strict';
// Blood alone advances the vehicle, illuminates the terrain and renders
// the glyphs. The worker owns the survey and weather arrays and the Wasm heap.
let wasm, stack, map, request, ready = false, stopped = false;
let blocked = false;
const imports = {
  drive_web_read(slot, pointer, size) {
    const source = map[slot];
    if (!source || source.byteLength !== size) return 0;
    new Uint8Array(wasm.memory.buffer, pointer, size).set(source);
    map[slot] = null;
    return 1;
  },
  drive_web_step(pointer, slots, weather, limit, grid, gridLimit) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (!request || slots !== 8) return 0;
    const [size,scan] = RegionWire.write(wasm.memory,request,weather,limit,grid,gridLimit);
    const {start, seek, position, zoom, origin=0} = request;
    new Int32Array(wasm.memory.buffer,pointer,slots).set([
      Math.floor(start / 86400000), start % 86400000, origin ? -origin : +seek,
      origin && seek ? -position-1 : position, zoom, size, scan, request.baker ? 1 : 0
    ]);
    return 1;
  },
  drive_web_blocked() {
    // Blood rejected the origin before consuming the weather command.
    blocked = true;
    postMessage({kind:'blocked',id:request.id});
  },
  drive_web_show(pointer, count, elapsed, total, metres, speed, stage, east, north, height, lat, lon, at, words, incident, temp, size, town) {
    if (words !== 15) throw new Error('Invalid weather summary.');
    const weather = Array.from(new Int32Array(wasm.memory.buffer,at,words));
    if (size !== 4) throw new Error('Invalid station temperature.');
    const temperature = Array.from(new Int32Array(wasm.memory.buffer,temp,size));
    if (count !== 2560 * 1664) throw new Error('Unexpected drive frame.');
    const pixels = new Uint8ClampedArray(wasm.memory.buffer, pointer, count * 4).slice();
    postMessage({kind:'frame', id:request.id, start:request.start, origin:request.origin || 0, zoom:request.zoom,
      pixels,elapsed,total,metres,speed,stage,east,north,height,lat,lon,weather,temperature,incident,
      baker:!!request.baker,town:!!town,version:request.version},[pixels.buffer]);
  }
};
function run() {
  const status = wasm.drive_web_run();
  if (wasm.asyncify_get_state() !== 1) {
    throw new Error(['Drive stopped.', 'Incompatible survey.', 'Departure outside range.',
      'Unable to render this section.'][status] || 'Drive failed.');
  }
  wasm.asyncify_stop_unwind();
}

// The hosted drive groups up to 64 adjacent tiles at a time. Undo both
// byte differences inside one square, starting over at each tile edge.
function undoSlopes(block, start, side) {
  let at = start;
  for (let y = 0; y < side; y++) {
    let west = 0;
    for (let x = 0; x < side; x++,at++) {
      west += block[at];
      block[at] = west + (y ? block[at-side] : 0);
    }
  }
}

function landBatch(out, start, block, count) {
  for (let t = 0; t < count; t++) {
    const at = start + 2656*t;
    out.set(block.subarray(2048*t,2048*(t+1)),at);
    const low = 2048*count + 256*t, high = low + 256*count;
    undoSlopes(block,low,16);
    for (let k = 0; k < 256; k++) {
      if (k >= 16) block[high+k] += block[high+k-16];
      out[at+2048+2*k] = block[low+k];
      out[at+2049+2*k] = block[high+k];
    }
    for (let s = 0; s < 4; s++) {
      const src = 2560*count + 4*t + s, dst = at+2560+24*s;
      for (let k = 0; k < 24; k++) {
        out[dst+k] = block[src+4*count*k] + (k >= 7 && k < 18 ? out[dst+k-1] : 0);
      }
    }
  }
}

function heightBatch(out, start, block, count) {
  for (let t = 0; t < count; t++) {
    const at = start + 5120*t, low = 1024*count + 4096*t;
    undoSlopes(block,low,64);
    // Unwrap each 2 by 4 group around its first point. The midpoint
    // predicts the low byte. The correction and high byte are exact.
    for (let a = 0; a < 512; a++) {
      const corner = low + (a>>5)*256 + (a&31)*2;
      const origin = block[corner]-128;
      let min = 128, max = 128;
      for (let y = 0; y < 4; y++) {
        const left = (block[corner+64*y]-origin)&255;
        const right = (block[corner+64*y+1]-origin)&255;
        min = Math.min(min,left,right);
        max = Math.max(max,left,right);
      }
      out[at+2*a] = origin + ((min+max+1)>>1) + block[512*t+a];
      out[at+2*a+1] = block[512*count+512*t+a];
    }
    for (let k = 0; k < 4096; k++) {
      const anchor = at + (k>>8)*64 + (k&62);
      out[at+1024+k] = block[low+k] - out[anchor];
    }
  }
}

function terrainLayout({codec,size,href}) {
  if (codec === undefined) return null; // Original gzip, including every offline layer.
  const height = codec === 'height';
  const grid = [32611,380928,3763200,576,480,512,7020];
  const header = height
    ? [0x31485254,35942464,...grid,64,5120,8,4,2,4,0xa7743ed1]
    : [0x314c5254,19198144,...grid,553024,2656,8,32,4,2024,2021];
  if (!href || (!height && codec !== 'land') || size !== header[1]) {
    throw new Error('Invalid drive terrain layout.');
  }
  return {header,decode:height ? heightBatch : landBatch};
}

function restoreTerrain(bytes, {header,decode}) {
  const info = new DataView(bytes.buffer,bytes.byteOffset,64);
  if (header.some((word,i) => info.getUint32(4*i,true) !== word)) {
    throw new Error('Invalid drive terrain header.');
  }
  const stride = header[10], block = new Uint8Array(64*stride);
  for (let tile = 0; tile < header[8]; tile += 64) {
    const count = Math.min(64,header[8]-tile), at = header[9]+tile*stride;
    block.set(bytes.subarray(at,at+count*stride));
    decode(bytes,at,block,count);
  }
}

async function unpack(part) {
  const layout = terrainLayout(part);
  let stream;
  if (part.href) {
    const link = new URL(part.href);
    if (part.bytes || !/^https?:$/.test(link.protocol) ||
        !/\/[a-f0-9]{64}\.gz$/.test(link.pathname) || link.search || link.hash) {
      throw new Error('Invalid drive download.');
    }
    const reply = await fetch(link, {credentials:'omit', redirect:'error', referrerPolicy:'no-referrer'});
    if (!reply.ok || !reply.body) throw new Error('Unable to load the road survey.');
    stream = reply.body;
    // Some deployments add HTTP Content-Encoding to gzip files.
    if (!/\bgzip\b/i.test(reply.headers.get('Content-Encoding') || '')) {
      stream = stream.pipeThrough(new DecompressionStream('gzip'));
    }
  } else {
    stream = new Blob([part.bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  }
  const reader = stream.getReader();
  const result = new Uint8Array(part.size);
  let at = 0;
  for (;;) {
    const {value,done} = await reader.read();
    if (done) break;
    if (at + value.length > part.size) {
      await reader.cancel();
      throw new Error('Incorrect layer size.');
    }
    result.set(value, at);
    at += value.length;
  }
  if (at !== result.length) throw new Error('Incomplete survey.');
  if (layout) restoreTerrain(result,layout);
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256',result));
  if (Array.from(hash,v => v.toString(16).padStart(2,'0')).join('') !== part.digest) {
    throw new Error('A survey file changed. Reload this page.');
  }
  return result;
}
self.onmessage = async ({data}) => {
  if (stopped) return;
  try {
    if (data.kind === 'load' && !wasm) {
      if (![9,12].includes(data.files.length)) throw new Error('Missing drive data.');
      const [code,...surveys] = await Promise.all(data.files.map(unpack));
      map = surveys;
      const instance = await WebAssembly.instantiate(code,{env:imports});
      wasm = instance.instance.exports;
      wasm.__wasm_call_ctors?.();
      const n = 512 * 1024;
      stack = wasm.blood_alloc(n,16) >>> 0;
      if (!stack) throw new Error('Unable to allocate the drive stack.');
      new Uint32Array(wasm.memory.buffer,stack,2).set([stack+8,stack+n]);
      run();
      ready = true;
      postMessage({kind:'ready'});
    } else if (data.kind === 'render' && ready) {
      // Retry the pending replay selection on the next valid trip. An
      // explicit opt-out (null) or a new selection always takes priority.
      if (blocked) {
        if (data.reports === undefined) data.reports = request.reports;
        if (data.grid === undefined) data.grid = request.grid;
        blocked = false;
      }
      request = data;
      wasm.asyncify_start_rewind(stack);
      run();
    }
  } catch (e) {
    stopped = true;
    postMessage({kind:'error', message:e.message});
  }
};
