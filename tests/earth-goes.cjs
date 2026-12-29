'use strict';
// Always offline. Optional arguments are folders of previously verified
// GOES-18 ACM objects, never URLs. No imagery is required by the fixtures.
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {existsSync,readFileSync}=require('node:fs');
const {join,basename}=require('node:path');
const {runInThisContext}=require('node:vm');
const fixture=require('./weather-goes-fixture.cjs');
const sha=b=>createHash('sha256').update(b).digest('hex');
const files=['weather/region-grid.js','weather/goes.js','weather/archive.js','earth/west.js','earth/gfs.js'];
const src=files.map(f=>readFileSync(join(__dirname,'../web',f),'utf8')).join('\n');
const host='https://noaa-goes18.s3.amazonaws.com/';
const clock=Date.now;
let requests=0;
global.self={};
global.fetch=async ()=>{requests++;throw Error('Unsolicited request');};
const observe=runInThisContext(src+'\nearthObservation');
assert.equal(requests,0);

function route({source,raw},fault='') {
  const counts={lists:0,ranges:0,bytes:0};
  global.fetch=async (url,args)=>{
    requests++;
    assert.ok(url.startsWith(host));
    assert.equal(args.credentials,'omit');
    assert.equal(args.referrerPolicy,'no-referrer');
    assert.equal(args.redirect,'error');
    assert(!args.signal.aborted);
    const u=new URL(url);
    if (u.pathname==='/') {
      const prefix=u.searchParams.get('prefix');
      assert.ok(++counts.lists<=2 && /^ABI-L2-ACMC\/\d{4}\/\d{3}\/\d\d\/$/.test(prefix));
      const key=source.key.startsWith(prefix);
      const body='<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'+
        '<Name>noaa-goes18</Name><Prefix>'+prefix+'</Prefix><KeyCount>'+Number(key)+'</KeyCount>'+
        '<MaxKeys>32</MaxKeys><IsTruncated>false</IsTruncated>'+(key ?
          '<Contents><Key>'+source.key+'</Key><LastModified>'+new Date(source.arrival*1000).toISOString()+
          '</LastModified><Size>'+source.size+'</Size></Contents>' : '')+'</ListBucketResult>';
      return new Response(body);
    }
    assert.equal(url,host+source.key);
    const [,a,b]=/^bytes=(\d+)-(\d+)$/.exec(args.headers.Range).map(Number);
    assert(a<=b && b<raw.length && b-a<131072);
    counts.bytes+=b+1-a;
    assert(++counts.ranges<=12 && counts.bytes<=950000);
    return new Response(raw.subarray(a,b+1),{status:fault==='status'?200:206,
      headers:{'Content-Length':String(b+1-a),'Last-Modified':new Date(source.arrival*1000).toUTCString()}});
  };
  return counts;
}

const tag=b=>Buffer.from(b.subarray(0,4)).toString();
const word=(b,i)=>new DataView(b.buffer,b.byteOffset).getUint32(i*4,true);
async function synthetic() {
  Date.now=()=>1707170160000;
  const t=1707170160, pair=fixture({whole:true,index:0});
  assert.equal(await observe(1672855199,false),null);
  assert.equal(await observe(t+1,true),null);
  assert.equal(requests,0);
  const abort=new AbortController();
  abort.abort();
  await assert.rejects(observe(t,false,abort.signal));
  assert.equal(requests,0);
  const before=route(pair);
  await assert.rejects(observe(t-60,true));
  assert.equal(before.ranges,0);
  route(pair);
  const later=await observe(t-60,false);
  assert.equal(tag(later.west),'ECW1');
  assert.equal(word(later.west,12),pair.source.arrival);
  assert.equal(word(later.west,14),t);
  assert.equal(word(later.fine,11),0);
  route(fixture({whole:true,index:0,damage:'scattered'}));
  const narrow=await observe(t,true);
  assert.equal(narrow.west,undefined); // wide read would exceed request cap
  assert.equal(tag(narrow.fine),'MWX1');
  assert.equal(word(narrow.fine,18),word(later.fine,18));
  for (const clear of [false,true]) {
    route(clear ? fixture({whole:true,index:0,damage:'clear'}) : pair);
    const sky=await observe(t,true);
    assert.equal(tag(sky.west),'ECM1');
    assert.equal(tag(sky.fine),'MWX1');
    assert.equal(word(sky.fine,10),4);
    assert.equal(word(sky.fine,11),1);
    assert.equal(word(sky.west,9),word(sky.fine,18));
    assert.equal(word(sky.west,12),word(sky.fine,23));
    const grid=sky.west.subarray(64,-4);
    assert.equal(grid.length,61440);
    assert.equal(grid.filter(x=>x===(clear?0:100)).length,36318);
    assert.equal(grid.filter(x=>x===255).length,25122);
  }
  route(pair,'status');
  await assert.rejects(observe(t,false));
  route(pair);
  await assert.rejects(observe(t-126,false)); // fractionally future
  Date.now=()=>1707171235000;
  route(pair);
  await assert.rejects(observe(1707171235,false));
  Date.now=clock;
  console.log('Earth GOES: no startup reads, bounds, dates, expiry, clear and missing cells passed.');
}

async function archive(dirs) {
  const lines=readFileSync(join(__dirname,'../tools/weather/mojave_events.txt'),'utf8').split('\n');
  const digest=createHash('sha256');
  let count=0, largest=0;
  for (const line of lines) {
    const [mode,stamp,arrival,size,hash,key]=line.split(/\s+/);
    if (!key?.startsWith('ABI-L2-ACMC/')) continue;
    const file=dirs.map(d=>join(d,basename(key))).find(existsSync);
    if (mode==='published' && !file) continue;
    assert(file,'missing '+key);
    const raw=readFileSync(file);
    assert.equal(sha(raw),hash);
    const counts=route({source:{key,arrival:+arrival,size:+size},raw});
    Date.now=()=>(+stamp+(mode==='published'?0:3600))*1000;
    const scan=await observe(+stamp,mode==='published');
    assert.equal(tag(scan.west),+arrival>+stamp?'ECW1':'ECM1');
    digest.update(scan.west.subarray(64,-4));
    largest=Math.max(largest,counts.bytes);
    assert.equal(word(scan.fine,18),word(scan.west,9));
    count++;
  }
  Date.now=clock;
  // Independent rasterio/PROJ sample_mask() in tools/weather/earth_clouds.py,
  // ACM and DQF sampled in pinned UTC order including unknowns.
  assert([59,60].includes(count));
  assert.equal(digest.digest('hex'),count===60 ?
    'c8d9c3aa2b1ec0df79a5c5329a37c83b0d3193910eb55fdb10044c820afb397d' :
    '481f7076b284c95d27ef8e64d4e4bc9b9db9e309fb0d3fdf4a6bd5fe9aeb3776');
  console.log('Earth GOES:',count*61440,'reference cells matched, largest mask transfer',largest,'bytes.');
}
synthetic().then(()=>process.argv.length>2 && archive(process.argv.slice(2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
