'use strict';
// Offline, including the optional local replay of every published test object.
const assert = require('node:assert/strict');
const {Worker,isMainThread,workerData} = require('node:worker_threads');
const {readFileSync,existsSync} = require('node:fs');
const {join,basename} = require('node:path');
const {createHash} = require('node:crypto');

const sha = b => createHash('sha256').update(b).digest('hex');
const N = 122880, T = Date.UTC(2024,1,5,21,56);
const R = 'noaa-mrms-pds', G = 'noaa-goes18';
let wall, elapsed;
const digits = t => new Date(t).toISOString().replace(/\D/g,'');
function rate(t,arrival=t+160000) {
  const ymd = digits(t).slice(0,8), hms = digits(t).slice(8,14);
  const key = 'CONUS/PrecipRate_00.00/'+ymd+'/MRMS_PrecipRate_00.00_'+ymd+'-'+hms+'.grib2.gz';
  return {key,arrival:arrival/1000,size:615737};
}
function abi(t) {
  const y = +digits(t).slice(0,4), d = Math.floor((t-Date.UTC(y,0))/86400000)+1;
  return y+String(d).padStart(3,'0')+digits(t).slice(8,15);
}
function mask(t,arrival=Math.ceil(t/1000)*1000+76000) {
  const start = abi(t-157000);
  const key = 'ABI-L2-ACMC/'+start.slice(0,4)+'/'+start.slice(4,7)+'/'+start.slice(7,9)+
    '/OR_ABI-L2-ACMC-M6_G18_s'+start+'_e'+abi(t)+'_c'+abi(t+32000)+'.nc';
  return {key,arrival:arrival/1000,size:3321673};
}
function xml(bucket,prefix,rows) {
  return '<?xml version="1.0" encoding="UTF-8"?>\n'+
    '<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'+
    '<Name>'+bucket+'</Name><Prefix>'+prefix+'</Prefix><KeyCount>'+rows.length+'</KeyCount>'+
    '<MaxKeys>32</MaxKeys><IsTruncated>false</IsTruncated>'+
    rows.map(r=>'<Contents><Key>'+r.key+'</Key><LastModified>'+new Date(1000*r.arrival).toISOString()+
      '</LastModified><ETag>&quot;tag&quot;</ETag><ChecksumAlgorithm>CRC32</ChecksumAlgorithm>'+
      '<Size>'+r.size+'</Size><StorageClass>STANDARD</StorageClass></Contents>').join('')+
    '</ListBucketResult>';
}

function catalogue(rows,options={}) {
  const calls = [], sources = [];
  global.fetch = async (url,args) => {
    const u = new URL(url), bucket = u.hostname.split('.')[0];
    const prefix = u.searchParams.get('prefix');
    calls.push({url,args,prefix});
    if (!prefix) return options.object(url,args);
    const found = rows.filter(r=>r.key.startsWith(prefix)).sort((a,b)=>a.key < b.key ? -1 : 1);
    const body = xml(bucket,prefix,found);
    return options.reply?.(body,bucket,args) || new Response(body);
  };
  return {calls,sources};
}

function fake(rows,options={}) {
  const {calls,sources} = catalogue(rows,options);
  global.MrmsRate = {async read(source,{signal}) {
    sources.push(source);
    if (options.radar) return options.radar(signal);
    const rate = new Uint16Array(N).fill(65535);
    rate[1] = 0; rate[2] = 65534; rate[N-1] = 27;
    return {rate,bytes:source.size,requests:1};
  }};
  global.GoesMask = {cells:()=>new Uint16Array(N),async read(source,sites,{signal}) {
    sources.push(source);
    if (options.goes) return options.goes(signal);
    const cloud = new Uint8Array(N).fill(255), center = new Uint8Array(N);
    cloud[0] = 0; cloud[2] = 56; center[2] = 2;
    cloud[N-1] = 100; center[N-1] = 3;
    return {cloud,center,bytes:140000,requests:7};
  }};
  return {calls,sources};
}

