'use strict';
// node tests/earth.cjs /path/to/Earth.html (or the staged Earth index.html)
// The exact release worker runs in memory. No web server or external access.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const file = process.argv[2], html = fs.readFileSync(file,'utf8');
const requests = new Map();
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([^<]*)<\/script>/g)]
  .map(([,size,digest,archive,body]) => {
    if (!archive) return {size:+size,digest,bytes:Buffer.from(body,'base64')};
    assert.equal(body,'');
    const href = 'https://example.invalid/earth/'+archive+'.gz';
    requests.set(href,archive);
    return {size:+size,href,digest};
  });
const archiveURLs=new Map(), loaded=[];
const history=[...html.matchAll(/<script type="application\/octet-stream" data-hour="(\d+)" data-records="(\[[\d,\[\]]+\])" data-bytes="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([^<]*)<\/script>/g)]
  .map(([,hour,clocks,size,digest,archive,body])=>{
    const item={hour:+hour,records:JSON.parse(clocks),size:+size,digest};
    if (!archive) return {...item,bytes:Buffer.from(body,'base64')};
    assert.equal(body,'');
    const href='https://example.invalid/earth/'+archive+'.gz';
    archiveURLs.set(href,archive);
    return {...item,href};
  });
const extended=history.length>0;
assert.equal(extended,html.includes('data-hour="'));
if (extended) {
  assert.equal(history.length,57);
  assert.equal(archiveURLs.size,files[1].href ? 57 : 0);
}
const clouds = extended || files.length >= 5;
const mojave = files.at(-1).size === 3264068;
assert.equal(files.length,2+3*Number(clouds && !extended)+Number(mojave));
if (mojave) assert.equal(files.at(-1).digest,
  'a1d99fe7f18e5186e8d6620d992f1c68cedd174c341aeb2d806fe6ff50761035');
assert.equal(files[0].href,undefined);
assert.equal(requests.size,files[1].href ? files.length-1 : 0);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
assert(!html.includes('__EARTH_'));
const script = html.match(/data-worker="([a-f0-9]*)"/)[1];
if (requests.size) {
  assert.match(script,/^[0-9a-f]{64}$/);
  const src = fs.readFileSync(path.join(path.dirname(file),script+'.js'));
  assert.equal(crypto.createHash('sha256').update(src).digest('hex'),script);
  assert.equal(src.toString(),['weather/region-grid.js','weather/goes.js','weather/archive.js',
    'earth/west.js','earth/gfs.js'].map(f=>fs.readFileSync(path.join(__dirname,'../web',f),'utf8')).join('\n'));
} else {
  assert.equal(script,'');
  assert(!html.includes('amazonaws.com'));
}
assert.equal(html.match(/<script id="host" type="text\/plain">([\s\S]*?)<\/script>/)[1],
  fs.readFileSync(path.join(__dirname,'../web/earth/worker.js'),'utf8'));
globalThis.fetch = async (url,opts) => {
  const {signal,...rest}=opts;
  assert.deepEqual(rest,{mode:'same-origin',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const timed=archiveURLs.has(url.href);
  if (timed) {
    assert(signal instanceof AbortSignal);
    loaded.push(url.href);
  } else assert.equal(signal,undefined);
  const archive = timed ? archiveURLs.get(url.href) : requests.get(url.href);
  assert(archive,'Unlisted or repeated request');
  requests.delete(url.href);
  const wire = fs.readFileSync(path.join(path.dirname(file),archive+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),archive);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto = crypto.webcrypto;
let last;
globalThis.self = globalThis;
globalThis.postMessage = out => {last = out;};
require('../web/earth/worker.js');

async function ask(data,kind) {
  last = null;
  await self.onmessage({data});
  assert.equal(last?.kind,kind,last?.message);
  return last;
}
// Native captures from 560 km over the Mojave, including the regional survey.
const skyViews = new Map([
  [1677044760000,'cbb1b084d3fd4d75ef7df95e7559e76af92ae7c91f364e23b179120162f09bb8'],
  [1693092120000,'b30316c83a7172095416556952c6b87f7ea3b81e178dfa403616acc98c72aa4a'],
  [1693696920000,'83914ddbbbad880dc9b5249de34ae24b0e03fc7c421e72399c6f483bd9767d31'],
  [1694301720000,'bb7700bd29bc8b7c0082ff3b840aaa05840a3b4c21e82c4b6ddce0f6ceca3f4a'],
  [1707159329000,'ba85bf58a70339bbdb1f36159e0d2a08b23e2f4f6aa2ac4e53923150a7daab32'],
  [1707170160000,'7dbd0a0354183258bd6316d9c541c3766ab81268b7cdb0139aaa596b5331b0e2'],
  [1707242400000,'dd83657c3973c48ffe30cb2445e78e1377ab370fedea73a06ad4600515d72828'],
  [1707774960000,'43185f33c7ea094bd5517e7e29813e5b923752f5fd86cfa3351aa8facdebe34e']
]);
const storm = 1707170160000, clear = 1707774960000;
const times=extended ? history.flatMap(h=>h.records.map(r=>r[0]*1000)) : [...skyViews.keys()];
const orbit = [1,35000000,-117000000,11700000,0,0];
const noCloud = '85a40f7ae2cc343ec7bbe8944d1a47718c56ad5c2ed3688be8cb6c4d684851ec';
const overcast = '3e3b3a28cd363c817a83f56e689c6542e68aab5d040fe27424d56f20ed34c7f1';

async function frame(commands,ms=storm,weather=true,draft=false) {
  const out = await ask({kind:'view',ms,commands,weather,draft},'frame');
  assert.equal(out.ms,ms);
  assert.equal(out.draft,draft);
  const recorded=times.some(t=>ms>=t &&
    Math.floor(ms/3600000)===Math.floor(t/3600000));
  assert.equal(out.weather,Number(clouds && weather && recorded && out.alt>12500));
  assert(ascii(out.bytes)>1000);
  const rgb = Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0; i<out.bytes.length; i+=4) {
    rgb[j++] = out.bytes[i];
    rgb[j++] = out.bytes[i+1];
    rgb[j++] = out.bytes[i+2];
  }
  out.sha = crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
  delete out.bytes;
  console.log(ms,out.lat,out.lon,out.alt,draft?'preview':'full',Math.round(out.elapsed)+'ms',out.sha);
  return out;
}
(async () => {
  const ready = await ask({kind:'start',files,history},'ready');
  assert.equal(ready.weather,clouds);
  assert.equal(ready.mojave,mojave);
  assert.deepEqual(ready.pinned.map(p=>p.ms),clouds ? times : []);
  assert.equal(loaded.length,0,'No archive fetch at startup');
  if (extended) {
    assert.equal(ready.pinned.length,96);
    assert.equal(ready.pinned.filter(p=>p.received).length,36);
  }
  for (const p of ready.pinned) {
    assert(p.observed*1000<=p.ms && p.ms-p.observed*1000<=1200000);
    assert(p.observed<=p.arrival);
    if (p.received) assert(p.received>=p.arrival && p.arrival*1000>p.ms);
    else assert(p.arrival*1000<=p.ms);
    assert(p.cycle<=p.posted && p.posted*1000<=p.ms);
    assert(p.valid*1000<=p.ms && p.ms<(p.valid+3600)*1000);
  }
  assert.equal(requests.size,0);
  // Hashes of the native Blood renderer, including its binary PPM header.
  const first = await frame([orbit]);
  assert.equal(first.sha,clouds ? overcast : noCloud);
  assert.equal((await frame([],storm,false)).sha,noCloud);
  if (clouds) {
    assert.equal((await frame([],clear)).sha,'515a389bf13886c1d2d030082e86d15c58fa60ff61442eb15c09d7cd431508d7');
    assert.equal((await frame([[1,35100000,-117000000,560000,0,0]])).sha,mojave ?
      '7dbd0a0354183258bd6316d9c541c3766ab81268b7cdb0139aaa596b5331b0e2' :
      '9146b5b03648772b6df259b28bfed74a920f0c6ba0921a7883511275b2b9d93e');
    const date = await frame([[1,51000000,180000000,2800000,0,0]],clear);
    assert.equal(date.lon,-180000000);
    assert.equal(date.sha,'ca10e972ae33a63c08cd85724ff71148d5ad3811f02cbac1528589e398c9f007');
  }
  if (mojave) {
    const desert = [1,35100000,-117000000,560000,0,0];
    if (clouds) {
      for (const [ms,sha] of skyViews) assert.equal((await frame([desert],ms)).sha,sha);
      if (extended) {
        // Compare all 96 PPM hashes in UTC order to the native Blood capture.
        loaded.length=0;
        const sum=crypto.createHash('sha256');
        for (const ms of times) {
          const view=await frame([desert],ms);
          sum.update('hour-'+ms/1000+' '+view.sha+'\n');
        }
        assert.equal(sum.digest('hex'),'4444de4f4bc001a27e62be3d895810c0de89378cb40f56d91018ee8c1a31ba70');
        assert.equal(loaded.length,archiveURLs.size,'One request per UTC hour');
        assert.equal(new Set(loaded).size,loaded.length);
        console.log('All 96 native Earth captures match in 57 UTC hours.');
      }
      const early = skyViews.keys().next().value;
      await frame([],early-1,true,true);
      await frame([],early+1,true,true);
      assert.equal((await frame([],early)).sha,skyViews.get(early));
    }
    const night = '4e4108b226e1d809f3556bddddb38912aea3e4de1f95c57443c2b4655c9e20aa';
    // This worker starts from EMJ1 alone. Check orbital, mixed and
    // close Vegas twice to catch a stale plane after reversing the zoom.
    const cityNight=1798513200000;
    const lights=[
      [560000,'da96629bf173a1ce38ebd6619e901f90b5afecef09a7231a298b554a5abab327'],
      [212000,'782e16132a91e77a45443fe790ca5865f7201dff2805166bd406598d2b646433'],
      [98000,'81da85548c8ccbd508058e64b33fa411c48be64285eb7640084bbc24c9368579'],
    ];
    for (const [height,sha] of [...lights,...lights.slice().reverse()]) {
      const c=[1,36114200,-115172800,height,0,0];
      assert.equal((await frame([c],cityNight,false)).sha,sha);
    }
    assert.equal((await frame([desert],1707807360000,false)).sha,night);
    await frame([[2,720000,310000,650000,320000,76000]],clear,true,true);
    if (clouds) {
      for (const [lat,lon,alt,hash] of [
        [34053762,-118242921,450000,'e815cb6cdef3f8e059720a042fb6ba3ac2aa5c3698cd4fcfd0bb801b7940b2e7'],
        [36114200,-115172800,450000,'83a5ef41ebc93eb30fa0697d5b674dfbca369c3401813a4ebdfb5bd2e89dd396'],
        [33940000,-118408000,76000,'c459293d233b5d69bbc37307f8826d9f90710fbc703ecfe04f6cbaf43c5a362e'],
        [36065000,-114762000,76000,'18d3ce0fffb3b4abdf963b50b909e2c03d500b16e8aa139ab86b49b6a3415825']
      ]) assert.equal((await frame([[1,lat,lon,alt,0,0]],clear)).sha,hash);
    }
    assert.equal((await frame([desert],1707807360000,false)).sha,night);
  }
  // Dallas at totality and 24 hours earlier. A held camera should follow
  // the UTC shadow and restore the original full frame after a zoom.
  const dallas=[1,32776700,-96797000,15600000,0,0], totality=1712601752900;
  const prior=await frame([dallas],totality-86400000,false);
  assert.equal(prior.sha,'e9cb908f9ca9d4321dd24388e4b1137005934a0b344e97374d99c9224e8f2437');
  assert.equal((await frame([],totality,false)).sha,
    'bca6b9a00c94392ab075ecb4822db2bdfc7cd70a27a5216fb2346571d4d27bb4');
  assert.equal((await frame([[1,dallas[1],dallas[2],7000000,0,0]],totality,false)).sha,
    'a1ca9bcb798c44f20fd0b5f0335e920cc680028bc46f101c0ce9eda5b2e8906f');
  assert.equal((await frame([dallas],prior.ms,false)).sha,prior.sha);
  const other = await frame([orbit],storm+60000);
  const without=(await frame([],storm+60000,false)).sha;
  if (!clouds) assert.equal(other.sha,without);
  else {
    assert.notEqual(other.sha,without);
    assert.equal(other.goes,1);
    // The 17:58:54 scan is valid through 18:18:54.000 inclusive,
    // while the 18:00 model remains valid until 19:00 exclusive.
    const utc=1707242400000, last=1707243534000;
    assert.equal((await frame([],utc-1,true,true)).weather,extended ? 1 : 0);
    for (const camera of [orbit,[1,35100000,-117000000,560000,0,0]]) {
      const live=await frame([camera],last,true,true);
      assert.ok(live.goes&1);
      if (camera!==orbit) assert.ok(live.goes&2);
      const after=await frame([],last+1,true,true);
      assert.equal(after.goes,0);
      assert.equal(after.weather,1);
      assert.equal((await frame([],utc+3599999,true,true)).weather,1);
      assert.equal((await frame([],utc+3600000,true,true)).weather,0);
      assert.equal((await frame([],last,true,true)).sha,live.sha);
    }
    assert.equal((await frame([orbit],storm+60000)).sha,other.sha);
  }
  const preview = await frame([[2,780000,400000,730000,438000,9300000]],storm,true,true);
  assert.notEqual(preview.lon,first.lon);
  const reverse = await frame([[2,730000,438000,780000,400000,11700000]],storm,true,true);
  assert.deepEqual([reverse.lat,reverse.lon,reverse.alt],orbit.slice(1,4));
  assert.equal((await frame([orbit])).sha,first.sha);
  const moved = await frame([[2,780000,400000,730000,438000,9300000]]);
  const reopened = await frame([[1,moved.lat,moved.lon,moved.alt,0,0]]);
  assert.equal(moved.sha,reopened.sha);
  const {cycleAt,packet}=require('./earth-gfs.cjs');
  const request=1798546589, run=cycleAt(request);
  const model=packet(new Uint8Array(1038240).fill(65),run,request,run.valid);
  const recent=(ms,data,draft=false)=>ask({kind:'view',ms,weather:2,model:data,draft,commands:[]},'frame');
  const sample=await recent(request*1000,model);
  assert.equal(sample.weather,2);
  assert(ascii(sample.bytes)>1000);
  assert.equal((await recent(request*1000-1)).weather,-1);
  assert.equal((await recent((run.valid+3600)*1000)).weather,-1);
  model[64]^=1;
  assert.equal((await recent(request*1000,model)).weather,-1);
  assert.equal((await frame([orbit])).sha,first.sha);
  const chosen=1709164800, leap=cycleAt(chosen,false,true);
  const data=packet(new Uint8Array(1038240).fill(65),leap,chosen+840,1709177379,request,1709177403);
  const historic=await recent(chosen*1000,data);
  assert.equal(historic.weather,3);
  assert(ascii(historic.bytes)>1000);
  assert.equal((await recent(chosen*1000-1)).weather,-1);
  assert.equal((await recent((chosen+3600)*1000-1,null,true)).weather,3);
  assert.equal((await recent((chosen+3600)*1000)).weather,-1);
  assert.equal((await recent(request*1000)).weather,-1);
  data[2543]^=1;
  assert.equal((await recent(chosen*1000,data)).weather,-1);
  const sameHour=cycleAt(storm/1000,false,true);
  const overlay=packet(new Uint8Array(1038240).fill(65),sameHour,storm/1000-60,
    sameHour.valid+4231,request,sameHour.valid+4233);
  assert.equal((await recent(storm-60000,overlay)).weather,3);
  assert.equal((await recent(storm)).weather,clouds ? 1 : 3);
  assert.equal((await frame([orbit])).sha,first.sha);
  await ask({kind:'view',ms:storm,weather:true,draft:false,commands:Array(33).fill(orbit)},'error');
  console.log('Earth worker, public survey, replay, camera and printable glyphs passed.');
})().catch(e=>{console.error(e);process.exitCode=1;});
