'use strict';
// node tests/mojave-sections.cjs Choose.html PROJECTOR MAPS SECTIONS
// Only the simulated browser file handles below read from SECTIONS.
// Both the staged worker and its Blood engine are the actual release.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { createHash } = require('node:crypto');
const { execFileSync } = require('node:child_process');
const printable = require('./printable.cjs');
const [page, program, maps, folder] = process.argv.slice(2).map(f => path.resolve(f));
const html = fs.readFileSync(page,'utf8');
function section(id) {
  const start=html.indexOf('<script id="'+id+'"');
  const b=html.indexOf('>',start)+1, e=html.indexOf('</script>',b);
  assert(start>=0 && b>start && e>=b);
  return html.slice(b,e);
}
const worker=path.resolve(__dirname,'../web/mojave/worker.js');
assert.equal(section('engineHost'),fs.readFileSync(worker,'utf8'));
const directory=fs.mkdtempSync(path.join(os.tmpdir(),'regional-'));
const fineDir=path.join(directory,'ten'), baseDir=path.join(directory,'base');
const source=name=>path.join(maps,name);
const read=name=>fs.readFileSync(source(name));
const digest=a=>createHash('sha256').update(a).digest('hex');
const manifest=fs.readFileSync(path.resolve(__dirname,'../tools/mojave_10m_sections.txt'),'utf8')
  .trim().split('\n').filter(s=>!s.startsWith('#')).map(s=>s.split(' '));
assert.equal(manifest.length,240);
let reads=0, latest, serial=0;
class LocalFile extends Blob {
  constructor(name,n,damage='') {
    super([]);
    this.name=name;
    this.lengthOnDisk=n;
    this.damage=damage;
  }
  get size() { return this.lengthOnDisk; }
}
globalThis.FileReaderSync=class {
  readAsArrayBuffer(file) {
    ++reads;
    if (file.damage==='access') throw new Error('File no longer available');
    const data=fs.readFileSync(path.join(folder,file.name));
    if (file.damage==='crc') data[data.length-1]^=1;
    return data.buffer.slice(data.byteOffset,data.byteOffset+data.length);
  }
};
globalThis.self={};
globalThis.postMessage=out=>{latest=out;};
require(worker);
const all=manifest.map(([name,n])=>new LocalFile(name,+n));
const rgb=Buffer.alloc(2560*1664*3);
const utc=1798480800000, night=1798524000000;
const at=(east,north,scale=8,ms=utc,roads=false)=>({ms,east,north,scale,roads});
const first=at(520000,4024000), seam=at(512000,4020000);
const byKey=new Map();
async function check(camera,active,enabled=29,add={},rejected=0) {
  const count=reads;
  await self.onmessage({data:{kind:'view',route:false,serial:++serial,metre:-1,
    ...camera,enabled,...add}});
  const f=latest;
  assert.equal(f.kind,'picture',f.message);
  assert.equal(f.serial,serial);
  assert.equal(f.active,active,'visible files at '+serial);
  assert.equal(f.rejected,rejected,'damaged files at '+serial);
  assert(reads-count<=6,'more than six files read');
  assert(f.bytes.length===2560*1664*4);
  printable(f.bytes);
  for(let i=0,j=0;i<f.bytes.length;i+=4) {
    rgb[j++]=f.bytes[i];rgb[j++]=f.bytes[i+1];rgb[j++]=f.bytes[i+2];
    assert.equal(f.bytes[i+3],255);
  }
  const actual=createHash('sha256').update('P6\n2560 1664\n255\n').update(rgb).digest('hex');
  const args=[enabled&2?'--mojave-weather':'--mojave-view',camera.ms,camera.east,camera.north,camera.scale].map(String);
  if(camera.roads) args.push('--roads');
  const cwd=active?fineDir:baseDir, key=cwd+args.join('/');
  if(!byKey.has(key)){
    execFileSync(program,args,{cwd,stdio:'pipe'});
    byKey.set(key,digest(fs.readFileSync(path.join(cwd,'mojave.ppm'))));
  }
  assert.equal(actual,byKey.get(key),'native parity at '+serial+', '+args.join(' '));
  console.log(serial,active,rejected,reads-count,actual.slice(0,12));
  return actual;
}
async function run(){
  for (const dir of [baseDir,fineDir]) {
    fs.mkdirSync(dir);
    for(const name of ['mojave.bin','mojave-relief.bin','mojave-network.bin','mojave-material.bin',
        'mojave-cover.bin','mojave-25m.bin','regional-replay.csv','regional-skies.bin'])
      fs.copyFileSync(source(name),path.join(dir,name),fs.constants.COPYFILE_FICLONE);
  }
  for (const [name,n,sha] of manifest) {
    assert(/^mojave-\d\d-\d\d-4x2\.mjz$/.test(name));
    const file=path.join(folder,name);
    assert.equal(fs.statSync(file).size,+n);
    assert.equal(digest(fs.readFileSync(file)),sha);
    fs.copyFileSync(file,path.join(fineDir,name),fs.constants.COPYFILE_FICLONE);
  }
  await self.onmessage({data:{kind:'load',module:Buffer.from(section('engine'),'base64'),
    pack:read('mojave.bin'),relief:read('mojave-relief.bin'),network:read('mojave-network.bin')}});
  assert.equal(latest.kind,'ready',latest.message);
  // A failed early selection must not become registered on a later pick.
  await self.onmessage({data:{kind:'view',route:false,serial:++serial,metre:-1,
    ...first,enabled:29,sections:all}});
  assert.equal(latest.kind,'picture',latest.message);
  assert.equal(latest.registered,0);
  assert.equal(latest.layers,0);
  assert.equal(reads,0);
  printable(latest.bytes);
  const old=await check(first,0,13,{material:read('mojave-material.bin'),fine:read('mojave-25m.bin'),
                                   cover25:read('mojave-cover.bin')});
  const orig=all[6];
  assert.equal(orig.name,'mojave-24-00-4x2.mjz');
  await check(first,0,29,{sections:[null]});
  assert(latest.selectionError);
  assert.equal(latest.registered,0);
  await check(first,0,29,{sections:[orig,orig]});
  assert(latest.selectionError);
  assert.equal(latest.registered,0);
  for (const damage of ['size','crc','access']) {
    const bad=new LocalFile(orig.name,orig.size-(damage==='size'?1:0),damage);
    assert.equal(await check(first,0,29,{sections:[bad]},1),old);
  }
  const one=await check(first,1,29,{sections:[orig]});
  assert.notEqual(one,old);
  const count=reads;
  assert.equal(await check(first,1),one);
  assert.equal(reads,count,'repeat must reuse the current window');
  await check(at(416000,4000000),0);
  assert.equal(await check(first,1,29,{sections:all}),one);
  assert.equal(latest.registered,240);
  await check(seam,2);
  await check(at(416000,4000000),4);
  await check(at(420000,4008000,19),6);
  await check(at(385000,4016000,20),0);
  await check(at(520000,4024000,8,night),0);
  await check(at(582598,3901093,8,utc,true),2);
  await check(at(633307,3788310,8,1707170160000),1,31,
    {reports:read('regional-replay.csv'),scans:read('regional-skies.bin')});
  for (const e of [325120,698880]) for (const n of [3715328,4028672]) await check(at(e,n),1);
  assert.equal(await check(first,0,13),old);
  assert.equal(await check(first,1),one);
  console.log(serial-1,'printable native matches, one premature selection rejected,',
    reads,'file reads, all 240 hashes passed');
}
run().catch(e=>{console.error(e);process.exitCode=1;})
  .finally(()=>fs.rmSync(directory,{force:true,recursive:true}));
