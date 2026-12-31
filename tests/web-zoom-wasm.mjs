// Optional offline check of a trusted, already staged site. No build or server.
// Run separately from the low-memory fixtures. This loads the actual South map.
import assert from 'node:assert/strict';
import { webcrypto } from 'node:crypto';
import { createReadStream, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { Readable } from 'node:stream';
import { DecompressionStream } from 'node:stream/web';
import test from 'node:test';
import vm from 'node:vm';

const site = process.argv[2];
test('staged South map zoom, replay, pause and memory', { skip: !site && 'pass a staged site directory' }, async t => {
  const epoch = 1798428600000, replay = epoch - 86400000;
  const timers = new Set();
  let ms = 0, frame, paints = 0;
  const host = {
    self: {}, AbortController, DecompressionStream, crypto: webcrypto,
    Date: { now: () => epoch + ms }, performance: { now: () => ms },
    setTimeout(fn) { timers.add(fn); return fn; },
    clearTimeout(fn) { timers.delete(fn); },
    async fetch(url) {
      if (url === './vegas.wasm') return { ok: true, arrayBuffer: () => readFileSync(join(site, 'vegas.wasm')) };
      if (url === './sun.bin.gz') return { ok: false };
      assert.ok(url === './south.bin.gz' || url === './strip.bin.gz', url);
      return { ok: true, headers: { get: () => null }, body: Readable.toWeb(createReadStream(join(site, url.slice(2)))) };
    },
    ImageData: class {
      constructor(bytes, w, h) {
        assert.deepEqual([w, h, bytes.byteLength], [2560, 1664, 2560 * 1664 * 4]);
      }
    },
    postMessage(message) {
      if (message.type === 'error' || message.type === 'zoom-unavailable') assert.fail(message.message || message.type);
      if (message.type === 'frame') {
        assert.equal(message.art, 1);
        assert.equal(message.imageSource, 'city1');
        frame = message;
      }
    },
  };
  const worker = vm.runInNewContext(readFileSync(join(site, 'worker.js'), 'utf8') +
    '\n({start, extra: () => lensBytes / MiB, size: () => wasm.memory.buffer.byteLength / MiB})', host);
  const send = data => host.self.onmessage({ data });
  const tap = direction => send({ type: 'input', event: [7, direction, 0, ms] });
  function check(percent, extra) {
    assert.equal(timers.size, 1);
    assert.equal(frame.zoomPercent, percent);
    assert.equal(worker.extra(), extra);
    assert.deepEqual([frame.view, frame.now, frame.shift, frame.x, frame.y], [1, replay + ms, -86400000, 320, 224]);
  }
  function tick(elapsed, percent, extra) {
    const [draw] = timers;
    timers.delete(draw);
    ms += elapsed;
    draw();
    check(percent, extra);
  }

  send({ type: 'view', view: [replay, 320, 224] });
  await worker.start({ getContext: () => ({ putImageData(_, x, y) {
    assert.deepEqual([x, y], [0, 0]);
    paints++;
  } }) });
  check(100, 0);
  tap(1);
  tap(0);
  tick(34, 100, 0);
  const normal = worker.size();

  // The shared camera stops at native detail. Pressing zoom-in
  // while already there must not allocate a second set of surfaces.
  tap(1);
  tick(34, 100, 0);
  tick(95, 100, 0);
  tick(95, 100, 0);
  assert.equal(worker.size(), normal);
  tap(0);
  tick(34, 100, 0);
  tick(190, 100, 0);

  send({ type: 'visibility', hidden: true });
  tap(-1);
  ms += 300;
  assert.equal(timers.size, 0);
  assert.equal(paints, 7);
  send({ type: 'visibility', hidden: false });
  check(100, 66);
  tick(95, 89, 66);
  tick(95, 80, 66);
  tap(-1);
  tap(-1);
  tick(34, 80, 66);
  tick(190, 57, 66);
  assert.ok(worker.size() >= normal + 66);
  tap(0);
  tick(34, 57, 66);
  tick(190, 100, 66);
  assert.equal(paints, 14);
  t.diagnostic(`Wasm linear memory in MiB, default ${normal}, after wide and reset ${worker.size()}`);
});
