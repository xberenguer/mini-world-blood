'use strict';
// Run the assembled offline worker against native --mojave-view frames.
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const printable = require('./printable.cjs');
// PAGE embeds the data, or use PICKER MJV1 [MJR1|MJR2|-] [MJN1].
const [page, plain, extra, graph] = process.argv.slice(2);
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

// Native --mojave-view digests in order of MJV1 alone, then with MJR1, then MJR2.
// A single digest means all three modes must be byte-identical.
const views = [
  [456287, 3796833, 25, false, 1798473600000, // Cajon morning
    '1e1c59600ede5dd5e8b4a31cf23106dea075f00117c054a1eb69cefa56ed28b1',
    '7ea2ea2ef0451c345a70b3619c3d19f5001abcdb028ca7b0f9e6c2bf0698125b',
    '427ab6af3d2013586e2e20f93d392c98736cfe284895a47123862fb16b29db56'],
  [456287, 3796833, 50, false, 1798473600000, // Cajon morning
    '9dd0570dcbb7036923dec515973f8814c6d4a32655b25a53d61c273273e2ab13',
    '1a3b6c241ad047563e73a16cc38dd7bd6f4e7fdb56fb5e7b03de094927be1065',
    '1ed18f2fc022c913451b824881e042aeccfbd20ac8f0c83dbf13171219e6142e'],
  [456287, 3796833, 25, false, 1798498800000, // Cajon afternoon
    'bc29d7f61b0e7cf675d9808354b8167deb47668fee4fdf2146b52c2869eea29c',
    '072dec101f78b16993d019fec870ab37a8855882a19066d04beb128f088550d3',
    'c3e16ffab31dc52f928529c1b7bcecd2934b576742f1448591f2a740540fa0ad'],
  [643000, 3931000, 25, false, 1798473600000, // Mountain Pass
    'b362b482f09ce128fd126eed0bc76e6b718b3d6fceeb93c6adec02363f1a8717',
    'a0ee2a3200e4941831beb678acea482c3553b15b7ad2f0e8a3e30826f02970f6',
    'aca7609a90a3736745e9289bb0c5a73f22fb1bd64edd8e4e031c37b5ddfd6c5d'],
  [456287, 3796833, 25, false, 1798488000000, // Cajon
    '746cca60ef19f4d1f454dd64185b2bdf1d45e431e34d9f06c530fa42b372332f',
    'fb59933b237c637b64d5566059698c07cf59a43db97ea5ce16ee079ef0f4411e',
    '566cebb2d162e9113ddaa742e41bb7bcf5a888e40b8317886be9cfbc72926bbb'],
  [456287, 3796833, 50, false, 1798488000000, // Cajon
    '30fa979595d86ee8b73669315d6c3f1642162b10db4ac8b57a0b6649333a7373',
    '4bfab73701cc7a6890a04226c3874c114d1eca57eb9201aba7e0fe457be5b73c',
    'ac3838a6e177f8cbd373bca48532bbfa809ce334ecab96be1b9d94e4bdbf3403'],
  [609743, 3918392, 25, false, 1798488000000, // Halloran
    '87c9ea46f99716de9d6ed009349ef6266378689e969d21817f748d6b07e4ad05',
    'ad7f86ead99764dcea7a5c5680f9f4cd58644b0d2396f4643d89468d3ab8d506',
    '22560ddb121b5cee4c2838d93e8679a006de2fcb2cd16782f8e523d9fd7c3331'],
  [512000, 3872000, 300, true, 1798488000000, // Overview
    '93d0320ef4e7418c93179f5e8e06e99714a116dde4cf622e67b334d0386ce9ec'],
  [456287, 3796833, 100, false, 1798488000000, // Cajon
    '23fc76098d0a0bc052bc5b07d8c895dd45e42b82e21b12335ef6428bfe16f6c0',
    '23fc76098d0a0bc052bc5b07d8c895dd45e42b82e21b12335ef6428bfe16f6c0',
    'fc1bc2ccbd774a75525590003662f59104ce40b343406730398eae78301eec56'],
  [456287, 3796833, 25, true, 1798488000000, // Route
    'd15a629477db41f2fad8cabf14f7a2134b2b6d94d4a865856e1b2b680e09e358',
    '70d0b1af5c7c16717dcc77967a1a729871a381fb970de5d457e5728ee1ca2b1f',
    '97094b993701418ebcb7397f9a5d44d18e2b093d93dcb056ea516a571c55bf16'],
  [456287, 3796833, 25, false, 1798531200000, // Night
    'd18507abcdeeca330c816a588f7c6803406ed19204f056f6be2cb5e8c8e1dd08'],
  [704000, 4032000, 95, false, 1798488000000, // Northeast corner
    '0b7a85b451312fd151889df04616426e37fb9486a1932cf3f726dbf1a88e87e7',
    '972075025f350388513ca7d7c2bc24a56604a31204ab52655bd98726d5311efb',
    '11ce6476faebf86d2637b5df659e324412ca249126e5f5ec71f710b519e946c2'],
];

