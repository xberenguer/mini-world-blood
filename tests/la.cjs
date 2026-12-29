'use strict';
// Exercise the exact staged worker with no browser, website or local artwork.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ascii = require('./printable.cjs');
const html = fs.readFileSync(process.argv[2],'utf8');
const base = 'https://example.invalid/la/';
const requests = new Map();
const files = [...html.matchAll(/<script type="application\/octet-stream" data-size="(\d+)"(?: data-archive="([0-9a-f]{64})" data-codec="(raw|outline|surface|edges|relief|links)" data-digest="([0-9a-f]{64})")?>([^<]*)<\/script>/g)]
  .map(([,size,archive,codec,digest,body]) => {
    if (!archive) return {size:+size,bytes:Uint8Array.from(Buffer.from(body,'base64')).buffer};
    assert.equal(body,'');
    const href = base+archive+'.gz';
    requests.set(href, archive);
    return {size:+size,href,codec,digest};
  });
assert([19,23].includes(files.length));
assert.equal(files[0].href,undefined);
assert.equal(requests.size, files[1].href ? files.length-1 : 0);
assert(html.includes(requests.size ? "connect-src 'self'" : "connect-src 'none'"));
globalThis.fetch = async (url,opts) => {
  assert.deepEqual(opts,{mode:'same-origin',credentials:'omit',redirect:'error'});
  const archive = requests.get(url.href);
  assert(archive,'Unlisted file request');
  requests.delete(url.href);
  const wire = fs.readFileSync(path.join(path.dirname(process.argv[2]),archive+'.gz'));
  assert.equal(crypto.createHash('sha256').update(wire).digest('hex'),archive);
  return new Response(wire);
};
if (!globalThis.crypto) globalThis.crypto = crypto.webcrypto;
assert(!html.includes('__LA_'));
assert.equal(html.match(/<script id="host" type="text\/plain">([\s\S]*?)<\/script>/)[1],
  fs.readFileSync(path.join(__dirname,'../web/la/worker.js'),'utf8'));
let last;
globalThis.self = globalThis;
globalThis.postMessage = data => { last = data; };
require('../web/la/worker.js');

async function ask(command,kind) {
  last = null;
  await self.onmessage({data:command});
  assert.equal(last?.kind,kind,last?.message);
  return last;
}
async function frame(ms,east,north,zoom,reports) {
  const out = await ask({kind:'view',ms,reports,camera:[1,east,north,zoom,0,0,0,0],art:0},'frame');
  assert.deepEqual([out.ms,out.east,out.north,out.zoom],[ms,east,north,zoom]);
  assert(ascii(out.bytes)>1000);
  const rgb = Buffer.allocUnsafe(2560*1664*3);
  for (let i=0,j=0;i<out.bytes.length;i+=4) {
    rgb[j++] = out.bytes[i];
    rgb[j++] = out.bytes[i+1];
    rgb[j++] = out.bytes[i+2];
  }
  return crypto.createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
}
(async () => {
  await ask({kind:'start',files},'ready');
  assert.equal(requests.size,0);
  const hall = [1798408836217,0,0,3300];
  const original = await frame(...hall);
  const west = await frame(1798513200000,-17647000,-2258000,1000);
  assert.notEqual(west,await frame(1798513202000,-17647000,-2258000,1000));
  assert.equal(west,await frame(1798513200000,-17647000,-2258000,1000));
  const wide = await frame(1798408836217,-1288000,-8814000,19);
  assert.notEqual(wide,await frame(1798430436217,-1288000,-8814000,19));
  assert.equal(wide,await frame(1798408836217,-1288000,-8814000,19));
  const board = await frame(1798606482000,755000,242000,25000);
  assert.notEqual(board,await frame(1798606573000,755000,242000,25000));
  const south = await frame(1798408836217,-3937000,-3430000,4100);
  assert.notEqual(south,await frame(1798426884121,-3937000,-3430000,4100));
  assert.notEqual(original,await frame(1798408836217,-1057000,-265000,2350));
  const night = await frame(1798426884121,-560700,203800,1350);
  assert.notEqual(original,night);
  const speed = await frame(1798473600000,-532000,992000,5000);
  assert.notEqual(speed,await frame(1798473602500,-532000,992000,5000));
  const midnight = await frame(1798790400000,62000,43000,6500);
  assert.notEqual(midnight,await frame(1798790400600,62000,43000,6500));
  assert.equal(midnight,await frame(1798790400000,62000,43000,6500));
  assert.equal(original,await frame(...hall));
  if (files.length===23) {
    const approach=[1707099661000,-16030000,-13060000,6800];
    const wheels=await frame(...approach,'archive');
    assert.equal(wheels,'b71ca04f79bf74240f90de1a3396d7462493983d3026e4ed0bc4754134315ffc');
    assert.deepEqual([last.lat,last.lon],[33934134,-118414610]);
    assert.deepEqual(last.weather.slice(10,12),[410,100]);
    assert.notEqual(wheels,await frame(1707099663000,...approach.slice(1)));
    assert.equal(wheels,await frame(...approach));
    const river=[1707169500000,-20481000,12257000,12000];
    const high=await frame(...river,'archive');
    assert.equal(high,'ac1f31c59631a97287044f14d82874598112b4749be90b5832c2026057c6f00a');
    assert.deepEqual(last.weather.slice(10,12),[320,100]);
    assert.equal(await frame(1706996700000,...river.slice(1)),'ec66d190b6a755b44d170bd8eb6d6631b3e6d8031b55782c12a07ac195750bec');
    assert.deepEqual(last.weather.slice(10,12),[0,100]);
    assert.equal(high,await frame(...river));
    assert.equal(await frame(1707170160000,0,0,4800),'7832b95d907c64c8f806dcc55dc1f1b78bdea9070b0776a23780094bd4466980');
    assert.equal(await frame(1707170160000,0,0,4800,null),'749a2c5d5546caa0ad8d960fc90e817cb5f63fca72bc5106cd9e2ffb0eb73168');
    assert.equal(last.weather[0],0);
    assert.equal(original,await frame(...hall));
  }
  console.log('LA daylight, night, moving traffic, repeat and printable characters verified');
  console.log('City Hall',original,'Downtown',night);
})().catch(e => { console.error(e);process.exitCode = 1; });
