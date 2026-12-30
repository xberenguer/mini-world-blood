'use strict';
// Exercise both actual Wasm imports offline, including overlapping sources.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {runInNewContext} = require('node:vm');
const read = name => readFileSync(join(__dirname,'../web',name),'utf8');
const memory = new WebAssembly.Memory({initial:32,maximum:34});
const station = 256, cap = 524288, scan = station+cap, size = 983172;
const wire = read('weather/wire.js');
require('../web/weather/wire.js');
const put = frame => RegionWire.write(memory,frame,station,cap,scan,size);

assert.deepEqual(put({}),[-1,-1]);
assert.deepEqual(put({grid:null,reports:null}),[0,0]);
assert.deepEqual(put({reports:'archive',grid:null}),[-3,0]);
assert.deepEqual(put({reports:'invalid',grid:'pending'}),[-2,-2]);
for (const grid of [new Uint8Array(size-1),new Uint8Array(size+1),new Int8Array(size)]) {
  assert.deepEqual(put({grid,reports:new Uint8Array(cap+1)}),[-2,-2]);
}
for (const args of [[station,cap+1,scan,size],[0,cap,cap-1,size],[-1,cap,scan,size],
    [station,cap,scan,size-1],[station,cap,1900000,size],[station,cap,0.5,size]]) {
  assert.throws(()=>RegionWire.write(memory,{},...args),/Invalid weather buffers/);
}
const reports = new Uint8Array(memory.buffer,scan+11,13);
const grid = new Uint8Array(memory.buffer,station+1,size);
grid.fill(45);
reports.fill(17);
const expected = grid.slice();
assert.deepEqual(put({reports,grid}),[13,size]);
assert(new Uint8Array(memory.buffer,station,13).every(x=>x===17));
assert.deepEqual(new Uint8Array(memory.buffer,scan,size),expected);
memory.grow(1);
assert.deepEqual(put({reports,grid}),[-2,-2]); // detached inputs

for (const city of ['la','drive']) {
  // Both bridges place controls after the two weather fields.
  // LA has independent terrain and overpass controls. Drive has Baker.
  const la = city === 'la', host = la ? 'env' : 'imports', len = la ? 15 : 8;
  const weather = la ? 11 : 5;
  const ctx = {self:{},Uint8Array,Int32Array};
  runInNewContext(wire+'\n'+read(city+'/worker.js')+
    '\nself.step=(memory,frame,n)=>{'+(la?'current':'request')+'=frame;'+
    'wasm={memory,asyncify_get_state:()=>2,asyncify_stop_rewind:()=>{}};'+
    'return '+host+'.'+city+'_web_step(0,n,'+[station,cap,scan,size].join(',')+')}',
    ctx);
  const time = 1707170160123;
  const frame = la ? {ms:time,camera:[1,2,3,4,5,6,7,8],art:0} :
    {start:time,seek:false,position:5,zoom:70};
  const msg = new Int32Array(memory.buffer,0,len);
  const cells = new Uint8Array(memory.buffer,scan,size);
  const input = new Uint8Array(size+19).fill(55);
  input.fill(147,7,size+7);
  frame.grid = input.subarray(7,size+7);
  frame.reports = new Uint8Array([0,1,2,3,4]).subarray(1,4);
  msg.fill(-99);
  for (const wrong of [len-1,len+1]) {
    assert.equal(ctx.self.step(memory,frame,wrong),0,city);
    assert(msg.every(x=>x===-99),city);
  }
  assert.equal(ctx.self.step(memory,frame,len),1,city);
  assert.deepEqual([...msg.slice(weather,weather+2)],[3,size]);
  assert.deepEqual([...msg.slice(weather+2)],la ? [0,0] : [0],city);
  if (la) assert.deepEqual([...msg.slice(2,11)],[...frame.camera,frame.art]);
  assert.equal(msg[0]*86400000+msg[1],time);
  assert.deepEqual([...new Uint8Array(memory.buffer,station,3)],[1,2,3]);
  assert(cells.every(x=>x===147));
  frame.grid = null;
  frame.reports = 'archive';
  if (la) frame.groundAction = 1;
  else frame.baker = true;
  assert.equal(ctx.self.step(memory,frame,len),1);
  assert.deepEqual([...msg.slice(weather,weather+2)],[-3,0]);
  assert.deepEqual([...msg.slice(weather+2)],la ? [1,0] : [1],city);
  if (la) {
    // A layer can be loaded, cleared or unchanged without moving the
    // other layer or clobbering either weather field. No asset is read here.
    for (const action of [1,-1,undefined]) {
      for (const [grades,flag] of [[new Uint8Array([1]),1],[null,-1],[undefined,0]]) {
        frame.groundAction = action;
        frame.grades = grades;
        msg.fill(-99);
        assert.equal(ctx.self.step(memory,frame,len),1);
        assert.deepEqual([...msg.slice(11)],[-3,0,action ?? 0,flag]);
      }
    }
  }
}
console.log('LA and drive weather imports: separate commands, bounded subviews, aliasing and memory growth passed.');
