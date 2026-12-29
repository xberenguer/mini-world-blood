'use strict';
// Always offline. Compare a native range walk and all 122,880 pairs
// with the browser. Pass the test executable and optional cache folders.
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {existsSync,readFileSync,writeFileSync,mkdtempSync,rmSync}=require('node:fs');
const {spawnSync}=require('node:child_process');
const {basename,dirname,join,resolve}=require('node:path');
const fixture=require('./weather-goes-fixture.cjs');
require('../web/weather/region-grid.js');
require('../web/weather/goes.js');

const exe=resolve(process.argv[2]), dirs=process.argv.slice(3);
const sites=GoesMask.cells();
const tmp=mkdtempSync(join(dirname(exe),'native-goes-'));
const path=join(tmp,'range-case.bin');
function words(...v) {
  const b=Buffer.alloc(4*v.length);
  v.forEach((x,i)=>b.writeUInt32LE(x,4*i));
  return b;
}

async function compare({source,raw},label,valid) {
  const pieces=[];
  let total=0;
  global.fetch=async (url,{headers})=>{
    assert.equal(url,'https://noaa-goes18.s3.amazonaws.com/'+source.key);
    const [,a,b]=headers.Range.match(/^bytes=(\d+)-(\d+)$/).map(Number);
    const n=b-a+1;
    assert(n>0 && n<=131072 && b<raw.length);
    total+=n;
    assert(total<=220000 && pieces.length<24);
    const bytes=raw.subarray(a,b+1);
    pieces.push(words(a,n),bytes);
    return new Response(bytes,{status:206,headers:{
      'Content-Length':String(n),'Last-Modified':new Date(source.arrival*1000).toUTCString()}});
  };
  const parts=[];
  if (valid) {
    const {cloud,center}=await GoesMask.read(source,sites);
    parts.push(cloud,center,...pieces);
  } else {
    await assert.rejects(GoesMask.read(source,sites));
    parts.push(raw);
  }
  const header=words(source.size,source.arrival,source.observed,valid ? pieces.length/2 : 0);
  writeFileSync(path,Buffer.concat([header,Buffer.from(source.key,'ascii'),...parts]));
  const run=spawnSync(exe,[path],{timeout:5000,encoding:'utf8'});
  assert.equal(run.status,0,label+' native exit '+run.status+' '+(run.error || run.stderr));
  return total;
}

async function test() {
  for (const legacy of [false,true]) {
    for (const damage of ['', 'missing','quality','clear','checksum','satellite','time',
      'longitude','axis','filter','class','offset','coordinate','stream','inflate','budget']) {
      const item=fixture({legacy,index:sites[0],damage});
      await compare(item,(legacy?'legacy ':'current ')+(damage||'normal'),
        ['','missing','quality','clear'].includes(damage));
    }
  }
  console.log('Native GOES matches browser for both layouts, regional queries, clear, missing and malformed inputs.');
  if (!dirs.length) return;
  let scans=0,smallest=Infinity,largest=0;
  for (const line of readFileSync(join(__dirname,'../tools/weather/mojave_events.txt'),'utf8').split('\n')) {
    const [mode,stamp,arrival,length,digest,key]=line.split(/\s+/);
    if (!key?.startsWith('ABI-L2-ACMC/')) continue;
    const file=dirs.map(d=>join(d,basename(key))).find(existsSync);
    if (!file && mode==='published') continue;
    assert(file,'Missing '+key);
    const raw=readFileSync(file);
    assert.equal(createHash('sha256').update(raw).digest('hex'),digest);
    const [,y,d,h,m,s]=key.match(/_e(\d{4})(\d{3})(\d\d)(\d\d)(\d\d)\d_c/).map(Number);
    const source={key,arrival:+arrival,observed:Date.UTC(y,0,d,h,m,s)/1000,size:+length};
    const bytes=await compare({source,raw},stamp,true);
    smallest=Math.min(smallest,bytes);
    largest=Math.max(largest,bytes);
    scans++;
  }
  assert(scans===18 || scans===19);
  console.log('Native GOES matched',scans,'archived scans,',scans*sites.length,
    'sites and all requested ranges,',smallest,'to',largest,'bytes.');
}

test().catch(e=>{console.error(e);process.exitCode=1;})
  .finally(()=>rmSync(tmp,{recursive:true,force:true}));
