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
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})"(?: data-share="(la)")?(?: data-codec="(land|height)")?)?>([a-zA-Z0-9+/=]*)<\/script>/g)]
  .map(([,size,digest,archive,share,codec,body],i) => {
    if (share) assert(i===9 || i===10,'Only weather may use the adjacent LA directory');
    if (!archive) return {size:+size,digest,bytes:Uint8Array.from(Buffer.from(body,'base64')).buffer};
    assert.equal(codec,i===2 ? 'land' : i===5 ? 'height' : undefined);
    assert.equal(body,'');
    const href = new URL((share?'../la/':'./')+archive+'.gz',base).href;
    requests.set(href, {archive,share});
    return {size:+size,href,digest,codec};
  });
assert([9,12].includes(files.length));
assert.equal(files[0].href,undefined);
assert.equal(requests.size, files[1].href ? files.length-1 : 0);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
globalThis.fetch = async (url,opts) => {
  assert.deepEqual(opts,{credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const layer = requests.get(url.href);
  assert(layer,'Unlisted file request');
  requests.delete(url.href);
  const {archive,share} = layer;
  const dir=path.dirname(process.argv[2]);
  // Like a browser fetch, deliver bounded chunks and verify the entire
  // transfer before signalling EOF to the decompressor.
  async function* wire() {
    const file=path.join(share ? path.join(dir,'..','la') : dir,archive+'.gz');
    const hash=crypto.createHash('sha256');
    for await (const chunk of fs.createReadStream(file)) {
      hash.update(chunk);
      yield chunk;
    }
    assert.equal(hash.digest('hex'),archive);
  }
  return new Response(wire());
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
// Comparisons later in the drive only need the measurements. Let each
// 16 MiB image go after checking its printable cells and full digest.
function matchPixels({pixels,...state},sha) {
  assert(ascii(pixels)>1000);
  const rgb=Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0;i<pixels.length;i+=4) {
    rgb[j++] = pixels[i];
    rgb[j++] = pixels[i+1];
    rgb[j++] = pixels[i+2];
  }
  const actual=crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
  assert.equal(actual,sha);
  return state;
}
async function checkAir() {
  // Snapshot the weather at the car's own clock, including a moving
  // origin and a stopped vehicle. A distance seek may use another hour.
  const scenes=[
    [1693245348364,64250000,true,3500,930,32076,2073],
    [1694109347983,64250000,true,3500,876,32076,2072],
    [1707392700000,4530000,false,14000,331,9752,30],
    [1707392700000,13379000,false,14000,313,9752,1679],
    [1707500399968,88800000,true,3500,414,14505,2068],
    [1707759599968,88800000,true,3500,455,14505,2068]
  ];
  for (const [start,position,seek,zoom,value,range,age] of [...scenes,scenes[2]]) {
    const f=await ask({kind:'render',id:22,start,zoom,seek,position,reports:'archive'},'frame');
    assert.deepEqual(f.temperature,[32,value,range,age]);
  }
  const cold={kind:'render',id:23,start:1707503670000,origin:88800000,position:0,zoom:3500};
  const air=await ask({...cold,reports:'archive'},'frame');
  assert.deepEqual(air.temperature,[32,414,14505,2070]);
  matchPixels(air,'ada45339111bcd87959e47dd6e685330a61dfb2b1238960fe585365cf6a07b82');
  for (const req of [{reports:null},{reports:'archive',grid:'pending'},
      {reports:'archive',grid:null,start:1708108470000}]) {
    const f=await ask({...cold,...req},'frame');
    assert.equal(f.temperature[0],-1);
  }
  for (const [start,rate,cover] of [[1693092720000,0,0],[1693705320000,720,100]]) {
    for (const step of [0,1,0]) {
      const f=await ask({...cold,start:start+step,origin:85415950,reports:'archive'},'frame');
      assert.deepEqual(f.weather.slice(10,12),[step ? -1 : rate,cover]);
      assert.equal(f.temperature[0],-1);
    }
  }
}

async function checkSections() {
  const start=1693704740000, wet=85415950, dry=85417950;
  let id=40;
  async function section(origin,position=0,seek=false,zoom=3500,reports,kind='frame') {
    const f=await ask({kind:'render',id:++id,start,origin,position,seek,zoom,reports},kind);
    assert.equal(f.id,id);
    if (kind==='frame') assert.deepEqual([f.start,f.origin,f.zoom],[start,origin,zoom]);
    return f;
  }
  // A failed start neither renders a road nor consumes a fresh weather
  // selection. The fallback uses the archive unless explicitly cancelled.
  const invalid=await section(427323740,0,false,7000,null,'blocked');
  assert.equal(invalid.pixels,undefined);
  const blocked=await section(42300000,0,false,7000,'archive','blocked');
  assert.equal(blocked.pixels,undefined);
  const fallback=await section(0);
  assert.deepEqual([fallback.metres,fallback.elapsed,fallback.weather[0]],[0,0,2]);
  assert.ok(fallback.total>30000000);
  await section(42300000,0,false,7000,'archive','blocked');
  const local=await section(42300000,0,false,7000,null);
  assert.deepEqual([local.metres,local.incident,local.weather[0]],[42300000,0,0]);

  // Native --drive-section at the same instant, two metres apart.
  for (const [origin,rate,total,speed,sha] of [
    [wet,720,12571011,27122,'8786381ec35c920fb0dd6b8861767ae7a44383e4b40120b9eba9a3085f6589d5'],
    [dry,0,12570937,27240,'cb56812084aded184ace48933f460c5da7d3aaadecf159419c83626635c2613b']
  ]) {
    const f=await section(origin,0,false,3500,'archive');
    assert.deepEqual([f.elapsed,f.total,f.metres,f.speed,f.incident],[0,total,origin,speed,0]);
    assert.deepEqual([f.weather[0],...f.weather.slice(10,12),...f.weather.slice(13)],[2,rate,100,20,206]);
    matchPixels(f,sha);
  }
  const ahead=await section(wet,90000000,true);
  assert.ok(ahead.elapsed>100000 && Math.abs(ahead.metres-90000000)<=17);
  assert.equal((await section(wet,ahead.elapsed,false,7000)).metres,ahead.metres);
  const back=await section(wet,0,true);
  assert.deepEqual([back.elapsed,back.metres,back.weather[10]],[0,wet,720]);
  const end=await section(wet,86400000);
  assert.deepEqual([end.elapsed,end.metres,end.speed],[end.total,427323740,0]);
  assert.equal((await section(wet,wet,true)).elapsed,0);
}

async function checkJean() {
  // Two departures meet the same detector at different times. Both
  // through cars divert, although the observed northbound flow differs.
  const early=1693701103391;
  for (const [start,t,total,metres,radar,cloud,sha] of [
    [early,1696609,41113301,39553504,0,66,'3d4b364acaab9978fcf32b2c97612616bb568688a9b540e63f337e016a93d897'],
    [1693703111867,1628133,39104825,39553498,20,206,'3af00d78c6a970eee0b6ae11606d24477f1e9122c757c22b16d237dc4059b903']
  ]) {
    const f=await frame(39553500,7000,sha,start,'archive');
    assert.deepEqual([f.origin,f.elapsed,f.total,f.metres,f.speed,f.incident],[0,t,total,metres,29804,7]);
    assert.deepEqual([...f.weather.slice(10,12),...f.weather.slice(13)],[0,100,radar,cloud]);
  }
  const arrival=await frame(42300000,7000,'712cbb67e7bf3da4dba1d64d2a5f297f4e40bb960f7aaef43a7375f868032fbe',early);
  assert.deepEqual([arrival.elapsed,arrival.incident,arrival.speed],[1913392,7,0]);
  // The pull-off holds this one car while through traffic keeps moving.
  for (const [position,code,metres,speed,rate,sha] of [
    [3636609,7,42300000,0,0,'66d0a85af30bd1c6ace83b4935f5a7a4ba4a2c5a5ce4568a8678518e08a9a587'],
    [26895609,7,42300000,0,-1,'8301ef589566a8608664cf089b814b6171543644a2ffc22d262471f21cd8540c'],
    [26899809,8,42301252,786,-1,'28769449c02ce7c607b1bac506996f6e302f91419fae41892c937222cba76759']
  ]) {
    const f=await ask({kind:'render',id:4,start:early,zoom:14000,seek:false,position},'frame');
    assert.deepEqual([f.elapsed,f.incident,f.metres,f.speed,f.weather[10]],[position,code,metres,speed,rate]);
    matchPixels(f,sha);
  }
  const off=await frame(42300000,7000,'925b38fafc8b8324f15e789c7f6efb47e7b5c5da65cee31346b1647b616c21bc',early,null);
  assert.deepEqual([off.incident,off.speed,off.total],[0,29921,15906364]);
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
    [town,8520000,3,242036258,25053,200,100,90,96,'e0857ae9d9df33b7220888a6518776d9e927a9b74c766ca84b33344f45729f8e'],
    [pass,4530000,1,111810000,0,0,0,270,395,'6b1e8e18e49adc1bd4da76474862886e490f25287042f0ecbb76d31a7b591d68'],
    [pass,13379000,1,111810000,0,0,100,239,244,'a6830f5cf2d271328aec012f88fcbd3e92ca4fb74a136fb77d0fc2248af2d210'],
    [pass,13389000,2,111874800,14400,0,100,249,254,'b019e29d88b5c61c3c8b61325d2b73f6deec478ffc7017254ba5ef3e48e352a4']
  ];
  const primm=1677054173073;
  cases.push(
    [primm,2226927,4,61010003,5100,0,100,0,66,'47be0fa1f7b6096cffe84ae331acf7970fe653a9d137704f1b156006758bdcf2'],
    [primm,2264927,4,61203431,4133,0,100,38,104,'775b796f3cb56ed7f64723955e9453ea05b1ede6172cb0306b8cf5cdabdcaf62'],
    [primm,2271927,4,61210000,0,0,100,45,111,'900f46bc91c9ed1ae5454237944cc5c9ed3e53d10eb50012d1f4085b8ea72528'],
    [primm,16681927,5,61249200,11200,0,100,55,121,'cff9f55589cbdce87f9b1911bb544267d22a3430e9ca256a3d08fbeb8a5d5e60']
  );
  for (const [start,t,code,metres,speed,rate,cover,radar,cloud,sha] of cases) {
    const f=await at(start,t,start===town?'archive':undefined);
    assert.deepEqual([f.incident,f.metres,f.speed],[code,metres,speed]);
    assert.deepEqual(f.weather.slice(4,7),[cover?2048:0,rate?94:0,0]);
    assert.deepEqual(f.weather.slice(10),[rate,cover,start===town?7300:-1,radar,cloud]);
    matchPixels(f,sha);
  }
  const again=await at(1677073200000,2340000);
  assert.deepEqual([again.incident,again.metres,again.speed],[6,61450000,0]);
  matchPixels(again,'29a722aa1bcd37e1f717d4e236b024949c8f82414a01ea8653644a98c625932f');
  assert.equal((await at(primm,2271927,null)).incident,0);
  matchPixels(await at(primm,2271927,'archive'),'900f46bc91c9ed1ae5454237944cc5c9ed3e53d10eb50012d1f4085b8ea72528');
  // Halloran uses the one-minute fallback. At Barstow the regional
  // radar still covers the car after the lane restriction ends.
  for (const [start,t,code] of [[pass,13404000,0],[pass,13349999,1],
      [pass,4560000,1],[pass,4499999,1],[town,8550000,0],[town,8489999,0]]) {
    const f=await at(start,t);
    assert.equal(f.incident,code);
    if (start===town && t===8550000) {
      assert.deepEqual(f.weather.slice(10),[160,100,7700,120,126]);
      matchPixels(f,'9c1b23c42b8b01302870514852111eb511979f16e2d7954f093f7be44676161e');
    } else assert.deepEqual(f.weather.slice(10),missing);
  }
  matchPixels(await at(town,8520000),cases[0].at(-1));
  const off=await at(town,8520000,null);
  assert.equal(off.incident,0);
  assert.deepEqual(off.weather.slice(10),missing);
  matchPixels(off,'ea6198df9665aae61fe2f9a3630dd393d2fa47a8e2153963395d8f2bad65c722');
  // Hold the Barstow camera on the divider at both edges of the minute.
  // Two lanes remain when the merge is absent, including on later trips.
  for (const [start,t,sha] of [
    [1707245580000,8519999,'e1be86ad4a7480b0d45295616dca5a5b8d98de72ac95c43c8282bf043f2d45e7'],
    [1707245640000,8520000,'dc205ec1c983c358702e1f40aad18c950d5223387406003350b2928dd7fc27ef']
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
    ['archive','0af5cd2704825ba237d8e8d8507333113459d55b76b3e1f04a6d5f3db2946f24'],
    [null,'8565325ebdd8c4a96d89e3d3b76679d2936b5dd602c453cecb6b45061d3777b4']
  ]) {
    const f=await at(1707403500000,4123955,mode);
    assert.deepEqual([f.incident,f.metres,f.speed,f.total],[0,111809990,29278,15850476]);
    assert.deepEqual(f.weather.slice(10),missing);
    matchPixels(f,sha);
  }
}
(async()=>{
  await ask({kind:'load',files},'ready');
  assert.equal(requests.size,0);
  const start=await frame(0,2400,'433d70d3ceb9d5d08b8078610fcc7d81c08634e02c24872d77bc7f93503a4e29');
  assert.equal(start.total,15883682);
  const jean='d5885fe17648211fbe8f53f4a30cfea79eb3be60118a72aae254f40bc16e10a5';
  const old=await frame(43824730,5200,jean);
  const after=await frame(43826000,7000,'bf08e90fb94d34946290a6617dcd559135b3103dfdb743a73f1d724695c0761c');
  assert.equal(old.stage,2);
  assert.equal(after.stage,2);
  assert(after.elapsed>old.elapsed);
  const held=await frame(73330000,14000,'4e153575aaa5de151e04b210ee0fdc5f73a5c358bd6f82e49b5903c27458f7af',1781640000000);
  const same=await ask({kind:'render',id:2,start:held.start,zoom:held.zoom,seek:false,position:held.elapsed+3000},'frame');
  assert.equal(same.metres,held.metres);
  assert.equal(same.speed,0);
  assert(ascii(same.pixels)>1000);
  await frame(326650000,7000,'13a5aae18c767a9ecde1377c6c8694b05e6f7e98325700f01c4cd7f824c38941');
  const end=await frame(427323740,3100,'049525fbf85df2a94467c3e691c0af063787bddd70ec7d41c358c26418111855');
  assert.deepEqual([end.elapsed,end.stage,end.speed],[start.total,7,0]);
  assert.equal((await frame(43824730,5200,jean)).elapsed,old.elapsed);
  // The 18:10 UTC partial eclipse at Baker falls 5,059,173 ms into
  // this trip. Both the distance seek and a fresh local clock must
  // use the camera on the boulevard and the elapsed UTC at the car.
  const station=142004660, peak=1712599800000, zoom=7000;
  for (const [start,sha] of [
    [peak-5059173-86400000,'dce4d7e9f5a37c2e65fb5ef2e279e68b662722d49a556f041dccf41064e31472'],
    [peak-5059173,'48e1fe554f8fa75ec64c0307262e999868d9e55349e34815c52d5179b2bde7b1']
  ]) {
    const f=await ask({kind:'render',id:4,start,zoom,seek:true,position:station,baker:true,reports:null},'frame');
    assert.deepEqual([f.town,f.elapsed,f.metres],[true,5059173,station-1]);
    matchPixels(f,sha);
  }
  const local=['9c5dbfee32617fb8fa0be34dc95e52b6ae3478eb2b685fdf7c4c549cc6ba2803',
               '057dd80db9e5a3772bf072b0231c3b2635b9a7d7857e83702eb235e4f1696864'];
  for (const i of [0,1,0]) {
    const f=await ask({kind:'render',id:5,start:peak,origin:station,zoom,seek:false,
      position:i*600,baker:true,reports:null},'frame');
    assert.deepEqual([f.town,f.origin,f.elapsed],[true,station,i*600]);
    matchPixels(f,local[i]);
  }
  if (files.length===12) {
    await checkAir();
    await checkSections();
    await checkJean();
    // The river gauge and the sky are independent. With observations
    // enabled a zero rain rate here is a real return under overcast skies.
    for (const [mode,sha] of [
      ['archive','e54bc5553943d696f781485d9356b9b0b102623824262bc0cbef3b1ee495ad3f'],
      [null,'10c143af2262c8180ce1c5f1752417bb0a9782ed31fffe1ec0395e88cc7c9c61']
    ]) {
      const crossing=await frame(291364000,14000,sha,1707228445987,mode);
      assert.equal(crossing.start+crossing.elapsed,1707238800000);
      assert.deepEqual([crossing.incident,crossing.speed,crossing.total],[0,27758,15908137]);
      assert.deepEqual(crossing.weather.slice(10),mode?[0,100,5900,0,66]:[-1,-1,-1,-1,-1]);
    }
    await frame(291364000,7000,'2474cde4a1a304d775aa9ac1a22621ececa74562ff5a1363d47773977bb06f60',1707228445987,'archive');
    await frame(291364000,14000,'536b499b3a2c67cd117f06db50d905d8feabb42456f31fc6e506faec22977b3d',1707055645987,'archive');
    const wash=[337770120,5200,'5b5bed73fc2d5f8cf9c4cdfd4f5a31b4e1a0c060d7d5017b661143da79405e65',1707150697747];
    const wet=await frame(...wash,'archive');
    assert.equal(wet.start+wet.elapsed,1707162960000);
    assert.deepEqual(wet.weather.slice(10,12),[400,100]);
    const dry=await frame(337770120,5200,'3eafaa8a3931944009ff42d9f5e615630998546a8763d1d2cddab452a795965e',1707755497747);
    assert.deepEqual(dry.weather.slice(10,12),[0,0]);
    const flood=await frame(332499700,1500,'08a68e5b99f6c9a5fdaa603c3521fee9bca42853c250f8138b0227ca74b06edf',1707109961109);
    assert.deepEqual(flood.weather.slice(10,12),[490,100]);
    const desert=await frame(135999900,2220,'81bfece0efa5c612957322fcf9b7fb7a4e9a31615fd2bff175db315f3e6f56ce',1707150697747);
    assert.equal(desert.weather[2],-1);
    assert.deepEqual(desert.weather.slice(10,12),[80,100]);
    const snowy=await frame(88400000,7000,'9d0d26d8320654fbc3d516d1c70b664071bce9182136efe05ab59e2f523cd52d',1707500414516);
    assert.equal(snowy.start+snowy.elapsed,1707503668000);
    assert.deepEqual(snowy.weather.slice(10,12),[0,100]);
    await frame(88800000,3500,'dfb56d4f23c766491c0d713669b575f04fe7f9ec72ae8b7e404e02155b58e12a',1707500399968);
    await frame(88800000,3500,'b1885e1de7ee7290ccd3d6899f97dd2b9109d1e66c6124b006fdfd8137d09790',1707759599968);
    assert.deepEqual((await frame(...wash)).weather,wet.weather);
    assert.equal((await frame(43824730,5200,jean,1798389000000,null)).weather[0],0);
    for (const [date,rate,cover,sha] of [
      [1693090466798,0,0,'e46ca495c69d0d27daf4a90d2fb41ff99bb8c555edefb7f1a1aa057f0df32ee1'],
      [1693695266798,1300,100,'e276a52f56066524917bfd76427c9ea357024deaadabc34bd93c9310f5b3f935'],
      [1694300066798,0,0,'9c4043b7efde486dae3e93205446b3e073c79ff8da2305546767ba1eddb07eb8']
    ]) {
      const nearJean=await frame(39553500,14000,sha,date,'archive');
      assert.equal(nearJean.elapsed,1653202);
      assert.deepEqual(nearJean.weather.slice(10,12),[rate,cover]);
    }
    for (const [start,ms,rain,cloud,sha] of [
      [1707155352111,1707170160000,180,100,'87a59d23ffe400b5259ee68ad610b6dc82bc9722926f4241fc64073d88a4ae8e'],
      [1707760152111,1707774960000,0,0,'69f34f4cea8998be130c58fefd9fd8c5773088c68998b06be87d643638a5d8f4']
    ]) {
      const car=await frame(407991200,7000,sha,start,'archive');
      assert.equal(car.start+car.elapsed,ms);
      assert.deepEqual(car.weather.slice(10,12),[rain,cloud]);
    }
    for (const [start,sha] of [
      [1677054566262,'ead1aaca9e0ddf9a5ec0a69393fe756ec646521bfc8cb53ad61c93a61c000b2b'],
      [1677054757152,'ce9aadc9b3f19e32d2a8517cace5563e52b3a49c3d214eb423e7abb2ebb402d2']
    ]) {
      const car=await frame(49763392,7000,sha,start,'archive');
      assert.equal(car.elapsed,1833738);
      assert.deepEqual(car.weather.slice(10,12),[0,100]);
    }
    await checkIncidents();
  }
  console.log('I-15 verified from Flamingo to City Hall, including Jean, Mountain Pass, Cajon and rewind');
})().catch(e=>{console.error(e);process.exitCode=1;});
