'use strict';
// Run the assembled offline worker against native --mojave-view frames.
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const printable = require('./printable.cjs');
const [page, plain, extra] = process.argv.slice(2);
const html = fs.readFileSync(page, 'utf8');
function section(id) {
  const start = html.indexOf('<script id="'+id+'"');
  const body = html.indexOf('>', start) + 1;
  const end = html.indexOf('</script>', body);
  assert(start >= 0 && body > start && end >= body, id);
  return html.slice(body, end);
}
const worker = path.join(__dirname, '../web/mojave/worker.js');
assert.equal(section('engineHost'), fs.readFileSync(worker, 'utf8'));
assert.equal(Boolean(plain), !section('pack'), 'supply external data only for a file picker');
const binary = id => Buffer.from(section(id), 'base64');
let latest;
globalThis.postMessage = packet => { latest = packet; };
globalThis.self = {};
require(worker);

async function send(data) {
  latest = null;
  await self.onmessage({data});
  assert(latest, 'worker response');
  return latest;
}

// Each pair is the original MJV1 frame followed by MJV1 + MJR1.
// A single digest means both modes must be byte-identical.
const views = [
  [456287, 3796833, 25, false, 1798488000000, // Cajon
    '746cca60ef19f4d1f454dd64185b2bdf1d45e431e34d9f06c530fa42b372332f',
    'cf964ff57fe273d0916b27b094d67e43c283e391a96c358864d0e24c5eca36a8'],
  [456287, 3796833, 50, false, 1798488000000, // Cajon
    '30fa979595d86ee8b73669315d6c3f1642162b10db4ac8b57a0b6649333a7373',
    '3ed91b9ac3c87993517b6fe9000a81a559d62d0ddaacdf47074f5b6c9d832ae7'],
  [609743, 3918392, 25, false, 1798488000000, // Halloran
    '87c9ea46f99716de9d6ed009349ef6266378689e969d21817f748d6b07e4ad05',
    '38975fd1d08ec41b826355bebac4f6c6c597ad3f114a78a5779526812187cd1e'],
  [512000, 3872000, 300, true, 1798488000000, // Overview
    '93d0320ef4e7418c93179f5e8e06e99714a116dde4cf622e67b334d0386ce9ec'],
  [456287, 3796833, 100, false, 1798488000000, // Cajon
    '23fc76098d0a0bc052bc5b07d8c895dd45e42b82e21b12335ef6428bfe16f6c0'],
  [456287, 3796833, 25, true, 1798488000000, // Route
    'd15a629477db41f2fad8cabf14f7a2134b2b6d94d4a865856e1b2b680e09e358',
    '3ce61cd16682b8e03eb420f062b32c75f2c662772f4a476ad5bfa644ccc7a528'],
  [456287, 3796833, 25, false, 1798531200000, // Night
    'd18507abcdeeca330c816a588f7c6803406ed19204f056f6be2cb5e8c8e1dd08'],
  [704000, 4032000, 95, false, 1798488000000, // Northeast corner
    '0b7a85b451312fd151889df04616426e37fb9486a1932cf3f726dbf1a88e87e7',
    'a91253e65325d87f460cfdd980e9fe5a70e19153e14edcc29650839d52635c8a'],
];

async function main() {
  const pack = plain ? fs.readFileSync(plain) : binary('pack');
  const relief = plain ? (extra && fs.readFileSync(extra)) : binary('relief');
  const loaded = await send({kind:'load', module:binary('engine'), compressed:!plain,
                             pack, relief:relief?.length ? relief : null});
  assert.equal(loaded.kind, 'ready', loaded.message);
  const rgb = Buffer.alloc(2560 * 1664 * 3);
  let serial = 0;
  for (const [east, north, scale, route, ms, base, fine = base] of [...views, views[0], views[0]]) {
    const result = await send({kind:'view', east, north, scale, route, ms, metre:-1, serial:++serial});
    assert.equal(result.kind, 'picture', result.message);
    assert.equal(result.serial, serial);
    const rgba = result.bytes;
    assert(printable(rgba) > 1000);
    for (let i = 0, j = 0; i < rgba.length; i += 4) {
      rgb[j++] = rgba[i];
      rgb[j++] = rgba[i+1];
      rgb[j++] = rgba[i+2];
      if (rgba[i+3] !== 255) throw Error('Transparent map');
    }
    const sum = createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    assert.equal(sum, relief?.length ? fine : base, 'native frame '+serial);
  }
  console.log(serial, 'native and browser frames match', relief?.length ? 'with relief' : 'without relief');
}

main().catch(error => { console.error(error); process.exitCode = 1; });
