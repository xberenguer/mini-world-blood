'use strict';
// Host only. All layers, movement, occlusion and ASCII are shared Blood.
let wasm, stack, layers, current, localArt, screen;
let broken = false;
const env = {
  la_web_read(part, ptr, len) {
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
  la_web_step(pointer, length) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (length !== 11 || !current) return 0;
    const {ms, camera, art} = current;
    new Int32Array(wasm.memory.buffer, pointer, length).set([
      Math.floor(ms / 86400000), ms % 86400000, ...camera, art
    ]);
    return 1;
  },
  la_web_show(pointer, length, east, north, zoom, day) {
    if (length !== 2560*1664) throw new Error('Invalid projection size.');
    const rgba = new Uint8ClampedArray(wasm.memory.buffer, pointer, length*4);
    const info = {kind:'frame', ms:current.ms, east, north, zoom, day};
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

async function decode({size, bytes}) {
  const reader = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')).getReader();
  const out = new Uint8Array(size);
  let at = 0;
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    if (at + value.length > size) throw new Error('Invalid file length.');
    out.set(value, at);
    at += value.length;
  }
  if (at !== size) throw new Error('Incomplete survey.');
  return out;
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
      wasm.asyncify_start_rewind(stack);
      resume();
    }
  } catch (e) {
    broken = true;
    postMessage({kind:'error', message:e.message});
  }
};
