// From the source root: node tests/worker-streams.mjs [web/worker.js]
// No build or network. Exercise the worker with local streams and a tiny
// suspended import stub. The decoder and weather parser stay in Blood.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { DecompressionStream, ReadableStream } from 'node:stream/web';
import test from 'node:test';
import vm from 'node:vm';

const source = readFileSync(process.argv[2] || 'web/worker.js', 'utf8');
const turn = () => new Promise(resolve => setImmediate(resolve));

function fixture(mode, prepare) {
  const requests = [], posts = [], staged = [];
  let resets = 0, state = 0, drawing;
  const words = prepare ? 272 : 268;
  const buffer = new ArrayBuffer(8192);
  const host = {
    mode, self: {}, AbortController, DecompressionStream, setTimeout, clearTimeout,
    performance: mode ? { now: () => 0 } : performance,
    postMessage: msg => posts.push(msg),
    fetch: (url, options) => new Promise(resolve => requests.push({ url, options, resolve })),
  };
  const yields = [];
  if (prepare) host.setTimeout = (fn, ms) => ms === 0 ? yields.push(fn) : setTimeout(fn, ms);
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
      return { env, readWeather, north, frame, presented, due: () => { nextDraw = 0; }, status: () => ({ level, loading, incoming, requested, failed }) };
    };`, host);
  const { env, readWeather, north, frame, presented, due, status } = host.bind({
    memory: { buffer },
    asyncify_start_rewind() { state = 2; },
    asyncify_get_state() { return state; },
    asyncify_stop_rewind() { state = 0; },
    asyncify_start_unwind() { state = 1; },
    asyncify_stop_unwind() { state = 0; },
    vegas_web_run() {
      if (drawing) {
        assert.equal(env.vegas_web_next(0, words), 1);
        drawing();
        assert.equal(env.vegas_web_next(0, words), 0);
        return;
      }
      const action = env.vegas_web_next(0, words);
      if (action === 3) {
        assert.equal(status().incoming, 0);
        assert.equal(status().loading, true);
        prepare(env, status().level + 1, buffer);
        assert.equal(env.vegas_web_next(0, words), 0);
        return;
      }
      assert.equal(action, 2);
      const part = status().level === 4 ? 11 : 9;
      const n = env.vegas_web_data(part, 0, 0);
      if (n === -1) { staged.length = 0; resets++; }
      else {
        assert.ok(n > 0);
        assert.equal(env.vegas_web_data(part, 1100, n), 1);
        staged.push(...new Uint8Array(buffer, 1100, n));
      }
      assert.equal(env.vegas_web_next(0, words), 0);
    },
  });
  if (prepare) assert.equal(env.vegas_web_data(13, 0, 0), 1);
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
  const drawWithoutInstall = () => { drawing = () => {}; frame(); drawing = undefined; };
  function accept(n) {
    drawing = () => {
      assert.equal(new Int32Array(buffer)[4], n);
      if (!prepare && n <= 3) assert.equal(env.vegas_web_data(n, 1100, 4), 1);
      if (!prepare && n === 2 && mode === 'merged') assert.equal(env.vegas_web_data(12, 1200, 76), 1);
      if (n === 2 && mode === 'old-cast') assert.equal(env.vegas_web_data(11, 0, 0), 0);
      if (n === 3 && mode !== 'no-survey') env.vegas_web_data(9, 0, 0);
      if (n === 4 && (mode === 'merged' || mode === 'summer-only')) env.vegas_web_data(11, 0, 0);
      presented(n); // stand in for Browser.picture after the eligibility probe
    };
    frame();
    drawing = undefined;
    assert.equal(status().failed, false);
    assert.equal(status().level, n);
  }
  return { west, discarded, next, send, status, staged, readWeather, requests, env, buffer, accept,
    posts, north, drawWithoutInstall, due, yields };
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
  f.drawWithoutInstall();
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

async function reachWest(mode, prepare) {
  const f = fixture(mode, prepare);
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

test('sliced North and Valley, then streamed West and Summerlin each require their own acknowledgement', async () => {
  const ticks = [];
  const f = await reachWest('merged', (env, n, buffer) => {
    const second = ticks.at(-1) === n;
    ticks.push(n);
    if (n <= 3) {
      assert.equal(env.vegas_web_data(n, second ? 1102 : 1100, 2), 1);
      if (second) assert.deepEqual([...new Uint8Array(buffer, 1100, 4)], [...northBytes]);
    }
    if (n === 2) {
      // A size probe must neither acknowledge the tick nor lose the cast on return.
      assert.equal(env.vegas_web_data(12, 0, 0), 76);
      assert.equal(env.vegas_web_data(12, 1200, 1), 0);
      if (second) {
        assert.equal(env.vegas_web_data(12, 1200, 76), 1);
        assert.deepEqual(new Uint8Array(buffer, 1200, 76), envelope());
      }
    }
    if (second) assert.equal(env.vegas_web_data(13, 0, 0), 1);
  });
  assert.deepEqual(f.requests.map(r => r.url), ['./summerlin.bin.gz']);
  reply(f.requests.shift(), northBytes);
  await turn();
  assert.deepEqual(f.staged, [...northBytes]);
  assert.deepEqual(ticks, [2, 2, 3, 3, 4, 4, 5, 5]);
  assert.equal(f.status().incoming, 5);
  f.accept(5);
});

test('a visible draw can run between preparation ticks without an early install or lost input', async () => {
  let ticks = 0;
  const f = fixture('no-survey', (env, n) => {
    assert.equal(n, 2);
    if (++ticks === 1) f.due();
    else {
      assert.equal(env.vegas_web_data(2, 1100, 4), 1);
      assert.equal(env.vegas_web_data(13, 0, 0), 1);
    }
  });
  f.send({ type: 'input', event: [1, 2, 3, 4] });
  f.send({ type: 'view', view: [86400042, 12, 24] });
  f.send({ type: 'layers', count: 2 });
  assert.deepEqual(f.requests.map(j => j.url), ['./north.bin.gz']);
  reply(f.requests.shift(), northBytes);
  await turn();
  assert.equal(ticks, 1);
  assert.equal(f.status().incoming, 0);
  assert.equal(f.yields.length, 1);
  f.drawWithoutInstall(); // ordinary draw during loading, no candidate yet
  const words = new Int32Array(f.buffer, 0, 272);
  assert.deepEqual([...words.slice(3, 5)], [1, 0]);
  assert.deepEqual([...words.slice(8, 12)], [1, 2, 3, 4]);
  assert.deepEqual([...words.slice(268)], [1, 42, 12, 24]);
  f.yields.shift()();
  await turn();
  assert.equal(ticks, 2);
  assert.equal(f.status().incoming, 2);
  f.accept(2);
  assert.equal(words[3], 0);
  assert.deepEqual([...words.slice(268)], [1, 42, 12, 24]);
});

test('sliced mode blocks West without matching survey and ignores premature part 11 probes', async () => {
  for (const mode of ['no-survey', 'old-cast']) {
    const f = fixture(mode, (env, n) => {
      if (n <= 3) assert.equal(env.vegas_web_data(n, 1100, 4), 1);
      assert.equal(env.vegas_web_data(13, 0, 0), 1);
    });
    const last = mode === 'no-survey' ? 3 : 4;
    f.send({ type: 'layers', count: 5 });
    for (let n = 2; n <= last; n++) {
      reply(f.requests.shift(), northBytes);
      await turn();
      f.accept(n);
    }
    assert.equal(f.requests.length, 0);
    assert.equal(f.status().requested, last);
    assert.equal(f.posts.at(-1).index, last + 1);
    assert.equal(f.posts.at(-1)[last === 3 ? 'missingSurvey' : 'oldWest'], true);
  }
});

test('sliced rejection discards unread North cast and allows a retry without it', async () => {
  let ticks = 0;
  const f = fixture('merged', (env, n) => {
    assert.equal(n, 2);
    assert.equal(env.vegas_web_data(2, 1100, 4), 1);
    assert.equal(env.vegas_web_data(12, 0, 0), ++ticks === 1 ? 76 : 0);
    assert.equal(env.vegas_web_data(13, 0, 0), 1);
  });
  const a = pair(f);
  reply(a.proof, envelope());
  reply(a.map, northBytes);
  await turn();
  assert.equal(f.status().incoming, 2);
  f.drawWithoutInstall();
  assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
  assert.equal(f.status().requested, 1);
  const b = pair(f);
  b.proof.resolve({ ok: false });
  reply(b.map, northBytes);
  await turn();
  f.accept(2);
  assert.equal(ticks, 2);
});

test('an unacknowledged preparation is bounded and releases unread North inputs', async () => {
  let ticks = 0;
  const f = fixture('merged', () => { ticks++; });
  const { proof, map } = pair(f);
  reply(proof, envelope());
  reply(map, northBytes);
  await turn();
  assert.equal(ticks, 512);
  assert.equal(f.status().failed, true);
  assert.equal(f.status().incoming, 0);
  assert.equal(f.status().loading, false);
  assert.equal(f.posts.at(-1).type, 'error');
  assert.equal(f.env.vegas_web_data(12, 0, 0), 0);
  assert.equal(f.env.vegas_web_data(2, 0, 0), 0);
});

// A fresh worker per case. Only the size and digest of the public show
// change in this VM. No city assets, real fetches, WASM or wall timers.
function publicFixture(edition, illustrated, broken = false) {
  const bytes = Uint8Array.of(65, 66, 67, 68);
  const hash = data => createHash('sha256').update(data).digest();
  const tiny = source.replace(/editionBytes\('bepis\.txt\.gz',\s*10205966,\s*'[a-f0-9]{64}'/,
    "editionBytes('bepis.txt.gz', 4, '" + hash(bytes).toString('hex') + "'");
  assert.ok(tiny !== source, 'public show descriptor missing');
  const jobs = [], timers = new Set(), posts = [], frames = [];
  const memory = { buffer: new ArrayBuffer(2048) };
  let state = 0;
  const wasm = {
    memory, blood_alloc: () => 1200,
    asyncify_get_state() { return state; },
    asyncify_start_rewind() { state = 2; },
    asyncify_stop_rewind() { state = 0; },
    asyncify_start_unwind() { state = 1; },
    asyncify_stop_unwind() { state = 0; },
    vegas_web_run() {
      if (env.vegas_web_next(0, 272) === 0) return;
      const words = new Int32Array(memory.buffer, 0, 272);
      frames.push({ size: env.vegas_web_data(14, 0, 0), leds: words[7], link: [...words.slice(268)] });
      env.vegas_web_next(0, 272);
    },
  };
  const host = {
    self: {}, AbortController, DecompressionStream, performance: { now: () => 0 },
    postMessage: data => posts.push(data),
    setTimeout(fn, ms) { const timer = { fn, ms }; timers.add(timer); return timer; },
    clearTimeout(timer) { timers.delete(timer); },
    crypto: { subtle: { digest: (algorithm, data) => algorithm === 'SHA-256' ? hash(data) : null } },
    WebAssembly: { instantiate: () => ({ instance: { exports: wasm } }) },
    fetch: (url, options) => new Promise(resolve => jobs.push({ url, options, resolve })),
  };
  const env = vm.runInNewContext(tiny + '\nlayers[1][1] = 4; env;', host);
  const send = data => host.self.onmessage({ data });
  send({ type: 'start', edition, illustrated, hidden: false, view: [1798502400123, -210, 56] });
  const find = url => jobs.find(job => job.url === './' + url);
  const show = find('bepis.txt.gz');
  for (const job of jobs) {
    if (job === show) continue;
    if (job === find('vegas.wasm')) job.resolve({ ok: !broken, arrayBuffer: () => new ArrayBuffer(0) });
    else if (job === find('south.bin.gz')) reply(job, northBytes);
    else job.resolve({ ok: false });
  }
  const fire = ms => {
    const timer = [...timers].find(t => t.ms === ms);
    assert.ok(timer, 'missing timer ' + ms);
    timers.delete(timer);
    timer.fn();
  };
  const read = n => env.vegas_web_data(14, 1100, n);
  return { show, find, send, bytes, frames, fire, read, memory, posts, timers };
}

test('city1 survey and illustration deliver one verified public file alongside the original link', async () => {
  for (const illustrated of [false, true]) {
    const f = publicFixture('city1', illustrated);
    assert.equal(!!f.find('strip.bin.gz'), illustrated);
    assert.ok(f.find('deuce.json'));
    assert.equal(f.show.options.mode, 'same-origin');
    assert.equal(f.show.options.redirect, 'error');
    assert.notEqual(f.show.options.signal, f.find('sun.bin.gz').options.signal);
    f.send({ type: 'leds', bytes: Uint8Array.of(1, 2) });
    reply(f.show, f.bytes, illustrated);
    await turn();
    for (let i = 0; illustrated && i < 50 && !f.frames.length; i++)
      await new Promise(resolve => setTimeout(resolve, 1));
    assert.deepEqual(f.frames, [{ size: 4, leds: 2, link: [20816, 123, -210, 56] }]);
    assert.equal(f.read(1), 0);
    assert.equal(f.read(0), 4);
    assert.equal(f.read(4), 1);
    assert.deepEqual(new Uint8Array(f.memory.buffer, 1100, 4), f.bytes);
    assert.equal(f.read(4), 0);
    f.fire(1000 / 30);
    assert.equal(f.frames.at(-1).size, 0);
    assert.deepEqual([...f.timers].map(t => t.ms), [1000 / 30]);
  }
});

test('standalone public survey can play the show without an illustrated layer or RTC', async () => {
  const f = publicFixture('bepis', false);
  assert.equal(f.find('strip.bin.gz'), undefined);
  assert.equal(f.find('deuce.json'), undefined);
  reply(f.show, f.bytes, false);
  await turn();
  assert.equal(f.frames[0].size, 4);
  assert.equal(f.posts.filter(p => p.type === 'bepis').length, 1);
});

test('no edition, no public show request or message-based installation', async () => {
  const f = publicFixture(undefined, true);
  assert.equal(f.show, undefined);
  f.send({ type: 'wall', part: 14, bytes: new Uint8Array(32) });
  f.send({ type: 'bepis', bytes: f.bytes });
  await turn();
  assert.equal(f.frames[0].size, 0);
});

test('show survives startup grace and becomes available without restoring a canceled link', async () => {
  const f = publicFixture('city1', false);
  await turn();
  assert.equal(f.frames.length, 0);
  f.fire(2500);
  await turn();
  assert.equal(f.frames[0].size, 0);
  assert.ok(f.find('sun.bin.gz').options.signal.aborted);
  assert.equal(f.show.options.signal.aborted, false);
  f.send({ type: 'view' });
  reply(f.show, f.bytes);
  await turn();
  f.fire(1000 / 30);
  assert.deepEqual(f.frames[1], { size: 4, leds: 0, link: [0, 0, 0, 0] });
});

test('missing, short, oversize and wrong-digest shows leave ordinary playback usable', async () => {
  for (const body of [null, [1], [1, 2, 3, 4, 5], [65, 66, 67, 69]]) {
    const f = publicFixture('city1', false);
    if (body) reply(f.show, Uint8Array.from(body));
    else f.show.resolve({ ok: false });
    await turn();
    assert.equal(f.frames[0].size, 0);
    assert.ok(f.posts.every(p => p.type === 'progress'));
    assert.deepEqual([...f.timers].map(t => t.ms), [1000 / 30]);
  }
});

test('show timeout and fatal worker guard discard even a late successful response', async () => {
  for (const broken of [false, true]) {
    const f = publicFixture('city1', false, broken);
    await turn();
    if (!broken) {
      f.fire(2500);
      await turn();
      f.fire(60000);
    }
    assert.ok(f.show.options.signal.aborted);
    reply(f.show, f.bytes);
    await turn();
    assert.equal(f.read(0), 0);
    assert.equal(f.posts.filter(p => p.type === 'error').length, Number(broken));
    assert.equal(f.frames.length, broken ? 0 : 1);
  }
});

// Keep the host state machine real. Substitute a tiny consumer at the
// synchronous Wasm boundary so the low-memory CI run needs no public data.
const regionOrder = ['season', 'mountain-roads', 'mountain-streets-416178196b9d13c6f96c47749f69b781bfb2a34e14803f3224b7338fb918d04e', 'ridge', 'basin', 'lots'];

function regionalFixture({ version = '20261228b', supports = true, memory = true, edition, probe = 'both', intervals, roof, detail, deadlines, hash } = {}) {
  const requests = [], posts = [], calls = [];
  const host = {
    self: {}, AbortController, performance, DecompressionStream, clearTimeout,
    // Drain the cooperative chunk yields before turn() advances the fixture.
    setTimeout: (fn, ms) => ms === 0 ? queueMicrotask(fn) :
      ms === 5000 && deadlines ? deadlines.push(fn) :
      ms === 15000 && intervals ? intervals.push(fn) :
      ms === 15000 && probe === 'timeout' ? setTimeout(fn, 0) : setTimeout(fn, ms),
    postMessage: event => posts.push(event), calls, memory, version, supports, edition, probe, roof, detail,
    crypto: { subtle: { digest: hash ?? ((algorithm, data) => {
      assert.equal(algorithm, 'SHA-256');
      return createHash('sha256').update(data).digest();
    }) } },
    fetch: (url, options) => new Promise((resolve, reject) => requests.push({url, options, resolve, reject})),
  };
  vm.runInNewContext(source + `
    start = async () => {};
    if (detail) Object.assign(detailFile, detail.pin);
    self.onmessage({data: {type: 'start', region: version, supplements: edition, details: detail?.tag,
      lots: roof?.edition ?? (roof && 'lots-' + roof.sha256), hidden: false}});
    level = requested = 5;
    running = true;
    // Four bytes per ordinary file, twelve for the larger VLT1 fixture.
    const buffer = new ArrayBuffer(12);
    Object.defineProperty(buffer, 'byteLength', {value: 512 * MiB, writable: true});
    let used = 0, previous = 0;
    wasm = { memory: {buffer, grow(pages) {
      if (typeof memory === 'number' && buffer.byteLength + pages * 65536 > memory * MiB)
        throw new RangeError('capacity');
      if (memory === 'rim' && buffer.byteLength >= 1424 * MiB) throw new RangeError('roof');
      if (!memory || (memory === 'six' && buffer.byteLength >= 1408 * MiB)) throw new RangeError('capacity');
      buffer.byteLength += pages * 65536;
    }}, asyncify_start_rewind() {}, asyncify_get_state: () => 1, asyncify_stop_unwind() {},
    vegas_web_run() {
      const part = transferring;
      calls.push(part);
      if (part === 15) { used = 0; return; }
      if (part !== previous) used = 0;
      previous = part;
      if (!used && part === 16 && !env.vegas_web_data(23, 0, 0)) throw new Error('no reservation');
      const count = env.vegas_web_data(part, 0, 0);
      if (!count || !env.vegas_web_data(part, used, count)) throw new Error('no chunk');
      used += count;
      if (part === 37 && detail?.bridge === 'silent') return;
      if (used === (part === 32 || part === 44 ? 12 : 4)) {
        env.vegas_web_data(new Uint8Array(buffer)[0] === 255 ? 22 : 21, 0, 0);
        used = 0;
      }
    }};
    env.vegas_web_data(13, 0, 0);
    const expected = lots[1] + Number(supports === 'wrong-size');
    if (supports === 'five-files' || (supports && env.vegas_web_data(25, 0, 0) === expected)) {
      env.vegas_web_data(15, 0, 0);
    }
    if (probe !== 'none' && env.vegas_web_data(27, 0, 0) === 10646156 &&
        (probe === 'traffic-only' || env.vegas_web_data(30, 0, 0) === 31704 + Number(probe === 'wrong'))) {
      env.vegas_web_data(29, 0, 0);
    }
    if (roof) {
      const pin = roof.infill ? infillLots : nextLots;
      Object.assign(pin, roof);
      const infillBridge = roof.infill && !roof.oldBridge;
      if (env.vegas_web_data(33, 0, 0) === (infillBridge ? 8482524 : 8482516) &&
          env.vegas_web_data(34, 0, 0) === (infillBridge ? 0xf2b5 : 0x1234) &&
          env.vegas_web_data(35, 0, 0) === (infillBridge ? 0x80c6 : 0xfeed)) env.vegas_web_data(36, 0, 0);
      pin.bytes = 12;
    }
    if (detail && detail.bridge !== 'old') {
      if (detail.bridge === 'confirm-only') env.vegas_web_data(41, 0, 0);
      else if (env.vegas_web_data(38, 0, 0) === 4 &&
               env.vegas_web_data(39, 0, 0) === 0x8765 &&
               env.vegas_web_data(40, 0, 0) === 0xf321 && detail.bridge !== 'partial') {
        env.vegas_web_data(41, 0, 0);
      }
    }
    for (const file of rimFiles) file[1] = 4;
    globalThis.take = () => env.vegas_web_data(28, 0, 0);
    globalThis.zoom = (part = 42) => env.vegas_web_data(part, 0, 0);
    globalThis.size = () => wasm.memory.buffer.byteLength / MiB;
    for (const file of regionFiles) file[1] = 4;
    globalThis.status = () => ({incoming, level, regionJob, failed, supportsRegion});
  `, host);
  const send = data => host.self.onmessage({ data });
  const start = () => send({ type: 'layers', count: 6, region: true });
  const cancel = () => send({ type: 'view' });
  function supply(name, status = 200, encoding = 'gzip') {
    const request = requests.shift();
    assert.equal(request.url, './' + name + '.bin.gz');
    assert.equal(request.options.mode, 'same-origin');
    assert.equal(request.options.redirect, 'error');
    assert.equal(request.options.credentials, 'omit');
    if (status === 'offline') return request.reject(new TypeError('network unavailable'));
    if (status !== 200) return request.resolve({status});
    let controller;
    const body = new ReadableStream({start(c) { controller = c; }});
    request.resolve({ status, headers: { get: () => encoding }, body });
    return controller;
  }
  return { start, send, cancel, supply, requests, posts, calls, status: host.status,
    take: host.take, zoom: host.zoom, size: host.size };
}

test('region requires a current site, a current bridge, consent and sufficient memory', () => {
  for (const mode of [{version: false}, {version: true}, {version: '20261228'}, {supports: false},
                      {supports: 'five-files'}, {supports: 'wrong-size'}, {memory: false}]) {
    const f = regionalFixture(mode);
    assert.equal(f.status().supportsRegion, mode.memory === false);
    f.send({type: 'layers', count: 6});
    assert.equal(f.posts.length, 0);
    f.start();
    assert.equal(f.requests.length, 0);
    assert.equal(f.status().level, 5);
    assert.equal(f.status().incoming, 0);
    if (mode.memory === false) assert.equal(f.posts.at(-1).reason, 'memory');
    else assert.equal(f.posts.length, 0);
  }
});

test('region waits for the sixth EOF, cancels cleanly and retries without old bytes', async () => {
  const f = regionalFixture();
  f.send({ type: 'layers', count: 6 });
  assert.equal(f.requests.length, 0);
  f.start();
  assert.equal(f.posts[0].total, 771178352);
  const old = f.requests.shift();
  f.cancel();
  assert.equal(old.options.signal.aborted, true);
  f.start();
  old.resolve({status: 200, body: null});
  for (const name of regionOrder) {
    const stream = f.supply(name);
    stream.enqueue(new Uint8Array([1, 2, 3, 4]));
    await turn();
    assert.equal(f.status().incoming, 0);
    assert.equal(f.requests.length, 0);
    stream.close();
    await turn();
  }
  assert.deepEqual(f.calls, [15, 16, 17, 18, 19, 20, 24]);
  assert.equal(f.status().incoming, 6);
  assert.equal(f.posts.at(-1).loaded, 24);
  assert.ok(!f.posts.some(p => p.type === 'unavailable'));
  f.cancel();
  assert.equal(f.calls.at(-1), 15);
  assert.equal(f.status().incoming, 0);
  assert.equal(f.status().level, 5);
});

async function reachLots(f, status, encoding, name = 'lots') {
  f.start();
  for (const name of regionOrder.slice(0, -1)) {
    const stream = f.supply(name);
    stream.enqueue(Uint8Array.of(1, 2, 3, 4));
    stream.close();
    await turn();
  }
  assert.equal(f.status().level, 5);
  assert.equal(f.status().incoming, 0);
  return f.supply(name, status, encoding);
}

test('lots require a complete gzip envelope even after the decoded size is reached', async () => {
  const f = regionalFixture();
  await reachLots(f, 404);
  await turn();
  assert.equal(f.posts.at(-1).reason, 'download');
  assert.equal(f.status().incoming, 0);
  const wire = gzipSync(Uint8Array.of(1, 2, 3, 4));
  for (const truncated of [true, false]) {
    const stream = await reachLots(f, 200, null);
    stream.enqueue(wire.subarray(0, 3));
    stream.enqueue(wire.subarray(3, wire.length - Number(truncated)));
    stream.close();
    for (let n = 0; n < 100 && f.status().regionJob; n++) await new Promise(resolve => setTimeout(resolve, 1));
    assert.equal(f.status().regionJob, undefined);
    assert.equal(f.status().incoming, truncated ? 0 : 6);
    if (truncated) assert.equal(f.posts.at(-1).reason, 'download');
    else assert.equal(f.posts.at(-1).loaded, 24);
  }
  f.cancel();
});

test('damaged, interrupted or overlong lots discard all staging and allow a fresh retry', async () => {
  const f = regionalFixture();
  for (const chunks of [[], [[1, 2]], [[255, 2], [3, 4]], [[1, 2, 3, 4], [5]], null]) {
    const stream = await reachLots(f);
    if (chunks) {
      for (const chunk of chunks) stream.enqueue(Uint8Array.from(chunk));
      stream.close();
    } else {
      stream.error(new Error('disconnected'));
    }
    await turn();
    assert.equal(f.calls.at(-1), 15);
    assert.equal(f.posts.at(-1).reason, 'download');
    assert.equal(f.status().incoming, 0);
    assert.equal(f.status().level, 5);
    assert.equal(f.status().failed, false);
    assert.equal(f.status().regionJob, undefined);
  }
  const old = await reachLots(f);
  old.enqueue(Uint8Array.of(255, 2));
  await turn();
  f.cancel();
  const fresh = await reachLots(f);
  old.enqueue(Uint8Array.of(3, 4));
  old.close();
  fresh.enqueue(Uint8Array.of(1, 2));
  fresh.enqueue(Uint8Array.of(3, 4));
  await turn();
  assert.equal(f.status().incoming, 0);
  fresh.close();
  await turn();
  assert.equal(f.status().incoming, 6);
  assert.equal(f.status().failed, false);
  assert.equal(f.posts.filter(event => event.type === 'unavailable').length, 5);
  f.cancel();
});

test('bad region sizes, a rejected file or trailing data keep the city available', async () => {
  const f = regionalFixture();
  for (const chunks of [[], [[1, 2]], [[1, 2, 3, 4, 5]], [[255, 2, 3, 4]], [[1, 2, 3, 4], [5]]]) {
    f.start();
    const stream = f.supply('season');
    for (const chunk of chunks) stream.enqueue(Uint8Array.from(chunk));
    stream.close();
    await turn();
    assert.equal(f.calls.at(-1), 15);
    assert.equal(f.posts.at(-1).reason, 'download');
    assert.equal(f.status().level, 5);
    assert.equal(f.status().incoming, 0);
    assert.equal(f.status().regionJob, undefined);
    assert.equal(f.requests.length, 0);
  }
});

const rimTraffic = 'mountain-traffic-bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004';
const rimLights = 'mountain-lamps-19cbe4cf43e3401464c3e74d974788fd2943f73dfecbba51c102d974b6d00b88';
async function throughSurvey(options = {}) {
  const f = regionalFixture({edition: '20261228c', ...options});
  const stream = await reachLots(f);
  stream.enqueue(Uint8Array.of(1, 2, 3, 4));
  stream.close();
  await turn();
  return f;
}

test('c keeps six for old negotiated versions, partial probes or insufficient extra memory', async () => {
  for (const options of [{edition:'20261228b'}, {probe:'none'}, {probe:'traffic-only'},
                         {probe:'wrong'}, {memory:'six'}]) {
    const f = await throughSurvey(options);
    assert.equal(f.requests.length, 0);
    assert.equal(f.status().incoming, 6);
    assert.equal(f.take(), 0);
    f.cancel();
  }
});

test('two independent checked supplements need separate EOFs and one normal frame', async () => {
  const f = await throughSurvey();
  for (const name of [rimTraffic, rimLights]) {
    const stream = f.supply(name);
    stream.enqueue(Uint8Array.of(1, 2));
    stream.enqueue(Uint8Array.of(3, 4));
    await turn();
    assert.equal(f.status().incoming, 0);
    assert.equal(f.take(), 0);
    stream.close();
    await turn();
  }
  assert.deepEqual(f.calls, [16,17,18,19,20,24,26,26,31,31]);
  assert.equal(f.status().incoming, 6);
  assert.equal(f.take(), 3);
  assert.equal(f.take(), 0);
  f.cancel();
});

test('missing, truncated, rejected, trailing and broken gzip streams lose only their bit', async () => {
  for (const bad of [rimTraffic, rimLights]) {
    for (const chunks of [null, [], [[1,2]], [[255,2,3,4]], [[1,2,3,4],[5]], 'gzip']) {
      const f = await throughSurvey();
      for (const name of [rimTraffic, rimLights]) {
        const parts = name === bad ? chunks : [[1,2,3,4]];
        const stream = f.supply(name, parts ? 200 : 404, parts === 'gzip' ? null : 'gzip');
        if (stream) {
          if (parts === 'gzip') stream.enqueue(Uint8Array.of(31,139,8));
          else for (const part of parts) stream.enqueue(Uint8Array.from(part));
          stream.close();
        }
        for (let n = 0; n < 100 && !f.requests.length && f.status().regionJob; n++) {
          await new Promise(r => setTimeout(r, 1));
        }
      }
      assert.equal(f.status().incoming, 6);
      assert.equal(f.take(), bad === rimTraffic ? 2 : 1);
      assert.ok(!f.calls.includes(15) && !f.posts.some(p => p.type === 'unavailable'));
      f.cancel();
    }
  }
});

test('optional timeout opens six and cancellation revokes both pending publications', async () => {
  const slow = await throughSurvey({probe:'timeout'});
  for (let i = 0; i < 100 && slow.status().regionJob; i++) await new Promise(r => setTimeout(r, 1));
  assert.equal(slow.status().incoming, 6);
  for (const name of [rimTraffic, rimLights]) {
    const old = slow.supply(name);
    old.enqueue(Uint8Array.of(1,2,3,4));
    old.close();
    await turn();
  }
  assert.equal(slow.take(), 0);
  assert.deepEqual(slow.calls, [16,17,18,19,20,24]);
  slow.cancel();
  for (const finish of [false,true]) {
    const f = await throughSurvey();
    for (const name of [rimTraffic, rimLights]) {
      const stream = f.supply(name);
      stream.enqueue(Uint8Array.of(1,2,3,4));
      if (finish || name === rimTraffic) stream.close();
      await turn();
    }
    f.cancel();
    assert.equal(f.status().incoming, 0);
    assert.equal(f.calls.at(-1), 15);
    assert.equal(f.take(), 0);
  }
});


test('active slow region additions continue across multiple timeout intervals', async () => {
  const intervals = [];
  const f = await throughSurvey({ intervals });
  const interval = async () => {
    assert.equal(intervals.length, 1);
    intervals.shift()();
    await turn();
  };
  const stream = f.supply(rimTraffic);
  for (let n = 1; n <= 4; ++n) {
    stream.enqueue(Uint8Array.of(n));
    await turn();
    await interval();
    assert.equal(f.requests.length, 0);
    assert.equal(f.status().incoming, 0);
  }
  stream.close();
  await turn();
  // The fixture keeps canceled callbacks. Drop the obsolete traffic timer.
  assert.equal(intervals.length, 2);
  intervals.shift();
  const lamps = f.supply(rimLights);
  lamps.enqueue(Uint8Array.of(1, 2));
  await turn();
  await interval();
  // A real stall of the second file preserves the completed first file.
  await interval();
  assert.equal(f.status().incoming, 6);
  assert.equal(f.take(), 1);
  lamps.close();
  await turn();
  assert.equal(f.take(), 0);
  f.cancel();
});

async function checkOptionalLots(roof, part) {
  const path = 'lots-' + roof.sha256 + '/lots';
  for (const options of [{edition:'20261228b'}, {memory:'rim'}, {roof:{...roof, bytes:roof.bytes + 8}},
                         {roof:{...roof, edition:''}}, {roof:{...roof, edition:'lots-' + 'f'.repeat(64)}},
                         {roof:{...roof, crc32c:roof.crc32c + 1}}, {roof:{...roof, sha256:''}}]) {
    const f = await throughSurvey({roof, ...options});
    assert.equal(f.calls.at(-1), 24);
    f.cancel();
  }
  for (const mode of ['valid', 'missing', 'offline', 'cache-miss', 'short', 'bad', 'extra']) {
    const f = regionalFixture({edition:'20261228c', roof});
    const offline = mode === 'offline' || mode === 'cache-miss';
    const stream = await reachLots(f, offline ? 'offline' : mode === 'missing' ? 404 : 200, 'gzip', path);
    if (mode === 'missing' || offline) {
      await turn();
      assert.equal(f.requests[0].options.cache, offline ? 'only-if-cached' : 'default');
      const old = f.supply('lots', mode === 'cache-miss' ? 504 : 200);
      if (old) {
        old.enqueue(new Uint8Array(4));
        old.close();
      }
    } else {
      const bytes = new Uint8Array(mode === 'short' ? 4 : 12);
      if (mode === 'bad') bytes[0] = 255;
      stream.enqueue(bytes);
      if (mode === 'extra') stream.enqueue(Uint8Array.of(1));
      if (mode === 'valid') {
        await turn();
        assert.equal(f.requests.length, 0);
        assert.equal(f.status().incoming, 0);
      }
      stream.close();
    }
    await turn();
    if (mode === 'valid' || mode === 'missing' || mode === 'offline') {
      assert.equal(f.calls.at(-1), mode === 'valid' ? part : 24);
      for (const name of [rimTraffic, rimLights]) { f.supply(name, 404); await turn(); }
      assert.equal(f.status().incoming, 6);
    } else {
      assert.equal(f.calls.at(-1), 15);
      assert.equal(f.status().incoming, 0);
      assert.equal(f.requests.length, 0);
    }
    f.cancel();
  }
}

test('only matched c hosts substitute the pinned larger VLT1 and wait for EOF', async () => {
  await checkOptionalLots({bytes:8482516, crc32c:0xfeed1234, sha256:'a'.repeat(64)}, 32);
});

test('infill needs its own matched bridge, bounded chunks and EOF', async () => {
  const roof = {infill:true, bytes:8482524, crc32c:0x80c6f2b5, sha256:'b'.repeat(64)};
  const old = await throughSurvey({roof:{...roof, oldBridge:true}});
  assert.equal(old.calls.at(-1), 24);
  old.cancel();
  await checkOptionalLots(roof, 44);
});

// A synthetic four-byte detail pack shares the real region transport.
const tinyRoad = Uint8Array.of(4,3,2,1);
function roadPin(bytes = tinyRoad) {
  const sha256 = createHash('sha256').update(bytes).digest('hex');
  return { pin: { bytes: 4, crc32c: 0xf3218765, sha256 }, tag: 'mountain-details-' + sha256 };
}
async function finishRim(f, keep = 3) {
  for (const [i,name] of [rimTraffic,rimLights].entries()) {
    const stream = f.supply(name, keep & (1 << i) ? 200 : 404);
    if (stream) { stream.enqueue(tinyRoad); stream.close(); }
    await turn();
  }
}
function roadStream(f, detail, status = 200, encoding = 'gzip') {
  assert.equal(f.requests.length, 1);
  assert.equal(f.requests[0].options.referrerPolicy, 'no-referrer');
  return f.supply(detail.tag + '/mountain-details', status, encoding);
}
async function checkPublished(f, bits) {
  for (let i = 0; i < 100 && f.status().regionJob; i++) await new Promise(resolve => setTimeout(resolve, 1));
  assert.equal(f.status().incoming, 6);
  assert.equal(f.status().failed, false);
  assert.equal(f.take(), bits);
  assert.equal(f.take(), 0);
  assert.equal(f.requests.length, 0);
  assert.ok(!f.posts.some(p => p.type === 'error' || p.type === 'unavailable'));
  f.cancel();
}

test('details require opt-in, c pairing, bounded pins and matching ordered probes', async () => {
  const detail = roadPin();
  const waiting = regionalFixture({edition:'20261228c',detail});
  waiting.send({type:'layers',count:6});
  assert.equal(waiting.requests.length,0);
  for (const options of [{edition:'20261228b'}, {memory:'six'}, {probe:'none'}, {probe:'wrong'}]) {
    const f = await throughSurvey({detail,...options});
    await checkPublished(f,0);
  }
  for (const bad of [{bridge:'old'}, {bridge:'partial'}, {bridge:'confirm-only'},
      {tag:''}, {tag:detail.tag + '/extra'}, {tag:'mountain-details-' + 'a'.repeat(64)},
      ...[{bytes:3},{bytes:0},{bytes:204800},{bytes:1.5},{crc32c:0},{crc32c:0xf3218766},
          {crc32c:0xf3208765},{crc32c:2**32},{sha256:'invalid'}].map(part => ({pin:{...detail.pin,...part}}))]) {
    const f=await throughSurvey({detail:{...detail,...bad}});
    await finishRim(f);
    assert.ok(!f.calls.includes(37));
    await checkPublished(f,3);
  }
});

test('details work with both lots editions, old-lots fallback and all independent EOF masks', async () => {
  const detail = roadPin();
  const roof = {bytes:8482516,crc32c:0xfeed1234,sha256:'a'.repeat(64)};
  for (const [mode,keep] of [['old',0],['new',1],['404',2],['roof-cap',3]]) {
    const f = regionalFixture({edition:'20261228c',detail,roof:mode==='old'?undefined:roof,
      memory:mode==='roof-cap'?'rim':true});
    const upgraded = mode==='new' || mode==='404';
    let lotsStream=await reachLots(f,mode==='404'?404:200,'gzip',upgraded?'lots-'+roof.sha256+'/lots':'lots');
    if (mode==='404') { await turn(); lotsStream=f.supply('lots'); }
    lotsStream.enqueue(new Uint8Array(mode==='new'?12:4));
    lotsStream.close();
    await turn();
    assert.equal(f.calls.at(-1),mode==='new'?32:24);
    await finishRim(f,keep);
    const stream=roadStream(f,detail);
    stream.enqueue(tinyRoad.subarray(0,1));
    stream.enqueue(tinyRoad.subarray(1));
    await turn();
    assert.equal(f.status().incoming,0);
    assert.ok(!f.calls.includes(37));
    assert.equal(f.take(),0);
    stream.close();
    await turn();
    assert.deepEqual(f.calls.filter(p => p===37),[37]);
    await checkPublished(f,keep|4);
  }
});

test('details checksum, EOF, HTTP, gzip and validation failures preserve both sibling bits', async () => {
  for (const mode of ['valid-gzip','gzip','short','empty','long','wrong','404','206','offline','reject','silent','digest-failure']) {
    const bytes=mode==='reject'?Uint8Array.of(255,3,2,1):tinyRoad;
    const detail=roadPin(bytes);
    if (mode==='silent') detail.bridge='silent';
    const hash=mode==='digest-failure'?()=>Promise.reject(new Error('no digest')):undefined;
    const f=await throughSurvey({detail,hash});
    await finishRim(f);
    const status=mode==='offline'?mode:['404','206'].includes(mode)?Number(mode):200;
    const stream=roadStream(f,detail,status,mode.endsWith('gzip')?null:'gzip');
    if (stream) {
      const gz=gzipSync(bytes);
      if (mode.endsWith('gzip')) stream.enqueue(mode==='gzip'?gz.subarray(0,-3):gz);
      else if (mode==='short') stream.enqueue(bytes.subarray(0,-1));
      else if (mode==='empty') { stream.enqueue(new Uint8Array(0)); stream.enqueue(bytes); }
      else if (mode==='wrong') stream.enqueue(Uint8Array.of(2,3,2,1));
      else { stream.enqueue(bytes); if(mode==='long') stream.enqueue(Uint8Array.of(1)); }
      stream.close();
    }
    await checkPublished(f,mode==='valid-gzip'?7:3);
    assert.equal(f.calls.includes(37),['valid-gzip','reject','silent'].includes(mode));
  }
});

test('a hung detail file, canceled digest or late callback cannot publish into a retry', async () => {
  const detail=roadPin();
  for (const phase of ['headers','body','digest','cancel','ready']) {
    const deadlines=[];
    let finish;
    const hash=['digest','cancel'].includes(phase) ? () => new Promise(resolve => {finish=resolve;}) : undefined;
    const f=await throughSurvey({detail,deadlines,hash});
    await finishRim(f);
    const req=f.requests[0];
    let stream;
    if (phase==='headers') f.requests.shift();
    else {
      stream=roadStream(f,detail);
      stream.enqueue(tinyRoad);
      if (phase!=='body') stream.close();
    }
    await turn();
    if (phase==='cancel' || phase==='ready') {
      assert.equal(f.status().incoming,phase==='ready'?6:0);
      f.cancel();
      assert.equal(f.calls.at(-1),15);
      assert.equal(f.take(),0);
      f.start();
      finish?.(createHash('sha256').update(tinyRoad).digest());
      await turn();
      assert.equal(f.calls.at(-1),15);
      assert.equal(f.status().incoming,0);
      assert.equal(f.requests.at(-1).url,'./season.bin.gz');
      f.cancel();
    } else {
      assert.equal(deadlines.length,1);
      deadlines[0]();
      await turn();
      assert.equal(req.options.signal.aborted,true);
      if (phase==='headers') req.resolve({status:404});
      if (phase==='body') stream.close();
      finish?.(createHash('sha256').update(tinyRoad).digest());
      await turn();
      assert.ok(!f.calls.includes(37));
      await checkPublished(f,3);
    }
  }
});

test('page offer and deployed worker pins agree without fetching or exposing arbitrary URLs', () => {
  const view = readFileSync(new URL('../web/view.js', import.meta.url), 'utf8');
  const stage = readFileSync(new URL('../tools/terrain/stage.py', import.meta.url), 'utf8');
  const build = stage.match(/^VIEW_BUILD = "([^"]+)"$/m)?.[1];
  assert.ok(build);
  const pins = vm.runInNewContext(source + '\ndetailFile', {self:{}});
  assert.match(pins.sha256,/^[0-9a-f]{64}$/);
  assert.ok(Number.isInteger(pins.bytes) && pins.bytes > 0 && pins.bytes < 204800);
  assert.ok(Number.isInteger(pins.crc32c) && pins.crc32c > 0 && pins.crc32c <= 0xffffffff);
  const marker = 'mountain-details-' + pins.sha256;
  for (const [tag,version,open,match] of [
    [marker,'20261228c',true,true], [undefined,'20261228c',true,false],
    [marker,'20261228b',true,false], [marker,'20261228c',false,false],
    [marker + '/invalid','20261228c',true,false],
    ['mountain-details-' + (pins.sha256[0] === 'a' ? 'b' : 'a').repeat(64),'20261228c',true,false],
  ]) {
    const host = {document:{documentElement:{dataset:{region:version,details:tag}},hidden:true},
      self:{}, dialog:open ? {showModal(){}} : {},canvas:null,edition:'',illustrated:false,entry:null};
    const offered = vm.runInNewContext(
      view.slice(view.indexOf('const regionVersion ='),view.indexOf('const destinations =')) +
      view.slice(view.indexOf('const lotEdition ='),view.indexOf('const worker = new Worker')) +
      'let message; const worker = {postMessage: m => message=m};' +
      view.slice(view.indexOf("worker.postMessage({ type: 'start'"),view.indexOf('function cancelPointer')) +
      '({message,workerPath})',host);
    // A cached renderer can accept the valley map but ignore a newer place ID.
    // Check the actual startup URL before any map or Wasm bytes arrive.
    if (open) {
      assert.equal(offered.workerPath, './worker.js?v=' + build);
      const urls = [];
      const startup = { self: {}, AbortController,
        fetch(url) { urls.push(url); return new Promise(() => {}); } };
      vm.runInNewContext(source, startup);
      startup.self.onmessage({ data: offered.message });
      assert.deepEqual(urls.filter(url => url.includes('vegas.wasm')), ['./vegas.wasm?v=' + build]);
    }
    const probes = vm.runInNewContext(source + `
      start=async()=>{};
      self.onmessage({data:message});
      const check = n => env.vegas_web_data(n,0,0);
      [13,25,15,27,30,29].forEach(check);
      self.onmessage({data:{type:'wall', part:37, bytes:new Uint8Array(40)}});
      [38,39,40,41,37].map(check);
    `,{self:{},message:offered.message});
    assert.deepEqual([...probes],match?[pins.bytes,pins.crc32c&65535,pins.crc32c>>>16,1,0]:[0,0,0,0,0]);
  }
});

test('zoom waits while hidden, drains in order and preserves pending replay and LED input', async () => {
  const f = publicFixture();
  await turn();
  f.send({ type: 'visibility', hidden: true });
  f.send({ type: 'view', view: [1798502400123, -9728, 3780] });
  f.send({ type: 'leds', bytes: Uint8Array.of(1, 2) });
  f.send({ type: 'wall', part: 7, bytes: new Uint8Array(20) });
  const taps = Array.from({ length: 131 }, (_, i) => [7, [1, -1, 0][i % 3], 0, 100 + i]);
  for (const event of taps) f.send({ type: 'input', event });
  assert.equal(f.timers.size, 0);
  assert.equal(f.frames.length, 1);
  const words = new Int32Array(f.memory.buffer, 0, 272);
  for (const n of [64, 64, 3, 0]) {
    if (f.frames.length === 1) f.send({ type: 'visibility', hidden: false });
    else f.fire(1000 / 30);
    assert.equal(words[3], n);
    assert.deepEqual([...words.slice(8, 8 + 4 * n)], taps.splice(0, n).flat());
    assert.deepEqual([...words.slice(268)], [20816, 123, -9728, 3780]);
    assert.equal(words[7], 2);
    assert.equal(words[264], 20);
    assert.equal(f.timers.size, 1);
  }
  f.send({ type: 'input', event: [4, 1, 2, 500] });
  f.fire(1000 / 30);
  assert.deepEqual([...words.slice(268)], [0, 0, 0, 0]);
});

test('a zoom tap separates drag samples without losing it or the pointer release', async () => {
  const f = publicFixture();
  await turn();
  const events = [[1, 510, 368, 0], [2, 2, 4, 1], [2, 3, 5, 2], [7, 1, 0, 3], [2, 4, 6, 4], [3, 5, 7, 5]];
  for (const event of events) f.send({ type: 'input', event });
  f.fire(1000 / 30);
  const words = new Int32Array(f.memory.buffer, 0, 272);
  assert.equal(words[3], 5);
  assert.deepEqual([...words.slice(8, 28)], events.filter((_, i) => i !== 1).flat());
});

function cameraFixture(region) {
  const html = readFileSync(new URL('../web/index.html', import.meta.url), 'utf8');
  const view = readFileSync(new URL('../web/view.js', import.meta.url), 'utf8');
  const nodes = {}, handlers = {}, sent = [], layers = [], options = [];
  for (const [, tag, id, rest] of html.matchAll(/<(\w+)[^>]*?\bid="([^"]+)"([^>]*)>/g)) {
    nodes[id] = {
      dataset: {}, hidden: /\bhidden\b/.test(rest),
      label: rest.match(/aria-label="([^"]+)"/)?.[1],
      focus() {}, addEventListener() {}, removeAttribute(name) { delete this[name]; },
      matches: selector => selector.split(', ').includes(tag),
      click() { this.onclick({ detail: 0 }); },
      setAttribute(name, value) { this[name] = value; },
    };
  }
  nodes.place.add = option => options.push(option);
  nodes.place.append = group => options.push(...group.options);
  nodes.region.showModal = () => assert.fail('Unexpected regional download prompt');
  let worker;
  const buttons = ['zoom-in', 'zoom-reset', 'zoom-out'].map(id => nodes[id]);
  vm.runInNewContext(view.replace('import.meta.url', 'location.href'), {
    document: { documentElement: { dataset: { region } }, getElementById: id => nodes[id],
      createElement: () => ({ options: [], append(option) { this.options.push(option); } }),
      querySelectorAll: () => buttons, addEventListener: (name, fn) => { handlers[name] = fn; } },
    window: { addEventListener() {} }, navigator: { connection: { saveData: true } },
    location: { href: 'https://local.invalid/', hash: '' }, URL, performance,
    Option: class { constructor(label, code) { this.label = label; this.value = String(code); } },
    clearTimeout() {}, setTimeout() {},
    Worker: class {
      constructor() { worker = this; }
      postMessage(data) {
        if (data.type === 'input') sent.push([...data.event].slice(0, 3));
        if (data.type === 'layers') layers.push(data.count);
      }
    },
  });
  const frame = (zoomPercent, layer = 1) => worker.onmessage({ data: { type: 'frame', layer,
    maxLayer: region ? 6 : 4, art: 0, x: 0, y: 0, now: 1798502400123, shift: 0, zoomPercent } });
  const choose = value => {
    nodes.place.value = value;
    nodes.place.onchange();
    assert.equal(nodes.place.value, '');
  };
  return { nodes, handlers, buttons, worker, frame, sent, layers, options, choose };
}

test('Silverado Ranch Park waits for the valley and jumps once on an explicit retry', () => {
  for (const region of [undefined, '20261228b', '20261228c']) {
    const { nodes, worker, frame, sent, layers, options, choose } = cameraFixture(region);
    frame(133, 2);
    const park = options.filter(o => o.label === 'Silverado Ranch Park');
    assert.deepEqual(park.map(o => o.value), ['33']);
    assert.equal(options.filter(o => o.value === '33').length, 1);
    choose(park[0].value);
    assert.deepEqual(layers, [3]);
    assert.deepEqual(sent, []);
    worker.onmessage({ data: { type: 'unavailable', index: 3 } });
    assert.match(nodes.error.textContent, /retry/);
    frame(133, 2);
    assert.deepEqual(layers, [3]);
    assert.deepEqual(sent, []);
    choose('33');
    assert.deepEqual(sent, []);
    frame(133, 3);
    frame(133, 3);
    assert.deepEqual(sent, [[5, 33, 0]]);
    choose('19');
    choose('33');
    assert.deepEqual(sent, [[5, 33, 0], [5, 19, 0], [5, 33, 0]]);
    assert.deepEqual(layers, [3, 3]);
  }
});

test('Home cancels a pending Silverado Ranch Park jump even if the valley arrives later', () => {
  const { nodes, frame, choose, layers, sent } = cameraFixture();
  frame(100);
  choose('33');
  nodes.home.click();
  frame(100, 3);
  assert.deepEqual(layers, [3]);
  assert.deepEqual(sent, [[5, 10, 0]]);
});

test('camera buttons use native activation and leave browser and clock key handling intact', () => {
  const { nodes, handlers, buttons, worker, frame, sent } = cameraFixture();
  assert.ok(buttons.every(b => b.disabled && b.matches('button')));
  assert.deepEqual(buttons.map(b => b.label), ['Zoom in', 'Reset zoom to 1×', 'Zoom out']);
  frame(); // A cached renderer has no lens.
  assert.ok(nodes.zoom.hidden && nodes['zoom-help'].hidden);
  frame(100);
  assert.ok(!nodes.zoom.hidden && !nodes['zoom-help'].hidden && buttons.every(b => !b.disabled));
  for (const button of buttons) button.click();
  assert.deepEqual(sent.splice(0), [[7, 1, 0], [7, 0, 0], [7, -1, 0]]);
  frame(133);
  assert.match(nodes.zoom['aria-label'], /133%/);
  nodes.loading.hidden = false;
  worker.onmessage({ data: { type: 'zoom-unavailable' } });
  assert.ok(!nodes.loading.hidden && nodes.error.hidden);
  nodes.loading.hidden = true;
  worker.onmessage({ data: { type: 'zoom-unavailable' } });
  assert.match(nodes.error.textContent, /1×/);
  assert.ok(buttons.every(b => !b.disabled));
  for (const key of ['+', '-', '0']) {
    for (const modifier of ['ctrlKey', 'metaKey']) {
      handlers.keydown({ key, [modifier]: true, target: nodes.city, preventDefault: assert.fail });
    }
  }
  handlers.keydown({ key: ' ', target: buttons[0], preventDefault: assert.fail });
  for (const key of ['+', '-', '0', 'ArrowRight']) {
    handlers.keydown({ key, code: key, target: nodes.city, preventDefault() {} });
    handlers.keyup({ code: key });
  }
  assert.deepEqual(sent, [[4, 1, 0], [4, 1, 1], [4, -1, 0], [4, -1, 1], [4, 0, 0], [5, 101, 0]]);
});

test('lens reserves 37 MiB once, before or after the regional map, including retries', async () => {
  const f = regionalFixture({ edition: '20261228c' });
  assert.equal(f.size(), 512);
  assert.equal(f.zoom(), 1);
  assert.equal(f.size(), 549);
  for (let i = 0; i < 2; i++) {
    f.start();
    assert.equal(f.size(), 1424 + 37);
    assert.equal(f.zoom(), 1);
    assert.equal(f.size(), 1424 + 37);
    f.cancel();
  }
  const g = await throughSurvey();
  await finishRim(g);
  assert.equal(g.status().incoming, 6);
  assert.equal(g.size(), 1424);
  assert.equal(g.zoom(), 1);
  assert.equal(g.size(), 1424 + 37);
  assert.equal(g.zoom(43), 1);
  assert.equal(g.size(), 1424 + 66);
  assert.equal(g.take(), 3);
  g.cancel();
});

test('wide lens adds 29 MiB only once, and a failed upgrade leaves closeups available', () => {
  for (const limit of [577, 578]) {
    const f = regionalFixture({ memory: limit });
    assert.equal(f.zoom(), 1);
    assert.equal(f.size(), 549);
    for (let i = 0; i < 2; i++) {
      assert.equal(f.zoom(43), +(limit === 578));
      if (limit === 577) assert.equal(f.posts.at(-1).type, 'zoom-unavailable');
      assert.equal(f.zoom(), 1);
      assert.equal(f.size(), limit === 577 ? 549 : 578);
      assert.equal(f.status().failed, false);
    }
  }
});

test('insufficient lens capacity keeps the city usable and optional map files fall back', () => {
  const f = regionalFixture({ edition: '20261228c', memory: 1424 });
  f.start();
  assert.equal(f.zoom(), 0);
  assert.equal(f.posts.at(-1).type, 'zoom-unavailable');
  assert.equal(f.size(), 1424);
  assert.equal(f.status().failed, false);
  assert.equal(f.requests[0].options.signal.aborted, false);
  f.cancel();

  const roof = { bytes: 8482516, crc32c: 0xfeed1234, sha256: 'a'.repeat(64) };
  for (const [part, extra] of [[42, 37], [43, 66]]) {
    for (const [limit, size] of [[1407, 512], [1408, 1408], [1424, 1424], [1425, 1424 + 1/16]]) {
      const g = regionalFixture({ edition: '20261228c', roof, memory: limit + extra });
      assert.equal(g.zoom(part), 1);
      g.start();
      assert.equal(g.size(), size + extra);
      assert.equal(g.requests.length, limit < 1408 ? 0 : 1);
      if (limit < 1408) assert.equal(g.posts.at(-1).reason, 'memory');
      assert.equal(g.status().failed, false);
      g.cancel();
    }
  }
});
