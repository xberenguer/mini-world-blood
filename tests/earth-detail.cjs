'use strict';
// Run against an Earth page assembled with --mojave --detail. No network.
// After a failed transfer, also check the local file recovery path.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const file = process.argv[2], html = fs.readFileSync(file,'utf8');
const source = html.match(/<script id="host" type="text\/plain">([\s\S]*?)<\/script>/)[1];
assert.equal(source, fs.readFileSync(path.join(__dirname,'../web/earth/worker.js'),'utf8'));
const fields = [...html.matchAll(/<script type="application\/octet-stream" (data-size|data-detail data-bytes)="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([^<]*)<\/script>/g)];
const supplied=new Map();
const entries=fields.map(([,label,size,digest,name,body])=>{
  if (!name) return {size:+size,digest,bytes:Buffer.from(body,'base64')};
  const href='https://example.invalid/earth/'+name+'.gz';
  supplied.set(href,name);
  return {size:+size,digest,href};
});
const detail=entries.pop();
assert.equal(fields.at(-1)[1],'data-detail data-bytes');
assert.equal(detail.size,12288068);
assert.equal(detail.digest,'39c8dd6d2d246b55f56c6714d7cf7bc1399efc3a3efc33c362477a99d0c07968');
assert.equal(entries.at(-1).size,3264068);
const weather=entries.length===6;
let requests=0, interrupt=false, packet;
globalThis.fetch=async (url,{signal,...options})=>{
  assert.deepEqual(options,{mode:'same-origin',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const id=supplied.get(url.href);
  assert(id);
  if (url.href===detail.href) {
    requests++;
    assert(signal instanceof AbortSignal);
    if (interrupt) return new Response(null,{status:404});
  }
  const wire=fs.readFileSync(path.join(path.dirname(file),id+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),id);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto=crypto.webcrypto;
globalThis.self=globalThis;
globalThis.postMessage=out=>{packet=out;};
async function ask(data,kind) {
  packet=null;
  await self.onmessage({data});
  assert.equal(packet?.kind,kind,packet?.message);
  return packet;
}
async function start(supplement) {
  delete require.cache[require.resolve('../web/earth/worker.js')];
  require('../web/earth/worker.js');
  const ready=await ask({kind:'start',files:entries,detail:supplement},'ready');
  assert(ready.mojave);
  return ready.detail;
}

// Exact RGB hashes from --earth-view or --earth-weather at game resolution.
const shots = {
  granite:[1798480800000,34946805,-115756368,28500,
    '6fb87fc33f495dc413df89cbc60f4bf9ff43740f3c12d87b105cab0716558cf6',
    'ddcb244460566a3f46329ce70985db9fa0311acc64e3c0dfdc96ee97aab1e357'],
  mead:[1780344000000,36015000,-114790000,45000,
    '1716613d39ff0942289615213dba365a23b11b1b78e29085148a57b168a53ddb',
    'c85f9d971e75a848ff5c65a12f98778778f0387c165fd5a04e3878e90f7e5dc7'],
  quiet:[1798513200000,34480000,-115690000,44000,
    'fc91ec25a54aa9f6a365377271e8da6d72eb6fcaa0c69788ae5067b77da5f1bd',
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602'],
  storm:[1707170160000,35100000,-117000000,112000,
    '2bd47bef2d4cd9f0aad4e141cf51a626b04869d3c43437ae938ea5c7e47db12f',
    '920f0449aa171b8c972075a22daf108867f44749746046cd863a522a7a8c4587'],
  middle:[1798480800000,34946805,-115756368,212000,
    'edf238c341fbc7f79afbfd8d4bc90a953f104a63e78920715569e4c5ff0e2c90',
    '022ba906ff1106acc2e6c8fb44750f7129780179528aed7d77106c47c4edd91e'],
  limit:[1798480800000,34946805,-115756368,320000,
    'a2eb74ec6a25114d3be4101bd03b193338d4bcc66415daa407ec507f35436f64',
    'a2eb74ec6a25114d3be4101bd03b193338d4bcc66415daa407ec507f35436f64'],
  close:[1798480800000,34946805,-115756368,50,
    '465a4237d747e16ab7e0973c6969b5f77e55169ad499b2eb41907693084d4b5a',
    '95edaf3f37be86aaea75e5de787e5ee76dd192c14a6beec2ca384041e28deed2'],
  ocean:[1798480800000,35884000,-126000000,42000,
    '98e312a35a18605e442ab765d0a305284913726a7896ce6e03ae540100103961',
    '98e312a35a18605e442ab765d0a305284913726a7896ce6e03ae540100103961'],
  baldy:[1798480800000,34289000,-117646000,86000,
    'c799d1b24caccf74bbcf17ee7a1730d1ad5ddc5c7ca9c63daa60fe847cde2f59',
    '5575aee76091c435eaff3b5cdd40609205d630c5140c328780b583ccbda81d92'],
  vegas:[1798513200000,36114200,-115172800,98000,
    '7af3c367c760d143b18cc27dfa4516783d3b1e032b4a99490c72393015d1fb3b',
    '9da78f475ab2409fc90993afd53f7de9f0b8323be7f350552d4d06e6333428cd'],
};
async function check(name,fine=true,draft=false,repeat=false) {
  const [ms,lat,lon,alt,detailHash,baseHash]=shots[name];
  const commands=repeat ? [] : [[1,lat,lon,alt,0,0]];
  const f=await ask({kind:'view',ms,commands,weather:name==='storm',draft},'frame');
  assert.deepEqual([f.ms,f.lat,f.lon,f.alt,f.draft],[ms,lat,lon,alt,draft]);
  assert.equal(f.weather,Number(name==='storm'));
  const ink=ascii(f.bytes);
  if (name==='quiet') assert(ink<1000);
  else assert(ink>1000);
  if (!draft) {
    const rgb=Buffer.allocUnsafe(2560*1664*3);
    for (let i=0,j=0; i<f.bytes.length; i+=4) {
      rgb[j++]=f.bytes[i];
      rgb[j++]=f.bytes[i+1];
      rgb[j++]=f.bytes[i+2];
    }
    const sha=crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    assert.equal(sha,fine ? detailHash : baseHash,name);
  }
  console.log(name,f.detail,draft?'gesture':'settled',Math.round(f.elapsed)+'ms');
  return f.detail;
}
(async()=>{
  assert.equal(await start(detail),'pending');
  assert.equal(await check('ocean'),'pending');
  assert.equal(requests,0);
  await check('baldy',true,true);
  assert.equal(await check('baldy',true,false,true),'ready');
  await check('baldy',true,false,true);
  for (const name of ['granite','close','mead','quiet','vegas','middle','limit','granite']) await check(name);
  if (weather) await check('storm');
  assert.equal(requests,Number(!!detail.href));
  interrupt=true;
  const broken=detail.href ? detail : {...detail,bytes:new Uint8Array(8)};
  assert.equal(await start(broken),'pending');
  assert.equal(await check('baldy',false),'missing');
  assert.equal(await check('vegas',false),'missing');
  assert.equal(requests,2*Number(!!detail.href));
  assert.equal(await start({...detail,digest:'0'.repeat(64)}),'local');
  const wrong=await ask({kind:'attach',bytes:new ArrayBuffer(detail.size)},'detail');
  assert.equal(wrong.detail,'missing');
  await check('baldy',false);
  const bytes=detail.bytes || fs.readFileSync(path.join(path.dirname(file),supplied.get(detail.href)+'.gz'));
  const raw=require('node:zlib').gunzipSync(bytes);
  const good=await ask({kind:'attach',bytes:Uint8Array.from(raw).buffer},'detail');
  assert.equal(good.detail,'ready');
  await check('baldy',true,false,true);
  console.log('Earth 200 m requests, native RGB equality, gestures, fallback and local attach passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
