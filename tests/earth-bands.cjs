'use strict';
// node tests/earth-detail.cjs Earth.html --bands /path/to/extracted/files
// Use the same worker, browser package and clocks as the 200 m checks.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {createHash} = require('node:crypto');
const ascii = require('./printable.cjs');

// Native P6 results, in mask order: EMD1, +MJR2, +MJM1, both supplements.
const cameras = {
  ridge50:[1780344000000,35266336,-115318755,50,
    '79d77368a1f6b4a688cc7cc90d4f144cbb2dd9e6263c69911b23bc8fdc99a890',
    null,null,
    'dfcdf7bc137710955f8ff9d95fd401c0bbcaa9bae94da5174d5e8648af049094'],
  ridge8000:[1780344000000,35266336,-115318755,8000,
    '47774ddcb8d7ed34bc64adea6aee4e9f1d084b724f4ff091c0d821f29d56f29f',
    '1bac5978b3fad06f089b8fb000d6833941b9a0bd81fabb7d270ddb1a91f8c049',
    '2fad8cb462d521ebe0b54aeb44dec68813bcb2fd6276700ca9e4f40dc31f865a',
    'c9acad6072f776cf897abb595270f36551097b5a3ed76d09988dafde06dde4bc'],
  ridge16000:[1780344000000,35266336,-115318755,16000,
    '0277048772f6b5f52eeb932d8ac818ee89ffd10b0cd8f1749a6d309e2252cb1b',
    '2d9aa639abbfe65d6f11e342ef41802e233eba7eeadf311e5d61e2be0531285f',
    '90bc8c267154ecc847b3488df9dc50e939ce50fd236d034694f1688a5978a429',
    '3d1364a519d8cc198590d27ef19bbd6d15aea46657c20eb6ae4bd8ec23c5146a'],
  ridge24250:[1780344000000,35266336,-115318755,24250,
    '322141705bb97b018a9a6fc6f30414a2701663cd0e3e01e98deeae2767b93e3b',
    '621b75687356170f8c0525d65b581d70071039bc752e1d25d1c64b9edef23cbb',
    '9d68dcb82d90d247728fb670589e7e915c5af1c843280888e32244ef26e47a85',
    'dc13b28fd0627fe82427d7fcf3e609edc06dc2fb0b6cb227d43b65ee48aa7472'],
  ridge33000:[1780344000000,35266336,-115318755,33000,
    '5b4077034b4f1c3f43394cf4a1e51bcebb50e768a50a0d588b23f74fe9b7d85e',
    'e859356616f7b67d6871c1afe914fd2f31b5f024f84a68588e2317f8929e400d',
    'fdfd9720a2f1a42f325d5225edd0a3f349d986a66bab85116cff0d27b7cfc6cb',
    '1de979f43721ba87a6cb063d79b6fd20833e722ed558cb8b35e4a3cf591dc799'],
  ridge48500:[1780344000000,35266336,-115318755,48500,
    '211e6690ba79e8b5e8d6bac4c690ca15d39dbc9fc083d88a79da7b7df2b20cb5',
    null,null,
    '211e6690ba79e8b5e8d6bac4c690ca15d39dbc9fc083d88a79da7b7df2b20cb5'],
  woods16000:[1780329600000,34191819,-117017636,16000,
    '07d107d44a7950b8cdfeea0a3552fad7a5342782c1b0d340c6ee98b3eeef1031',
    null,null,
    '473791b37b1c839f48cff70bb7c15e66fc04408c927a3ca5441afeebb2008d29'],
  canyon16000:[1780329600000,36117960,-115499106,16000,
    '0958f9aaecea03a9d03edeb7fc7e4b9ec4a69a611b41336af04200ace991a29d',
    null,null,
    'aaae3fa1b03f0def065f4d18115288612684246e90193f3b5b41f300241200b3'],
  snow:[1798480800000,34289000,-117646000,8000,
    '5ded389609a9a61367b60589a50877267c87e6196fdf2a4e83c55cbb4b04a10f',
    null,null,
    '8052db423dbeb0dadec1f0a166a02b6d8d3afef74053429700c27ea6ef4207ce'],
  edge:[1780344000000,35172844,-118976600,16000,
    'ebaa214ce203c72bbe3172b3e51b505af584aea69161c32d89b00508989abfb2',
    null,null,
    '5f23dd9fd832f3fa59672e777fd087049f4b854d48579e51649959eedfe281b9'],
  outer:[1780329600000,35540640,-114915148,11500,
    'd0f78d2d34540229644db708eb0113d14f38b9440cbac5e9cabf652832be7f87',
    null,null,
    '44f0733e11b1d94ae08f3b570de66bdbbb84f36d318c690a93c1730ad3ae81d1'],
  night:[1798514508000,35266336,-115318755,8000,
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602',
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602',
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602',
    '8fac9a4aaa056d621f70a452609b2e66058e9c08817e405a2fadd729b3b65602'],
  cloud:[1707170160000,34191819,-117017636,16000,
    'b4012cf90e1e3553bafdbeaaa1e46ee953859d76358392605b1f7dd38fb2b4ae',
    null,null,
    '32698c3982ed96afd5dab0cc03ea0dafc4c51002ccd319cd330bf2cb737036be'],
  foreign:[1780344000000,51507400,-127800,6000,
    '81f8dc1f4f1c5c21696966b4caf0fbc460155af5e959b8846dfe50bc0ea145a7',
    null,null,
    '81f8dc1f4f1c5c21696966b4caf0fbc460155af5e959b8846dfe50bc0ea145a7']
};

