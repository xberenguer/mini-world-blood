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
  [456287, 3796833, 25, false, 1798473600000, // Cajon morning
    '1e1c59600ede5dd5e8b4a31cf23106dea075f00117c054a1eb69cefa56ed28b1',
    '7ea2ea2ef0451c345a70b3619c3d19f5001abcdb028ca7b0f9e6c2bf0698125b'],
  [456287, 3796833, 50, false, 1798473600000, // Cajon morning
    '9dd0570dcbb7036923dec515973f8814c6d4a32655b25a53d61c273273e2ab13',
    '1a3b6c241ad047563e73a16cc38dd7bd6f4e7fdb56fb5e7b03de094927be1065'],
  [456287, 3796833, 25, false, 1798498800000, // Cajon afternoon
    'bc29d7f61b0e7cf675d9808354b8167deb47668fee4fdf2146b52c2869eea29c',
    '072dec101f78b16993d019fec870ab37a8855882a19066d04beb128f088550d3'],
  [643000, 3931000, 25, false, 1798473600000, // Mountain Pass
    'b362b482f09ce128fd126eed0bc76e6b718b3d6fceeb93c6adec02363f1a8717',
    'a0ee2a3200e4941831beb678acea482c3553b15b7ad2f0e8a3e30826f02970f6'],
  [456287, 3796833, 25, false, 1798488000000, // Cajon
    '746cca60ef19f4d1f454dd64185b2bdf1d45e431e34d9f06c530fa42b372332f',
    'fb59933b237c637b64d5566059698c07cf59a43db97ea5ce16ee079ef0f4411e'],
  [456287, 3796833, 50, false, 1798488000000, // Cajon
    '30fa979595d86ee8b73669315d6c3f1642162b10db4ac8b57a0b6649333a7373',
    '4bfab73701cc7a6890a04226c3874c114d1eca57eb9201aba7e0fe457be5b73c'],
  [609743, 3918392, 25, false, 1798488000000, // Halloran
    '87c9ea46f99716de9d6ed009349ef6266378689e969d21817f748d6b07e4ad05',
    'ad7f86ead99764dcea7a5c5680f9f4cd58644b0d2396f4643d89468d3ab8d506'],
  [512000, 3872000, 300, true, 1798488000000, // Overview
    '93d0320ef4e7418c93179f5e8e06e99714a116dde4cf622e67b334d0386ce9ec'],
  [456287, 3796833, 100, false, 1798488000000, // Cajon
    '23fc76098d0a0bc052bc5b07d8c895dd45e42b82e21b12335ef6428bfe16f6c0'],
  [456287, 3796833, 25, true, 1798488000000, // Route
    'd15a629477db41f2fad8cabf14f7a2134b2b6d94d4a865856e1b2b680e09e358',
    '70d0b1af5c7c16717dcc77967a1a729871a381fb970de5d457e5728ee1ca2b1f'],
  [456287, 3796833, 25, false, 1798531200000, // Night
    'd18507abcdeeca330c816a588f7c6803406ed19204f056f6be2cb5e8c8e1dd08'],
  [704000, 4032000, 95, false, 1798488000000, // Northeast corner
    '0b7a85b451312fd151889df04616426e37fb9486a1932cf3f726dbf1a88e87e7',
    '972075025f350388513ca7d7c2bc24a56604a31204ab52655bd98726d5311efb'],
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
