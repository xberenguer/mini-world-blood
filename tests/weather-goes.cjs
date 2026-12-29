'use strict';
// Always offline. The worker exercises the same implementation as the browser.
const assert = require('node:assert/strict');
const {readFileSync,existsSync} = require('node:fs');
const {join,basename} = require('node:path');
const {createHash} = require('node:crypto');
const {Worker,isMainThread,workerData} = require('node:worker_threads');
const fixture = require('./weather-goes-fixture.cjs');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const root = join(__dirname,'..');

function transport({raw,source}, options={}) {
  const count = {bytes:0, requests:0};
  global.fetch = async (url,config) => {
    assert.equal(url, 'https://noaa-goes18.s3.amazonaws.com/'+source.key);
    assert.equal(config.credentials,'omit');
    assert.equal(config.redirect,'error');
    assert.equal(config.referrerPolicy,'no-referrer');
    assert.equal(config.cache,'no-store');
    assert.deepEqual(Object.keys(config.headers),['Range']);
    const [lo,hi]=config.headers.Range.slice(6).split('-').map(Number);
    const len=hi-lo+1;
    count.bytes+=len;
    assert(++count.requests<=12 && count.bytes<=220000);
    assert(0<=lo && lo<=hi && hi<raw.length && len<=131072);
    const headers={'Content-Length':String(len),'Last-Modified':new Date(source.arrival*1000).toUTCString()};
    if (!options.hidden) headers['Content-Range']='bytes '+lo+'-'+hi+'/'+raw.length;
    if (options.controller) {
      assert.equal(config.signal,options.controller.signal);
      options.controller.abort();
    }
    const end=hi+1+(options.delta||0);
    return new Response(raw.subarray(lo,end),{status:options.status||206,headers:{...headers,...options.headers}});
  };
  return count;
}

async function offline() {
  global.fetch = () => assert.fail('unexpected request');
  require('../web/weather/region-grid.js');
  require('../web/weather/goes.js');
  const sites=GoesMask.cells();
  assert.equal(sites.length,384*320);
  const little=Buffer.alloc(2*sites.length);
  for(let i=0;i<sites.length;i++) little.writeUInt16LE(sites[i],i*2);
  // GDAL raster transform and pyproj inverse, all centres including projection boundaries.
  assert.equal(sha(little),'6e648fdb4e8690b53cdfa4d738552099800dd9ba87769e34aea0d45d382f8beb');
  const index=sites[0];
  const f=fixture({index});
  const {source}=f;
  const invalid=[{size:1},{size:2**24+1},{arrival:17},{arrival:NaN},{observed:source.observed+1}];
  for(const [a,b] of [['ACMC','CODC'],['M6','M4'],['G18','G17'],['/21/','/22/'],
    ['_s20240362','_s20240372'],['_e20240362153','_e20240362159'],
    ['_e20240362153','_e20240362149'],['_c20240362154','_c20240362152'],
    ['.nc','.nc?extra=1'],['.nc','.nc/../../other']]) invalid.push({key:source.key.replace(a,b)});
  invalid.push({key:source.key.replaceAll('2024','2022')});
  for (const bad of invalid) await assert.rejects(GoesMask.read({...source,...bad},sites),/GOES-18/);
  await assert.rejects(GoesMask.read(source,sites.slice(1)),/site count/);
  await assert.rejects(GoesMask.read(source,new Uint16Array(sites.length)),/site outside/);
  const controller=new AbortController();
  controller.abort();
  await assert.rejects(GoesMask.read(source,sites,{signal:controller.signal}),{name:'AbortError'});
  for (const legacy of [true,false]) {
    for (const damage of ['', 'quality', 'missing']) {
      const mock=fixture({legacy,index,damage});
      const meter=transport(mock,{hidden:legacy});
      const v=await GoesMask.read(source,sites);
      assert.equal(v.cloud.length,122880);
      assert.equal(v.center.length,122880);
      assert.equal(v.bytes,meter.bytes);
      assert.equal(v.requests,meter.requests);
      assert.equal(v.cloud[0],damage?255:88); // 7 cloudy + 1 clear + 1 rejected quality
      assert.equal(v.center[0],damage?0:1);
      assert(v.cloud.includes(100));
    }
  }
  transport(fixture({index,damage:'clear'}));
  const clear=await GoesMask.read(source,sites);
  assert.equal(clear.cloud[0],0);
  assert.equal(clear.center[0],1);
  const large=fixture({index,damage:'budget'});
  const used=transport(large);
  await assert.rejects(GoesMask.read(large.source,sites),/range budget/);
  assert(used.bytes<=220000);
  for(const damage of ['checksum','satellite','time','longitude','axis','filter','class','offset','coordinate','stream','inflate']) {
    transport(fixture({index,damage}));
    await assert.rejects(GoesMask.read(source,sites),undefined,damage);
  }
  for(const option of [{status:200},{status:416},{delta:1},{delta:-1},{headers:{'Content-Length':'1'}},
    {headers:{'Content-Range':'bytes 2-18001/240000'}},{headers:{'Content-Encoding':'gzip'}},
    {headers:{'Last-Modified':new Date(0).toUTCString()}}]) {
    const meter=transport(f,option);
    await assert.rejects(GoesMask.read(source,sites));
    assert.equal(meter.requests,1);
  }
  const active=new AbortController();
  transport(f,{controller:active});
  await assert.rejects(GoesMask.read(source,sites,{signal:active.signal}),{name:'AbortError'});
  console.log('GOES-18 worker: projection, both metadata layouts, quality, bounds and transport passed.');
  return sites;
}

