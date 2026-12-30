'use strict';
// node tests/mojave-material.cjs CHOOSE.html NATIVE_PROJECTOR SURVEY_FOLDER [--fine|--wide [--coverage]] [--cover]
// Use only published inputs. Run the native projector in a private temporary
// directory so an unrelated live weather file cannot change the reference.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { createHash } = require('node:crypto');
const { execFileSync } = require('node:child_process');
const printable = require('./printable.cjs');
const [page, executable, folder, ...flags] = process.argv.slice(2);
const cover = flags.includes('--cover');
const option = flags.find(f => f === '--fine' || f === '--wide');
const wide = option === '--wide';
const coverage = flags.includes('--coverage');
assert.equal(flags.length, +cover + !!option + coverage);
assert(!coverage || wide);
const html = fs.readFileSync(page, 'utf8');
const input = name => path.join(folder, name);
const read = name => fs.readFileSync(input(name));
const hash = data => createHash('sha256').update(data).digest('hex');
function section(id) {
  const start = html.indexOf('<script id="' + id + '"');
  const begin = html.indexOf('>', start) + 1;
  const end = html.indexOf('</script>', begin);
  assert(start >= 0 && begin > start && end >= begin);
  return html.slice(begin, end);
}
assert.equal(section('pack'), '', 'use a small file picker page');
const worker = path.resolve(__dirname, '../web/mojave/worker.js');
assert.equal(section('engineHost'), fs.readFileSync(worker, 'utf8'));
let frame;
globalThis.postMessage = data => { frame = data; };
globalThis.self = {};
require(worker);

const samples = [
  'mojave.bin', 'mojave-relief.bin', 'mojave-network.bin',
  'mojave-material.bin', 'regional-replay.csv', 'regional-skies.bin'
];
const bits = [0, 0, 0, 1, 2, 2];
if (option) {
  samples.push(wide ? 'mojave-25m.bin' : 'mojave-fine.bin');
  bits.push(4);
}
if (cover) {
  samples.push('mojave-cover.bin');
  bits.push(8);
}
const seen = new Map();
function native(cwd, v) {
  const args = [v.enabled & 2 ? '--mojave-weather' : '--mojave-view',
    v.ms, v.east, v.north, v.scale].map(String);
  if (v.roads) args.push('--roads');
  const key = args.join(' ') + ':' + (v.enabled & 13);
  if (!seen.has(key)) {
    for (const [i, file] of samples.entries()) {
      const dest = path.join(cwd, file);
      if (!bits[i] || (v.enabled & bits[i])) {
        if (!fs.existsSync(dest)) fs.copyFileSync(input(file), dest, fs.constants.COPYFILE_FICLONE);
      } else if (fs.existsSync(dest)) fs.unlinkSync(dest);
    }
    execFileSync(path.resolve(executable), args, { cwd, stdio:'pipe' });
    seen.set(key, hash(fs.readFileSync(path.join(cwd, 'mojave.ppm'))));
  }
  return seen.get(key);
}

