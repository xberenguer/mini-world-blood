'use strict';
// Offline synthetic rate grid, plus optional SHA-pinned NOAA objects.
const assert = require('node:assert/strict');
const {Worker,isMainThread,workerData} = require('node:worker_threads');
const {readFileSync,existsSync} = require('node:fs');
const {join,basename} = require('node:path');
const {createHash} = require('node:crypto');
const {Readable} = require('node:stream');
const {createDeflate,gzipSync,crc32} = require('node:zlib');

const sha = b => createHash('sha256').update(b).digest('hex');
const key = 'CONUS/PrecipRate_00.00/20240205/MRMS_PrecipRate_00.00_20240205-215600.grib2.gz';
const arrival = 1707170336;
const cat = (...a) => Buffer.concat(a);
function word(n) {
  const b=Buffer.alloc(4);
  b.writeUInt32BE(n);
  return b;
}
function chunk(type,data) {
  const b=cat(Buffer.from(type),data);
  return cat(word(data.length),b,word(crc32(b)));
}

// Distinct values on adjacent cells. Exercise byte carries, both negative
// sentinels, a measured zero, and values above the displayable range.
function* rows(fault) {
  const blank=Buffer.alloc(14001);
  let last=blank;
  for (let y=0; y<3500; y++) {
    if (y===3499 && fault==='short') break;
    if (y===3499 && fault==='filter') {yield Buffer.from([5]);yield blank.subarray(1);continue;}
    if (y<1857 || y>=2147) {yield blank;continue;}
    const b=Buffer.alloc(14001);
    for (let col=0; col<428; col++) {
      const i=428*(y-1857)+col;
      const sample=i%191===0?0:i%181===0?20:i%167===0?30:i%163===0?6584:31+i*37%6400;
      b.writeUInt16BE(sample,1+2*(1099+col));
    }
    const filter=y%5;
    const line=Buffer.from(b);
    line[0]=filter;
    for(let i=1;i<b.length;i++) {
      const a=i>2?b[i-2]:0, up=last[i], c=i>2?last[i-2]:0;
      const p=a+up-c, da=Math.abs(p-a), db=Math.abs(p-up), dc=Math.abs(p-c);
      const paeth=da<=db && da<=dc?a:db<=dc?up:c;
      line[i]-=[0,a,up,(a+up)>>1,paeth][filter];
    }
    yield line;
    last=b;
  }
  if (fault==='long') yield Buffer.from([0]);
}

async function field(fault='') {
  const compressed=[];
  for await (const b of Readable.from(rows(fault)).pipe(createDeflate())) compressed.push(b);
  const idat=Buffer.concat(compressed);
  const header=cat(word(7000),word(3500),Buffer.from([16,0,0,0,0]));
  const png=[Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header)];
  for(let p=0;p<idat.length;p+=8192) png.push(chunk('IDAT',idat.subarray(p,p+8192)));
  png.push(chunk('IEND',Buffer.alloc(0)));
  const g=cat(Buffer.alloc(175),...png,Buffer.from('7777'));
  g.write('GRIB');
  g[6]=209; g[7]=2;
  g.writeUInt32BE(g.length,12);
  for (const [p,id,size] of [[16,1,21],[37,3,72],[109,4,34],[143,5,21],[164,6,6],[170,7,g.length-174]]) {
    g.writeUInt32BE(size,p); g[p+4]=id;
  }
  for (const [p,n] of [[43,24500000],[53,6367470],[58,6378160],[63,6356775],[67,7000],
    [71,3500],[75,1],[79,1000000],[83,54995000],[87,230005000],[92,20005001],
    [96,299994998],[100,10000],[104,10000],[148,24500000]]) g.writeUInt32BE(n,p);
  g.set([0,161,0,0,255,1,3,7,232,2,5,21,56,0,2,7],21);
  g[51]=2;g[52]=g[57]=g[62]=1;g[91]=48;
  g.set([6,1,8,0,97],118);g[131]=102;g[137]=255;g[138]=1;
  g[153]=41;g.writeFloatBE(-30,154);g[161]=1;g[162]=16;g[169]=255;
  return g;
}

function mock(gz,source,options={}) {
  let calls=0;
  global.fetch=async (url,params)=>{
    assert.equal(++calls,1);
    assert.equal(url,'https://noaa-mrms-pds.s3.amazonaws.com/'+source.key);
    assert.equal(params.credentials,'omit');
    assert.equal(params.redirect,'error');
    assert.equal(params.referrerPolicy,'no-referrer');
    assert.equal(params.cache,'no-store');
    if (options.controller) {
      assert.equal(options.controller.signal,params.signal);
      options.controller.abort();
    }
    return new Response(gz,{status:options.status||200,headers:{
      'Content-Length':String(source.size),'Last-Modified':new Date(source.arrival*1000).toUTCString(),
      ...options.headers
    }});
  };
  return ()=>calls;
}

