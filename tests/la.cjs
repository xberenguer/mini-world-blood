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
async function frame(ms,east,north,zoom,reports) {
  const out = await ask({kind:'view',ms,reports,camera:[1,east,north,zoom,0,0,0,0],art:0},'frame');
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
  // A partial eclipse over City Hall. Match clear native frames, with no
  // artwork or observation files, across a held clock, zoom and rewind.
  const partial=1712599933200;
  const prior=await frame(partial-86400000,0,0,1500);
  assert.equal(prior,'b132bcaabb902374ea9f49b4dca214e401e7f8c5467913176bc6d1759088a065');
  const peak=await frame(partial,0,0,1500);
  assert.equal(peak,'c47216b842f82b71aea6def3ad201b9f907a2e506dc2be6789389f25e7864645');
  assert.equal(await frame(partial,0,0,1500),peak);
  assert.equal(await frame(partial,0,0,450),
    '004386ea2262c0205cd3d635b9f0d2ea9974f151ea642289280aaf932a1eb955');
  assert.equal(await frame(partial-86400000,0,0,1500),prior);
  // Pin the public fallback at the quay and the LA pilot rendezvous.
  // A clock seek must restore the entire frame, including hull shadows.
  for (const [ms,e,n,z,first,later] of [
    [1798478546000,-1599000,-35920000,6000,
      '98b458540f275c0d41682b8c2dfa27d7157d64109cfe7da836ddce6beda44182',
      '0eae1f76c66f24145b5570f02d9999a98fce58704188cfa8dc78067537580e57'],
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
    [[1798581666500,3611000,-32477000,12500],'952099a411201efc0f17335bfa25c034b3435354e546633503c629452053dbe1'],
    [[1798582662000,-19732000,-10096000,7000],'3f205d2e558dbf98d3189ba3b7e7d1271480314b7a8d9b5d167a256c69a2f080'],
  ]) {
    assert.equal(await frame(...args),expected);
    assert.notEqual(await frame(args[0]+3000,...args.slice(1)),expected);
    assert.equal(await frame(...args),expected);
  }
  const roll=[1798514508000,-15021000,-12709000,5000];
  const atSpeed=await frame(...roll);
  assert.equal(atSpeed,'a13767d4f16502acc6218fe7d29eb90946afcc56f6cd3acc29c777fb8b431af9');
  assert.notEqual(await frame(roll[0]+600,...roll.slice(1)),atSpeed);
  assert.equal(await frame(...roll),atSpeed);
  // Night apron, animated push from the surveyed lead-in, then rewind.
  const gate = [-14578000,-12378000,15000];
  assert.equal(await frame(1798514508000,-15300000,-12000000,1600),'2d9d40c086030412edfb30751a6081dd08b028800bd53ea6f29577b29ec8e584');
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
    const beach=[-4163000,-38256000,7000];
    const t=1773698400000;
    const fresh=await frame(t,...beach,'archive');
    assert.equal(fresh,'0d3c3c8d0aaae93107069a52ca5153adc156092f9ed599297af4b91817697c8b');
    assert.equal(await frame(1707242400000,...beach),'1fec2a75d486cf3c41d060ee29b360e872b1455d4c19f92772416a0cb1ead5f3');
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
    assert.equal(await frame(1707113639000,...underpass),'ae51d549b00bd9ae9e5e90828fd47b57da9bd7b48700b53e62e2c8dd2eaf1049');
    assert.equal(await frame(1707113710000,...underpass),'ffeefc963b7428ac500cf91a4b118bc3b3cf0e4f9116086560d598761775344a');
    assert.equal(await frame(1707115140000,...underpass),'5c2477614da70076e3df104f0e44599ef073c8fe47b3d3423edbebaf4b3f2a6e');
    assert.equal(await frame(1707115200000,...underpass),'0c2066151bec9f0efa9a4a0d7f8bf2737f21ad69085507ca785e4d56557135d6');
    assert.equal(await frame(1707235200000,17730000,10324000,12500),'afe9ae595aa920ca038b7981291f257bab045563f294b3859088e93701af1a4e');
    const bowl=[-4207000,-4353000,7000];
    const race=await frame(1707012960000,...bowl,'archive');
    assert.equal(race,'868bc652263e1724c5c528433f3035a5e145c3105a1b17a0870955b05d716ab4');
    assert.notEqual(race,await frame(1707012960400,...bowl));
    assert.equal(await frame(1707099360000,...bowl),'c080aea92fefee853638cd430b18469f800c56a070979a1f3d04d99a670db980');
    assert.equal(await frame(1707012960000,...bowl),race);
    assert.equal(await frame(1707099360000,...bowl,null),'d5701a63b58ded816c523e6bf9e473105b39f152d6194c40b8abb2360aae2741');
    const wide=[1707099657000,-15417000,-12240000,435];
    assert.equal(await frame(...wide,'archive'),'3189650c5556b50c2d663047377a0a5b62fdfc9c47bf9465d973a397567c3741');
    const approach=[1707099661000,-16030000,-13060000,6800];
    const wheels=await frame(...approach,'archive');
    assert.equal(wheels,'7fc8e853c85061f74b23091488384a079f3230d0fc9969b42eb87d3abdce5bdf');
    assert.deepEqual([last.lat,last.lon],[33934134,-118414610]);
    assert.deepEqual(last.weather.slice(10,12),[410,100]);
    assert.notEqual(wheels,await frame(1707099663000,...approach.slice(1)));
    assert.equal(wheels,await frame(...approach));
    const river=[1707169500000,-20481000,12257000,12000];
    const high=await frame(...river,'archive');
    assert.equal(high,'90b9d3e3914e67726893f1092a44c022af85d8bd6d7c562f044e9889113753ed');
    assert.deepEqual(last.weather.slice(10,12),[320,100]);
    assert.equal(await frame(1706996700000,...river.slice(1)),'a4520f6311e8ad1f8251161e5a1c98f09e0ef5dd295d7bb63b0c7dbebf40c8ed');
    assert.deepEqual(last.weather.slice(10,12),[0,100]);
    assert.equal(high,await frame(...river));
    // The frame keeps rain on the wet side as the camera crosses a cell edge.
    for (const [x,rate,sha] of [
      [25711500,0,'9480741f196a0616806ca677d506e2b873e322d04cdc8a6ba07e70d5bbfdd15b'],
      [25712500,490,'dd06c61745de0913ea49b01d7adbf16f1af5e8e47e052f58674fc79bf0ea752b'],
      [25711500,0,'9480741f196a0616806ca677d506e2b873e322d04cdc8a6ba07e70d5bbfdd15b']
    ]) {
      assert.equal(await frame(1707170160000,x,1511360,3500),sha);
      assert.deepEqual(last.weather.slice(10,12),[rate,100]);
    }
    // Both Sunday starts were overcast and dry on the measured grid.
    // The race calendar decides whether a crowd is present.
    const gate=[-3320000,8830000,7000];
    for (const [ms,expected] of [
      [1707069616000,'6294075e6c95fdc811d47fc5204d6066f2afb68edba2d76d735e137d69774605'],
      [1709488816000,'d7403741cb728714309a2f8e3d253b3fdeb2cc0764c18cef5d8061c8933e1271'],
      [1709490715000,'f6971991ec08a363133a2eedc66dbe527005b6f35ddf193c61784ece587c75a1'],
      [1707069616000,'6294075e6c95fdc811d47fc5204d6066f2afb68edba2d76d735e137d69774605']
    ]) {
      assert.equal(await frame(ms,...gate),expected);
      assert.deepEqual(last.weather.slice(10,12),[0,100]);
    }
    // Same measured sky, different trail order. Rewind must restore
    // both the walkers and the earlier thermometer at the airport.
    for (const [ms,air,expected] of [
      [1773698400000,910,'292bebba5da92c703c789549d503f06382984bc80b1d64ff56b05356dde0e62b'],
      [1773698400250,910,'5b0a3b6872e2700f35e527209238789e233322367db9fdad7da0a51a7b32d35f'],
      [1774044000000,970,'66e7f7147457da207db0ec39a31638a643ec2352ddd13b13c3a053464544a95e'],
      [1774044000250,970,'66e7f7147457da207db0ec39a31638a643ec2352ddd13b13c3a053464544a95e'],
      [1773698400000,910,'292bebba5da92c703c789549d503f06382984bc80b1d64ff56b05356dde0e62b']
    ]) {
      assert.equal(await frame(ms,-5710000,17775000,14000),expected);
      assert.deepEqual(last.weather.slice(10,12),[0,0]);
      assert.deepEqual(last.temperature,[4,air,4945,420]);
    }
    const hondo=[17858516,1758471,7000];
    assert.equal(await frame(1707170160000,...hondo),'b6513d9dcc00deeda0581ecfb09c0b3d0f2be1fba37a59ab88e6fa4077bea7c2');
    assert.deepEqual(last.weather.slice(10,12),[180,100]);
    assert.equal(await frame(1707170164900,...hondo),'d71b70e98755dad9d7d303699f759a5c059ec59ab83638adf56818731d4e6e2b');
    assert.equal(await frame(1707774960000,...hondo),'f3975aa187500353e71912b3c57b2907ea7cefa24b60f0d5a5e12a3462821ac8');
    assert.deepEqual(last.weather.slice(10,12),[0,0]);
    assert.equal(await frame(1707170160000,...hondo),'b6513d9dcc00deeda0581ecfb09c0b3d0f2be1fba37a59ab88e6fa4077bea7c2');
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