function crc32c(b) {
  let n = 0xffffffff;
  for (const x of b) {
    n ^= x;
    for (let i=0; i<8; i++) n = (n>>>1) ^ (n&1 ? 0x82f63b78 : 0);
  }
  return ~n >>> 0;
}

function inspect(job,mask,t,live=false) {
  assert.equal(job.mask,mask);
  assert.equal(job.when,Math.floor(t/1000));
  assert.equal(job.live,live);
  assert.equal(job.partial,mask !== 5);
  const b = Buffer.from(job.data);
  assert.equal(b.length,983172);
  const words = Array.from({length:32},(_,i)=>b.readUInt32LE(4*i));
  const r=job.radar,c=job.cloud;
  assert.deepEqual(words,[0x3158574d,983172,32611,320000,4032000,384,320,1000,8,
    job.when,mask,+live,600,1200,18,0,r?.observed||0,0,c?.observed||0,0,0,
    r?.arrival||0,0,c?.arrival||0,0,0,r?.valid||0,0,c?.valid||0,0,0,0]);
  assert.equal(b.readUInt32LE(b.length-4),crc32c(b.subarray(0,-4)));
  return b;
}

async function clocks() {
  wall = T;
  const rows = [rate(T-240000),rate(T-120000),rate(T),rate(T+120000),
    mask(T-125700),mask(T-427000,T+100000),mask(T+300)];
  const {calls} = fake(rows);
  const job = await WeatherArchive.read(T);
  const b = inspect(job,5,T);
  assert.equal(job.radar.observationMs,T);
  assert.equal(job.cloud.observationMs,T-125700);
  assert.equal(job.radar.valid,3);
  assert.equal(job.cloud.valid,3);
  assert.deepEqual([...b.subarray(128,152)],[
    255,255,255,0,255,255,255,4, 0,0,255,255,255,255,255,1, 254,255,255,56,255,255,255,69]);
  assert.deepEqual([...b.subarray(-12,-4)],[27,0,255,100,255,255,255,101]);
  assert.equal(job.requests,10);
  assert.deepEqual(calls.map(c=>c.prefix),[
    'CONUS/PrecipRate_00.00/20240205/MRMS_PrecipRate_00.00_20240205-21','ABI-L2-ACMC/2024/036/21/']);
  for (const c of calls) {
    const u = new URL(c.url);
    assert([R,G].some(host=>u.origin === 'https://'+host+'.s3.amazonaws.com'));
    assert.equal(u.pathname,'/');
    assert.deepEqual([...u.searchParams],[['list-type','2'],['prefix',c.prefix],['max-keys','32']]);
    assert.deepEqual(c.args,{signal:c.args.signal,credentials:'omit',referrerPolicy:'no-referrer',
      cache:'no-store',redirect:'error'});
  }
  const now = await WeatherArchive.read(T,{live:true});
  inspect(now,5,T,true);
  assert.equal(now.radar.observationMs,T-240000);
  assert.equal(now.cloud.observationMs,T-125700);

  const year = Date.UTC(2025,0,1,0,1);
  wall = year;
  const {calls:hours} = fake([rate(year-120000),mask(year-2700)]);
  const cross = await WeatherArchive.read(year);
  assert.equal(cross.mask,5);
  assert.deepEqual(hours.map(h=>h.prefix),[
    'CONUS/PrecipRate_00.00/20241231/MRMS_PrecipRate_00.00_20241231-23',
    'CONUS/PrecipRate_00.00/20250101/MRMS_PrecipRate_00.00_20250101-00',
    'ABI-L2-ACMC/2024/366/23/','ABI-L2-ACMC/2025/001/00/']);
  const first = Date.UTC(2020,9,14);
  const old = fake([rate(first,year)]);
  const historic = await WeatherArchive.read(first);
  assert.equal(historic.mask,1);
  assert.equal(old.calls.length,1);
  assert.equal(historic.radar.arrival,year/1000);

  fake([rate(T-600000),mask(T-1199700)]);
  assert.equal((await WeatherArchive.read(T)).mask,5);
  await assert.rejects(WeatherArchive.read(T+1),/No usable/);
  fake([mask(T+300)]);
  await assert.rejects(WeatherArchive.read(T+999),/No usable/);
  assert.equal((await WeatherArchive.read(T+1000)).mask,4);
  fake([rate(T-5000),mask(T-50700)]);
  await assert.rejects(WeatherArchive.read(T,{live:true}),RangeError);
  wall = T;
  await assert.rejects(WeatherArchive.read(T,{live:true}),/No usable/);
  // A late response cannot revive radar, even if the wall clock moves backwards.
  elapsed = 0;
  fake([rate(T-595000),mask(T-125700)],{reply(){elapsed=5001; wall=T-10000;}});
  const late = await WeatherArchive.read(T,{live:true});
  inspect(late,4,T,true);
  assert.equal(late.radar,null);
  wall = T; elapsed = 0;
  fake([rate(T-595000)],{reply(){wall=T+5001;}});
  await assert.rejects(WeatherArchive.read(T,{live:true}),/No usable/);
}

