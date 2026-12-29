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

// Reverse the two transport layouts after bounded decompression. Neither
// layout changes the survey that the native and Wasm readers receive.
function unpackBuildings(bytes) {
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
  let at = start, i = 0;
  const pair = () => {
    if (i >= pairs) throw new Error('Missing outline ring.');
    const low = bytes[tail+i], high = bytes[tail+pairs+i++];
    out[at++] = low;
    out[at++] = high;
    return low+256*high;
  };
  for (let record = 0; record < count; record++) {
    for (let lane = 0; lane < 10; lane++) out[at++] = bytes[start+lane*count+record];
    let n = out[at-9];
    const stride = out[at-7]&128 ? 2 : 1;
    if (!n) {
      const rings = pair();
      if (rings < 1 || rings > 213) throw new Error('Invalid outline rings.');
      for (let r = 0; r < rings; r++) {
        const corners = pair();
        if (corners < 3) throw new Error('Short outline ring.');
        n += corners;
      }
    }
    const next = i + stride*n;
    if (n < 3 || n > 640 || next > pairs) throw new Error('Invalid outline length.');
    while (i < next) {
      out[at++] = bytes[tail+i];
      out[at++] = bytes[tail+pairs+i++];
    }
  }
  if (at !== bytes.length || i !== pairs) throw new Error('Trailing outline data.');
  return out;
}

function unpackSurface(bytes) {
  if (bytes.length !== 58372868 || new DataView(bytes.buffer,bytes.byteOffset,4)
      .getUint32(0,true) !== 0x3147414c) throw new Error('Invalid ground survey.');
  let start = 64;
  for (const [w,h] of [[4000,3000],[1000,750]]) {
    const n = w*h, lanes = bytes.slice(start,start+2*n);
    for (let k = 0; k < 2; k++) {
      let pos = start+k, i = k*n;
      for (let x = 0; x < w; x++,pos+=2) bytes[pos] = lanes[i++];
      for (let x = w; x < n; x++,pos+=2) bytes[pos] = lanes[i++]+bytes[pos-2*w];
    }
    start += 4*n;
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
        !['raw','outline','surface'].includes(codec) || !/^[0-9a-f]{64}$/.test(digest)) {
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
  const raw = codec === 'outline' ? unpackBuildings(out) :
    codec === 'surface' ? unpackSurface(out) : out;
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
      wasm.asyncify_start_rewind(stack);
      resume();
    }
  } catch (e) {
    broken = true;
    postMessage({kind:'error', message:e.message});
  }
};
