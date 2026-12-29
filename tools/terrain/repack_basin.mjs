// Called by repack_basin.py with the registered BSN1 size and digest.
// Stream two passes over the gzipped source. No raw survey on disk.
import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream, readFileSync } from 'node:fs';
import { pipeline } from 'node:stream/promises';
import vm from 'node:vm';
import { createGzip, createGunzip } from 'node:zlib';

const [input, output, rawSize, digest] = process.argv.slice(2);
const size = Number(rawSize);
const entries = 128 + 126 * 256;
const gunzip = () => createGunzip({ chunkSize: 256 * 1024 });

// See basin_checked in src/valleybasin.blood. Only the three-byte
// material records are candidates. Keep all other bytes literal.
async function* sections(stream) {
  const source = stream[Symbol.asyncIterator]();
  const hash = createHash('sha256');
  let left = Buffer.alloc(0), total = 0;
  async function take(n) {
    total += n;
    if (total > size) throw new Error('Oversize BSN1');
    const out = Buffer.allocUnsafe(n);
    for (let p = 0; p < n;) {
      if (!left.length) {
        const next = await source.next();
        if (next.done) throw new Error('Short BSN1');
        left = next.value;
      }
      const used = left.copy(out, p);
      p += used;
      left = left.subarray(used);
    }
    hash.update(out);
    return out;
  }
  yield [await take(64 + 8192 + 10752 * 4)];
  for (let section = 0; section < 4153; section++) {
    const head = await take(3152);
    const high = head.readUInt16LE(0), count = head.readUInt16LE(2);
    if (high > 19 || !count || count > 1024) throw new Error('Bad BSN1 section');
    const header = high ? Buffer.concat([head, await take(16384)]) : head;
    yield [header, await take(count * 192)];
  }
  yield [await take(4)];
  if (left.length || !(await source.next()).done || total !== size || hash.digest('hex') !== digest) {
    throw new Error('Unregistered BSN1');
  }
}

function word(bytes, i) {
  return bytes[i] | (bytes[i + 1] << 8) | (bytes[i + 2] << 16);
}

// Count all 24-bit combinations, then reuse the 64 MiB array for ranks.
// Break frequency ties by value for repeatable output across runtimes.
const ranks = new Uint32Array(1 << 24);
await pipeline(createReadStream(input), gunzip(), async source => {
  for await (const [, bytes] of sections(source)) {
    if (bytes) for (let i = 0; i < bytes.length; i += 3) ranks[word(bytes, i)]++;
  }
});
const words = [];
for (let i = 0; i < ranks.length; i++) if (ranks[i]) words.push(i);
words.sort((a, b) => ranks[b] - ranks[a] || a - b);
const table = Buffer.alloc(3 * entries);
ranks.fill(entries);
for (let i = 0; i < Math.min(words.length, entries); i++) {
  table.writeUIntLE(words[i], 3 * i, 3);
  ranks[words[i]] = i;
}

async function* encode(source) {
  yield table;
  for await (const [header, bytes] of sections(source)) {
    const out = Buffer.allocUnsafe(3 + header.length + (bytes ? bytes.length / 3 * 4 : 0));
    out[0] = 255;
    out.writeUInt16LE(header.length, 1);
    out.set(header, 3);
    let p = 3 + header.length;
    if (bytes) for (let i = 0; i < bytes.length; i += 3) {
      const rank = ranks[word(bytes, i)];
      if (rank < 128) {
        out[p++] = rank;
      } else if (rank === entries) {
        out[p++] = 254;
        out[p++] = bytes[i];
        out[p++] = bytes[i + 1];
        out[p++] = bytes[i + 2];
      } else {
        out[p++] = 128 + ((rank - 128) >> 8);
        out[p++] = (rank - 128) & 255;
      }
    }
    yield out.subarray(0, p);
  }
}
await pipeline(createReadStream(input), gunzip(), encode, createGzip({ level: 6 }),
  createWriteStream(output, { flags: 'wx' }));

// Validate gzip EOF and restore the registered digest with the actual
// worker decoder from this checkout. Never evaluate staged site data.
const worker = readFileSync(new URL('../../web/worker.js', import.meta.url), 'utf8');
const decode = vm.runInNewContext(worker + '\nbasinDecoder', { self: {} })(size);
const restored = createHash('sha256');
let count = 0;
await pipeline(createReadStream(output), gunzip(), async source => {
  for await (const bytes of source) {
    for (const chunk of decode(bytes)) {
      count += chunk.length;
      restored.update(chunk);
    }
  }
});
if (count !== size || restored.digest('hex') !== digest) throw new Error('Basin round trip failed');
