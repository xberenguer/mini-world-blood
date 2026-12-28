// From the source root: node tests/worker-streams.mjs [web/worker.js]
// No build or network. Exercise the worker with local streams and a tiny
// suspended import stub. The decoder and weather parser stay in Blood.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ReadableStream } from 'node:stream/web';
import test from 'node:test';
import vm from 'node:vm';

const source = readFileSync(process.argv[2] || 'web/worker.js', 'utf8');
const turn = () => new Promise(resolve => setImmediate(resolve));

function fixture() {
  const requests = [], posts = [], staged = [];
  let resets = 0, state = 0;
  const buffer = new ArrayBuffer(2048);
  const host = {
    self: {}, AbortController, setTimeout, clearTimeout, performance,
    postMessage: msg => posts.push(msg),
    fetch: (url, options) => new Promise(resolve => requests.push({ url, options, resolve })),
  };
  vm.runInNewContext(source + `
    globalThis.bind = instance => {
      wasm = instance;
      level = requested = 3;
      running = true;
      layers[4][1] = 4; // Four bytes stand in for the full decoded West file.
      env.vegas_web_data(9, 0, 0);
      return { env, readWeather, status: () => ({ loading, incoming, requested, failed }) };
    };`, host);
  const { env, readWeather, status } = host.bind({
    memory: { buffer },
    asyncify_start_rewind() { state = 2; },
    asyncify_get_state() { return state; },
    asyncify_stop_rewind() { state = 0; },
    asyncify_start_unwind() { state = 1; },
    asyncify_stop_unwind() { state = 0; },
    vegas_web_run() {
      assert.equal(env.vegas_web_next(0, 268), 2);
      const n = env.vegas_web_data(9, 0, 0);
      if (n === -1) { staged.length = 0; resets++; }
      else {
        assert.ok(n > 0);
        assert.equal(env.vegas_web_data(9, 1100, n), 1);
        staged.push(...new Uint8Array(buffer, 1100, n));
      }
      assert.equal(env.vegas_web_next(0, 268), 0);
    },
  });
  const send = data => host.self.onmessage({ data });
  function west(cancel) {
    let stream;
    const body = new ReadableStream({ start(controller) { stream = controller; }, cancel });
    send({ type: 'layers', count: 4 });
    const job = requests.shift();
    assert.equal(job?.url, './west.bin.gz');
    job.resolve({ ok: true, headers: { get: () => 'gzip' }, body });
    return { body, push: (...chunk) => stream.enqueue(Uint8Array.from(chunk)),
      finish: () => stream.close(), fail: () => stream.error(new Error('interrupted')) };
  }
  function discarded() {
    assert.equal(status().failed, false);
    assert.equal(status().loading, false, 'retry is still blocked');
    assert.equal(status().incoming, 0);
    assert.equal(status().requested, 3);
    assert.equal(posts.filter(p => p.type === 'unavailable' && p.index === 4).length, 1);
    assert.equal(resets, 1);
    assert.deepEqual(staged, []);
    assert.equal(requests.length, 0);
  }
  function next() {
    state = 2;
    assert.equal(env.vegas_web_next(0, 268), 1);
    return new Int32Array(buffer, 0, 268);
  }
  return { west, discarded, next, send, status, staged, readWeather, requests, env, buffer };
}

test('exact length is provisional until EOF, trailing bytes cancel and discard', async () => {
  const f = fixture();
  let cancels = 0;
  const stream = f.west(() => { cancels++; });
  stream.push(1, 2, 3, 4);
  await turn();
  assert.equal(f.status().incoming, 0);
  assert.deepEqual(f.staged, [1, 2, 3, 4]);
  stream.push(5);
  await turn();
  f.discarded();
  assert.equal(cancels, 1);
  assert.equal(stream.body.locked, false);
});

test('pending cancel cannot block retry, late rejection cannot erase its bytes', async () => {
  const f = fixture();
  let reject;
  const first = f.west(() => new Promise((_, fail) => { reject = fail; }));
  first.push(1, 2, 3);
  first.push(4, 5);
  await turn();
  assert.equal(typeof reject, 'function');
  f.discarded();
  assert.equal(first.body.locked, false);
  const retry = f.west();
  retry.push(6, 7);
  await turn();
  reject(new Error('late cancellation failure'));
  await turn();
  assert.deepEqual(f.staged, [6, 7]);
  retry.push(8, 9);
  retry.finish();
  await turn();
  assert.equal(retry.body.locked, false);
  assert.deepEqual(f.staged, [6, 7, 8, 9]);
  assert.equal(f.next()[4], 4);
  assert.equal(f.next()[4], 0);
});

test('short EOF and interrupted reads reset the partial transfer', async () => {
  for (const method of ['finish', 'fail']) {
    const f = fixture(), stream = f.west();
    stream.push(1);
    await turn();
    stream[method]();
    await turn();
    f.discarded();
    assert.equal(stream.body.locked, false);
  }
});

test('opt-in only, canceled reply cannot replace a pending report during West reset', async () => {
  const f = fixture();
  await f.readWeather(16);
  assert.equal(f.requests.length, 0);
  const west = f.west();
  f.send({ type: 'weather', enabled: true });
  const late = f.readWeather(16), old = f.requests.shift();
  f.send({ type: 'weather', enabled: false });
  assert.ok(old.options.signal.aborted);
  f.send({ type: 'weather', enabled: true });
  const fresh = f.readWeather(16);
  const reply = value => ({ status: 200, body: new ReadableStream({
    start(c) { c.enqueue(Uint8Array.of(value)); c.close(); }
  }) });
  f.requests.shift().resolve(reply(42));
  await fresh;
  old.resolve(reply(99));
  await late;
  west.push(1);
  west.finish();
  await turn();
  f.discarded();
  assert.deepEqual([...f.next().slice(266)], [2, 1]);
  assert.equal(f.env.vegas_web_data(10, 1100, 1), 1);
  assert.equal(new Uint8Array(f.buffer)[1100], 42);
  assert.equal(f.next()[267], 0);
});
