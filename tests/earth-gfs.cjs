'use strict';
// No network. Use a synthetic constant field and, optionally, local copies
// of the three public GRIB ranges listed in earth_cloud_inputs.txt.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const crypto = require('node:crypto');
const vm = require('node:vm');
const code = readFileSync(join(__dirname,'../web/earth/gfs.js'),'utf8');
const source = {self:{},Date,Math,Uint8Array,TextDecoder};
const {cycleAt,record,decodeCloud,packet,read,currentCloud} = vm.runInNewContext(
  code+'\n({cycleAt,record,decodeCloud,packet,read,currentCloud})',source);
const sha = data=>crypto.createHash('sha256').update(data).digest('hex');

function fixture(date,lead) {
  // A single group with zero residuals and two initial values of 52.5%.
  const b=Buffer.alloc(217);
  const set=(i,x)=>b.writeUInt32BE(x,i);
  b.write('GRIB'); b[7]=2; set(12,b.length); b.write('7777',b.length-4);
  for (const [i,s,n] of [[16,1,21],[37,3,72],[109,4,34],[143,5,49],[192,6,6],[198,7,15]]) {
    set(i,n); b[i+4]=s;
  }
  b[22]=7; b.writeUInt16BE(+date.slice(0,4),28);
  b[30]=+date.slice(4,6); b[31]=+date.slice(6,8); b[32]=+date.slice(8);
  set(43,1038240); set(67,1440); set(71,721); set(79,0xffffffff);
  set(83,90000000); set(92,0x80000000+90000000); set(96,359750000);
  set(100,250000); set(104,250000);
  b[118]=6; b[119]=1; b[126]=1; set(127,lead); b[131]=10; b[137]=255;
  set(148,1038240); b[153]=3; b[161]=1; b[162]=12; b[164]=1; set(174,1);
  b[179]=4; b[183]=1; b[184]=1; set(185,1038240); b[189]=8; b[190]=2; b[191]=2;
  b[197]=255; b.writeUInt16BE(525,203); b.writeUInt16BE(525,205);
  const step=lead ? lead+' hour fcst' : 'anl';
  const index='636:5000:d='+date+':TCDC:entire atmosphere:'+step+':\n637:5217:d='+date+':other:\n';
  return {index,b};
}
module.exports = {fixture,cycleAt,packet};

async function check(cache) {
  const when=1798546589, run=cycleAt(when);
  assert.deepEqual([run.date,run.lead,run.valid],['2026122906',6,1798545600]);
  for (let i=0; i<1440; i++) {
    const t=when+i*60, choice=cycleAt(t);
    assert(choice.valid<=t && choice.valid+3600>t && choice.cycle%21600===0);
    assert(choice.lead>=3 && choice.lead<=9 && t-choice.cycle>=12600);
  }
  const {index,b}=fixture(run.date,run.lead);
  const span=record(index,run);
  assert.equal(span.first,5000);
  assert.equal(span.length,b.length);
  for (const bad of [index+index,index.replace('5217','4999'),index.replace('5217','9000000'),
    index.replace('6 hour','0-6 hour ave'),index.replace('entire atmosphere','low cloud layer')]) {
    assert.throws(()=>record(bad,run));
  }
  const field=decodeCloud(b,run.cycle,6);
  assert(field.every(v=>v===52));
  assert.throws(()=>decodeCloud(b,run.cycle,5));
  assert.throws(()=>decodeCloud(b,run.cycle-21600,6));
  for (const offset of [0,7,15,21,67,83,108,118,119,131,153,161,165,174,178,188,191,197,202,203,214]) {
    const damaged=Buffer.from(b);
    damaged[offset]^=128;
    assert.throws(()=>decodeCloud(damaged,run.cycle,6),/field/,'byte '+offset);
  }
  assert.throws(()=>packet(field,run,run.valid-1,run.cycle));
  assert.throws(()=>packet(field,run,run.valid+3600,run.cycle));
  assert.throws(()=>packet(field,run,when,when+1));
  assert.throws(()=>packet(field,run,when,run.cycle-1));
  const headers={'Last-Modified':new Date(1000*run.valid).toUTCString(),'Content-Length':String(b.length)};
  const response=(bytes,status=206,extra={})=>async()=>new Response(bytes,{status,headers:{...headers,...extra}});
  source.fetch=response(b);
  assert.equal((await read('local',null,run,when,span)).bytes.length,b.length);
  for (const fake of [response(b,200),response(b.subarray(1)),response(Buffer.alloc(b.length+1)),
    response(b,206,{'Last-Modified':new Date((when+2)*1000).toUTCString()}),
    response(b,206,{'Content-Range':'bytes 100-316/40000'})]) {
    source.fetch=fake;
    await assert.rejects(read('local',null,run,when,span));
  }
  // An unpublished cycle can use the preceding run for the same valid hour.
  const fixed=1707170160, earlier=cycleAt(fixed,true);
  const alternate=fixture(earlier.date,earlier.lead);
  source.Date=class extends Date {static now(){return fixed*1000;}};
  const calls=[];
  source.fetch=async (url,options)=>{
    calls.push(url);
    assert.equal(options.credentials,'omit');
    assert.equal(options.referrerPolicy,'no-referrer');
    assert.equal(options.redirect,'error');
    if (calls.length===1) return new Response(null,{status:404});
    const index=url.endsWith('.idx');
    const body=index ? alternate.index : alternate.b;
    return new Response(body,{status:index ? 200 : 206,headers:{
      'Last-Modified':new Date((fixed-1200)*1000).toUTCString(),'Content-Length':String(body.length)}});
  };
  const older=await currentCloud(new AbortController().signal);
  assert.equal(calls.length,3);
  assert.equal(older.valid,1707166800);
  assert.equal(older.cycle,1707134400);
  assert(older.data.subarray(64,-4).every(v=>v===52));
  if (cache) {
    // Expected grid SHA-256 from the independent GDAL / NumPy producer.
    for (const [name,cycle,lead,hash] of [
      ['20240205-18-003',1707156000,3,'ba18df48a7c155add3f55f93248fa28773af4d6cdf21c1220fd1610a7a932932'],
      ['20240212-18-003',1707760800,3,'0c732ee5b0eec8b2df7613744af319caae07f0596709b8f3c30b0768bcf23524'],
      ['20261229-06-005',1798524000,5,'2014234f5d7277bc2364685e83d5db8dfdbfbbf6e4b8ac4953f99e845270066f']]) {
      const raw=readFileSync(join(cache,name+'.grib2'));
      assert.equal(sha(decodeCloud(raw,cycle,lead)),hash);
    }
  }
  console.log('GFS geometry, clocks, lengths, range and field guards passed.',cache?'3 GDAL references matched.':'');
}
if (require.main===module) check(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