async function parity(archive,dirs) {
  // Start with a fresh module so the synthetic site cache cannot carry over.
  delete require.cache[require.resolve('../web/weather/archive.js')];
  require('../web/weather/archive.js');
  require('../web/weather/region-grid.js');
  require('../web/weather/goes.js');
  require('../web/weather/mrms.js');
  const all = readFileSync(archive);
  assert.equal(sha(all),'a2c743d4800ad20c7c9e79a97f87dd22c673fce5d9e6b6d72d2d3002004b58b6');
  const inventory = readFileSync(join(__dirname,'../tools/weather/mojave_events.txt'),'utf8');
  const pairs = new Map(), aggregate = createHash('sha256');
  for (const line of inventory.trim().split('\n')) {
    const [mode,t,arrival,size,digest,key] = line.split(/\s+/);
    if (!key?.startsWith('CONUS/PrecipRate_00.00/') && !key?.startsWith('ABI-L2-ACMC/')) continue;
    const file = dirs.map(d=>join(d,basename(key))).find(existsSync);
    if (!file && mode === 'published') continue;
    assert(file,'missing '+key);
    if (!pairs.has(+t)) pairs.set(+t,[]);
    pairs.get(+t).push({key,size:+size,arrival:+arrival,file,digest,live:mode === 'published'});
  }
  let n = 0;
  const transfers = [];
  for (const [t,rows] of pairs) {
    const live = rows[0].live;
    if (live && rows.length !== 2) continue;
    assert.equal(rows.length,2);
    wall = t*1000;
    for (const r of rows) {
      r.body = readFileSync(r.file);
      assert.equal(sha(r.body),r.digest);
    }
    const {calls} = catalogue(rows,{object(url,args) {
      const r = rows.find(row=>url.endsWith('/'+row.key));
      const {body,size,arrival} = r;
      const range = args.headers?.Range;
      const headers = {'Last-Modified':new Date(arrival*1000).toUTCString()};
      if (range) {
        const [,a,b] = /^bytes=(\d+)-(\d+)$/.exec(range);
        headers['Content-Length'] = b-a+1;
        return new Response(body.subarray(+a,+b+1),{status:206,headers});
      }
      headers['Content-Length'] = size;
      return new Response(body,{headers});
    }});
    const job = await WeatherArchive.read(t*1000,{live});
    assert.equal(job.mask,5);
    assert.equal(job.requests,calls.length);
    assert(job.requests <= 17 && job.bytes <= 3496800);
    transfers.push(job.bytes);
    if (live) {
      assert.equal(sha(job.data),'561498eb454a18eb255d0b7b5a418cdf0d9124607b301223fbb59e43e9379d3f');
    } else {
      // Independent complete MWX1 from Python. Project to rate and mask only.
      const ref = Buffer.from(all.subarray(n*983172,(n+1)*983172));
      ref.writeUInt32LE(5,40);
      for (const index of [1,3,4]) for (const offset of [64,84,104]) ref.writeUInt32LE(0,offset+4*index);
      for (let p=128; p<983168; p+=8) {
        ref[p+2] = ref[p+4] = ref[p+5] = ref[p+6] = 255;
        ref[p+7] &= 101;
      }
      ref.writeUInt32LE(crc32c(ref.subarray(0,-4)),983168);
      assert(ref.equals(job.data),'packet mismatch at '+t);
      aggregate.update(job.data);
      n++;
    }
    for (const r of rows) delete r.body;
  }
  assert.equal(n,96);
  assert.equal(aggregate.digest('hex'),'331deb3012e5f7edc2f8101e5ca5d7a7b5790869e9c29426aad6e2d4593abe8a');
  console.log('Offline parity:',transfers.length,'packets,',Math.min(...transfers),'to',Math.max(...transfers),'bytes.');
}

