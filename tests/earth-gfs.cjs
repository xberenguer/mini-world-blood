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
const {cycleAt,record,decodeCloud,packet,read,hourCloud} = vm.runInNewContext(
  code+'\n({cycleAt,record,decodeCloud,packet,read,hourCloud})',source);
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
  b[118]=6; b[119]=1; b[122]=lead ? 96 : 81; b[126]=1; set(127,lead); b[131]=10; b[137]=255;
  set(148,1038240); b[153]=3; b[161]=1; b[162]=12; b[164]=1; set(174,1);
  b[179]=4; b[183]=1; b[184]=1; set(185,1038240); b[189]=8; b[190]=2; b[191]=2;
  b[197]=255; b.writeUInt16BE(525,203); b.writeUInt16BE(525,205);
  const step=lead ? lead+' hour fcst' : 'anl';
  const index='636:5000:d='+date+':TCDC:entire atmosphere:'+step+':\n637:5217:d='+date+':other:\n';
  return {index,b};
}
module.exports = {fixture,cycleAt,packet};

async function check(cache,history) {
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
  for (const offset of [0,7,15,21,67,83,108,118,119,122,131,153,161,165,174,178,188,191,197,202,203,214]) {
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
  const older=await hourCloud(new AbortController().signal,fixed);
  assert.equal(calls.length,3);
  assert.equal(older.valid,1707166800);
  assert.equal(older.cycle,1707134400);
  assert(older.data.subarray(64,-4).every(v=>v===52));
  assert.equal(older.archive,false);
  assert.equal(Buffer.from(older.data.subarray(0,4)).toString(),'ECL1');
  // Archived analyses are normally posted after their UTC hour. Validate
  // both postings and keep the explicit selection distinct from retrieval.
  const now=1798546589, send=t=>hourCloud(new AbortController().signal,t);
  const first=1616414400;
  source.Date=class extends Date {static now(){return now*1000;}};
  for (const [request,date,lead] of [
    [first,'2021032212',0],[first+7199,'2021032212',1],
    [1672531199,'2022123118',5],[1672531200,'2023010100',0],
    [1709164800,'2024022900',0],[1709251199,'2024022918',5],
    [1709251200,'2024030100',0],[fixed,'2024020518',3],
    [1798545599,'2026122906',5],[now,'2026122906',6]]) {
    const selected=cycleAt(request,false,request<1798545600);
    assert.equal(selected.date,date);
    assert.equal(selected.lead,lead);
    const field=fixture(date,lead);
    const seen=[];
    source.fetch=async (url,options)=>{
      const path='https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.'+date.slice(0,8)+'/'+
        date.slice(8)+'/atmos/gfs.t'+date.slice(8)+'z.pgrb2.0p25.f00'+lead;
      const index=!seen.length;
      assert.equal(url,path+(index ? '.idx' : ''));
      assert.equal(options.headers.Range,index ? undefined : 'bytes=5000-5216');
      seen.push(url);
      const bytes=index ? field.index : field.b;
      return new Response(bytes,{status:index ? 200 : 206,headers:{
        'Last-Modified':new Date((selected.cycle+(index ? 13203 : 13200))*1000).toUTCString(),
        'Content-Length':String(bytes.length)}});
    };
    const result=await send(request);
    assert.equal(seen.length,2);
    assert.equal(result.cycle,selected.cycle);
    assert.equal(result.valid,Math.floor(request/3600)*3600);
    assert.equal(result.archive,request!==now);
    const header=Buffer.from(result.data);
    assert.equal(header.subarray(0,4).toString(),result.archive ? 'ECR1' : 'ECL1');
    assert.deepEqual(Array.from({length:8},(_,i)=>header.readUInt32LE(32+4*i)),
      [request,result.valid,result.valid+3600,selected.cycle,result.arrival,
        result.archive ? 2 : 1,result.archive ? now : 0,result.archive ? result.indexed : 0]);
    if (result.archive) {
      assert.throws(()=>packet(field.b,selected,request,result.arrival,now,result.indexed));
      const cells=result.data.subarray(64,-4);
      assert.throws(()=>packet(cells,selected,request,now+1,now,result.indexed));
      assert.throws(()=>packet(cells,selected,request,result.arrival,now,now+1));
      assert.throws(()=>packet(cells,selected,request,result.arrival,result.valid+3599,result.indexed));
      if (!lead) assert.throws(()=>packet(cells,selected,request,result.arrival));
    }
  }
  let failures=0;
  source.fetch=async ()=>{failures++;return new Response(null,{status:404});};
  for (const bad of [first-1,0,NaN,now+1,now-.5,'now']) await assert.rejects(send(bad));
  assert.equal(failures,0);
  await assert.rejects(send(first));
  assert.equal(failures,1);
  await assert.rejects(send(fixed));
  assert.equal(failures,3);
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
  if (history) {
    // Instantaneous 0.25 degree messages. Decode each saved range without
    // downloading anything. Hashes are of the rotated GDAL percentage grid.
    for (const [name,cycle,lead,hash] of [
      ['20210322-12-000',1616414400,0,'5b729c61bec7df617d313985ee4b5943661fc2881403d149e9707c2dd94ac63a'],
      ['20210322-12-001',1616414400,1,'094108fc640d8f8d471107e55a08f8efa53a15bdb5898567835242cacb1cc89f'],
      ['20221231-18-005',1672509600,5,'3c781292e6653f31a382bbbad9273ffe69b9e3372e26981a6277219b08164f98'],
      ['20240101-00-000',1704067200,0,'c9bafe099399612d5889cd0a85838ed8e05edc581541bd7fc416ebcc79dfb515'],
      ['20240229-00-000',1709164800,0,'37b6b970c4c393ca5f83c50c225a1efd6e1613d6dce32ca27cfb822f182353a8'],
      ['20250916-18-001',1758045600,1,'b038b543ef70a8cbc07dd27003a4f0c87dd5c85b9c44ddf81391efc01e9cb26c'],
      ['20260618-00-000',1781740800,0,'6dda34bc4e4665df79e28ad576e4b51b4ac0d4b4e4c269c45a0b3368783faf23']]) {
      const raw=readFileSync(join(history,name+'.grib2'));
      assert.equal(sha(decodeCloud(raw,cycle,lead)),hash);
    }
  }
  console.log('GFS geometry, clocks, lengths, range and field guards passed.',
    cache?'3 pinned GDAL references matched.':'',history?'7 archive GDAL references matched.':'');
}
if (require.main===module) check(process.argv[2],process.argv[3]).catch(e=>{console.error(e);process.exitCode=1;});
