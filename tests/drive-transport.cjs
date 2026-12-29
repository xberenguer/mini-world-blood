'use strict';
// node tests/drive-transport.cjs /path/to/drive/index.html /path/to/surveys
// Check the published transfers against the two original numeric layers.
const assert = require('node:assert/strict');
const {createHash,webcrypto} = require('node:crypto');
const {readFileSync} = require('node:fs');
const {dirname,join} = require('node:path');
const {runInNewContext} = require('node:vm');
const {gunzipSync} = require('node:zlib');
const [page,folder] = process.argv.slice(2);
const html = readFileSync(page,'utf8');
const worker = readFileSync(join(__dirname,'../web/drive/worker.js'),'utf8');
assert(html.includes(worker),'The staged drive must include the current worker.');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
let reply;
const {unpack,restoreTerrain,terrainLayout} = runInNewContext(
  worker+'\n({unpack,restoreTerrain,terrainLayout})',
  {self:{},crypto:webcrypto,URL,Uint8Array,DecompressionStream,fetch:async () => reply});

async function compare(codec) {
  const original = readFileSync(join(folder,'i15-'+codec+'.bin'));
  const size = original.length, digest = sha(original);
  const tags = [...html.matchAll(new RegExp('data-size="'+size+'" data-digest="'+digest+
    '" data-archive="([0-9a-f]{64})" data-codec="'+codec+'"','g'))];
  assert.equal(tags.length,1);
  const file = tags[0][1]+'.gz';
  const wire = readFileSync(join(dirname(page),file));
  assert.equal(sha(wire),tags[0][1]);
  const part = {codec,size,digest,href:'https://example.invalid/drive/'+file};
  for (const bad of [{codec:'other'},{size:size-1},{href:undefined}]) {
    await assert.rejects(unpack({...part,...bad}),/terrain layout/);
  }
  const packed = gunzipSync(wire);
  assert.equal(packed.length,size);
  const decoded = () => new Response(new ReadableStream({
    start(controller) { controller.enqueue(packed); controller.close(); }
  }), {headers:{'Content-Encoding':'gzip'}});
  // Exercise both HTTP content decoding and worker-side gzip.
  reply = codec === 'land' ? decoded() : new Response(wire);
  const result = await unpack(part);
  assert.equal(Buffer.compare(result,original),0);
  for (const at of [0,4,32,36,40,63]) {
    packed[at] ^= 1;
    assert.throws(() => restoreTerrain(packed,terrainLayout(part)),/terrain header/);
    packed[at] ^= 1;
  }
  // A corrupt last partial batch still has a valid size and header.
  packed[size-1] ^= 1;
  reply = decoded();
  await assert.rejects(unpack(part),/survey file changed/);
  console.log(codec,size,'original bytes verified from',wire.length,'gzip bytes');
}

(async () => {
  await compare('land');
  await compare('height');
})().catch(e => { console.error(e); process.exitCode = 1; });
