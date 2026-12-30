'use strict';
// Same camera, UTC and printable output as the native --earth-view.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const printable = require('./printable.cjs');
const page = process.argv[2], html=fs.readFileSync(page,'utf8');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
assert.equal(html.match(/<script id="host" type="text\/plain">([\s\S]*?)<\/script>/)[1],
  read('../web/earth/worker.js'));
const barcelona=[], files=[], archives=new Map(), requests=[], states=[];
const fields=/<script type="application\/octet-stream" (data-size|data-barcelona="(\d+)" data-bytes)="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([^<]*)<\/script>/g;
for(const [,,slot,size,digest,name,body] of html.matchAll(fields)) {
  const file={size:+size,digest};
  if(name) {
    file.href='https://example.invalid/earth/'+name+'.gz';
    archives.set(file.href,{name,slot:+slot});
  } else file.bytes=Buffer.from(body,'base64');
  if(slot) barcelona.push({...file,slot:+slot});
  else files.push(file);
}
assert.deepEqual(barcelona.map(b=>b.slot),[11,12]);
globalThis.fetch=async(url,{signal,...opts})=>{
  assert.deepEqual(opts,{mode:'same-origin',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const {name,slot}=archives.get(url.href);
  if(slot) {
    assert(signal instanceof AbortSignal);
    requests.push(slot);
  }
  const bytes=fs.readFileSync(path.join(path.dirname(page),name+'.gz'));
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),name);
  return new Response(bytes);
};
globalThis.self=globalThis;
if(!globalThis.crypto) globalThis.crypto=crypto.webcrypto;
let packet;
globalThis.postMessage=out=>{
  if(out.kind==='barcelona') states.push([out.slot,out.state]);
  else packet=out;
};
async function ask(data,kind) {
  packet=undefined;
  await self.onmessage({data});
  assert.equal(packet?.kind,kind,packet?.message);
  return packet;
}
async function check(){
  require('../web/earth/worker.js');
  await ask({kind:'start',files,barcelona},'ready');
  assert.equal(states.length,0);
  const rows=read('earth-barcelona-frames.txt').trim().split('\n').map(s=>s.split(' '));
  for(const [name,time,y,x,z,expected] of [...rows,...rows.slice(4,10).reverse()]) {
    const [ms,lat,lon,alt]=[time,y,x,z].map(Number);
    const commands=[[1,lat,lon,alt,0,0]];
    const out=await ask({kind:'view',commands,ms,weather:0,draft:false},'frame');
    assert.deepEqual([out.ms,out.lat,out.lon,out.alt],[ms,lat,lon,alt]);
    assert(printable(out.bytes)>100);
    const rgb=Buffer.allocUnsafe(2560*1664*3);
    for(let i=0,j=0;i<out.bytes.length;i+=4){
      rgb[j++]=out.bytes[i]; rgb[j++]=out.bytes[i+1]; rgb[j++]=out.bytes[i+2];
    }
    const hash=crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    console.log(name,Math.round(out.elapsed)+'ms',hash);
    assert.equal(hash,expected,name);
    if(name==='planet') assert.equal(states.length,0);
    if(name==='iberia') assert.deepEqual(states,[[11,'ready']]);
  }
  assert.deepEqual(states,[[11,'ready'],[12,'ready']]);
  if(archives.size) assert.deepEqual(requests,[11,12]);
  console.log('Earth to Barcelona, return and both surveys verified.');
}
check().catch(error=>{console.error(error);process.exitCode=1;});