async function archive(sites, path, dirs) {
  const snapshots=readFileSync(path);
  assert.equal(sha(snapshots),'5eaed202f5392b78bddf1af6cb11b1e8b88dc827ffb712848182751388a65bd8');
  const lines=readFileSync(join(root,'tools/weather/mojave_events.txt'),'utf8').trim().split('\n');
  let checked=0, least=Infinity, most=0;
  for (const line of lines) {
    const [mode,stamp,published,length,digest,key]=line.split(/\s+/);
    if (!key?.startsWith('ABI-L2-ACMC/')) continue;
    const file=dirs.map(d=>join(d,basename(key))).find(existsSync);
    if (mode==='published' && !file) continue;
    assert(file,'missing '+key);
    const raw=readFileSync(file);
    assert.equal(sha(raw),digest);
    const source={key,arrival:+published,size:+length};
    transport({raw,source},{hidden:true});
    const {cloud,center,bytes}=await GoesMask.read(source,sites);
    least=Math.min(least,bytes); most=Math.max(most,bytes);
    if (mode==='published') {
      // Separate 2026 Python sample outside the 90-scan web archive.
      assert.equal(sha(cloud),'5345bbcaceafd6872ce4e41ec14076df4c1f8d80ace482cc1561d393fce57e74');
      assert.equal(sha(center),'4fed6d0703bd075866d30d82be310e919f43ac57e1fff8b50d6d313b0d0512b5');
    } else {
      const row=checked*983172;
      assert.equal(snapshots.readUInt32LE(row+36),+stamp);
      for(let i=0;i<sites.length;i++) {
        const p=row+128+8*i;
        assert.equal(cloud[i],snapshots[p+3]);
        assert.equal(center[i],snapshots[p+7]>>5);
      }
    }
    checked++;
  }
  assert(checked===90 || checked===91);
  console.log('GOES-18 offline parity:',checked,'scans,',checked*sites.length,'sites,',least,'to',most,'bytes.');
}

if (isMainThread) {
  const worker=new Worker(__filename,{workerData:process.argv.slice(2)});
  worker.once('exit',status=>{process.exitCode=status;});
} else {
  offline().then(sites=>workerData.length && archive(sites,workerData[0],workerData.slice(1)))
    .catch(error=>{console.error(error);process.exitCode=1;});
}