async function refusals() {
  wall = T;
  const noRows = fake([]);
  const controller = new AbortController();
  controller.abort();
  await assert.rejects(WeatherArchive.read(T,{signal:controller.signal}),{name:'AbortError'});
  for (const t of [NaN,0,T+1,T-0.5,2**32*1000,Date.UTC(2020,9,13,23,59,59)]) {
    await assert.rejects(WeatherArchive.read(t),RangeError);
  }
  await assert.rejects(WeatherArchive.read(T,{live:'true'}),RangeError);
  assert.equal(noRows.calls.length,0);
  await assert.rejects(WeatherArchive.read(T),/No usable/);

  const rows = [rate(T),mask(T-81000)];
  for (const reply of [
    () => new Response('unavailable',{status:503}),
    () => new Response('forbidden',{status:403}),
    () => {throw new TypeError('offline');},
    x => new Response(x,{headers:{'Content-Length':x.length+1}}),
    x => new Response(x,{headers:{'Content-Length':50000}}),
    x => new Response(x,{headers:{'Content-Encoding':'gzip'}}),
    x => new Response(x.padEnd(32769)),
    x => new Response('<!DOCTYPE x>'+x),
    x => new Response(x.replace('<Key>','<Key>https://example.invalid/')),
    x => new Response(x.replace('<Key>','<Key>x</Key><Key>')),
    x => new Response(x.replace('<Name>','<Name>other-')),
    x => new Response(x.replace('<Prefix>','<Prefix>../../')),
    x => new Response(x.replace('false','true')),
    x => new Response(x.replace('<KeyCount>1','<KeyCount>0')),
    x => new Response(x.replace('2024-02-05T','2024-02-31T')),
    x => new Response(x.replace('<Size>','<Size>999999')),
    x => new Response(x.replace(/(\.grib2\.gz|\.nc)/,'-foreign$1')),
    x => new Response(x.replace(/215600|_s202403621/,'999999')),
  ]) {
    const {sources} = fake(rows,{reply});
    await assert.rejects(WeatherArchive.read(T),/verify/);
    assert.equal(sources.length,0);
  }
  fake([rows[0],rows[0],{...rows[1],key:rows[1].key.replace('-M6_','-M4_')}]);
  await assert.rejects(WeatherArchive.read(T),/verify/);

  const drop = async()=>{throw new Error('invalid source');};
  for (const options of [
    {goes:drop}, {goes:async()=>({cloud:new Uint8Array(1)})},
    {goes:async()=>({cloud:new Uint8Array(N).fill(1),center:new Uint8Array(N)})},
    {goes:async()=>({cloud:new Uint8Array(N),center:new Uint8Array(N).fill(2)})},
    {goes:async()=>({cloud:new Uint8Array(N).fill(255),center:new Uint8Array(N).fill(1)})},
    {goes:async()=>({cloud:new Uint8Array(N).fill(255),center:new Uint8Array(N),requests:1,bytes:1})},
    {reply:(x,b)=>b===G && new Response('',{status:404})}
  ]) {
    fake(rows,options);
    const job = await WeatherArchive.read(T);
    const b = inspect(job,1,T);
    assert.equal(job.cloud,null);
    assert.deepEqual([...b.subarray(-12,-4)],[27,0,255,255,255,255,255,1]);
  }
  fake(rows,{radar:drop});
  const job = await WeatherArchive.read(T);
  const b = inspect(job,4,T);
  assert.equal(job.radar,null);
  assert.deepEqual([...b.subarray(-12,-4)],[255,255,255,100,255,255,255,100]);
  fake(rows,{radar:drop,goes:drop});
  await assert.rejects(WeatherArchive.read(T),/verify/);

  fake(rows,{
    radar:async()=>({rate:new Uint16Array(N).fill(65535),requests:1,bytes:1}),
    goes:async()=>({cloud:new Uint8Array(N).fill(255),center:new Uint8Array(N),requests:1,bytes:1})
  });
  await assert.rejects(WeatherArchive.read(T),/No usable/);

  const active = new AbortController();
  fake(rows,{goes:async signal=>{
    active.abort();
    signal.throwIfAborted();
  }});
  await assert.rejects(WeatherArchive.read(T,{signal:active.signal}),{name:'AbortError'});
  const pending = new AbortController();
  fake(rows,{reply:(x,b,{signal})=>new Promise((resolve,reject)=>{
    signal.addEventListener('abort',()=>reject(signal.reason),{once:true});
    queueMicrotask(()=>pending.abort());
  })});
  await assert.rejects(WeatherArchive.read(T,{signal:pending.signal}),{name:'AbortError'});
}

