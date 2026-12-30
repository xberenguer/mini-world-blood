'use strict';
// node tests/mojave-material.cjs CHOOSE.html NATIVE_PROJECTOR SURVEY_FOLDER
// Use only published inputs. Run the native projector in a private temporary
// directory so an unrelated live weather file cannot change the reference.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { createHash } = require('node:crypto');
const { execFileSync } = require('node:child_process');
const printable = require('./printable.cjs');
const [page, executable, folder] = process.argv.slice(2);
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
const seen = new Map();
function native(cwd, v) {
  const args = [v.enabled & 2 ? '--mojave-weather' : '--mojave-view',
    v.ms, v.east, v.north, v.scale].map(String);
  if (v.roads) args.push('--roads');
  const key = args.join(' ') + ':' + (v.enabled & 1);
  if (!seen.has(key)) {
    for (const [i, file] of samples.entries()) {
      const dest = path.join(cwd, file);
      if (i < 3 || (v.enabled & (i === 3 ? 1 : 2))) {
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
    assert(printable(frame.bytes) > 1000);
    for (let i = 0, j = 0; i < frame.bytes.length; i += 4) {
      rgb[j++] = frame.bytes[i];
      rgb[j++] = frame.bytes[i+1];
      rgb[j++] = frame.bytes[i+2];
      if (frame.bytes[i+3] !== 255) throw Error('Transparent map');
    }
    const actual = createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    const reference = native(cwd, { ...command, enabled:enabled & expected });
    assert.equal(actual, reference, 'native frame ' + serial + ' ' + JSON.stringify(command));
    return actual;
  }
  const original = await check(peak, 0);
  const material = read(samples[3]);
  assert.equal(await check(peak, 1, {material:material.subarray(1)}), original);
  material[1000] ^= 1;
  assert.equal(await check(peak, 1, {material}), original);
  material[1000] ^= 1;
  expected = 1;
  const added = await check(peak, 1, {material});
  assert.notEqual(added, original);
  assert.equal(await check(peak, 0), original);
  assert.equal(await check(peak, 1), added);
  for (const scale of [300, 240, 200, 150, 100, 75, 50, 35, 25]) {
    const v = { ...lake, scale, roads:true };
    const on = await check(v, 1);
    assert.equal(on === await check(v, 0), scale >= 100, 'zoom ' + scale);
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
  await check({ ...storm, ms:1707774960000 }, 3);
  await check({ ...peak, ms:1707084027000 }, 3);
  assert.equal(await check(peak, 3), added);
  assert.equal(frame.reports | frame.observations, 0, 'outside observation times');
  console.log(serial, 'native and browser frames match,', seen.size, 'references, all 9 scales');
}

const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'mojave-parity-'));
run(cwd).catch(e => { console.error(e); process.exitCode = 1; })
  .finally(() => fs.rmSync(cwd, { recursive:true }));
