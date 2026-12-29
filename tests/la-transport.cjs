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
const {unpackBuildings,unpackSurface,unpackLinks,decode} =
  runInNewContext(source+'\n({unpackBuildings,unpackSurface,unpackLinks,decode})',host);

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

function edgeFixture() {
  const header = Buffer.alloc(64);
  header.write('LAH1');
  const tile = Buffer.from(Array.from({length:16},(_,i)=>i));
  const small = Buffer.from([63,3,42,0,0,0,0,0,0,0]);
  const a = Buffer.from([126,126,4,0,0,0]);
  const wide = Buffer.from([140,0,42,128,0,0,0,0,0,0]);
  const b = Buffer.from([2,0,3,0,3,0,...Array.from({length:24},(_,i)=>i)]);
  const large = Buffer.from([99,3,40,64,0,0,0,0,0,0]);
  const c = Buffer.from([99,0,0,198,180,178]);
  const raw = Buffer.concat([header,tile,small,a,wide,b,large,c]);
  raw.writeUInt32LE(raw.length,4);
  raw.writeUInt32LE(1,40);
  raw.writeUInt32LE(1,44);
  raw.writeUInt32LE(2,48);
  raw.writeUInt32LE(3,52);
  small[3] |= 16;
  const heads = Buffer.from(Array.from({length:10},(_,i)=>[small[i],wide[i],large[i]]).flat());
  const pairs = Buffer.from([226,0,2,0,99,0,130,4,252,252,...b.slice(2),...c.slice(2)]);
  const packed = Buffer.concat([raw.subarray(0,80),heads,
    pairs.filter((_,i)=>!(i&1)),pairs.filter((_,i)=>i&1)]);
  return {raw,packed};
}

function checkRelief() {
  const view = new Uint8Array(58372868);
  const data = new DataView(view.buffer);
  data.setUint32(0,0x3147414c,true);
  const w = 4000, n = w*3000, color = 64+2*n;
  view.set([9,245,2],64);
  view[64+w] = 2;
  view[64+n] = 138;
  view[64+n+w] = 255;
  view[color] = 255;
  view[color+n] = 140;
  view[color+w] = 2;
  view[color+n+w] = 165;
  const cells = 640*480, climate = 51000064;
  view[climate+6*cells] = 250;
  view[climate+7*cells] = 10;
  view[climate+17*cells] = 254;
  view[climate+18*cells] = 1;
  view[view.length-1] = 19;
  assert.equal(unpackSurface(view,true),view);
  assert.deepEqual([...view.slice(64,70)],[9,138,254,0,0,0]);
  assert.deepEqual([...view.slice(64+2*w,68+2*w)],[11,137,0,0]);
  assert.equal(data.getUint16(color,true),(22<<11)|(63<<5)|13);
  assert.equal(data.getUint16(color+2*w,true),32);
  assert.equal(view[climate+7],4);
  assert.equal(view[climate+17],2);
  assert.equal(view[climate+18],1);
  assert.equal(view.at(-1),19);
}

function checkLinks() {
  const count = 883534, start = 18500;
  const view = new Uint8Array(start+6*count);
  const data = new DataView(view.buffer);
  data.setUint32(0,0x3153524c,true);
  data.setUint32(52,count,true);
  assert.throws(()=>unpackLinks(view),/road/);
  data.setUint32(56,start,true);
  view.fill(128,start,start+4*count);
  [127,126,130,131,192,128].forEach((v,i)=>{ view[start+i*count] = v; });
  assert.equal(unpackLinks(view),view);
  assert.equal(data.getUint32(start,true),2047|(2046<<11)|(1<<22));
  assert.equal(data.getUint16(start+4,true),2|(14<<12));
  for (const at of [start+6,view.length-6]) {
    assert.equal(data.getUint32(at,true),1|(1<<11)|(1<<22));
    assert.equal(data.getUint16(at+4,true),2);
  }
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
  const edge = edgeFixture();
  assert.deepEqual(Buffer.from(unpackBuildings(edge.packed,true)),edge.raw);
  for (const [pos,value] of [[80,0],[80,62],[83,2],[89,144],[110,64],[131,1]]) {
    const bad = Buffer.from(edge.packed);
    bad[pos] = value;
    assert.throws(() => unpackBuildings(bad,true),/outline/);
  }
  checkLinks();
  checkRelief();
  const layer = {href,codec:'raw',size:4,digest};
  const mock = (data,opts) => { result = new Response(data,opts); };
  mock(gzipSync(bytes));
  assert.deepEqual(Buffer.from(await decode(layer)),bytes);
  mock(bytes,{headers:{'Content-Encoding':'gzip'}});
  assert.deepEqual(Buffer.from(await decode(layer)),bytes);
  mock(gzipSync(bytes));
  await assert.rejects(decode({...layer,codec:'surface'}),/ground/);
  for (const codec of ['edges','relief','links']) {
    mock(gzipSync(bytes));
    await assert.rejects(decode({...layer,codec}),/outline|ground|road/);
  }
  mock(gzipSync(edge.packed));
  const tagged = {...layer,codec:'edges',size:edge.raw.length,
    digest:crypto.createHash('sha256').update(edge.raw).digest('hex')};
  assert.deepEqual(Buffer.from(await decode(tagged)),edge.raw);
  mock(gzipSync(edge.packed));
  await assert.rejects(decode({...tagged,codec:'raw'}),/verification/);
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
  console.log('LA outlines, ground, road deltas and invalid downloads verified');
})().catch(e => {console.error(e); process.exitCode=1;});
