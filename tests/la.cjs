'use strict';
// Exercise the exact staged worker with no browser, website or local artwork.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const html = fs.readFileSync(process.argv[2],'utf8');
const base = 'https://example.invalid/la/';
const requests = new Map();
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)"(?: data-archive="([0-9a-f]{64})" data-codec="(raw|outline|surface|edges|relief|links)" data-digest="([0-9a-f]{64})")?>([^<]*)<\/script>/g)]
  .map(([,size,archive,codec,digest,body]) => {
    if (!archive) return {size:+size,bytes:Uint8Array.from(Buffer.from(body,'base64')).buffer};
    assert.equal(body,'');
    const href = base+archive+'.gz';
    requests.set(href, archive);
    return {size:+size,href,codec,digest};
  });
assert([19,24].includes(files.length));
assert.equal(files[0].href,undefined);
assert.equal(requests.size, files[1].href ? files.length-1 : 0);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
globalThis.fetch = async (url,opts) => {
  assert.deepEqual(opts,{mode:'same-origin',credentials:'omit',redirect:'error'});
  const archive = requests.get(url.href);
  assert(archive,'Unlisted file request');
  requests.delete(url.href);
  const wire = fs.readFileSync(path.join(path.dirname(process.argv[2]),archive+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),archive);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto = crypto.webcrypto;
assert(!html.includes('__LA_'));
assert.equal(html.match(/<script id="host" type="text\/plain">([\s\S]*?)<\/script>/)[1],
  ['weather/wire','la/worker'].map(name => fs.readFileSync(
    path.join(__dirname,'../web/'+name+'.js'),'utf8')).join('\n'), 'Staged renderer differs from the tested worker');
assert.equal(html.includes('id="regional-worker"'), !!requests.size);
let last;
globalThis.self = globalThis;
globalThis.postMessage = data => { last = data; };
require('../web/weather/wire.js');
require('../web/la/worker.js');

async function ask(command,kind) {
  last = null;
  await self.onmessage({data:command});
  assert.equal(last?.kind,kind,last?.message);
  return last;
}
async function frame(ms,east,north,zoom,reports,grades,change = 0) {
  const out = await ask({kind:'view',ms,reports,grades,camera:[1,east,north,zoom,0,0,0,0],art:0},'frame');
  assert.equal(out.gradeChange,change);
  assert.deepEqual([out.ms,out.east,out.north,out.zoom],[ms,east,north,zoom]);
  assert(ascii(out.bytes)>1000);
  const rgb = Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0;i<out.bytes.length;i+=4) {
    rgb[j++] = out.bytes[i];
    rgb[j++] = out.bytes[i+1];
    rgb[j++] = out.bytes[i+2];
  }
  return crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
}
(async () => {
  await ask({kind:'start',files},'ready');
  assert.equal(requests.size,0);
  // Optional, local-only LGC1. Verify the same stopped frame survives
  // zoom, an invalid replacement and removal. Never ship this input.
  if (process.argv[3]) {
    const grades = Uint8Array.from(fs.readFileSync(process.argv[3]));
    const bad = grades.slice();
    bad[73] ^= 1;
    const at = 1798478546000;
    const span = (zoom, overlay, change = 0) =>
      frame(at,2970900,-25236350,zoom,undefined,overlay,change);
    const plain = await span(689);
    const deck = await span(689,grades,1);
    assert.notEqual(deck,plain);
    const closer = await span(1000);
    assert.notEqual(closer,deck);
    assert.equal(await span(689),deck);
    assert.equal(await span(689,bad,-1),deck);
    assert.equal(await span(689,null,2),plain);
    assert.notEqual(await span(1000),closer);
    console.log('I-710 overlay, zoom, rejected replacement and removal verified');
  }
  // These views also include the interpolated seasonal ground observations.
  // A partial eclipse over City Hall. Match clear native frames, with no
  // artwork or observation files, across a held clock, zoom and rewind.
  const partial=1712599933200;
  const prior=await frame(partial-86400000,0,0,1500);
  assert.equal(prior,'c1642883440a606fe28f3ea76478d01bdb82712e6c983eaa80d0347e59be8288');
  const peak=await frame(partial,0,0,1500);
  assert.equal(peak,'58bbb82283d53b33ab2f47a710af458036dd9a01bc50ba853d0727b6ac9bc136');
  assert.equal(await frame(partial,0,0,1500),peak);
  assert.equal(await frame(partial,0,0,450),
    '8ca5b88c5dd4c2bca78d8989fcffd6ee5c25a1345818a22ab24c5ec1159610f6');
  assert.equal(await frame(partial-86400000,0,0,1500),prior);
  // Pin the public fallback at the quay and the LA pilot rendezvous.
  // A clock seek must restore the entire frame, including hull shadows.
  for (const [ms,e,n,z,first,later] of [
    [1798478546000,-1599000,-35920000,6000,
      '63e5c7c55a6ed3716d715cfdc332f0a0d3cc07c14e81793d3224804f96e6e153',
      '9a8eff0eba58c026f18f70f9b2071cd8a33c1a2054a963d2f9dc70a5375d53e2'],
    [1798569698000,-47000,-40520000,6600,
      '1fc6e249a9771543007e957ac39fcd5ed5110ef8213f407d0022625a89d69d25',
      '0b897ebf02f3ceffb5c2ab6ec408a98b62b8f72a875a03eae54f49135dd21276']
  ]) {
    assert.equal(await frame(ms,e,n,z),first);
    assert.equal(await frame(ms+20000,e,n,z),later);
    assert.equal(await frame(ms,e,n,z),first);
  }
  assert.equal(await frame(1798514508000,2290000,-32900000,4500),
    'b9f2619c1ff4993437fcf11bfd525436c0bb27352ac32618fd5de8ab54f4914a');
  // Daytime ferry, channel sailboats and measured profiles at Playa del Rey.
  for (const [args,expected] of [
    [[1798582744750,-19060000,-8734000,13000],'1c1ad6ff45d2e960b24fae7cc1816d04df643f3426e76fc2efb30a796e1e11b5'],
    [[1798581666500,3611000,-32477000,12500],'19aa27983222893d49d0915a3670af277c8f936d3ffb7194f2e27fe857f73430'],
    // Includes the measured breakwater tips at the Ballona mouth.
    [[1798582662000,-19732000,-10096000,7000],'f9439c8de07c4224f0dcf1e9871f45c26f4df83dbea755555d39afee65afc384'],
  ]) {
    assert.equal(await frame(...args),expected);
    assert.notEqual(await frame(args[0]+3000,...args.slice(1)),expected);
    assert.equal(await frame(...args),expected);
  }
  const roll=[1798514508000,-15021000,-12709000,5000];
  const atSpeed=await frame(...roll);
  assert.equal(atSpeed,'28d672782d7ec1fdcc5f159f4b8db548e5b4619df8bc33d87a7b8a1d12ef0adc');
  assert.notEqual(await frame(roll[0]+600,...roll.slice(1)),atSpeed);
  assert.equal(await frame(...roll),atSpeed);
  // Night apron, animated push from the surveyed lead-in, then rewind.
  const gate = [-14578000,-12378000,15000];
  assert.equal(await frame(1798514508000,-15300000,-12000000,1600),'5a3e4b59e3baa37b0eb285d69e0723ca1d10a34f9847e7cf6b30dc4309f3b101');
  const docked=await frame(1798645151000,...gate);
  assert.equal(docked,'262bf866d96a0b990fe6386b376348ff607562d9fffba26a1130eaab440949ee');
  assert.equal(await frame(1798645183000,...gate),'ba320a86e80e57a42fdab8726b43139815e1c7fa491da633cb7215d96fc01df0');
  assert.equal(await frame(1798645151000,...gate),docked);
  const hall = [1798408836217,0,0,3300];
  const original = await frame(...hall);
  const west = await frame(1798513200000,-17647000,-2258000,1000);
  assert.notEqual(west,await frame(1798513202000,-17647000,-2258000,1000));
  assert.equal(west,await frame(1798513200000,-17647000,-2258000,1000));
  const wide = await frame(1798408836217,-1288000,-8814000,19);
  assert.notEqual(wide,await frame(1798430436217,-1288000,-8814000,19));
  assert.equal(wide,await frame(1798408836217,-1288000,-8814000,19));
  const board = await frame(1798606482000,755000,242000,25000);
  assert.notEqual(board,await frame(1798606573000,755000,242000,25000));
  const south = await frame(1798408836217,-3937000,-3430000,4100);
  assert.notEqual(south,await frame(1798426884121,-3937000,-3430000,4100));
  assert.notEqual(original,await frame(1798408836217,-1057000,-265000,2350));
  // Check the finished ASCII on the downtown freeway, clear of the
  // interchange and the tower lights. A changing skyline alone must
  // never satisfy the moving traffic check. These are cells, not cars.
  function freewayLights() {
    const rear = new Set(), front = new Set();
    for (let y=559; y<1378; y++) for (let x=665; x<825; x++) {
      const i = 4*(2560*y+x);
      const r = last.bytes[i], g = last.bytes[i+1], b = last.bytes[i+2];
      const cell = Math.floor((y+1)/7)*512+Math.floor(x/5);
      if (r>125 && r>2*g && r>2*b) rear.add(cell);
      if (r>=155 && g>=150 && b>=135) front.add(cell);
    }
    assert(rear.size>=30 && front.size>=30,'Expected both lamp colors in the downtown freeway cells');
    return rear;
  }
  const night = await frame(1798426884121,-560700,203800,1350);
  assert.notEqual(original,night);
  const rear = freewayLights();
  assert.notEqual(night,await frame(1798426886521,-560700,203800,1350));
  const later = freewayLights();
  assert([...later].filter(cell=>!rear.has(cell)).length>=10,'Taillights stayed in the same cells');
  assert.equal(night,await frame(1798426884121,-560700,203800,1350));
  const speed = await frame(1798473600000,-532000,992000,5000);
  assert.notEqual(speed,await frame(1798473602500,-532000,992000,5000));
  const midnight = await frame(1798790400000,62000,43000,6500);
  assert.notEqual(midnight,await frame(1798790400600,62000,43000,6500));
  assert.equal(midnight,await frame(1798790400000,62000,43000,6500));
  assert.equal(original,await frame(...hall));
  if (files.length===24) {
    // 24L. Both narrow-bodies lift 42 s into their own departure.
    // Follow the ground coordinate, not the projected body. At +15 s
    // the day shadow and airborne silhouette must both remain in frame.
    // These full-frame hashes belong only to the 24-file public edition.
    const climb = [
      [-3000,-16261175,-11453427,
        'fc1315e42d36bbde29723fbb2bed753315721c10b2defe8f83380f8dd83be5ad',
        '5e5d7d02fa1e327135130c4ac39cfc7b7fe7e48ebf5d671519677500d92a53f1'],
      [0,-16485492,-11477848,
        'bdb3af9db368e550ee03ece15336f8fea993b348c1787151e08593760d42d62c',
        'edc41b908f0331552f1d591ec56a25729de714f7050198af30d54b412630cd3d'],
      [3000,-16718118,-11503174,
        '3c4c86996e13bdc81dcb6820765cdbfe1870432e23d7c9e8614712810916b605',
        '00bb2331513a0218e15c5edc7eeae55dcd22530285252c10bd58b78e29feba23'],
      [8000,-17105827,-11545383,
        '400c759bb44006d01eb21f17919755ee3d627e256dde9c39901cd6c2514ea8a5',
        '77b673aa7c5abad95d90c5e80deb5f5a7a8e39960e9ab25b0bb216ed57f23d7c'],
      [15000,-17648620,-11604477,
        'ef069e5c1cf6d1ffc277d5dee955a2d76237536768fd98ffdeff876fcce54e8c',
        '24b4e4f19da4a2b652426468719445ab8cff8a14000106f3026475495dbd8f21']
    ];
    for (const [lift,slot] of [[1798567272044,3],[1798547399086,4]]) {
      for (const row of [...climb,climb[1]]) {
        const [offset,e,n] = row;
        assert.equal(await frame(lift+offset,e,n,4300),row[slot],
          `24L lift ${lift} offset ${offset} ms`);
      }
    }
    // Match the native runway exits, including the wait on V and the
    // subsequent movement across the inner strip. Rewind on the same worker.
    for (const [start,e,n,z,shots] of [
      [1798648951824,-16752000,-11507000,1600,[
        [0,'4369ffe60b7db00742ed9588af07951eaf422da6c349a09f767afd0554ee0f2e'],
        [55000,'9873c1358e672f98326db4373e1c8d70b5e5bfa876e604cea2d5f84e4eee2feb'],
        [83000,'9770275dfad284a96d10fdfa3ca6675412bd769f70693123b47f2b9d3cbdb25b'],
        [105000,'751eac4db80a701c174d3dad14fa574a236027eb2627ab502b40bb7d9d3fdb7a'],
      ]],
      [1798649541630,-15511000,-12762000,1290,[
        [0,'bfdf26f3bc057d6f67329091b363443d73b78b495234f5fc427be874396c6d78'],
        [55000,'2ddb8595aed1dadec68927a0de9efb626a74408e5d3adadb91618fd9b0bf3bc7'],
        [83000,'307253e32623deac349731e5b1580145c5161033db9a1ec5ca9175e2f4bba644'],
        [105000,'9f12d7c36ff0123e5057be1d33b745aedd0b64c7d605ec6beebe1d35af070889'],
      ]],
    ]) {
      for (const [dt,expected] of [...shots,shots[0]]) {
        assert.equal(await frame(start+dt,e,n,z),expected,
          `LAX arrival ${start} offset ${dt} ms`);
      }
    }
    // Weather fixtures include the continuous seasonal ground field and
    // time-dependent freeway arrivals. Rewind the complete render.
    const beach=[-4163000,-38256000,7000];
    const t=1773698400000;
    const fresh=await frame(t,...beach,'archive');
    assert.equal(fresh,'88136fef1ac88e7caaf1de6a788b9629beb852182b30720d7af2811d5b68e852');
    assert.equal(await frame(1707242400000,...beach),'502b6cb9b907e81c5dfe31b5ff2cff07cd2e381f555cef6eedff7bed8e1ae360');
    // Draw a fresh backdrop 3.5 seconds into a bucket, then rewind to
    // the same sunlight after a weather change. Compare the entire frame.
    await frame(t,...beach,null);
    assert.notEqual(fresh,await frame(t+3500,...beach,'archive'));
    assert.equal(await frame(t,...beach),fresh);
    const pool=[-13271000,-14659000,7000];
    assert.equal(await frame(1707162960000,...pool),'e94a1125e7ac2911ed708bd6e24db262b39d2958edcd9805299455457522d416');
    assert.equal(await frame(1707767760000,...pool),'eb5b1cd5b2d052ca89d3e997197a52596378b720d39bacf591c7e643c65e090a');
    assert.equal(await frame(1707767764800,...pool),'15e73086303ce5d37f080b06b1f9397ccdc9f898f800a38ff7834679c1088bb5');
    assert.equal(await frame(1707767760000,...pool),'eb5b1cd5b2d052ca89d3e997197a52596378b720d39bacf591c7e643c65e090a');
    const underpass=[245000,-3268000,12500];
    assert.equal(await frame(1707113639000,...underpass),'1765ed82e632032073858f56b8f5bfe69124183cf89c265cadc8496fee1d0a01');
    assert.equal(await frame(1707113710000,...underpass),'6e9af419442d1a6417710cfac45086045e22815882f6c663a591ce35fd8fb7a3');
    assert.equal(await frame(1707115140000,...underpass),'ec8e15a819e1a6818d5ebc6e64292657b3edfc2a466c54c01e4939fa9529e9bd');
    assert.equal(await frame(1707115200000,...underpass),'0e88b61b06fcf452fad461b35236e8af967b384a8852596a0b72489925a0b2b0');
    assert.equal(await frame(1707235200000,17730000,10324000,12500),'729f4babbf78011ebbc8c6dc11cc5fa395364533edc0d457116a3cb58cc2024f');
    const bowl=[-4207000,-4353000,7000];
    const race=await frame(1707012960000,...bowl,'archive');
    assert.equal(race,'868bc652263e1724c5c528433f3035a5e145c3105a1b17a0870955b05d716ab4');
    assert.notEqual(race,await frame(1707012960400,...bowl));
    assert.equal(await frame(1707099360000,...bowl),'c080aea92fefee853638cd430b18469f800c56a070979a1f3d04d99a670db980');
    assert.equal(await frame(1707012960000,...bowl),race);
    assert.equal(await frame(1707099360000,...bowl,null),'d5701a63b58ded816c523e6bf9e473105b39f152d6194c40b8abb2360aae2741');
    const wide=[1707099657000,-15417000,-12240000,435];
    assert.equal(await frame(...wide,'archive'),'f96fac4de0396b3cafe5e9f65bb716f4fd84480853238e2fcb07784322339b78');
    const approach=[1707099661000,-16030000,-13060000,6800];
    const wheels=await frame(...approach,'archive');
    assert.equal(wheels,'7087bd813cf94859d9f1b55b6a1ce1b95933a48bd0fefb8bdae202a5ffc9f863');
    assert.deepEqual([last.lat,last.lon],[33934134,-118414610]);
    assert.deepEqual(last.weather.slice(10,12),[410,100]);
    assert.notEqual(wheels,await frame(1707099663000,...approach.slice(1)));
    assert.equal(wheels,await frame(...approach));
    const river=[1707169500000,-20481000,12257000,12000];
    const high=await frame(...river,'archive');
    assert.equal(high,'25f7e825e94b4685faa1803f43da00ee1ef549edbd657a5e1a00420ecfa82bd8');
    assert.deepEqual(last.weather.slice(10,12),[320,100]);
    assert.equal(await frame(1706996700000,...river.slice(1)),'cf7d390c98fa79edfe111bf99529a54344032050a4e68603470e7dc82c05bd00');
    assert.deepEqual(last.weather.slice(10,12),[0,100]);
    assert.equal(high,await frame(...river));
    // The frame keeps rain on the wet side as the camera crosses a cell edge.
    for (const [x,rate,sha] of [
      [25711500,0,'c024935d3cbd76ddd16dc3b83ab22f182cdfec3d6a8f5d7b24a7b6a5ca0790b4'],
      [25712500,490,'8b018a97944a14a22245cec8ee0a38703279f6b90cb99970b63e460e761ad2eb'],
      [25711500,0,'c024935d3cbd76ddd16dc3b83ab22f182cdfec3d6a8f5d7b24a7b6a5ca0790b4']
    ]) {
      assert.equal(await frame(1707170160000,x,1511360,3500),sha);
      assert.deepEqual(last.weather.slice(10,12),[rate,100]);
    }
    // Both Sunday starts were overcast and dry on the measured grid.
    // The race calendar decides whether a crowd is present.
    const gate=[-3320000,8830000,7000];
    for (const [ms,expected] of [
      [1707069616000,'d985c7f301488e5dec414f353d0e2d09870e26df0a8ff2056b89c1346169619d'],
      [1709488816000,'7ca7f3a17a02c0ca519f8fe224a803411caee2b9aaa6e44c97fd65cdc0348977'],
      [1709490715000,'5d17831ae5de126d5e545e5bbb67aacf491b23db94a842f85e314036cc0dc763'],
      [1707069616000,'d985c7f301488e5dec414f353d0e2d09870e26df0a8ff2056b89c1346169619d']
    ]) {
      assert.equal(await frame(ms,...gate),expected);
      assert.deepEqual(last.weather.slice(10,12),[0,100]);
    }
    // Same measured sky, different trail order. Rewind must restore
    // both the walkers and the earlier thermometer at the airport.
    for (const [ms,air,expected] of [
      [1773698400000,910,'6aaeb2937e8763edeff8a8cfc57a89b256826af52d15dbeb63af7954eb68c7bf'],
      [1773698400250,910,'4c05df4bed61786a97d00d8f4f66fe755237b98ccf370f11591243e1b84d9129'],
      [1774044000000,970,'411bc0b1cbe2001975894a478885dec0d526f0841d4d9d2a298d4eb5bd1209f7'],
      [1774044000250,970,'411bc0b1cbe2001975894a478885dec0d526f0841d4d9d2a298d4eb5bd1209f7'],
      [1773698400000,910,'6aaeb2937e8763edeff8a8cfc57a89b256826af52d15dbeb63af7954eb68c7bf']
    ]) {
      assert.equal(await frame(ms,-5710000,17775000,14000),expected);
      assert.deepEqual(last.weather.slice(10,12),[0,0]);
      assert.deepEqual(last.temperature,[4,air,4945,420]);
    }
    const hondo=[17858516,1758471,7000];
    assert.equal(await frame(1707170160000,...hondo),'05fc5c41b2a1507411f9ff6c5072d47b5560f7fe1c8b027e71288cc7c57e988a');
    assert.deepEqual(last.weather.slice(10,12),[180,100]);
    assert.equal(await frame(1707170164900,...hondo),'6967a5d44c0cc373c43df073f7eb2bbe5c092cd5f594c6390c71f5c1fc96f7ff');
    assert.equal(await frame(1707774960000,...hondo),'f3975aa187500353e71912b3c57b2907ea7cefa24b60f0d5a5e12a3462821ac8');
    assert.deepEqual(last.weather.slice(10,12),[0,0]);
    assert.equal(await frame(1707170160000,...hondo),'05fc5c41b2a1507411f9ff6c5072d47b5560f7fe1c8b027e71288cc7c57e988a');
    const boardwalk=[22136000,-23274000,4200];
    assert.equal(await frame(1707170160000,...boardwalk),'820fa090a6082bc93d8b20fcaa497f06292111967eef63548b878ad67f3388c9');
    assert.equal(await frame(1707774960000,...boardwalk),'009dd89b55bb91b9cfb891c466a05a3ae830e2943e43a018720d87a655b33592');
    assert.notEqual(await frame(1707774963200,...boardwalk),'009dd89b55bb91b9cfb891c466a05a3ae830e2943e43a018720d87a655b33592');
    assert.equal(await frame(1707774960000,...boardwalk),'009dd89b55bb91b9cfb891c466a05a3ae830e2943e43a018720d87a655b33592');
    assert.equal(await frame(1707170160000,0,0,4800),'62ab841993a3645ec4e8fe427271b79656d91ed20887b462e45cd495f4f08cda');
    assert.deepEqual(last.temperature,[2,570,5579,540]);
    assert.equal(await frame(1707774960000,0,0,4800),'7ee570f8abcfd4e16f917197d7b7ccf781e0f1b626c5b0b14bebe323322d37cb');
    assert.deepEqual(last.temperature,[2,670,5579,540]);
    assert.equal(await frame(1707170160000,0,0,4800,null),'22b52dd23e474f757258eafdbc702d62d2645e28aef3e617bb7bc63e0a4750d2');
    assert.equal(last.temperature[0],-1);
    assert.equal(last.weather[0],0);
    assert.equal(original,await frame(...hall));
  }
  console.log('LA daylight, night, moving traffic, repeat and printable characters verified');
  console.log('City Hall',original,'Downtown',night);
})().catch(e => { console.error(e);process.exitCode = 1; });
