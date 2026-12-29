// Private Pages staging pass. Decode the verified d2 stream twice and
// check the third pass through the same d3 reader a visitor receives.
// No raw survey is written. The worker always comes from this checkout.
import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream, readFileSync } from 'node:fs';
import { pipeline } from 'node:stream/promises';
import vm from 'node:vm';
import { createGzip, createGunzip } from 'node:zlib';

const [input, output, sizeArg, digest] = process.argv.slice(2);
const size = Number(sizeArg);
if (!Number.isSafeInteger(size) || size <= 0 || size % 4 || size > 0xffffffff ||
    !/^[0-9a-f]{64}$/.test(digest)) throw new Error('Missing ridge registration');
const worker = readFileSync(new URL('../../web/worker.js', import.meta.url), 'utf8');
const { ridgeDecoder, reliefDecoder } = vm.runInNewContext(
  worker + '\n({ ridgeDecoder, reliefDecoder })', { self: {} });
const gunzip = () => createGunzip({ chunkSize: 256 * 1024 });
const width = 8195;

function restore(decode) {
  return async function* verified(source) {
    let count = 0;
    const hash = createHash('sha256');
    for await (const bytes of source) {
      for (const chunk of decode(bytes)) {
        hash.update(chunk);
        count += chunk.length;
        yield chunk;
      }
    }
    if (count !== size || hash.digest('hex') !== digest) throw new Error('Unregistered ridge');
  };
}

// Each exact WorldCover or Sentinel field is conditioned on its value in
// the preceding sample and the one above. Both reset at a block boundary.
const tables = [[16, 0], [32, 4], [16, 9], [8, 13]].map(([k, shift]) => ({
  k, shift, counts: new Uint32Array(k ** 3),
  frequencies: new Uint16Array(k ** 3), starts: new Uint16Array(k ** 3)
}));

function word(raw, i) {
  return raw[i] | raw[i + 1] << 8;
}

await pipeline(createReadStream(input), gunzip(), restore(ridgeDecoder(size, true)), async source => {
  for await (const raw of source) {
    for (const { k, shift, counts } of tables) {
      const mask = k - 1;
      let left = 0;
      for (let p = 2; p < raw.length; p += 4) {
        const value = (word(raw, p) >>> shift) & mask;
        const north = p < 4 * width ? 0 : (word(raw, p - 4 * width) >>> shift) & mask;
        counts[(left * k + north) * k + value]++;
        left = value;
      }
    }
  }
});

// Normalize each context to 256 slots. Keep one slot for every observed
// symbol. Correct rounding at the largest frequency, ties to lower index.
// Unseen contexts contain only symbol zero.
function normalize({ k, counts, frequencies, starts }) {
  for (let row = 0; row < counts.length; row += k) {
    let total = 0, used = 0;
    for (let i = row; i < row + k; i++) total += counts[i];
    for (let i = row; i < row + k; i++) {
      if (counts[i]) frequencies[i] = Math.max(1, Math.round(256 * counts[i] / total));
      used += frequencies[i];
    }
    while (used !== 256) {
      let peak = row;
      for (let i = row + 1; i < row + k; i++) if (frequencies[i] > frequencies[peak]) peak = i;
      const delta = used > 256 ? -1 : 256 - used;
      frequencies[peak] += delta;
      used += delta;
    }
    let base = 0;
    for (let i = row; i < row + k; i++) {
      starts[i] = base;
      base += frequencies[i];
    }
  }
}

function header() {
  const out = Buffer.alloc(8 + tables.reduce((n, t) => n + t.frequencies.byteLength, 0));
  out.write('RD3');
  out.writeUInt32LE(size, 4);
  let p = 8;
  for (const t of tables) {
    normalize(t);
    for (const f of t.frequencies) {
      out.writeUInt16LE(f, p);
      p += 2;
    }
  }
  return out;
}

function block(raw) {
  const n = raw.length / 4;
  // The reader reserves one ordinary d2 block plus framing. Reserve no
  // more here, even if a malformed surface would require more refills.
  const out = Buffer.allocUnsafe(20 + Math.min(10 * n, 4 * width * 24));
  // Signed difference of the vertical difference, modulo 16 bits.
  // Split the zigzag value into low and mostly zero high planes.
  let slope = 0;
  for (let j = 0; j < n; j++) {
    const x = word(raw, 4 * j) - (j < width ? 0 : word(raw, 4 * (j - width)));
    const delta = ((x - slope) << 16) >> 16;
    const q = (delta << 1) ^ (delta >> 31);
    out[4 + j] = q;
    out[4 + n + j] = q >>> 8;
    slope = x;
  }

  // Inverse of reliefFields. Push samples and fields in reverse order.
  // All states fit in 31 bits. Each refill writes one little-endian u16.
  const states = [32768, 32768, 32768, 32768];
  let p = out.length;
  for (let i = raw.length - 2; i >= 2; i -= 4) {
    const north = i < 4 * width ? 0 : word(raw, i - 4 * width);
    const left = i === 2 ? 0 : word(raw, i - 4);
    const value = word(raw, i);
    for (let lane = 3; lane >= 0; lane--) {
      const { k, shift, frequencies, starts } = tables[lane], mask = k - 1;
      const context = ((left >>> shift) & mask) * k + ((north >>> shift) & mask);
      const index = context * k + ((value >>> shift) & mask);
      const f = frequencies[index];
      if (!f) throw new Error('Unknown ridge field');
      let state = states[lane];
      if (state >= f * 8388608) {
        p -= 2;
        if (p < 20 + 2 * n) throw new Error('Oversize d3 block');
        out.writeUInt16LE(state & 65535, p);
        state >>>= 16;
      }
      states[lane] = Math.floor(state / f) * 256 + state % f + starts[index];
    }
  }
  for (let j = 0; j < 4; j++) out.writeUInt32LE(states[j], 4 + 2 * n + 4 * j);
  const length = 16 + 2 * n + out.length - p;
  out.writeUInt32LE(length);
  out.copy(out, 4 + 2 * n + 16, p);
  return out.subarray(0, length + 4);
}

async function* encode(source) {
  yield header();
  for await (const raw of source) yield block(raw);
}

await pipeline(createReadStream(input), gunzip(), restore(ridgeDecoder(size, true)),
  encode, createGzip({ level: 6 }), createWriteStream(output, { flags: 'wx' }));
await pipeline(createReadStream(output), gunzip(), restore(reliefDecoder(size)), async source => {
  for await (const _ of source) { /* The verifier consumes through the gzip trailer. */ }
});