// --roads without a highlighted path. The overview and night ignore relief.
const overview = {east:512000, north:3872000, scale:300, ms:1798480800000, roads:true};
const roadsOnly = [
  [512000, 3872000, 300, 1798480800000, '297c2eddb0496eac6e984b8f1701b17a8ec583493e3a77ef591c7aa59d78ac05'], // overview
  [667500, 3983000, 50, 1798531200000, '3e15aa916e5836706e38d5e4065723f9e14f1dd875e4a772cb5932e4dd24a5d7'], // night
  [617169, 4014930, 35, 1798470000000, 'a900ecb1ecdc1ac30a90190244b940d4792d7218c29ca8ae0a12074e741ae006'], // dawn
  [495512, 3835200, 25, 1798506600000, 'd0753986ef247ff5e2cb291136d1f8439e66b303ec3ff15392fc7179fed7a159'], // dusk
];

// --path ID, then --path ID 176124. Each row gives total metres,
// expected focus after the seek, overview SHA-256 and close-up SHA-256.
const paths = [
  [425836, 558919, 3882785,
    'e7d95d7839b968577926cd28bce4368b5785a502e4cbaf564d01512f20777772',
    '647d867803c121f4711326e1109c28981bc5959cbdc259888705bbe2d438a894'],
  [426833, 559619, 3882888,
    '1fd721dc85046e1c857c533c89143df0234c8b0d8512ec389f3146e595db788f',
    '02559a56ed6665bdfc66a01e71f203878e69a0e74dbaf26abe53130a30da92aa'],
  [449824, 559439, 3882898,
    '1334c98cc870094ef7b82d4c69011032abe1b854267a180c64253bcd0e453a56',
    'a0aae82a20bdf048420568e7fe1f5e28f74dc4c919032d8fa755f92b31bc6a8d'],
  [467094, 559439, 3882898,
    'fa16f31565dd8cdd519119b316255fc1aa8311318ef9fa218174bc46ac310ecd',
    'a0aae82a20bdf048420568e7fe1f5e28f74dc4c919032d8fa755f92b31bc6a8d'],
  [489855, 608876, 3918098,
    '8e0a00895aa10926414bdfe0936e0b1f02282d7e40625613fb97f54830ade4ee',
    '00b95af26c2fe2d55f5de72975ce50e7bcd6a5b67f65403801b50297e883de77'],
  [499916, 617144, 3889860,
    '484368da34a83feb23f2de1889a5de565b7b22312f1adfa6275ad69284b73b48',
    '81012f55d6a88e15cfdfac32e9173f9867430e1f050e24942429965e661364e4'],
  [603676, 628484, 3914212,
    'f5b5d635730c3549e05e5cc02497da368e680885132798237e843ce961e7f378',
    '98c166a3bf3ffe8ced84ed61492f0e68d23fa041666660446acd84d92a25e080'],
];

// --path 7 METRES, including clamping and a rewind after crossing the end.
const seeks = [
  [0, 664401, 3998222, 'fd42ce4b5b311118858f4fae2541224aa466137fa8a2b9236779ea0eb5771c21'],
  [19999, 678854, 3989559, '152e5c202fa1f000eaab1145c786c32a605dbd9df012a5f9697cb49e4cb89741'],
  [267000, 595693, 3901670, '2b7671a762006cd05cb89a04ed9f3fd8418aa886cd415164513cd2eb0068f4f1'],
  [450000, 453729, 3818483, '1cb25705a8152f3d45ba59274ab2201fdac4d23b72f8a86dd82977ae2f73bc1e'],
  [603676, 385048, 3768803, '8722d6197754026fc05f9d204568d32e97ea57cf95432d115baa02ca159d74ed'],
  [603677, 385048, 3768803, '8722d6197754026fc05f9d204568d32e97ea57cf95432d115baa02ca159d74ed'],
  [19999, 678854, 3989559, '152e5c202fa1f000eaab1145c786c32a605dbd9df012a5f9697cb49e4cb89741'],
];

