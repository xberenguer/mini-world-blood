// Offline worker checks. Optional last argument is a staged basin-b1.bin.gz.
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
      assert.ok(block.length > 0 && block.length <= 256 * 1024);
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

test('only a c-edition d2b1 request selects b1 and its ridge stays d2', async () => {
  for (const [packed, supplements] of [['d1'], ['d2'], [''], ['../b1'], ['d2b1', '20261228b']]) {
    assert.equal(await stream({packed, supplements, data: [raw], url: './basin.bin.gz'}), hash(raw));
  }
  const bytes = Buffer.of(1, 3, 2, 3, 3, 3, 4, 3);
  assert.equal(await stream({name: 'ridge', part: 19, size: 8, url: './ridge-d2.bin.gz', data: [bytes]}),
    hash(Buffer.of(1, 2, 3, 4, 4, 5, 6, 7)));
});

if (process.argv[2]) test('registered browser delivery restores the complete BSN1', async () => {
  const body = Readable.toWeb(createReadStream(process.argv[2]));
  assert.equal(await stream({body, size: 401313492, gzip: true}),
    'a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1');
});
