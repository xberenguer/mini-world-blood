// The host passes local survey files to Blood and presents only the completed
// glyph buffer. No map service, timers, tracking or storage writes.
'use strict';
const size = 73728068, reliefSize = 6647616, wideSize = 47893416, networkSize = 1172868;
const parts = [];
// Keep handles to the user's selection. Never expand the entire region
// in JavaScript. Blood requests each visible section by its grid address.
const localSections = new Map();
function registerSections(files) {
  if (!Array.isArray(files) || !files.length || files.length > 240 ||
      typeof FileReaderSync !== 'function') return false;
  const pending = new Map();
  for (const file of files) {
    if (!(file instanceof Blob) || typeof file.name !== 'string' || file.size > 12*1024*1024) return false;
    const match = /^mojave-(\d\d)-(\d\d)-4x2\.mjz$/.exec(file.name);
    if (!match) return false;
    const col = +match[1], row = +match[2];
    if (col >= 48 || row >= 40 || col % 4 || row % 2) return false;
    const id = 12*(row/2) + col/4;
    if (pending.has(id)) return false;
    pending.set(id,file);
  }
  for (const [id,file] of pending) localSections.set(id,file);
  return true;
}
let wasm, state, stack;
let loaded = false, stopped = false, startedAt;
let layers = 0;
// A late load uses the same read import as the base survey. Length checks
// bound the copies. Blood validates the pack and reports accepted layers.
async function additions({ material, reports, scans, fine, cover25 }) {
  let accept = 0;
  const local = async (a, n) => {
    if (a instanceof Uint8Array && a.length === n) return a;
    if (!(a instanceof Blob) || a.size !== n) return null;
    if (typeof FileReaderSync === 'function') return a;
    try { return new Uint8Array(await a.arrayBuffer()); } catch { return null; }
  };
  if (!(layers & 1) && material) {
    const file = await local(material, 98304064);
    if (file) {
      parts.push(file);
      accept |= 1;
    }
  }
  if (!(layers & 4) && fine) {
    const file = await local(fine, (fine.size ?? fine.length) === 176284256 ? 176284256 : 991296);
    if (file) {
      parts.push(file);
      accept |= 4;
    }
  }
  if (((layers | accept) & 1) && !(layers & 8) && cover25) {
    const file = await local(cover25, 98304080);
    if (file) {
      parts.push(file);
      accept |= 8;
    }
  }
  if (!(layers & 2) && reports && scans) {
    const csv = await local(reports, 611729);
    const sky = csv && await local(scans, 94384512);
    if (sky) {
      parts.push(csv, sky);
      accept |= 2;
    }
  }
  return accept;
}
const imports = {
  mojave_web_read(pointer, length) {
    if (length === 0) return parts[0]?.size ?? parts[0]?.length ?? 0;
    const next = parts.shift();
    if (!next || (next.size ?? next.length) !== length) return 0;
    const dest = new Uint8Array(wasm.memory.buffer, pointer, length);
    if (next instanceof Blob) {
      // Read a few MiB at a time on this dedicated worker. Avoid a second
      // full-size buffer while the original survey is still on screen.
      const reader = new FileReaderSync(), step = 4 * 1024 * 1024;
      try {
        for (let i = 0; i < length; i += step) {
          const chunk = reader.readAsArrayBuffer(next.slice(i, i + step));
          if (chunk.byteLength !== Math.min(step, length - i)) return 0;
          dest.set(new Uint8Array(chunk), i);
        }
      } catch { return 0; }
    } else dest.set(next);
    // The first read announces how many surveys are available.
    return 1 + parts.length;
  },
  mojave_web_section(id, pointer, length) {
    const file = localSections.get(id);
    if (!file) return 0;
    if (!length) return file.size || -1;
    if (file.size !== length) return -1;
    try {
      const chunk = new FileReaderSync().readAsArrayBuffer(file);
      if (chunk.byteLength !== length) return -1;
      new Uint8Array(wasm.memory.buffer, pointer, length).set(new Uint8Array(chunk));
      return length;
    } catch { return -1; }
  },
  mojave_web_step(pointer, length) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (length !== 21 || !state) return 0;
    const { ms, east, north, scale, route, metre, choice = 0, roads = false, pins = [] } = state;
    if (!Number.isInteger(choice) || choice < 0 || choice > 8 ||
        !Array.isArray(pins) || pins.length > 3 || !pins.every(pin =>
          Array.isArray(pin) && pin.length === 3 && pin.every(v => (v | 0) === v) &&
          pin[2] > 0 && pin[2] <= 7500)) throw new Error('Invalid road selection.');
    const command = new Int32Array(wasm.memory.buffer, pointer, length);
    command.fill(0).set([
      Math.floor(ms / 86400000), ms % 86400000, east, north, scale, +route, metre,
      choice, +roads, pins.length, ...pins.flat()
    ]);
    command[19] = state.enabled & 31;
    command[20] = state.add;
    return 1;
  },
  mojave_web_present(pointer, length, stamp, east, north, scale, targetE, targetN, height, months, land, snow, distance,
                     accepted, reports, observations, active, rejected) {
    if (length !== 2560 * 1664) throw new Error('Unexpected frame size');
    layers = accepted;
    // A failed 25 m parent must not silently carry a rejected selection
    // into a later, unrelated file pick.
    if (!(layers & 16)) localSections.clear();
    const data = new Uint8ClampedArray(wasm.memory.buffer, pointer, length * 4);
    const message = {
      kind: 'picture', ms: Number(stamp), east, north, scale, targetE, targetN,
      height, months, land, snow, distance, layers, reports, observations,
      active, rejected, registered: localSections.size, selectionError: state.selectionError,
      serial: state.serial, elapsed: performance.now() - startedAt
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
      // Base layers are copied once. Only the 10 m files remain addressable.
      const { material, reports, scans, fine, cover25, sections, ...view } = data;
      const add = await additions({ material, reports, scans, fine, cover25 });
      const selected = sections?.length && registerSections(sections);
      state = { ...view, add: add | (selected ? 16 : 0),
        selectionError: !!sections?.length && !selected };
      startedAt = performance.now();
      wasm.asyncify_start_rewind(stack);
      run();
    }
  } catch (error) {
    stopped = true;
    postMessage({ kind: 'error', message: error.message });
  }
};
