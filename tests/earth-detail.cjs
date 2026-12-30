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
  northEdge:[1798480800000,36415000,-117000000,102000,
    '9abce0b903b073287df6e0e7abe4492cecffd41fbccae80cbbf003a07bececa3',
    'd912146972a7af62882c798c44b431bfdd97be4f0b10c6f55f66fa6c64d78979'],
  southEdge:[1798480800000,33550000,-117000000,102000,
    '185a3b6316b7d4a177a1190c808e8b097c5d5ee6105b3d365cc818663f2c40df',
    'c7d068a1d87f3cdd136b085b48e8535d40b2404a547a91305344dc5391c22cc0'],
  eastEdge:[1798480800000,35000000,-114765000,102000,
    '2d8896265137f04731f865989a2d58e5e39c051ee2afad40a64b5e0347fc7c27',
    'c2e8b1a75da591126a777f7a13bebedeaa7ef8207ac75cb15f8be2d09d3fc523'],
  westEdge:[1798480800000,35000000,-118970000,102000,
    '64f41a506e59ba37208ac64b11f5661fdac2b8ed2e34fd1f8c35d5d54f4d03ae',
    '81135af195cda65b22e198c47ef748e82a4e9cc07f1e922a403e77376854d4ff'],
  granite:[1798480800000,34946805,-115756368,28500,
    '6fb87fc33f495dc413df89cbc60f4bf9ff43740f3c12d87b105cab0716558cf6',
    'ddcb244460566a3f46329ce70985db9fa0311acc64e3c0dfdc96ee97aab1e357'],
  mead:[1780344000000,36015000,-114790000,45000,
    '1716613d39ff0942289615213dba365a23b11b1b78e29085148a57b168a53ddb',
    'c85f9d971e75a848ff5c65a12f98778778f0387c165fd5a04e3878e90f7e5dc7'],
  quiet:[1798513200000,34480000,-115690000,44000,
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602',
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602'],
  nightCloud:[1677044760000,36114200,-115172800,98000,
    '3ee93d1f65eddf0325eb0b8296319dbb298715afd01e32b7f203ea39c772f7ba',
    '6bf0fc2f883929839ff58f35825e2c967743682b118929e18c3f0ae6c3065925'],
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
  nightWide:[1798513200000,36114200,-115172800,560000,
    'da96629bf173a1ce38ebd6619e901f90b5afecef09a7231a298b554a5abab327',
    'da96629bf173a1ce38ebd6619e901f90b5afecef09a7231a298b554a5abab327'],
  nightMid:[1798513200000,36114200,-115172800,212000,
    '231d7df24b048dddf040aa845223aaf3d36acdf64824fdfef81d5ea53db9ddc6',
    '782e16132a91e77a45443fe790ca5865f7201dff2805166bd406598d2b646433'],
  nightClose:[1798513200000,36114200,-115172800,77500,
    '7a6845dfc34dd3371e933d551ab4a6f2a37abb978ddee3f28f4e815d48387add',
    '66cc14e370b40d091afedc0f9873ad7c10a9a8dae0a70669f6e26702e632e965'],
  dawn:[1798469700000,36114200,-115172800,98000,
    '185d73a5d061d5c619fe2f33a851bdcc03dbab149a389b643831b52007445424',
    '52e341369b48e4bfe87507865e577288251128d2aa69396e31e371232af9c95a'],
  dusk:[1798504800000,36114200,-115172800,98000,
    '19d1fe9f972fb6a59cde690b74c0cd29f7435936709dbed14ecc0c1365c3a6b7',
    '81347ab097a32f335b24f89773d66553e89b3959634ff67d9706234d33d08ca6'],
  noon:[1798480800000,36114200,-115172800,98000,
    'fba7bd105ddffda7c974ff6e20c72cd7741300967030fc02c326bfcfdc4a3089',
    'ee689d09015f45b7f793b79b88ca8fb22b819dc1593b70a64087a7edb0c71c78'],
  coast:[1798513200000,33940000,-118408000,76000,
    '3ce4b0d6bc4301f22e40989affefb3c3712e441b893be29a4cec7a1cf6ad597f',
    '57883b09bf2332751382eddaced7e123a29c79d29bd52ec1a6927b125923f2d8'],
  basin:[1798513200000,34053762,-118242921,146000,
    '24bfcf8c6fec2e94fb15df2a30683d28f8d9245c9577744ca8ae71d49868b93a',
    '407932c4c663a003004a34ef3902f9e676b2b99ad5509feea11d974880d0c210'],
  vegas:[1798513200000,36114200,-115172800,98000,
    '3a2c37613e5a022771f5f929a6555af2217efc24815bdbfb614afa90219f72b3',
    '81da85548c8ccbd508058e64b33fa411c48be64285eb7640084bbc24c9368579'],
};
async function check(name,fine=true,draft=false,repeat=false) {
  const [ms,lat,lon,alt,detailHash,baseHash]=shots[name];
  const commands=repeat ? [] : [[1,lat,lon,alt,0,0]];
  const clouds=name==='storm' || name==='nightCloud';
  const f=await ask({kind:'view',ms,commands,weather:clouds,draft},'frame');
  assert.deepEqual([f.ms,f.lat,f.lon,f.alt,f.draft],[ms,lat,lon,alt,draft]);
  assert.equal(f.weather,Number(clouds));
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
// Explicit local timing run. Keep the comparison hashes outside the
// render timer. A changed byte anywhere, including during a gesture,
// is a regression for work intended only to reduce rendering cost.
async function measure(camera,spacing) {
  assert(['vegas','baldy','storm'].includes(camera));
  assert(['800','200'].includes(spacing));
  const [ms,lat,origin,alt]=shots[camera];
  const wet=camera==='storm';
  if (wet) assert(weather,'assemble with --weather to measure storm');
  const fine=spacing==='200';
  const startTime=performance.now();
  await start(fine ? detail : null);
  console.log('start',(performance.now()-startTime).toFixed(2));
  let anchor;
  const expected=fine ? 'ready' : 'local';
  for (const kind of ['cold','held','drag','pan','return']) {
    const draft=kind==='drag';
    const count=kind==='cold' || kind==='return' ? 1 : 7;
    for (let i=0;i<count;i++) {
      const lon=origin+(draft || kind==='pan' ? 4000*(i+1) : 0);
      const commands=[[1,lat,lon,alt,0,0]];
      const t=performance.now();
      const f=await ask({kind:'view',ms,commands,weather:wet,draft},'frame');
      const elapsed=performance.now()-t;
      assert.deepEqual([f.ms,f.lat,f.lon,f.alt,f.draft,f.weather],[ms,lat,lon,alt,draft,+wet]);
      assert.equal(f.detail,expected);
      const sha=crypto.createHash('sha256').update(f.bytes).digest('hex');
      if (kind==='cold') anchor=sha;
      if (kind==='held' || kind==='return') assert.equal(sha,anchor);
      console.log(kind,f.elapsed.toFixed(2),elapsed.toFixed(2));
      console.log('rgba',kind,i,sha);
      if (i===0) assert(ascii(f.bytes)>1000);
    }
  }
}
(async()=>{
  if (process.argv[3]==='--bands') return require('./earth-bands.cjs')({start,ask,detail,weather},process.argv[4]);
  if (process.argv[3]==='--measure') return measure(process.argv[4],process.argv[5]);
  assert.equal(await start(detail),'pending');
  assert.equal(await check('ocean'),'pending');
  assert.equal(requests,0);
  await check('baldy',true,true);
  assert.equal(await check('baldy',true,false,true),'ready');
  await check('baldy',true,false,true);
  for (const name of ['granite','close','mead','quiet','vegas','middle','limit','granite']) await check(name);
  for (const name of ['northEdge','southEdge','eastEdge','westEdge']) await check(name);
  // Frozen UTC. Zoom both ways, revisit the Strip after two light
  // transitions and pan to the LA coast without changing the transfer.
  for (const name of ['nightWide','nightMid','vegas','nightClose','nightMid','nightWide',
                      'dawn','noon','dusk','vegas','basin','coast']) await check(name);
  if (weather) {
    await check('storm');
    await check('nightCloud');
    await check('vegas');
  }
  assert.equal(requests,Number(!!detail.href));
  interrupt=true;
  const broken=detail.href ? detail : {...detail,bytes:new Uint8Array(8)};
  assert.equal(await start(broken),'pending');
  assert.equal(await check('baldy',false),'missing');
  assert.equal(await check('vegas',false),'missing');
  for (const name of ['nightWide','nightMid','nightClose','dusk','noon','vegas']) await check(name,false);
  for (const name of ['northEdge','southEdge','eastEdge','westEdge']) await check(name,false);
  if (weather) await check('nightCloud',false);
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
