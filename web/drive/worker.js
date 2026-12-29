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
    if (!request || slots !== 7) return 0;
    const [size,scan] = RegionWire.write(wasm.memory,request,weather,limit,grid,gridLimit);
    const {start, seek, position, zoom, origin=0} = request;
    new Int32Array(wasm.memory.buffer,pointer,slots).set([
      Math.floor(start / 86400000), start % 86400000, origin ? -origin : +seek,
      origin && seek ? -position-1 : position, zoom, size, scan
    ]);
    return 1;
  },
  drive_web_blocked() {
    // Blood rejected the origin before consuming the weather command.
    blocked = true;
    postMessage({kind:'blocked',id:request.id});
  },
  drive_web_show(pointer, count, elapsed, total, metres, speed, stage, east, north, height, lat, lon, at, words, incident, temp, size) {
    if (words !== 15) throw new Error('Invalid weather summary.');
    const weather = Array.from(new Int32Array(wasm.memory.buffer,at,words));
    if (size !== 4) throw new Error('Invalid station temperature.');
    const temperature = Array.from(new Int32Array(wasm.memory.buffer,temp,size));
    if (count !== 2560 * 1664) throw new Error('Unexpected drive frame.');
    const pixels = new Uint8ClampedArray(wasm.memory.buffer, pointer, count * 4).slice();
    postMessage({kind:'frame', id:request.id, start:request.start, origin:request.origin || 0, zoom:request.zoom,
      pixels,elapsed,total,metres,speed,stage,east,north,height,lat,lon,weather,temperature,incident,version:request.version},[pixels.buffer]);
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
async function unpack(part) {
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
