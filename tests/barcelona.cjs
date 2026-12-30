'use strict';
// Run the exact staged worker and verify all printable cells against
// independently captured native P6 frames, both offline and hosted.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const html = fs.readFileSync(process.argv[2],'utf8');
const hashes = fs.readFileSync(path.join(__dirname,'barcelona-frames.txt'),'utf8')
  .trim().split('\n').map(line=>line.split(' '));
const origin = 'https://example.invalid';
const base = origin+'/barcelona/';
const requests = new Map();
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)" data-digest="([0-9a-f]{64})"(?: data-archive="([0-9a-f]{64})")?>([^<]*)<\/script>/g)]
  .map(([,size,digest,archive,body])=>{
    if (!archive) return {size:+size,digest,bytes:Uint8Array.from(Buffer.from(body,'base64')).buffer};
    assert.equal(body,'');
    const href=base+archive+'.gz';
    requests.set(href,archive);
    return {size:+size,digest,href};
  });
assert.equal(files.length,2);
assert.equal(files[0].href,undefined);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
assert(html.includes('Font: TMB, dades actualitzades el 23/11/2026'));
assert(html.includes('Dirección General del Catastro') && html.includes('OpenStreetMap contributors'));
globalThis.fetch = async (url,opts)=>{
  assert.deepEqual(opts,{mode:'same-origin',credentials:'omit',redirect:'error'});
  const archive=requests.get(url.href);
  assert(archive,'Unknown network request');
  requests.delete(url.href);
  const wire = fs.readFileSync(path.join(path.dirname(process.argv[2]),archive+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),archive);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto=crypto.webcrypto;
const worker=fs.readFileSync(path.join(__dirname,'../web/barcelona/worker.js'),'utf8');
assert.equal(html.match(/<script id="worker" type="text\/plain">([\s\S]*?)<\/script>/)[1],worker);
let last;
globalThis.self=globalThis;
globalThis.location={origin};
globalThis.postMessage=message=>{last=message;};
require('../web/barcelona/worker.js');

async function ask(data,kind) {
  last=null;
  await self.onmessage({data});
  assert.equal(last?.kind,kind,last?.message);
  return last;
}
async function frame(row) {
  const [tag,clock,x,y,z,hash]=row;
  const ms=+clock;
  const shot=await ask({kind:'view',ms,commands:[[1,+x,+y,0,0,+z]]},'frame');
  assert.deepEqual([shot.ms,shot.east,shot.north,shot.zoom],[ms,+x,+y,+z]);
  if (tag.startsWith('spring') || tag.startsWith('autumn'))
    assert.equal(shot.offset,({spring0:60,spring1:120,autumn0:120,autumn1:60})[tag]);
  assert(ascii(shot.bytes)>1000);
  const rgb=Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0;i<shot.bytes.length;i+=4) {
    rgb[j++]=shot.bytes[i];
    rgb[j++]=shot.bytes[i+1];
    rgb[j++]=shot.bytes[i+2];
  }
  const actual=crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
  assert.equal(actual,hash,'Wasm/native PPM mismatch at '+tag);
}

(async()=>{
  await ask({kind:'start',files},'ready');
  assert.equal(requests.size,0);
  for (const row of hashes) await frame(row);
  const replay = ['sag-lit','sagBefore','sagDuring','sag-lit','sand-next','sand','sand-next',
    'busTurn','bus19','busTurn','mataronight','edge','mataro','mataronight','c581','c580',
    'ap71','ap70','c321','c320','turn','clearwater','swim2','swim','t1night','t1'];
  for (const tag of replay) await frame(hashes.find(row=>row[0]===tag));
  const ms=+hashes[0][1];
  const pose=await ask({kind:'view',ms,commands:[[1,0,0,0,0,1000],[2,640000,416000,0,0,16000]]},'frame');
  assert.deepEqual([pose.east,pose.north,pose.zoom],[0,0,16000]);
  const drag=await ask({kind:'view',ms,commands:[[2,640000,416000,-140000,24000,16000]]},'frame');
  assert(drag.east>0 && drag.north<0);
  await ask({kind:'view',ms,commands:[[1,0,0,0,0,34000]]},'error');
  console.log(hashes.length,'native views,',replay.length,'replay frames, centred zoom, pan and rejection passed');
})().catch(e=>{console.error(e); process.exitCode=1;});
