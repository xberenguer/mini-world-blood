// From the source root: node tests/worker-streams.mjs [web/worker.js]
// No build or network. Exercise the worker with local streams and a tiny
// suspended import stub. The decoder and weather parser stay in Blood.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { DecompressionStream, ReadableStream } from 'node:stream/web';
import test from 'node:test';
import vm from 'node:vm';

const source = readFileSync(process.argv[2] || 'web/worker.js', 'utf8');
const turn = () => new Promise(resolve => setImmediate(resolve));

function fixture(mode) {
  const requests = [], posts = [], staged = [];
  let resets = 0, state = 0, drawing;
  const buffer = new ArrayBuffer(8192);
  const host = {
    mode, self: {}, AbortController, DecompressionStream, setTimeout, clearTimeout,
    performance: mode ? { now: () => 0 } : performance,
    postMessage: msg => posts.push(msg),
    fetch: (url, options) => new Promise(resolve => requests.push({ url, options, resolve })),
  };
  vm.runInNewContext(source + `
    globalThis.bind = instance => {
      wasm = instance;
      level = requested = 3;
      running = true;
      layers[4][1] = 4; // Four bytes stand in for the full decoded West file.
      if (!mode) env.vegas_web_data(9, 0, 0);
      else {
        // Tiny decoded files. Simulate the startup probe before first presentation.
        layers[2][1] = layers[3][1] = layers[5][1] = 4;
        level = 0;
        if (mode === 'merged') env.vegas_web_data(12, 0, 0);
        if (mode === 'old-cast') env.vegas_web_data(11, 0, 0);
        level = requested = 1;
      }
      const presented = n => { level = n; };
      const north = () => { level = requested = 1; layers[2][1] = 4; };
      const frame = () => { draw(); clearTimeout(timer); };
      return { env, readWeather, north, frame, presented, status: () => ({ level, loading, incoming, requested, failed }) };
    };`, host);
  const { env, readWeather, north, frame, presented, status } = host.bind({
    memory: { buffer },
    asyncify_start_rewind() { state = 2; },
    asyncify_get_state() { return state; },
    asyncify_stop_rewind() { state = 0; },
    asyncify_start_unwind() { state = 1; },
    asyncify_stop_unwind() { state = 0; },
    vegas_web_run() {
      if (drawing) {
        assert.equal(env.vegas_web_next(0, 268), 1);
        drawing();
        assert.equal(env.vegas_web_next(0, 268), 0);
        return;
      }
      assert.equal(env.vegas_web_next(0, 268), 2);
      const part = status().level === 4 ? 11 : 9;
      const n = env.vegas_web_data(part, 0, 0);
      if (n === -1) { staged.length = 0; resets++; }
      else {
        assert.ok(n > 0);
        assert.equal(env.vegas_web_data(part, 1100, n), 1);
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
  const rejectNorth = () => { drawing = () => {}; frame(); drawing = undefined; };
  function accept(n) {
    drawing = () => {
      assert.equal(new Int32Array(buffer)[4], n);
      if (n <= 3) assert.equal(env.vegas_web_data(n, 1100, 4), 1);
      if (n === 2 && mode === 'merged') assert.equal(env.vegas_web_data(12, 1200, 76), 1);
      if (n === 2 && mode === 'old-cast') assert.equal(env.vegas_web_data(11, 0, 0), 0);
      if (n === 3) env.vegas_web_data(9, 0, 0);
      if (n === 4 && (mode === 'merged' || mode === 'summer-only')) env.vegas_web_data(11, 0, 0);
      presented(n); // stand in for Browser.picture after the eligibility probe
    };
    frame();
    drawing = undefined;
    assert.equal(status().failed, false);
    assert.equal(status().level, n);
  }
  return { west, discarded, next, send, status, staged, readWeather, requests, env, buffer, accept,
    posts, north, rejectNorth };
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

// Only the transport envelope is synthetic. CRC, tap and survey checks
// belong to Blood. Four bytes stand in for the complete northern raster.
const northBytes = Uint8Array.of(7, 8, 9, 10);
function envelope(length = 76) {
  const data = new Uint8Array(length);
  data.set([78, 67, 83, 49, 1]);
  data[length - 1] = 47;
  return data;
}
function reply(job, bytes, compressed = false) {
  const wire = compressed ? gzipSync(bytes) : bytes;
  job.resolve({ ok: true, headers: { get: () => compressed ? null : 'gzip' },
    body: new ReadableStream({ start(c) {
      c.enqueue(wire.subarray(0, 3));
      c.enqueue(wire.subarray(3));
      c.close();
    } }) });
}
function pair(f) {
  f.send({ type: 'layers', count: 2 });
  const proof = f.requests.shift(), map = f.requests.shift();
  assert.equal(proof?.url, './northcast.bin.gz');
  assert.equal(proof.options.mode, 'same-origin');
  assert.equal(proof.options.redirect, 'error');
  assert.equal(map?.url, './north.bin.gz');
  return { proof, map };
}
function startNorth() {
  const f = fixture();
  f.north();
  assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
  return f;
}
function ordinary(f) {
  assert.equal(f.status().incoming, 2);
  assert.equal(f.status().failed, false);
  assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
  assert.equal(f.env.vegas_web_data(2, 1100, 4), 1);
  assert.deepEqual([...new Uint8Array(f.buffer, 1100, 4)], [...northBytes]);
  assert.ok(!f.posts.some(p => p.type === 'unavailable'));
}

test('no companion request without an aligned bridge probe', async () => {
  const f = fixture();
  f.north();
  f.send({ type: 'layers', count: 2 });
  assert.deepEqual(f.requests.map(r => r.url), ['./north.bin.gz']);
  reply(f.requests.shift(), northBytes);
  await turn();
  ordinary(f);
});

test('North plus optional companion supports whole and sequential reads', async () => {
  for (const chunks of [[4], [1, 2, 1]]) {
    const f = startNorth(), { map, proof } = pair(f);
    const ncs = envelope(5716);
    reply(proof, ncs, chunks.length > 1);
    await turn();
    assert.equal(f.status().incoming, 0);
    assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
    reply(map, northBytes);
    for (let i = 0; i < 100 && f.status().loading; i++)
      await new Promise(resolve => setTimeout(resolve, 1));
    assert.equal(f.next()[4], 2);
    let offset = 0;
    for (const count of chunks) {
      assert.equal(f.env.vegas_web_data(2, 0, 0), 4 - offset);
      assert.equal(f.env.vegas_web_data(2, 1100 + offset, count), 1);
      offset += count;
    }
    assert.deepEqual([...new Uint8Array(f.buffer, 1100, 4)], [...northBytes]);
    assert.equal(f.env.vegas_web_data(12, 0, 0), ncs.length);
    assert.equal(f.env.vegas_web_data(12, 1200, 1), 0);
    assert.equal(f.env.vegas_web_data(12, 1200, ncs.length), 1);
    assert.deepEqual([...new Uint8Array(f.buffer, 1200, ncs.length)], [...ncs]);
    assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
    assert.deepEqual(f.posts.filter(p => p.type === 'progress').map(p => p.index), [2, 2]);
  }
});

test('optional 404, malformed framing, interruption and excess bytes keep North usable', async () => {
  for (const input of [null, 'error', envelope(56), envelope(77), new Uint8Array(76), envelope(360037)]) {
    const f = startNorth(), { map, proof } = pair(f);
    if (!input) proof.resolve({ ok: false });
    else if (input === 'error') proof.resolve({ ok: true, headers: { get: () => 'gzip' },
      body: new ReadableStream({ start(c) { c.error(new Error('interrupted')); } }) });
    else reply(proof, input);
    reply(map, northBytes);
    await turn();
    ordinary(f);
  }
});

test('stalled companion cannot block North or publish bytes after the deadline', async () => {
  const f = startNorth(), { map, proof } = pair(f);
  reply(map, northBytes);
  await new Promise(resolve => setTimeout(resolve, 300));
  assert.ok(proof.options.signal.aborted);
  reply(proof, envelope());
  await turn();
  ordinary(f);
});

test('failed map, retry and rejected bridge never retain a companion', async () => {
  const f = startNorth(), first = pair(f);
  first.map.resolve({ ok: false });
  await turn();
  assert.ok(first.proof.options.signal.aborted);
  assert.equal(f.status().requested, 1);
  const second = pair(f);
  reply(first.proof, envelope(96));
  reply(second.proof, envelope());
  reply(second.map, northBytes);
  await turn();
  assert.equal(f.env.vegas_web_data(12, 0, 0), 76);
  f.rejectNorth();
  assert.equal(f.status().failed, false);
  assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
  assert.equal(f.env.vegas_web_data(2, 0, 0), 0);
  assert.equal(f.status().requested, 1);
});

test('weather is independent of North, including opt-out in the same frame', async () => {
  for (const cancel of [false, true]) {
    const f = startNorth(), { map, proof } = pair(f);
    f.send({ type: 'weather', enabled: true });
    const weather = f.readWeather(100), payload = new Uint8Array(76).fill(42);
    const job = f.requests.shift();
    job.resolve({ status: 200, body: new ReadableStream({ start(c) { c.enqueue(payload); c.close(); } }) });
    await weather;
    reply(map, northBytes);
    reply(proof, envelope());
    await turn();
    if (cancel) f.send({ type: 'weather', enabled: false });
    const words = f.next();
    assert.equal(words[4], 2);
    assert.equal(words[267], cancel ? 0 : 76);
    assert.equal(f.env.vegas_web_data(12, 0, 0), 76);
    assert.equal(f.env.vegas_web_data(12, 1100, 76), 1);
    assert.equal(new Uint8Array(f.buffer)[1100], 78);
    assert.equal(f.env.vegas_web_data(10, 1200, 76), cancel ? 0 : 1);
    if (!cancel) assert.equal(new Uint8Array(f.buffer)[1200], 42);
  }
});

test('a complete-looking companion with a trailing byte stays unavailable until EOF', async () => {
  const f = startNorth(), { map, proof } = pair(f);
  let chunks;
  const body = new ReadableStream({ start(c) { chunks = c; } });
  proof.resolve({ ok: true, headers: { get: () => 'gzip' }, body });
  chunks.enqueue(envelope(5716));
  reply(map, northBytes);
  await turn();
  assert.equal(f.status().incoming, 0);
  assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
  chunks.enqueue(Uint8Array.of(42));
  chunks.close();
  await turn();
  ordinary(f);
  assert.equal(body.locked, false);
});

async function reachWest(mode) {
  const f = fixture(mode);
  f.send({ type: 'layers', count: 5 });
  if (mode === 'merged') {
    const cast = f.requests.shift();
    assert.equal(cast.url, './northcast.bin.gz');
    reply(cast, envelope());
  }
  for (const [n, name] of [[2, 'north'], [3, 'valley'], [4, 'west']]) {
    assert.deepEqual(f.requests.map(r => r.url), ['./' + name + '.bin.gz']);
    reply(f.requests.shift(), northBytes);
    await turn();
    assert.equal(f.status().incoming, n);
    assert.equal(f.requests.length, 0);
    if (n === 4) assert.deepEqual(f.staged.splice(0), [...northBytes]);
    f.accept(n);
  }
  await turn();
  return f;
}

test('North file 12 is optional, Summerlin file 11 streams only after West', async () => {
  for (const mode of ['merged', 'summer-only']) {
    const f = await reachWest(mode);
    assert.deepEqual(f.requests.map(r => r.url), ['./summerlin.bin.gz']);
    reply(f.requests.shift(), Uint8Array.of(5, 6));
    await turn();
    assert.equal(f.status().level, 4);
    assert.equal(f.status().requested, 4);
    assert.equal(f.posts.at(-1).oldWest, false);
    assert.deepEqual(f.staged, []);
    f.send({ type: 'layers', count: 5 });
    assert.deepEqual(f.requests.map(r => r.url), ['./summerlin.bin.gz']);
    reply(f.requests.shift(), Uint8Array.of(11, 12, 13, 14));
    await turn();
    assert.deepEqual(f.staged, [11, 12, 13, 14]);
    f.accept(5);
    assert.equal(f.requests.length, 0);
  }
});

for (const mode of ['west-v1', 'old-cast']) {
  test(mode + ' cannot authorize Summerlin with no post-West probe', async () => {
    const f = await reachWest(mode);
    for (const job of f.requests) job.resolve({ ok: false });
    assert.deepEqual(f.requests.map(r => r.url), []);
    assert.equal(f.status().level, 4);
    assert.equal(f.status().requested, 4);
    assert.equal(f.posts.at(-1).type, 'unavailable');
    assert.equal(f.posts.at(-1).index, 5);
    assert.equal(f.posts.at(-1).oldWest, true);
  });
}
