// Offline worker checks. Optional staged basin-b1.bin.gz and ridge-d3.bin.gz.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createReadStream, readFileSync } from 'node:fs';
import { Readable } from 'node:stream';
import { DecompressionStream, ReadableStream } from 'node:stream/web';
import test from 'node:test';
import vm from 'node:vm';
import { gzipSync } from 'node:zlib';

const worker = readFileSync(new URL('../web/worker.js', import.meta.url), 'utf8');
const table = Buffer.alloc(3 * (128 + 126 * 256));
for (let i = 0; i < table.length; i += 3) table.writeUIntLE(i / 3, i, 3);
const tokens = Buffer.from([0, 127, 128, 0, 128, 255, 253, 255, 254, 1, 2, 3, 255, 2, 0, 4, 5]);
const coded = Buffer.concat([table, tokens]);
const raw = Buffer.from([0,0,0, 127,0,0, 128,0,0, 127,1,0, 127,126,0, 1,2,3, 4,5]);
const fragments = (bytes, step) => new ReadableStream({
  start(s) {
    for (let i = 0; i < bytes.length; i += step) s.enqueue(bytes.subarray(i, i + step));
    s.close();
  }
});

async function stream({ data = [coded], size = raw.length, packed = 'd2b1', name = 'basin',
  url = './basin-b1.bin.gz', part = 20, supplements = '20261228c', gzip = false,
  ack, cancel = false, body }) {
  const sum = createHash('sha256'), controller = new AbortController();
  let bytes = 0, requests = 0, reported = 0;
  const c = vm.createContext({
    AbortController, controller, DecompressionStream, performance, self: {}, clearTimeout, setTimeout,
    postMessage(msg) {
      assert.equal(msg.loaded, bytes);
      assert.equal(msg.total, size);
      reported = msg.loaded;
    },
    offer: { type: 'start', region: '20261228b', relief: packed, supplements },
    file: [name, size, part],
    fetch: async (path, options) => {
      assert.equal(path, url);
      assert.equal(options.credentials, 'omit');
      assert.equal(options.mode, 'same-origin');
      assert.equal(options.redirect, 'error');
      assert.equal(options.signal, controller.signal);
      requests++;
      return { status: 200, headers: { get: () => gzip ? null : 'gzip' },
        body: body || new ReadableStream({start(s) {
          for (const b of data) s.enqueue(b);
          s.close();
        }}) };
    },
    take(id, block) {
      assert.equal(id, part);
      const bound = part === 19 && packed === 'd3b1' ? 8195 * 24 * 4 : 256 * 1024;
      assert.ok(block.length > 0 && block.length <= bound);
      sum.update(block);
      bytes += block.length;
      if (cancel) controller.abort();
      return ack ?? (bytes === size ? 21 : 0);
    }
  });
  vm.runInContext(worker, c);
  await vm.runInContext(`
    start = async () => {};
    self.onmessage({ data: offer });
    regionJob = { controller, loaded: 0, total: file[1], reported: 0, yieldAfter: 0 };
    transfer = (id, block) => { regionAck = take(id, block); };
    readRegionFile(regionJob, file)`, c);
  assert.equal(requests, 1);
  if (cancel) assert.ok(bytes > 0 && bytes < size);
  else assert.equal(reported, size);
  return sum.digest('hex');
}
const hash = bytes => createHash('sha256').update(bytes).digest('hex');

test('b1 restores rank endpoints and both literal forms on every split', async () => {
  const split = [coded.subarray(0, table.length-1), ...[...coded.subarray(table.length-1)].map(b => Buffer.of(b))];
  assert.equal(await stream({data: split}), hash(raw));
  assert.equal(await stream({gzip: true, body: fragments(gzipSync(coded), 17)}), hash(raw));
  const long = Buffer.alloc(65535, 177);
  const run = Buffer.concat([Buffer.of(255,255,255), long]);
  const large = Buffer.concat([table, run, run, run, run, run, tokens]);
  const expected = Buffer.concat([long, long, long, long, long, raw]);
  assert.equal(await stream({size: expected.length, body: fragments(large, 1013)}), hash(expected));
  await stream({size: expected.length, data: [large], cancel: true});
  await assert.rejects(stream({size: expected.length, data: [large], ack: 21}), /Invalid region/);
});

test('incomplete, oversize, corrupt gzip and missing final ACK abort the load', async () => {
  const cuts = [...tokens.keys()].map(offset => table.length + offset);
  for (const n of [0, 1, table.length - 1, ...cuts]) {
    await assert.rejects(stream({data: [coded.subarray(0, n)]}), /Incomplete/);
  }
  for (const tail of [[0], [254], [255], [255,0,0], [255,21,0]]) {
    await assert.rejects(stream({data: [coded, Buffer.from(tail)]}), /Oversize/);
  }
  for (const extra of [[0], [254], [255,0,0], [255,3,0]]) {
    await assert.rejects(stream({size: 2, data: [table, Buffer.from(extra)]}), /Invalid basin run|Oversize/);
  }
  await assert.rejects(stream({ack: 0}), /Invalid region/);
  await assert.rejects(stream({gzip: true, data: [gzipSync(coded).subarray(0, -1)]}));
});

test('the c-edition d2b1 pair retains b1 and the d2 ridge', async () => {
  for (const [packed, supplements] of [
    ['d1'], ['d2'], [''], ['../b1'], ['d2b1', '20261228b'], ['d3b1', '20261228b']
  ]) {
    assert.equal(await stream({packed, supplements, data: [raw], url: './basin.bin.gz'}), hash(raw));
  }
  const bytes = Buffer.of(1, 3, 2, 3, 3, 3, 4, 3);
  assert.equal(await stream({name: 'ridge', part: 19, size: 8, url: './ridge-d2.bin.gz', data: [bytes]}),
    hash(Buffer.of(1, 2, 3, 4, 4, 5, 6, 7)));
});