async function timeout() {
  const {setTimeout,clearTimeout} = global;
  let fire, cleared = 0;
  global.setTimeout = (fn,ms) => {assert.equal(ms,30000); fire=fn; return 123;};
  global.clearTimeout = id => {assert.equal(id,123); cleared++;};
  const goes = signal => new Promise((resolve,reject)=>{
    signal.addEventListener('abort',()=>reject(signal.reason),{once:true});
    queueMicrotask(fire);
  });
  try {
    fake([mask(T-81000)],{goes});
    await assert.rejects(WeatherArchive.read(T),{name:'TimeoutError'});
    fake([rate(T),mask(T-81000)],{goes});
    const partial = await WeatherArchive.read(T);
    assert.equal(partial.mask,1);
    assert.equal(cleared,2);
  } finally {
    global.setTimeout = setTimeout;
    global.clearTimeout = clearTimeout;
  }
}

async function suite([archive,...dirs]) {
  const clock = Date.now, monotonic = performance.now.bind(performance);
  Date.now = ()=>wall;
  Object.defineProperty(performance,'now',{value:()=>elapsed,configurable:true});
  elapsed = 0;
  let calls = 0;
  global.fetch = () => {calls++; throw new Error('unexpected network');};
  require('../web/weather/archive.js');
  assert.equal(calls,0);
  await clocks();
  await refusals();
  await timeout();
  console.log('NOAA worker: acquisition, publication, receipt, expiry, missing data, XML, limits and abort passed.');
  Object.defineProperty(performance,'now',{value:monotonic});
  if (archive) await parity(archive,dirs);
  Date.now = clock;
}

if (isMainThread) {
  const worker = new Worker(__filename,{workerData:process.argv.slice(2)});
  worker.once('exit',status=>{process.exitCode=status;});
} else {
  suite(workerData).catch(e=>{console.error(e);process.exitCode=1;});
}