async function main() {
  const pack = plain ? fs.readFileSync(plain) : binary('pack');
  const relief = plain ? (extra && extra !== '-' ? fs.readFileSync(extra) : null) : binary('relief');
  const network = plain ? (graph && fs.readFileSync(graph)) : binary('network');
  const hasNetwork = !!network?.length;
  const hasRelief = !!relief?.length;
  const wide = hasRelief && (plain ? relief.length : relief.readUInt32LE(relief.length - 4)) === 47893416;
  const loaded = await send({kind:'load', module:binary('engine'), compressed:!plain, pack,
                             relief:hasRelief ? relief : null, network:hasNetwork ? network : null});
  assert.equal(loaded.kind, 'ready', loaded.message);
  assert.equal(loaded.relief, hasRelief, 'relief availability');
  assert.equal(loaded.wide, wide, 'relief revision');
  assert.equal(loaded.network, hasNetwork, 'network availability');
  const rgb = Buffer.alloc(2560 * 1664 * 3);
  let serial = 0;
  async function check(command, digest, distance = 432981, x = command.east, y = command.north) {
    const result = await send({kind:'view', metre:-1, route:false, ...command, serial:++serial});
    assert.equal(result.kind, 'picture', result.message);
    assert.equal(result.serial, serial);
    assert.equal(result.distance, distance, 'path length at frame '+serial);
    assert.deepEqual([result.ms, result.scale, result.targetE, result.targetN],
                     [command.ms, command.scale, Math.min(x,703999), y], 'focus at frame '+serial);
    const w = 640 * command.scale, h = 416 * command.scale;
    assert.deepEqual([result.east, result.north],
                     [Math.max(320000+w, Math.min(x,704000-w)),
                      Math.max(3712000+h, Math.min(y,4032000-h))], 'camera at frame '+serial);
    const rgba = result.bytes;
    assert(printable(rgba) > 1000);
    for (let i = 0, j = 0; i < rgba.length; i += 4) {
      rgb[j++] = rgba[i];
      rgb[j++] = rgba[i+1];
      rgb[j++] = rgba[i+2];
      if (rgba[i+3] !== 255) throw Error('Transparent map');
    }
    const sum = createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    assert.equal(sum, digest, 'native frame '+serial+' '+JSON.stringify(command));
  }

  // Exercise the unextended command first, even with MJN1 present.
  async function legacy([east, north, scale, route, ms, base, fine = base, broad = base], options = {}) {
    await check({east, north, scale, route, ms, ...options}, wide ? broad : hasRelief ? fine : base);
  }
  for (const view of [...views, views[0], views[0]]) await legacy(view);
  if (wide) {
    // Collect native MJR2 frames away from the route. Cross both fades,
    // then revisit the same sun and location after the 200 m overview.
    const middle = [
      [35, '48b2aa8b8f980055bda77133baee23b8b1adc84f6364dfff3edfd8a1b0ac852b'],
      [75, '22c67abedb627c62446255087c58aa8641d18853ec2e00fa8d0ac79f416cad64'],
      [100, '47f5c513c86e92d170e4f6c499d8a2e85223a22c8cb6dc8c5f36b3b7ce979054'],
      [150, '9de33399b59eeb90c61fb062e482adeb40232ce7172f1087b6f0b029aef8b903'],
      [199, '22c273df322ecca1058d2c2b08b2de9d287909508e47b3c1aa77cb3bf250b250'],
      [200, '435594d63398bf3e162d0e8b2e35ade6006c73061c524e9a8d15014c818bdc53'],
    ];
    for (const [scale, digest] of [...middle, middle[2]]) {
      await check({east:540000, north:3910300, scale, ms:1798480800000}, digest);
    }
  }
  if (hasNetwork) {
    for (const [east, north, scale, ms, digest] of wide ? roadsOnly : roadsOnly.slice(0,2)) {
      await check({east, north, scale, ms, roads:true, choice:0}, digest);
    }
    for (const [i, [distance, x, y, map, mid]] of paths.entries()) {
      const command = {...overview, choice:i+1, route:true};
      await check(command, map, distance);
      if (wide) await check({...command, scale:35, metre:176124}, mid, distance, x, y);
    }
    if (wide) {
      for (const [metre, x, y, digest] of seeks) {
        await check({...overview, choice:7, scale:25, route:true, metre}, digest, 603676, x, y);
      }
    }

    // Same endpoints as path 1. An invalid or incomplete selection must
    // remove both the last trace and its follow position, even on a seek.
    const start = [664401,3998222,1], end = [385048,3768803,1];
    const via = [472140,3773242,7500];
    const separate = [664215,3998175,1]; // MJN1 vertex 33040, isolated from 33071
    const pick = (pins, distance, digest = roadsOnly[0][4], metre = 19999) =>
      check({...overview, choice:8, route:true, pins, metre}, digest, distance);
    await pick([], 0);
    await pick([start], 0);
    await pick([start,end], paths[0][0], paths[0][3], -1);
    await pick([start,separate], -1);
    await pick([start,start], -1);
    await pick([start,[385050,3768803,1]], -1);
    await pick([start,[385050,3768803,3]], paths[0][0], paths[0][3], -1);
    // Independent shortest segments through San Bernardino are 354675.483
    // and 94460.603 m. The named preset also visits two freeway waypoints.
    await check({...overview, choice:8, pins:[start,via,end]}, roadsOnly[0][4], 449136);
    await pick([start,[491052,3851929,1],end], paths[0][0], paths[0][3], -1);
    // Removing the via point must restore the direct path, including its focus.
    if (wide) {
      const [length, east, north, , mid] = paths[0];
      await check({...overview, choice:8, pins:[start,end], route:true, metre:176124, scale:35},
                  mid, length, east, north);
    } else {
      await pick([start,end], paths[0][0], paths[0][3], -1);
    }
    await check({...overview, choice:1, route:false}, roadsOnly[0][4], paths[0][0]);
    await legacy(views[7], {choice:0, roads:false, pins:[]});
    await legacy(views[0]);
  }
  console.log(serial, 'native and browser frames match', wide ? 'MJR2' : hasRelief ? 'MJR1' : 'base',
              hasNetwork ? 'with MJN1' : 'without MJN1');
}

main().catch(error => { console.error(error); process.exitCode = 1; });
