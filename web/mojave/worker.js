// The host loads MJV1 and optional MJR1/MJR2 relief and MJN1 roads and presents only the completed
// Blood glyph buffer. No map service, timers, tracking or storage writes.
'use strict';
const size = 73728068, reliefSize = 6647616, wideSize = 47893416, networkSize = 1172868;
const parts = [];
let wasm, state, stack;
let loaded = false, stopped = false, startedAt;
const imports = {
  mojave_web_read(pointer, length) {
    if (length === 0) return parts[0]?.length || 0;
    const next = parts.shift();
    if (!next || next.length !== length) return 0;
    new Uint8Array(wasm.memory.buffer, pointer, length).set(next);
    // The first read announces how many surveys are available.
    return 1 + parts.length;
  },
  mojave_web_step(pointer, length) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (length !== 19 || !state) return 0;
    const { ms, east, north, scale, route, metre, choice = 0, roads = false, pins = [] } = state;
    if (!Number.isInteger(choice) || choice < 0 || choice > 8 ||
        !Array.isArray(pins) || pins.length > 3 || !pins.every(pin =>
          Array.isArray(pin) && pin.length === 3 && pin.every(v => (v | 0) === v) &&
          pin[2] > 0 && pin[2] <= 7500)) throw new Error('Invalid road selection.');
    new Int32Array(wasm.memory.buffer, pointer, length).fill(0).set([
      Math.floor(ms / 86400000), ms % 86400000, east, north, scale, +route, metre,
      choice, +roads, pins.length, ...pins.flat()
    ]);
    return 1;
  },
  mojave_web_present(pointer, length, stamp, east, north, scale, targetE, targetN, height, months, land, snow, distance) {
    if (length !== 2560 * 1664) throw new Error('Unexpected frame size');
    const data = new Uint8ClampedArray(wasm.memory.buffer, pointer, length * 4);
    const message = {
      kind: 'picture', ms: Number(stamp), east, north, scale, targetE, targetN,
      height, months, land, snow, distance, serial: state.serial, elapsed: performance.now() - startedAt
    };
    message.bytes = data.slice();
    postMessage(message, [message.bytes.buffer]);
  }
};
function run() {
  const result = wasm.mojave_web_run();
  if (wasm.asyncify_get_state() !== 1) {
    throw new Error(result === 1 ? 'This survey is damaged or incompatible.' : 'The terrain could not be drawn.');
  }
  wasm.asyncify_stop_unwind();
}
async function unpack(zipped, expected) {
  const stream = new Blob([zipped]).stream().pipeThrough(new DecompressionStream('gzip'));
  const reader = stream.getReader(), value = new Uint8Array(expected);
  let index = 0;
  for (;;) {
    const block = await reader.read();
    if (block.done) break;
    if (index + block.value.length > expected) {
      await reader.cancel();
      throw new Error('Survey exceeds the expected size.');
    }
    value.set(block.value, index);
    index += block.value.length;
  }
  if (index !== expected) throw new Error('Incomplete terrain survey.');
  return value;
}
self.onmessage = async ({ data }) => {
  if (stopped) return;
  try {
    if (data.kind === 'load') {
      if (wasm) throw new Error('Survey already open.');
      const load = async (bytes, count) => {
        if (data.compressed) return unpack(bytes, count);
        if (!(bytes instanceof Uint8Array) || bytes.length !== count) throw new Error('Wrong survey size.');
        return bytes;
      };
      parts.push(await load(data.pack, size));
      let wide = false;
      if (data.relief) {
        const bytes = data.relief;
        // A gzip trailer chooses a fixed allocation only. unpack still checks
        // the entire stream length and Blood validates the decoded structure.
        const length = data.compressed && bytes.byteLength >= 4
          ? new DataView(bytes.buffer, bytes.byteOffset + bytes.byteLength - 4, 4).getUint32(0, true)
          : bytes.byteLength;
        if (length !== reliefSize && length !== wideSize) throw new Error('Wrong relief size.');
        wide = length === wideSize;
        parts.push(await load(bytes, length));
      }
      if (data.network) parts.push(await load(data.network, networkSize));
      const result = await WebAssembly.instantiate(data.module, { env: imports });
      wasm = result.instance.exports;
      wasm.__wasm_call_ctors?.();
      const bytes = 512 * 1024;
      stack = wasm.blood_alloc(bytes, 16) >>> 0;
      if (!stack) throw new Error('Unable to allocate the terrain stack.');
      new Uint32Array(wasm.memory.buffer, stack, 2).set([stack + 8, stack + bytes]);
      run();
      loaded = true;
      postMessage({ kind: 'ready', wide, relief: !!data.relief, network: !!data.network });
    } else if (data.kind === 'view' && loaded) {
      state = data;
      startedAt = performance.now();
      wasm.asyncify_start_rewind(stack);
      run();
    }
  } catch (error) {
    stopped = true;
    postMessage({ kind: 'error', message: error.message });
  }
};
