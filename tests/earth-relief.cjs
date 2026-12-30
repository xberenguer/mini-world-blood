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
const files=[], archives=new Map();
let relief;
const fields=/<script type="application\/octet-stream" (data-size|(data-relief) data-bytes)="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([^<]*)<\/script>/g;
for(const [,,slot,size,digest,name,body] of html.matchAll(fields)) {
  const file={size:+size,digest};
  if(name) {
    file.href='https://example.invalid/earth/'+name+'.gz';
    archives.set(file.href,{name,slot});
  } else file.bytes=Buffer.from(body,'base64');
  if(slot) relief=file;
  else files.push(file);
}
assert.equal(relief.size,58320068);
const corrupt=process.argv.includes('--corrupt');
globalThis.fetch=async(url,{signal,...opts})=>{
  assert.deepEqual(opts,{mode:'same-origin',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const {name,slot}=archives.get(url.href);
  const bytes=fs.readFileSync(path.join(path.dirname(page),name+'.gz'));
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),name);
  if(slot && corrupt) bytes[12]^=1;
  return new Response(bytes);
};
globalThis.self=globalThis;
if(!globalThis.crypto) globalThis.crypto=crypto.webcrypto;
let packet;
globalThis.postMessage=out=>{
  packet=out;
};
async function ask(data,kind) {
  packet=undefined;
  await self.onmessage({data});
  assert.equal(packet?.kind,kind,packet?.message);
  return packet;
}
async function check(){
  require('../web/earth/worker.js');
  if(corrupt && relief.bytes) relief.bytes[12]^=1;
  const ready=await ask({kind:'start',files,relief},'ready');
  assert.equal(ready.relief,!corrupt);
  const rows=read('earth-relief-frames.txt').trim().split('\n').map(s=>s.split(' '));
  if(corrupt) {
    rows.length=1;
    assert.equal(rows[0][0],'world');
    rows[0][5]='ee08fcaddff8a13e95db07f1d8545a6de7f61eaeb053d2e8a51a3cf20413c6d8';
  }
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
  }
  console.log(corrupt?'Damaged relief returned to the original chart.':'Worldwide coast and relief frames match.');
}
check().catch(error=>{console.error(error);process.exitCode=1;});