async function synthetic() {
  global.fetch=()=>assert.fail('unexpected network request');
  require('../web/weather/region-grid.js');
  require('../web/weather/mrms.js');
  const g=await field(), gz=gzipSync(g);
  const source={key,arrival,size:gz.length,observed:1707170160};
  for(const bad of [{size:5},{size:4*1024*1024},{arrival:12},{observed:17},
      {key:key.replace('/20240205/','/20240204/')},{key:basename(key).replace('20240205','20240231')},
      {key:key.replace('215600','240000')},{key:key+'?x=1'},{key:key.replaceAll('PrecipRate','Other')}]) {
    await assert.rejects(MrmsRate.read({...source,...bad}),/MRMS:/);
  }
  const cancelled=new AbortController();
  cancelled.abort();
  await assert.rejects(MrmsRate.read(source,{signal:cancelled.signal}),{name:'AbortError'});
  for(const name of [key,basename(key)]) {
    const calls=mock(gz,source);
    const {rate,bytes,requests}=await MrmsRate.read({...source,key:name});
    assert.equal(calls(),1);
    assert.equal(requests,1);
    assert.equal(bytes,gz.length);
    assert.equal(rate.length,122880);
    assert.equal(rate.filter(x=>x===65535).length,1327);
    assert.equal(rate.filter(x=>x===65534).length,763);
    assert.equal(rate.filter(x=>x===0).length,714);
    // Expected from independent GDAL/pyproj site indices and the pattern in rows().
    const little=Buffer.alloc(rate.byteLength);
    rate.forEach((v,i)=>little.writeUInt16LE(v,i*2));
    assert.equal(sha(little),'876bfda58cde90bc43d96ca35785c8ac516b8692afbc5e441e7105379fc53de4');
  }
  const controller=new AbortController();
  mock(gz,source,{controller});
  await assert.rejects(MrmsRate.read(source,{signal:controller.signal}),{name:'AbortError'});
  for(const options of [{status:206},{status:404},{headers:{'Content-Length':'1'}},
    {headers:{'Last-Modified':new Date(0).toUTCString()}},{headers:{'Content-Encoding':'gzip'}}]) {
    mock(gz,source,options);
    await assert.rejects(MrmsRate.read(source));
  }
  for(const wrong of [gz.subarray(1),cat(gz,Buffer.from([1]))]) {
    mock(wrong,source);
    await assert.rejects(MrmsRate.read(source));
  }
  async function reject(b) {
    const changed={...source,size:b.length};
    mock(b,changed);
    await assert.rejects(MrmsRate.read(changed));
  }
  for(const p of [0,6,7,15,21,31,36,67,83,96,108,119,130,153,154,161,162,169,174,181,202,220,g.length-1]) {
    const b=Buffer.from(g); b[p]^=1;
    await reject(gzipSync(b));
  }
  for(const p of [0,gz.length-5,gz.length-1]) {
    const b=Buffer.from(gz); b[p]^=1;
    await reject(b);
  }
  for (const fault of ['short','long','filter']) await reject(gzipSync(await field(fault)));
  console.log('MRMS worker: all five predictors, projection, rate limits, stream integrity and transport passed.');
}

async function archive(path,dirs) {
  const all=readFileSync(path);
  assert.equal(sha(all),'a2c743d4800ad20c7c9e79a97f87dd22c673fce5d9e6b6d72d2d3002004b58b6');
  const lines=readFileSync(join(__dirname,'../tools/weather/mojave_events.txt'),'utf8').trim().split('\n');
  let n=0;
  for(const line of lines) {
    const [mode,t,stamp,length,hash,key]=line.split(/\s+/);
    if (!key?.startsWith('CONUS/PrecipRate_00.00/')) continue;
    const file=dirs.map(d=>join(d,basename(key))).find(existsSync);
    if (!file && mode==='published') continue;
    assert(file,'missing '+key);
    const b=readFileSync(file);
    assert.equal(sha(b),hash);
    const source={key,size:+length,arrival:+stamp};
    mock(b,source);
    const {rate}=await MrmsRate.read(source);
    if (mode==='published') {
      const little=Buffer.alloc(rate.byteLength);
      rate.forEach((v,i)=>little.writeUInt16LE(v,i*2));
      assert.equal(sha(little),'903c62bca53aa1dcb07c83ae45c9440a45ecc54e0320e94878b2350220049a5e');
    } else {
      const p=n*983172;
      assert.equal(all.readUInt32LE(p+36),+t);
      for(let i=0;i<rate.length;i++) assert.equal(rate[i],all.readUInt16LE(p+128+8*i));
    }
    n++;
  }
  assert(n===96 || n===97);
  console.log('MRMS offline parity:',n,'scans,',n*122880,'rates.');
}

if (isMainThread) {
  const worker=new Worker(__filename,{workerData:process.argv.slice(2)});
  worker.once('exit',status=>{process.exitCode=status;});
} else {
  synthetic().then(()=>workerData.length && archive(workerData[0],workerData.slice(1)))
    .catch(error=>{console.error(error);process.exitCode=1;});
}
