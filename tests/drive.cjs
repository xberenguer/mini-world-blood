'use strict';
// Exercise the exact staged worker with no browser, website or local artwork.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const html = fs.readFileSync(process.argv[2],'utf8');
const base = 'https://example.invalid/drive/';
const requests = new Map();
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([a-zA-Z0-9+/=]*)<\/script>/g)]
  .map(([,size,digest,archive,body]) => {
    if (!archive) return {size:+size,digest,bytes:Uint8Array.from(Buffer.from(body,'base64')).buffer};
    assert.equal(body,'');
    const href = base+archive+'.gz';
    requests.set(href, archive);
    return {size:+size,href,digest};
  });
assert([9,12].includes(files.length));
assert.equal(files[0].href,undefined);
assert.equal(requests.size, files[1].href ? files.length-1 : 0);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
globalThis.fetch = async (url,opts) => {
  assert.deepEqual(opts,{credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const archive = requests.get(url.href);
  assert(archive,'Unlisted file request');
  requests.delete(url.href);
  const wire = fs.readFileSync(path.join(path.dirname(process.argv[2]),archive+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),archive);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto = crypto.webcrypto;
assert(!html.includes('@@'));
assert.equal(html.match(/<script id="worker" type="text\/plain">([\s\S]*?)<\/script>/)[1],
  ['weather/wire','drive/worker'].map(name => fs.readFileSync(
    path.join(__dirname,'../web/'+name+'.js'),'utf8')).join('\n'), 'Staged renderer differs from the tested worker');
assert.equal(html.includes('id="regional-worker"'), !!requests.size);
let last;
globalThis.self = globalThis;
globalThis.postMessage = data => { last = data; };
require('../web/weather/wire.js');
require('../web/drive/worker.js');

async function ask(command,kind) {
  last = null;
  await self.onmessage({data:command});
  assert.equal(last?.kind,kind,last?.message);
  return last;
}
// Compare actual browser-worker results against matched native Mac/Linux
// frames, including the old map join, a station hold and an exact rewind.
async function frame(distance,zoom,sha,start=1798389000000,reports) {
  const out = await ask({kind:'render',id:1,start,zoom,seek:true,position:distance,reports},'frame');
  assert.deepEqual([out.start,out.zoom],[start,zoom]);
  assert(Math.abs(out.metres-distance)<=25);
  return matchPixels(out,sha);
}
function matchPixels(out,sha) {
  assert(ascii(out.pixels)>1000);
  const rgb=Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0;i<out.pixels.length;i+=4) {
    rgb[j++] = out.pixels[i];
    rgb[j++] = out.pixels[i+1];
    rgb[j++] = out.pixels[i+2];
  }
  const actual=crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
  assert.equal(actual,sha);
  return out;
}
// The held car can occupy one metre for hours. Use elapsed time so the
// weather, road notice and pixels are all tested at the same instant.
async function checkIncidents() {
  const town=1707245610000, pass=1707392700000, zoom=14000;
  const missing=[-1,-1,-1,-1,-1];
  async function at(start,position,reports) {
    const f=await ask({kind:'render',id:3,start,zoom,seek:false,position,reports},'frame');
    assert.deepEqual([f.start,f.elapsed,f.zoom],[start,position,zoom]);
    assert.equal(f.weather[0],reports===null?0:2);
    return f;
  }
  // 14x native --drive-view captures with the released weather archive.
  const cases=[
    [town,8520000,3,242036258,25053,190,100,210,395,'24853b54a65e9e277f825ffba50ebb59397ced4ff774602c978df2333fb2482c'],
    [pass,4530000,1,111810000,0,0,0,270,395,'0aeeb58db6384449fb7b9139a058bdf509842b9aaec2b6c9833f38a8e3bd11c0'],
    [pass,13379000,1,111810000,0,0,100,239,244,'20592c06f144d0f94d9f88b0133420ce29cc8a3863ac76e5e399b5545b4d4e4b'],
    [pass,13389000,2,111874800,14400,0,100,249,254,'3ed3f30e119548a5b8132a48501e0b00ad8df8db44db586f85b40ab40cb23fc3']
  ];
  for (const [start,t,code,metres,speed,rate,cover,radar,cloud,sha] of cases) {
    const f=await at(start,t,start===town?'archive':undefined);
    assert.deepEqual([f.incident,f.metres,f.speed],[code,metres,speed]);
    assert.deepEqual(f.weather.slice(4,7),[cover?2048:0,rate?90:0,0]);
    assert.deepEqual(f.weather.slice(10),[rate,cover,-1,radar,cloud]);
    matchPixels(f,sha);
  }
  // One millisecond before each sample and the first excluded instant.
  // The road can still be closed while the sky has no observations.
  for (const [start,t,code] of [[pass,13404000,0],[pass,13349999,1],
      [pass,4560000,1],[pass,4499999,1],[town,8550000,0],[town,8489999,0]]) {
    const f=await at(start,t);
    assert.equal(f.incident,code);
    assert.deepEqual(f.weather.slice(10),missing);
  }
  matchPixels(await at(town,8520000),cases[0].at(-1));
  const off=await at(town,8520000,null);
  assert.equal(off.incident,0);
  assert.deepEqual(off.weather.slice(10),missing);
  matchPixels(off,'ea6198df9665aae61fe2f9a3630dd393d2fa47a8e2153963395d8f2bad65c722');
  // Hold the Barstow camera on the divider at both edges of the minute.
  // Two lanes remain when the merge is absent, including on later trips.
  for (const [start,t,sha] of [
    [1707245580000,8519999,'7c5930bee63ddf0d0a9dd48c9eeb275f1358b48dde1b87bc35f6f4b7a35dcc4d'],
    [1707245640000,8520000,'de2129879bee217bb8f56ae4aebf5fb16e95158465abfbd6b6b419f8554cc133']
  ]) {
    const ordinary=await at(start,t,'archive');
    assert.equal(ordinary.incident,0);
    assert(Math.abs(ordinary.metres-242036258)<30);
    matchPixels(ordinary,sha);
  }
  await frame(242036258,14000,'cd77291fc3644941d67ab983f3ac47dc08c75fad2b7d57d624f5c3db457a7d80',1798389000000,null);
  // At 07:53 PST the road has reopened, the sky has no fresh sample
  // and ground tint follows archive selection even at the same position.
  for (const [mode,sha] of [
    ['archive','59e33d6df73330629c1018b6deebc3ba36c122025d3bb86537d6bcb4bb43bb28'],
    [null,'fb7fa83079f8a79f48fa17415a5bc9fbfb773a2bd738f29fa73f2c14fcd8f16a']
  ]) {
    const f=await at(1707403500000,4123955,mode);
    assert.deepEqual([f.incident,f.metres,f.speed,f.total],[0,111809990,29278,15844581]);
    assert.deepEqual(f.weather.slice(10),missing);
    matchPixels(f,sha);
  }
}
(async()=>{
  await ask({kind:'load',files},'ready');
  assert.equal(requests.size,0);
  const start=await frame(0,2400,'073efb760ee63ea6ee5d621d9034d70b307fa05b818ef9dd11adb5c66c13e4e3');
  assert.equal(start.total,15877788);
  const jean='d1b1a12b8be264865ea22ad6df6b9639594a9a043ab78e87b51a1d03a11308be';
  const old=await frame(43824730,5200,jean);
  const after=await frame(43826000,7000,'acbea769353b077a4b0ba65627958a023f7a8680e9d262daabebe6de45c9e92d');
  assert.equal(old.stage,2);
  assert.equal(after.stage,2);
  assert(after.elapsed>old.elapsed);
  const held=await frame(73330000,14000,'4e153575aaa5de151e04b210ee0fdc5f73a5c358bd6f82e49b5903c27458f7af',1781640000000);
  const same=await ask({kind:'render',id:2,start:held.start,zoom:held.zoom,seek:false,position:held.elapsed+3000},'frame');
  assert.equal(same.metres,held.metres);
  assert.equal(same.speed,0);
  assert(ascii(same.pixels)>1000);
  await frame(326650000,7000,'2bceb949903fe1825722508a0efb3a0be07dfa81a2deeee791e84bc5d3a60fff');
  const end=await frame(427323740,3100,'017d1c11cf9afef44830af098bac4d0cded3f78589f3262406daba754bdb9137');
  assert.deepEqual([end.elapsed,end.stage,end.speed],[start.total,7,0]);
  assert.equal((await frame(43824730,5200,jean)).elapsed,old.elapsed);
  if (files.length===12) {
    // Lower Narrows discharge follows the car clock even without a weather
    // file. The bridge remains open and the local sky has no fresh sample.
    const river=[291364000,14000,'10c143af2262c8180ce1c5f1752417bb0a9782ed31fffe1ec0395e88cc7c9c61',1707228445987];
    for (const mode of ['archive',null]) {
      const crossing=await frame(...river,mode);
      assert.equal(crossing.start+crossing.elapsed,1707238800000);
      assert.deepEqual([crossing.incident,crossing.speed,crossing.total],[0,27758,15902242]);
      assert.deepEqual(crossing.weather.slice(10),[-1,-1,-1,-1,-1]);
    }
    await frame(291364000,7000,'8fbbc062046ea546ed654dbfda33ef1427197ad4c96aedcf338b19a70dc86eb3',1707228445987,'archive');
    await frame(291364000,14000,'6f11df85501c81472c8be523dd546b3706cb2091afc7865377154b0a34885571',1707055645987,'archive');
    const wash=[337770120,5200,'55f469717b5922cc01be7e96885386264a508eecc159638adc33874c3ee4ef0b',1707150697747];
    const wet=await frame(...wash,'archive');
    assert.equal(wet.start+wet.elapsed,1707162960000);
    assert.deepEqual(wet.weather.slice(10,12),[400,100]);
    const dry=await frame(337770120,5200,'e082932013848348efcfc56d96fba1d6ad66946c7256610875bb38bc5be08627',1707755497747);
    assert.deepEqual(dry.weather.slice(10,12),[0,0]);
    const flood=await frame(332499700,1500,'e3a76220cb101db32abf12519ccae2fa1621746327389ad683490850ac4641e3',1707109961109);
    assert.deepEqual(flood.weather.slice(10,12),[490,100]);
    const desert=await frame(135999900,2220,'c0c27c7b6bdc7af3e88dec3d2f20fe5c7c554605df55cb678e9030e84a2ffb97',1707150697747);
    assert.equal(desert.weather[2],-1);
    assert.deepEqual(desert.weather.slice(10,12),[80,100]);
    const snowy=await frame(88400000,7000,'35ea026e4ac497de4da4146e237819557eb444528c7d95cd1c435335ba288df5',1707500414516);
    assert.equal(snowy.start+snowy.elapsed,1707503668000);
    assert.deepEqual(snowy.weather.slice(10,12),[0,100]);
    await frame(88800000,3500,'9feaf745d006b7aecb3fc45377c481aac9af81076cced5a906164ffa1dc75619',1707500399968);
    await frame(88800000,3500,'cdcd0acb90a2e3b36433fbfb5f6f35c4e5faae90c8e45d97aebcb5ccfe620002',1707759599968);
    assert.deepEqual((await frame(...wash)).weather,wet.weather);
    assert.equal((await frame(43824730,5200,jean,1798389000000,null)).weather[0],0);
    await checkIncidents();
  }
  console.log('I-15 verified from Flamingo to City Hall, including Jean, Mountain Pass, Cajon and rewind');
})().catch(e=>{console.error(e);process.exitCode=1;});
