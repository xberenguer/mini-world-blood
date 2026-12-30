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
  matchPixels(air,'585c1da0c04b766c0aade8de8a40acaf2b581c1cc38a07bc1a2dfa27ed4d0288');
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
    [wet,720,12571011,27122,'7a1b12decbaed6eaad38dd0ee8ca3790c85006b98606b3633d02b2786b5a5a92'],
    [dry,0,12570937,27240,'bec871d867fe3a77954d1fc1a13c65b73518c55572c7b35c934578c0c9b64e47']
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
    [early,1696609,41113301,39553504,0,66,'4876dcf880399978bcfb8869874b19636571142c33fab4e01b5277c4beefd848'],
    [1693703111867,1628133,39104825,39553498,20,206,'6889bc42c1fcffb1be7f3ef0819f0a642857e39caf5f29af3901bdeb48248377']
  ]) {
    const f=await frame(39553500,7000,sha,start,'archive');
    assert.deepEqual([f.origin,f.elapsed,f.total,f.metres,f.speed,f.incident],[0,t,total,metres,29804,7]);
    assert.deepEqual([...f.weather.slice(10,12),...f.weather.slice(13)],[0,100,radar,cloud]);
  }
  const arrival=await frame(42300000,7000,'c15d489d6197229dc0811121d628d9e07ca2e47187f85dd7757cfb37ea835eb4',early);
  assert.deepEqual([arrival.elapsed,arrival.incident,arrival.speed],[1913392,7,0]);
  // The pull-off holds this one car while through traffic keeps moving.
  for (const [position,code,metres,speed,rate,sha] of [
    [3636609,7,42300000,0,0,'659276c5ec7f363f249a8a44cd051fd62bfcfdd8a2ecbb91b3960290087f80fd'],
    [26895609,7,42300000,0,-1,'c32c8c070f35060f2f6e3fef3438209cf9f5d62f9ee8ad3534e276f36041197b'],
    [26899809,8,42301252,786,-1,'417c9aa31ba2172ff396a22ddf6aa34bf360e5316534f41f9bfab51d36166b13']
  ]) {
    const f=await ask({kind:'render',id:4,start:early,zoom:14000,seek:false,position},'frame');
    assert.deepEqual([f.elapsed,f.incident,f.metres,f.speed,f.weather[10]],[position,code,metres,speed,rate]);
    matchPixels(f,sha);
  }
  const off=await frame(42300000,7000,'638e728ce7e218e434fad9ed984eefb3263df0b9fc0ca5d9ed3fc4f50a94549c',early,null);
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
    [town,8520000,3,242036258,25053,200,100,90,96,'970bef6625b8d6ff87d532ef6de098a00fc7f4b170eb64c811a82343904730f5'],
    [pass,4530000,1,111810000,0,0,0,270,395,'0aeeb58db6384449fb7b9139a058bdf509842b9aaec2b6c9833f38a8e3bd11c0'],
    [pass,13379000,1,111810000,0,0,100,239,244,'418c8d970bd0290944c6d299e5e10eb941d384f90b41df888d46c5dec923a72b'],
    [pass,13389000,2,111874800,14400,0,100,249,254,'91f8a2c9c6c71d7a1d5f06f49c43764b42025bf2677c532fcf5f70ea3d17a1f5']
  ];
  const primm=1677054173073;
  cases.push(
    [primm,2226927,4,61010003,5100,0,100,0,66,'6e676e7df077593a71b6b84a5fff0e6b27ff2da82483428a0ccd531f8807341a'],
    [primm,2264927,4,61203431,4133,0,100,38,104,'fe862e21db1dcb9ed4b589dedf78b06c81741af7fd889c95c5600456433b0fd8'],
    [primm,2271927,4,61210000,0,0,100,45,111,'925cb7bdb81f8866882d1cece977d09bb53cf5a01999e86ddd1a67ccb77c926d'],
    [primm,16681927,5,61249200,11200,0,100,55,121,'52bbc1cad957ee10493d2b076d6e6e06464410aaf2f7938818b6bd039e41415e']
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
  matchPixels(again,'3b8c534392b13d9f0ceefb272a7a587794e43f234c7221c4371f00e869e09f20');
  assert.equal((await at(primm,2271927,null)).incident,0);
  matchPixels(await at(primm,2271927,'archive'),'925cb7bdb81f8866882d1cece977d09bb53cf5a01999e86ddd1a67ccb77c926d');
  // Halloran uses the one-minute fallback. At Barstow the regional
  // radar still covers the car after the lane restriction ends.
  for (const [start,t,code] of [[pass,13404000,0],[pass,13349999,1],
      [pass,4560000,1],[pass,4499999,1],[town,8550000,0],[town,8489999,0]]) {
    const f=await at(start,t);
    assert.equal(f.incident,code);
    if (start===town && t===8550000) {
      assert.deepEqual(f.weather.slice(10),[160,100,7700,120,126]);
      matchPixels(f,'b36550ddb97261753bf057d3015f01af28d91a4c4d5d7adf9028c370d25ace06');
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
    [1707245580000,8519999,'9c5412722fe9f88344b9b08e5723609f15dfec108c861d5c5c586795135448a6'],
    [1707245640000,8520000,'26b3684d6e2b0e262a76dd0d6ab7e265a189bedc074ebc56121ef842b40912c8']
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
    ['archive','8cee0dcdb4cfa4e5329c2db81618af7ce228bcf7efb66925f673b413a2276909'],
    [null,'de3a16e7bcf443c8b588d9734188ce0a83c42628e47ea4ba18160314d0e1397a']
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
  const start=await frame(0,2400,'9f5cf670d8b4b0cb0fd3c36fd56ffae140e0837443971d2ed03487d49a3fa16e');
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
      ['archive','95d5faf72eb289520241026673252d56eae686fcda78a5e54c509038ee88335b'],
      [null,'10c143af2262c8180ce1c5f1752417bb0a9782ed31fffe1ec0395e88cc7c9c61']
    ]) {
      const crossing=await frame(291364000,14000,sha,1707228445987,mode);
      assert.equal(crossing.start+crossing.elapsed,1707238800000);
      assert.deepEqual([crossing.incident,crossing.speed,crossing.total],[0,27758,15908137]);
      assert.deepEqual(crossing.weather.slice(10),mode?[0,100,5900,0,66]:[-1,-1,-1,-1,-1]);
    }
    await frame(291364000,7000,'94b7b11e687414d94e92b95934115825e85d3b20189c5c40485dab78ebaa29b8',1707228445987,'archive');
    await frame(291364000,14000,'40d98d7b018b681ab726d2c96bad00b1a38a186d8946fac9bb2e028dfc3635ff',1707055645987,'archive');
    const wash=[337770120,5200,'f7b5e95c886a792e0d61bc7a2ac384f8c4a58964a2b6b3cf71eb06c73437d9b2',1707150697747];
    const wet=await frame(...wash,'archive');
    assert.equal(wet.start+wet.elapsed,1707162960000);
    assert.deepEqual(wet.weather.slice(10,12),[400,100]);
    const dry=await frame(337770120,5200,'3eafaa8a3931944009ff42d9f5e615630998546a8763d1d2cddab452a795965e',1707755497747);
    assert.deepEqual(dry.weather.slice(10,12),[0,0]);
    const flood=await frame(332499700,1500,'410c98a0fd20b69acc194d690e53ee603bf1e8824218e6fd521d2c21660ef3c7',1707109961109);
    assert.deepEqual(flood.weather.slice(10,12),[490,100]);
    const desert=await frame(135999900,2220,'a56ccb662504970e06650d616b74e5e380c76aab880c3a386455b3e6f529ac7f',1707150697747);
    assert.equal(desert.weather[2],-1);
    assert.deepEqual(desert.weather.slice(10,12),[80,100]);
    const snowy=await frame(88400000,7000,'65d4e58297bc76770772aa61c1c409b17c7bff940fdc361583209d8e7c20d2bd',1707500414516);
    assert.equal(snowy.start+snowy.elapsed,1707503668000);
    assert.deepEqual(snowy.weather.slice(10,12),[0,100]);
    await frame(88800000,3500,'ec558b5c7da906dbbfe63ee17433b5c35b4a043067a32236f25284f6ee74bb5d',1707500399968);
    await frame(88800000,3500,'c5f80f2e6d7408b3cc501a8509b4bbea6548ddca91c0043ceba2f477bfa19992',1707759599968);
    assert.deepEqual((await frame(...wash)).weather,wet.weather);
    assert.equal((await frame(43824730,5200,jean,1798389000000,null)).weather[0],0);
    for (const [date,rate,cover,sha] of [
      [1693090466798,0,0,'e46ca495c69d0d27daf4a90d2fb41ff99bb8c555edefb7f1a1aa057f0df32ee1'],
      [1693695266798,1300,100,'7c5c4c1ec020e2f3fb6fa4806908b4532aa51ff9aaa55a8d426ba228444abc2b'],
      [1694300066798,0,0,'9c4043b7efde486dae3e93205446b3e073c79ff8da2305546767ba1eddb07eb8']
    ]) {
      const nearJean=await frame(39553500,14000,sha,date,'archive');
      assert.equal(nearJean.elapsed,1653202);
      assert.deepEqual(nearJean.weather.slice(10,12),[rate,cover]);
    }
    for (const [start,ms,rain,cloud,sha] of [
      [1707155352111,1707170160000,180,100,'f1a39e1347be8483242a84efd2ddcd48945822c9ffbc4c11f902d02d05250522'],
      [1707760152111,1707774960000,0,0,'69f34f4cea8998be130c58fefd9fd8c5773088c68998b06be87d643638a5d8f4']
    ]) {
      const car=await frame(407991200,7000,sha,start,'archive');
      assert.equal(car.start+car.elapsed,ms);
      assert.deepEqual(car.weather.slice(10,12),[rain,cloud]);
    }
    for (const [start,sha] of [
      [1677054566262,'5f0632226c5ee85628d7a448d7d3794e65b0d5f848473834705e1103a20912a4'],
      [1677054757152,'7e99779aa7cfcbce91e7f58e3eebd297f52de0b980f671e78253f51b40388292']
    ]) {
      const car=await frame(49763392,7000,sha,start,'archive');
      assert.equal(car.elapsed,1833738);
      assert.deepEqual(car.weather.slice(10,12),[0,100]);
    }
    await checkIncidents();
  }
  console.log('I-15 verified from Flamingo to City Hall, including Jean, Mountain Pass, Cajon and rewind');
})().catch(e=>{console.error(e);process.exitCode=1;});