module.exports = async function exercise({start,ask,detail,weather},folder) {
  let reads=0,largest=0,read;
  class Survey {
    constructor(bytes) {
      this.bytes=bytes;
      this.size=bytes.length;
    }
    async arrayBuffer() { return Uint8Array.from(this.bytes).buffer; }
    slice(start,end) {
      assert(start>=0 && end<=this.size && start<end);
      const bytes=this.bytes.subarray(start,end);
      reads++;
      largest=Math.max(largest,bytes.length);
      return this.lost ? null : bytes;
    }
  }
  globalThis.File=Survey;
  globalThis.FileReaderSync=class {
    readAsArrayBuffer(bytes) { return Uint8Array.from(bytes).buffer; }
  };
  const instantiate=WebAssembly.instantiate;
  WebAssembly.instantiate=(code,{env})=>{
    read=env.earth_web_read;
    return instantiate(code,{env});
  };
  try { assert.equal(await start(detail),'pending'); }
  finally { WebAssembly.instantiate=instantiate; }
  const relief=new Survey(readFileSync(join(folder,'mojave-relief.bin')));
  const colour=new Survey(readFileSync(join(folder,'mojave-material.bin')));
  const version=()=>read(10,0,0);
  const send=files=>self.onmessage({data:{kind:'bands',files}});
  async function set(files,mask,changed=true,state='ready') {
    const old=version();
    const status=await ask({kind:'bands',files},'bands');
    assert.deepEqual(status,{kind:'bands',state,mask,changed});
    assert.equal(version()&3,mask);
    assert.equal(version()!==old,changed);
  }
  let frames=0;
  async function view(name,draft=false,repeat=false,mask=version()&3) {
    const [ms,lat,lon,alt,...want]=cameras[name];
    const cloudy=name==='cloud' || name==='rain';
    if (cloudy && !weather) return;
    const commands=repeat ? [] : [[1,lat,lon,alt,0,0]];
    const f=await ask({kind:'view',ms,commands,weather:cloudy,draft},'frame');
    assert.deepEqual([f.ms,f.lat,f.lon,f.alt,f.draft,f.detail],[ms,lat,lon,alt,draft,'ready']);
    assert.equal(f.weather,Number(cloudy));
    ascii(f.bytes);
    if (draft) return;
    const rgb=Buffer.allocUnsafe(2560*1664*3);
    for (let i=0,j=0;i<f.bytes.length;i+=4) {
      rgb[j++]=f.bytes[i]; rgb[j++]=f.bytes[i+1]; rgb[j++]=f.bytes[i+2];
    }
    const hash=createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
    assert.equal(hash,want[mask],name+' / '+mask+' actual '+hash);
    frames++;
  }
  await send([relief]);
  assert.equal(version(),0,'wait for the parent survey');
  await view('ridge8000');
  await set([{},relief,colour],0,false,'invalid');
  await set([new Survey(Buffer.alloc(5))],0,false,'invalid');
  const corrupt=new Survey(relief.bytes);
  corrupt.arrayBuffer=async()=>{const b=await relief.arrayBuffer();new Uint8Array(b)[80]^=1;return b;};
  await set([corrupt],0,false,'invalid');
  await set([colour,corrupt],2,true,'invalid');
  await view('ridge8000',false,true);
  await set([{}],2,false,'invalid');
  await view('ridge8000',false,true);
  const saved=version();
  let finish,signal;
  const entered=new Promise(resolve=>{signal=resolve;});
  const slow=new Survey(relief.bytes);
  slow.arrayBuffer=()=>new Promise(resolve=>{finish=resolve;signal();});
  const loading=send([slow]);
  await entered;
  await set([],0);
  finish(await relief.arrayBuffer());
  await loading;
  assert.equal(version(),0,'clearing cancels the pending selection');
  await view('ridge8000',false,true);
  await set([colour],2);
  assert.notEqual(version(),saved);
  await set([relief],3);
  const z=0x10000000,m=0x20000000,pre=reads;
  for (const args of [[z-1,0,1],[m+colour.size,0,1],[z+relief.size-1,0,2],
      [3*z,0,8],[z,-1,1],[z,0,-1],[m,0,0],[m,0,17694721],[m,0x7fffffff,1],
      [m+0.1,0,1],[m,2.5,4],[z,0,Infinity]]) assert.equal(read(...args),0);
  assert.equal(reads,pre);
  await view('night');
  await view('ridge48500');
  assert.equal(reads,pre,'no strips for darkness or distant views');
  await view('ridge8000',true);
  await view('ridge8000',false,true);
  const resident=reads;
  assert(resident>pre);
  await view('ridge8000',false,true);
  assert.equal(reads,resident,'reuse the resident band');
  await set([relief,relief],3,true,'invalid');
  await view('ridge8000',false,true);
  assert(reads>resident,'replacing a file invalidates the cache');
  for (const name of Object.keys(cameras)) await view(name);
  for (const name of ['ridge33000','ridge24250','ridge16000','ridge8000']) await view(name);
  colour.lost=true;
  await view('canyon16000',false,false,0);
  assert.equal(version()&3,1,'keep the other valid file');
  await view('ridge8000');
  await set([],0);
  await view('ridge8000',false,true);
  assert(largest>0 && largest<=17694720);
  console.log('Earth file selection, fallback, reuse and invalidation passed',frames,'native frames',reads,'reads, largest',largest);
};
