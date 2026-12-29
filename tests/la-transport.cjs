'use strict';
// Reject partial or mixed-version LA maps before any survey reaches Blood.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {runInNewContext} = require('node:vm');
const {gzipSync} = require('node:zlib');
const crypto = require('node:crypto');
const source = readFileSync(join(__dirname,'../web/la/worker.js'),'utf8');
const bytes = Buffer.from('test');
const href = 'https://example.invalid/la/'+'0'.repeat(64)+'.gz';
const digest = crypto.createHash('sha256').update(bytes).digest('hex');
let result;
const host = {
  self:{}, crypto:crypto.webcrypto, Blob, DecompressionStream, URL, Uint8Array,
  fetch:async () => result
};
const {unpackBuildings,decode} = runInNewContext(source+'\n({unpackBuildings,decode})',host);

function fixture() {
  // One triangle and one wide building with a courtyard.
  const header = Buffer.alloc(64);
  header.write('LAH1');
  const tiles = Buffer.from(Array.from({length:32},(_,i)=>i));
  const small = Buffer.from([14,3,71,0,17,1,18,2,0,0]);
  const wide = Buffer.from([16,0,83,128,11,3,9,3,1,2]);
  const a = Buffer.from([1,2,3,4,0,1]);
  const b = Buffer.concat([Buffer.from([2,0,3,0,3,0]),Buffer.alloc(24,7)]);
  header.writeUInt32LE(64+32+20+a.length+b.length,4);
  header.writeUInt32LE(1,40);
  header.writeUInt32LE(2,44);
  header.writeUInt32LE(2,48);
  header.writeUInt32LE(2,52);
  const raw = Buffer.concat([header,tiles,small,a,wide,b]);
  const lanes = (buf,w) => Buffer.concat(Array.from({length:w},(_,lane) =>
    buf.filter((_,i) => i%w === lane)));
  const packed = Buffer.concat([header,lanes(tiles,16),lanes(Buffer.concat([small,wide]),10),
    lanes(Buffer.concat([a,b]),2)]);
  return {raw,packed};
}

(async () => {
  const {raw,packed} = fixture();
  assert.deepEqual(Buffer.from(unpackBuildings(packed)),raw);
  for (const i of [0,4,40,48,52,98,119,120]) {
    const bad = Buffer.from(packed);
    bad[i] = 255;
    assert.throws(() => unpackBuildings(bad),/outline/);
  }
  assert.throws(() => unpackBuildings(packed.subarray(0,24)),/outline/);
  const layer = {href,codec:'raw',size:4,digest};
  const mock = (data,opts) => { result = new Response(data,opts); };
  mock(gzipSync(bytes));
  assert.deepEqual(Buffer.from(await decode(layer)),bytes);
  mock(bytes,{headers:{'Content-Encoding':'gzip'}});
  assert.deepEqual(Buffer.from(await decode(layer)),bytes);
  mock(gzipSync(bytes));
  await assert.rejects(decode({...layer,codec:'surface'}),/ground/);
  mock(gzipSync(bytes));
  await assert.rejects(decode({...layer,digest:'1'.repeat(64)}),/verification/);
  mock(gzipSync(bytes));
  await assert.rejects(decode({...layer,size:5}),/Incomplete/);
  mock(gzipSync(bytes));
  await assert.rejects(decode({...layer,size:3}),/length/);
  mock(gzipSync(bytes).subarray(0,-4));
  await assert.rejects(decode(layer));
  mock(bytes,{status:404});
  await assert.rejects(decode(layer),/download/);
  for (const invalid of [{size:0},{size:Infinity},{href:'file:///tmp/missing.gz'},
                         {codec:'unknown'},{digest:'bad'},{href:'https://example.invalid/foo.gz'}]) {
    await assert.rejects(decode({...layer,...invalid}),/Invalid/);
  }
  console.log('LA archives, two outline encodings and invalid downloads verified');
})().catch(e => {console.error(e); process.exitCode=1;});