async function run(cwd) {
  await self.onmessage({data:{kind:'load', module:Buffer.from(section('engine'), 'base64'),
    pack:read(samples[0]), relief:read(samples[1]), network:read(samples[2])}});
  assert.equal(frame.kind, 'ready', frame.message);
  const rgb = Buffer.alloc(2560 * 1664 * 3);
  const peak = { east:617169, north:4014930, ms:1798480800000, scale:25 };
  const lake = { ...peak, east:620295, north:3816158 };
  const storm = { ...peak, east:384000, north:3766000, ms:1707170160000, roads:true };
  let serial = 0, expected = 0;
  async function check(camera, enabled, add = {}) {
    const command = { kind:'view', ...camera, serial:++serial, enabled, metre:-1, route:false };
    await self.onmessage({data:{ ...command, ...add }});
    assert.equal(frame.kind, 'picture', frame.message);
    assert.equal(frame.layers, expected, 'available layers at frame ' + serial);
    assert.equal(frame.serial, serial);
    assert.equal(frame.bytes.length, 2560 * 1664 * 4);
    const ink = printable(frame.bytes);
    for (let i = 0, j = 0; i < frame.bytes.length; i += 4) {
      rgb[j++] = frame.bytes[i];
      rgb[j++] = frame.bytes[i+1];
      rgb[j++] = frame.bytes[i+2];
      if (frame.bytes[i+3] !== 255) throw Error('Transparent map');
    }
    const actual = createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    // This unlit 32 km desert view uses only space cells with different
    // background colours. Require its exact original native image.
    if (ink <= 1000) {
      assert.equal(ink, 0);
      assert.equal(actual, 'd29747332307c2d258e9b8d0cc92fb10d057384fa63b42e93c739908fc0dd45d');
    }
    const reference = native(cwd, { ...command, enabled:enabled & expected });
    assert.equal(actual, reference, 'native frame ' + serial + ' ' + JSON.stringify(command));
    return actual;
  }
  const words = a => new Uint32Array(a.buffer, a.byteOffset, 2560 * 1664);
  function registeredPan(base, label) {
    const pan = words(frame.bytes);
    // The shifted camera moves 80 samples east and 70 south. Both
    // displacements are whole characters. Ignore the clipped edge rows.
    for (let y = 7; y < 1517; y++) {
      const a = (y + 140) * 2560 + 160, b = y * 2560;
      assert(base.subarray(a, a + 2400).every((v, i) => v === pan[b+i]), label);
    }
  }
  const original = await check(peak, 0);
  const cover25 = cover && read('mojave-cover.bin');
  if (cover) assert.equal(await check(peak, 8, {cover25}), original, 'no 25 m effect without material');
  const material = read(samples[3]);
  assert.equal(await check(peak, 1, {material:material.subarray(1)}), original);
  material[1000] ^= 1;
  assert.equal(await check(peak, 9, {material, cover25}), original);
  material[1000] ^= 1;
  expected = 1;
  const added = await check(peak, 1, {material});
  assert.notEqual(added, original);
  assert.equal(await check(peak, 0), original);
  assert.equal(await check(peak, 1), added);
  for (const scale of [300, 240, 200, 150, 100, 75, 50, 35, 25]) {
    const v = { ...lake, scale, roads:true };
    const on = await check(v, 1);
    assert.equal(on === await check(v, 0), scale >= 200, 'zoom ' + scale);
  }
  // Both sides of the middle distance transition, including the
  // 100 m sample centres. No road or weather overlays in these pans.
  for (const scale of [75, 100, 150]) {
    const middle = { ...lake, east:540000, north:3910300, scale };
    const before = await check(middle, 1);
    const last = words(frame.bytes);
    await check({ ...middle, east:middle.east + 80*scale, north:middle.north - 70*scale }, 1);
    registeredPan(last, 'middle distance pan at ' + scale);
    const dark = { ...middle, ms:1798514508000 };
    assert.equal(await check(dark, 1), await check(dark, 0), 'night at ' + scale);
    assert.equal(await check(middle, 1), before, 'restore daylight at ' + scale);
  }
  for (const ms of [1798470000000, 1798503720000, 1798505400000, 1798514508000]) {
    const v = { ...peak, ms };
    const lit = await check(v, 1);
    if (ms === 1798514508000) assert.equal(lit, await check(v, 0), 'night');
  }
  await check({ ...peak, east:491996, north:4002697 }, 1);
  const dry = await check(storm, 1);
  const reports = read(samples[4]), scans = read(samples[5]);
  assert.equal(await check(storm, 3, {reports}), dry);
  scans[scans.length - 1] ^= 1;
  assert.equal(await check(storm, 3, {reports, scans}), dry);
  scans[scans.length - 1] ^= 1;
  reports[100] ^= 1;
  assert.equal(await check(storm, 3, {reports, scans}), dry);
  reports[100] ^= 1;
  expected = 3;
  const wet = await check(storm, 3, {reports, scans});
  assert.notEqual(wet, dry);
  assert(frame.reports > 0 && (frame.observations & 3) && (frame.observations & 28));
  await check(storm, 2);
  assert.equal(await check(storm, 1), dry);
  assert.equal(await check(storm, 3), wet);
  const wideStorm = { ...storm, scale:100 };
  assert.notEqual(await check(wideStorm, 3), await check(wideStorm, 1), 'weather over intermediate relief');
  await check({ ...storm, ms:1707774960000 }, 3);
  await check({ ...peak, ms:1707084027000 }, 3);
  assert.equal(await check(peak, 3), added);
  assert.equal(frame.reports | frame.observations, 0, 'outside observation times');
  if (option) {
    const tract = { ...peak, east:516800, north:4021600 };
    const before = await check(tract, 1);
    const original = frame.bytes;
    const fine = read(samples[6]);
    assert.equal(await check(tract, 5, {fine:fine.subarray(1)}), before);
    fine[900000] ^= 1;
    assert.equal(await check(tract, 5, {fine}), before);
    fine[900000] ^= 1;
    expected = 7;
    const after = await check(tract, 5, {fine});
    assert.notEqual(after, before);
    // One font cell of support around the projected 16 km page. Nothing
    // outside that rectangle can be altered by a local lighting correction.
    const fineDay = frame.bytes;
    const old = words(original), next = words(fineDay);
    let changed = 0, outside = 0;
    for (let y = 0; y < 1664; y++) {
      for (let x = 0; x < 2560; x++) {
        const p = y * 2560 + x;
        if (old[p] === next[p]) continue;
        if (x < 635 || x >= 1925 || y < 121 || y >= 1415) outside++;
        changed++;
      }
    }
    assert(changed > 0);
    assert.equal(outside > 0, wide, '25 m correction outside the Black Mountains');
    await check({ ...tract, east:518800, north:4019850 }, 5);
    registeredPan(next, '25 m registered pan');
    for (const scale of [35, 45, 49, 50, 75]) {
      const q = { ...tract, scale };
      const fineHash = await check(q, 5);
      const near = frame.bytes;
      const baseHash = await check(q, 1);
      if (scale === 49 && wide) {
        // Smoothstep rounds to 1/256 here. A few changed glyphs are
        // legitimate. The regional correction must be nearly invisible.
        let diff = 0;
        for (let i = 0; i < near.length; i++) diff += Math.abs(near[i] - frame.bytes[i]);
        const error = diff / (2560 * 1664 * 3);
        assert(error < 0.1, '49 m mean RGB error ' + error);
        console.log('49 m fade, mean RGB error', error.toFixed(5));
      } else assert.equal(fineHash === baseHash, scale >= 49, 'fine scale ' + scale);
    }
    const night = { ...tract, ms:1798514508000 };
    assert.equal(await check(night, 5), await check(night, 1));
    assert.equal((await check(lake, 5)) !== (await check(lake, 1)), wide);
    if (wide) {
      for (const [east,north] of [[320000,4032000], [704000,4032000],
              [704000,3712000], [320000,3712000], [650337,3763362],
              [440000,3856000], [568000,3888000], [656000,4000000]]) {
        await check({ ...tract, east, north }, 5);
      }
      for (const scale of [20, 15, 10, 8]) {
        await check({ ...tract, east:633307, north:3788310, scale }, 5);
      }
      await check({ ...storm, scale:8 }, 7);
      assert.equal(await check(tract, 5), after, 'ring and time changes restore the same frame');
    }
    await check({ ...tract, ms:storm.ms }, 7);
    await check(tract, 4);
    assert.equal(await check(tract, 5), after);
  }
  if (cover) {
    const baseline = option ? 5 : 1;
    const both = baseline | 8;
    const without = await check(lake, baseline);
    assert.equal(await check(lake, both, {cover25:cover25.subarray(1)}), without);
    cover25[1000] ^= 1;
    assert.equal(await check(lake, both, {cover25}), without);
    cover25[1000] ^= 1;
    expected |= 8;
    const withCover = await check(lake, both, {cover25});
    assert.notEqual(withCover, without);
    assert.equal(await check(peak, 8), original, 'parent colour disabled');
    for (const scale of [8, 10, 15, 20, 25, 35, 49, 50, 75]) {
      const view = { ...lake, scale, roads:true };
      const first = await check(view, both);
      assert.equal(first === await check(view, baseline), scale >= 49, '25 m colour at ' + scale);
    }
    for (const ms of [1798470000000, 1798503720000, 1798514508000]) {
      const view = { ...peak, ms };
      const lit = await check(view, both);
      if (ms === 1798514508000) assert.equal(lit, await check(view, baseline), 'unchanged night');
    }
    await check({ ...storm, scale:8 }, both | 2);
    await check({ ...lake, east:572800, north:4003200, scale:10 }, both);
    if (wide) {
      // Remote 50 m tree and shrub responses under the 25 m terrain.
      for (const [east, north] of [[652925, 3903875], [635075, 3998075],
              [498375, 3783425], [666175, 3943225]]) {
        await check({ east, north, ms:1780344000000, scale:8 }, both);
      }
    }
    assert.equal(await check(lake, both), withCover, 'pan and time reversal');
    assert.equal(await check(lake, baseline), without, 'disable returns 50 m colour');
  }
  if (coverage) {
    for (let j = 0; j < 20; j++) {
      for (let k = 0; k < 24; k++) {
        const i = j % 2 ? 23 - k : k;
        await check({ ...peak, east:328000 + 16000*i, north:4024000 - 16000*j }, cover ? 13 : 5);
      }
      console.log((j+1)*24, 'of 480 regional frames matched');
    }
  }
  console.log(serial, 'native and browser frames match,', seen.size, 'references');
}

const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'mojave-parity-'));
run(cwd).catch(e => { console.error(e); process.exitCode = 1; })
  .finally(() => fs.rmSync(cwd, { recursive:true }));
