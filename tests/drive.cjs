'use strict';
// Exercise the exact staged worker with no browser, website or local artwork.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const html = fs.readFileSync(process.argv[2],'utf8');
const base = 'https://example.invalid/drive/';
const requests = new Map();
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)" data-digest="([a-f0-9]{64})"(?: data-archive="([a-f0-9]{64})")?>([a-zA-Z0-9+/=]*)<\/script>/g)]
  .map(([,size,digest,archive,body]) => {
    if (!archive) return {size:+size,digest,bytes:Uint8Array.from(Buffer.from(body,'base64')).buffer};
    assert.equal(body,'');
    const href = base+archive+'.gz';
    requests.set(href, archive);
    return {size:+size,href,digest};
  });
assert.equal(files.length,5);
assert.equal(files[0].href,undefined);
assert.equal(requests.size, files[1].href ? files.length-1 : 0);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
globalThis.fetch = async (url,opts) => {
  assert.deepEqual(opts,{credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
  const archive = requests.get(url.href);
  assert(archive,'Unlisted file request');
  requests.delete(url.href);
  const wire = fs.readFileSync(path.join(path.dirname(process.argv[2]),archive+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),archive);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto = crypto.webcrypto;
assert(!html.includes('@@'));
assert.equal(html.match(/<script id="worker" type="text\/plain">([\s\S]*?)<\/script>/)[1],
  fs.readFileSync(path.join(__dirname,'../web/drive/worker.js'),'utf8'));
let last;
globalThis.self = globalThis;
globalThis.postMessage = data => { last = data; };
require('../web/drive/worker.js');

async function ask(command,kind) {
  last = null;
  await self.onmessage({data:command});
  assert.equal(last?.kind,kind,last?.message);
  return last;
}
// Compare actual browser-worker results against matched native Mac/Linux
// frames, including the old map join, a station hold and an exact rewind.
async function frame(distance,zoom,sha,start=1798389000000) {
  const out = await ask({kind:'render',id:1,start,zoom,seek:true,position:distance},'frame');
  assert.deepEqual([out.start,out.zoom],[start,zoom]);
  assert(Math.abs(out.metres-distance)<=25);
  assert(ascii(out.pixels)>1000);
  const rgb=Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0;i<out.pixels.length;i+=4) {
    rgb[j++] = out.pixels[i];
    rgb[j++] = out.pixels[i+1];
    rgb[j++] = out.pixels[i+2];
  }
  const actual=crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
  assert.equal(actual,sha);
  return out;
}
(async()=>{
  await ask({kind:'load',files},'ready');
  assert.equal(requests.size,0);
  const start=await frame(0,2400,'00b55d79b146e39174ec32234037eb5ff85a4b4cff966b9026de8722c7743a86');
  assert.equal(start.total,15877788);
  const jean='34d809a239a19eba8e2a927a7c938433cb0f110b76010ca1e5aa726f6e0492c4';
  const old=await frame(43824730,5200,jean);
  const after=await frame(43826000,7000,'ddace9db9aad8dbc5719aed03b5f958f68ea7e813206ae20b38ddb45503a8bf2');
  assert.equal(old.stage,2);
  assert.equal(after.stage,2);
  assert(after.elapsed>old.elapsed);
  const held=await frame(73330000,14000,'9b3154cd92c0993ffd79107a958545e9cfe09d2720c8a281f73a52025ec19814',1781640000000);
  const same=await ask({kind:'render',id:2,start:held.start,zoom:held.zoom,seek:false,position:held.elapsed+3000},'frame');
  assert.equal(same.metres,held.metres);
  assert.equal(same.speed,0);
  assert(ascii(same.pixels)>1000);
  await frame(326650000,7000,'f34eb6f5b21a7a1c64a8682ad6ff1e7a2b4a3f29eb55052459817164cc624553');
  const end=await frame(427323740,3100,'6be84a100b6a8aa6b24cd95ec238209b00ac78e0cb383dc2515f956205ecbfac');
  assert.deepEqual([end.elapsed,end.stage,end.speed],[start.total,7,0]);
  assert.equal((await frame(43824730,5200,jean)).elapsed,old.elapsed);
  console.log('I-15 verified from Flamingo to City Hall, including Jean, Mountain Pass, Cajon and rewind');
})().catch(e=>{console.error(e);process.exitCode=1;});
