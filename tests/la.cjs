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
  const night = await frame(1798426884121,-560700,203800,1350);
  assert.notEqual(original,night);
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
    assert.equal(fresh,'20cc6b0a899bec5164107d36cf4ec96d5b43c27ba2e83931a4ce6050785f5f31');
    assert.equal(await frame(1707242400000,...beach),'57f9f03208141b5e4a2c40913a039bac63e6ad1d2bc2a30e9fca7cb4f0d965d1');
    // Draw a fresh backdrop 3.5 seconds into a bucket, then rewind to
    // the same sunlight after a weather change. Compare the entire frame.
    await frame(t,...beach,null);
    assert.notEqual(fresh,await frame(t+3500,...beach,'archive'));
    assert.equal(await frame(t,...beach),fresh);
    const pool=[-13271000,-14659000,7000];
    assert.equal(await frame(1707162960000,...pool),'d716207d796e4a96c5ad5df110c9261e0436e7b878e83b0a5fde1728fd167621');
    assert.equal(await frame(1707767760000,...pool),'7fc72e5337f51f42d1803e8bb81ccbd3859b78656c5a5f8adb1273d9eaf19c88');
    assert.equal(await frame(1707767764800,...pool),'4cf3ada1020f7f539c860494f67835681455ca9d22e71a4528cf67c66aa44dcf');
    assert.equal(await frame(1707767760000,...pool),'7fc72e5337f51f42d1803e8bb81ccbd3859b78656c5a5f8adb1273d9eaf19c88');
    const underpass=[245000,-3268000,12500];
    assert.equal(await frame(1707113639000,...underpass),'b641cb5e298def0779264f33d75a73a8dbacedb66ea08ed0aa50816b454e1c26');
    assert.equal(await frame(1707113710000,...underpass),'a90fa2635a11a3e822191ee71e4e5803a8b9f75c39e9bde4a171094c93b5c527');
    assert.equal(await frame(1707115140000,...underpass),'ee9cf3d2ae03c65792896f23bd0fcf38ca2acd5c08555755acfac2b45d9c0a84');
    assert.equal(await frame(1707115200000,...underpass),'7390833a09327984c232170b4695bc42e90f1950c1bbc1a31b34ddcc85ce5c59');
    assert.equal(await frame(1707235200000,17730000,10324000,12500),'18fc7447957a467ef1b0a12c7fa5f5a79e11894fdca1cbfbd22d6d7d8af04b99');
    const bowl=[-4207000,-4353000,7000];
    const race=await frame(1707012960000,...bowl,'archive');
    assert.equal(race,'ea47ec8a2f416a2e7157ccb541edc9a4373b85b7612ab6a0a392a2bba9188d39');
    assert.notEqual(race,await frame(1707012960400,...bowl));
    assert.equal(await frame(1707099360000,...bowl),'d387cb527fa5a3601aca46fcb9b8128b21aefd89a5fd22ae1950133301386b42');
    assert.equal(await frame(1707012960000,...bowl),race);
    assert.equal(await frame(1707099360000,...bowl,null),'a61c8f4836c05f2ded9cef79fe8d4c24c729ae6581b6ec45e913ef70f54bc30e');
    const approach=[1707099661000,-16030000,-13060000,6800];
    const wheels=await frame(...approach,'archive');
    assert.equal(wheels,'dc176f2ca547b9e80addc87b744cb38efc2019ae8f487f2ebb56243074f60a7b');
    assert.deepEqual([last.lat,last.lon],[33934134,-118414610]);
    assert.deepEqual(last.weather.slice(10,12),[410,100]);
    assert.notEqual(wheels,await frame(1707099663000,...approach.slice(1)));
    assert.equal(wheels,await frame(...approach));
    const river=[1707169500000,-20481000,12257000,12000];
    const high=await frame(...river,'archive');
    assert.equal(high,'661f5b410746a6838092c3cf0457d6275b75748c3099b61a3b494dc95263a253');
    assert.deepEqual(last.weather.slice(10,12),[320,100]);
    assert.equal(await frame(1706996700000,...river.slice(1)),'dd8ca883b9370a5e86c3fdfcf3006e7584c832a931da907075f3ccf34084ef81');
    assert.deepEqual(last.weather.slice(10,12),[0,100]);
    assert.equal(high,await frame(...river));
    // The frame keeps rain on the wet side as the camera crosses a cell edge.
    for (const [x,rate,sha] of [
      [25711500,0,'a71057acd23667cb0f64f100854d97dc68106bef49d3930180e3c2298e43037c'],
      [25712500,490,'3e59226d7e620b71a1911fe25a4966ed105cf2c905f14925d77f989458ed3082'],
      [25711500,0,'a71057acd23667cb0f64f100854d97dc68106bef49d3930180e3c2298e43037c']
    ]) {
      assert.equal(await frame(1707170160000,x,1511360,3500),sha);
      assert.deepEqual(last.weather.slice(10,12),[rate,100]);
    }
    // Both Sunday starts were overcast and dry on the measured grid.
    // The race calendar decides whether a crowd is present.
    const gate=[-3320000,8830000,7000];
    for (const [ms,expected] of [
      [1707069616000,'47cb30b23688ee59f6288e9fb8ad691d84e3b363401dc753dd21ada0f37a16db'],
      [1709488816000,'a537b2e1b15aa62e55d0dcb428534b54713e0689b958ae8cded7ddc37274576d'],
      [1709490715000,'a3d4ba52ecaf55f1b784c6c82968b1e892f1395f030cc6139e470b23c40a17cc'],
      [1707069616000,'47cb30b23688ee59f6288e9fb8ad691d84e3b363401dc753dd21ada0f37a16db']
    ]) {
      assert.equal(await frame(ms,...gate),expected);
      assert.deepEqual(last.weather.slice(10,12),[0,100]);
    }
    // Same measured sky, different trail order. Rewind must restore
    // both the walkers and the earlier thermometer at the airport.
    for (const [ms,air,expected] of [
      [1773698400000,910,'869113b3e5fe30dd40b63de60a19deb7281cd694897027f3cdab92ee54cb0db9'],
      [1773698400250,910,'6f4acb5ddd463408f1bd37827b795f1f4562a48220bf33b79ba6bffe40ee6c49'],
      [1774044000000,970,'49735a968d99bca6e3da24417a0372b81f4547f54d85ca2f57693949f158a920'],
      [1774044000250,970,'49735a968d99bca6e3da24417a0372b81f4547f54d85ca2f57693949f158a920'],
      [1773698400000,910,'869113b3e5fe30dd40b63de60a19deb7281cd694897027f3cdab92ee54cb0db9']
    ]) {
      assert.equal(await frame(ms,-5710000,17775000,14000),expected);
      assert.deepEqual(last.weather.slice(10,12),[0,0]);
      assert.deepEqual(last.temperature,[4,air,4945,420]);
    }
    const hondo=[17858516,1758471,7000];
    assert.equal(await frame(1707170160000,...hondo),'568e8e1ab7803a72551e9b2d398a064a3255d12ce17adbac491470e9cecd6492');
    assert.deepEqual(last.weather.slice(10,12),[180,100]);
    assert.equal(await frame(1707170164900,...hondo),'c1cbd0cd0c7010be127f607be9b163fc799bdfe6c754a46eb07dd38cf2533644');
    assert.equal(await frame(1707774960000,...hondo),'046c8f3d8a8949e91509dec0fa498ca3e922aac07adfb8a2292037e683657039');
    assert.deepEqual(last.weather.slice(10,12),[0,0]);
    assert.equal(await frame(1707170160000,...hondo),'568e8e1ab7803a72551e9b2d398a064a3255d12ce17adbac491470e9cecd6492');
    const boardwalk=[22136000,-23274000,4200];
    assert.equal(await frame(1707170160000,...boardwalk),'eac66170408f2a507f2b05dc04aab3a7472e11d071b8c47dc7bfa51543334b30');
    assert.equal(await frame(1707774960000,...boardwalk),'c379bead019849284eac4336c72b7351c1f41be7dfce06473b2b69c5a992e97b');
    assert.notEqual(await frame(1707774963200,...boardwalk),'c379bead019849284eac4336c72b7351c1f41be7dfce06473b2b69c5a992e97b');
    assert.equal(await frame(1707774960000,...boardwalk),'c379bead019849284eac4336c72b7351c1f41be7dfce06473b2b69c5a992e97b');
    assert.equal(await frame(1707170160000,0,0,4800),'5aef53eafa9e293aba46b74e96de88ba7e3b2036b9fe3f2418c475e0730a12af');
    assert.deepEqual(last.temperature,[2,570,5579,540]);
    assert.equal(await frame(1707774960000,0,0,4800),'95fc3646a932b2697faa63239ba96f61abc4d1a079d652ebf1836c6657b31419');
    assert.deepEqual(last.temperature,[2,670,5579,540]);
    assert.equal(await frame(1707170160000,0,0,4800,null),'749a2c5d5546caa0ad8d960fc90e817cb5f63fca72bc5106cd9e2ffb0eb73168');
    assert.equal(last.temperature[0],-1);
    assert.equal(last.weather[0],0);
    assert.equal(original,await frame(...hall));
  }
  console.log('LA daylight, night, moving traffic, repeat and printable characters verified');
  console.log('City Hall',original,'Downtown',night);
})().catch(e => { console.error(e);process.exitCode = 1; });