// A hand-coded stream independent of the encoder. The four fields have
// distinct values. A 50/50 cover distribution needs exactly one zero
// refill word after 16 samples. Height wraps 0, 65535, 0, 32768.
const cells = 8195 * 24;
const ridge = { packed: 'd3b1', name: 'ridge', part: 19, url: './ridge-d3.bin.gz' };
function header(size, refill = false) {
  const out = Buffer.alloc(8 + 2 * (16 ** 3 + 32 ** 3 + 16 ** 3 + 8 ** 3));
  out.write('RD3');
  out.writeUInt32LE(size, 4);
  let p = 8;
  for (const [k, symbol] of [[16, 10], [32, 31], [16, 7], [8, 3]]) {
    for (let row = 0; row < k * k; row++) {
      out.writeUInt16LE(refill ? 128 : 256, p + 2 * symbol);
      if (refill) out.writeUInt16LE(128, p + 2 * symbol + 2);
      p += k * 2;
    }
    refill = false;
  }
  return out;
}

function block(n, refill = false) {
  const out = Buffer.alloc(20 + 2 * n + (refill ? 2 : 0));
  out.writeUInt32LE(out.length - 4);
  for (let i = 0; i < 4; i++) out.writeUInt32LE(32768, 4 + 2 * n + i * 4);
  return out;
}

const smallBlock = block(16, true);
smallBlock.set([0, 1, 2, 255], 4);
smallBlock[4 + 16 + 3] = 255;
const smallHeader = header(64, true);
const small = Buffer.concat([smallHeader, smallBlock]);
const preview = { ...ridge, size: 64 };

test('d3 restores all fields and signed wraps across split lengths, states and refills', async () => {
  const expected = Buffer.alloc(64);
  for (let i = 0; i < 16; i++) {
    expected.writeUInt16LE([0, 65535, 0][i] ?? 32768, 4 * i);
    expected.writeUInt16LE(10 | 31 << 4 | 7 << 9 | 3 << 13, 4 * i + 2);
  }
  const split = [smallHeader.subarray(0, -1), ...[...small.subarray(smallHeader.length - 1)].map(b => Buffer.of(b))];
  assert.equal(await stream({ ...preview, data: split }), hash(expected));
  assert.equal(await stream({ ...preview, gzip: true, body: fragments(gzipSync(small), 17) }), hash(expected));
  assert.equal(await stream({ packed: 'd3b1' }), hash(raw));
  for (const [packed, supplements] of [['d3b1', '20261228b'], ['../d3b1'], ['d3']]) {
    assert.equal(await stream({ ...ridge, packed, supplements, url: './ridge.bin.gz',
      data: [raw] }), hash(raw));
  }
});

test('d3 rejects malformed dictionaries, lengths, states, tails and bad gzip', async () => {
  const off = smallHeader.length;
  const failure = data => assert.rejects(stream({ ...preview, data: [data] }),
    /Incomplete|Invalid|Oversize/);
  for (const cut of [0, 1, 7, 8, off - 1, off, off + 3, off + 4, small.length - 1]) {
    await failure(small.subarray(0, cut));
  }
  for (const [i, value] of [[0, 0], [4, 63], [8, 1], [8 + 20, 127],
    [off, 0], [off, 53], [off, 0xffffffff], [off + 36, 0], [off + 36, 0x80000000]]) {
    const bad = Buffer.from(small);
    bad.writeUInt32LE(value, i);
    await failure(bad);
  }
  for (const delta of [-2, 2]) {
    const bad = Buffer.alloc(small.length + delta);
    small.copy(bad);
    bad.writeUInt32LE(bad.length - off - 4, off);
    await failure(bad);
  }
  const state = Buffer.from(small);
  state[off + 40] = 1; // A deterministic field cannot end in state 32769.
  await failure(state);
  await failure(Buffer.concat([small, Buffer.of(0)]));
  await assert.rejects(stream({ ...preview, data: [small, Buffer.of(0)] }), /Oversize/);
  // A different, well-formed field sequence is caught by the survey pin
  // and by Blood withholding its final acceptance, not by the syntax.
  const altered = Buffer.from(small);
  altered[altered.length - 1] = 1;
  assert.notEqual(await stream({ ...preview, data: [altered] }), await stream({ ...preview, data: [small] }));
  await assert.rejects(stream({ ...preview, data: [altered], ack: 0 }), /Invalid region/);
  await assert.rejects(stream({ ...preview, data: [gzipSync(small).subarray(0, -1)], gzip: true }));
});

test('d3 honors cancellation and accepts only the very last ACK', async () => {
  const size = 4 * (cells + 2);
  const job = { ...ridge, size, data: [header(size), block(cells), block(2)] };
  await stream({ ...job, cancel: true });
  await assert.rejects(stream({ ...job, ack: 21 }), /Invalid region/);
  await stream(job);
});

if (process.argv[2]) test('registered browser delivery restores the complete BSN1', async () => {
  const body = Readable.toWeb(createReadStream(process.argv[2]));
  const packed = process.argv[3] ? 'd3b1' : 'd2b1';
  assert.equal(await stream({body, packed, size: 401313492, gzip: true}),
    'a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1');
});

if (process.argv[3]) test('registered browser delivery restores the complete d3 ridge', async () => {
  const body = Readable.toWeb(createReadStream(process.argv[3]));
  assert.equal(await stream({ ...ridge, body, size: 352548900, gzip: true }),
    'c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2');
});
