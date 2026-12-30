'use strict';
// node tests/barcelona-link.cjs [Earth.html]
// Exercise both viewer scripts without a worker, map files or a network.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const read = name => fs.readFileSync(path.join(__dirname,'..',name),'utf8');
const city = read('web/barcelona/view.js');
const globe = read('web/earth/view.js');
const link = read('web/barcelona/index.html').match(/<a id="earth" [^>]*href="([^"]+)">([^<]+)<\/a>/);
const near = Number(read('src/planetlens.blood').match(/const PLANET_NEAR:f64=([\d.]+)/)[1]);

// The actual Earth parser is the final script in the assembled file.
// Compare it without loading the embedded surveys or executing external code.
if (process.argv[2]) {
  const fd = fs.openSync(process.argv[2],'r');
  try {
    const size = fs.fstatSync(fd).size;
    const len = Math.min(size,Buffer.byteLength(globe)+2048);
    const tail = Buffer.alloc(len);
    assert.equal(fs.readSync(fd,tail,0,len,size-len),len);
    assert(tail.includes('<script>'+globe+'</script>'),'Earth.html has a different view script');
  } finally { fs.closeSync(fd); }
}

function viewer(script, location, hosted=false) {
  const nodes = {earth:Object.assign(new URL(link[1]),{textContent:link[2]})};
  const get = id => nodes[id] ??= {dataset:{},setAttribute(){},addEventListener(){},getContext(){}};
  const document = {
    hidden:true, getElementById:get, querySelectorAll:()=>[],
    querySelector:q=>q.startsWith('script[') ? q==='script[data-archive]' && hosted : get(q)
  };
  const context = vm.createContext({
    document,location,performance,clearTimeout,URL,Blob,DecompressionStream,
    crypto:require('node:crypto').webcrypto,
    ResizeObserver:class {observe(){}},Worker:class {postMessage(){}}
  });
  context.window=context;
  vm.runInContext(script,context);
  assert(vm.runInContext('!!worker',context),'viewer initialization failed');
  return context;
}

const earth = viewer(globe,new URL('file:///My%20Maps/Earth.html'));
const rows = read('tools/bcn-shots.txt').trim().split('\n').map(line=>{
  const [,ms,e,n,...args]=line.split(' ');
  return [+ms,+e,+n,+args.at(-1)];
});
rows.push([1577836800000,0,0,1000],[4102444800000,-20480000,-15360000,250],
          [1798623000000,32768000,30720000,32000]);
for (const hosted of [false,true]) {
  const page = hosted ? 'https://example.invalid/barcelona/' : 'file:///My%20Maps/Barcelona.html?x=1#old';
  const ctx=viewer(city,new URL(page),hosted);
  const target=ctx.document.getElementById('earth');
  const dest=hosted ? 'https://xberenguer.github.io/mini-world-blood/earth/' : 'file:///My%20Maps/Earth.html';
  if (hosted) assert.equal(target.textContent,link[2]);
  else assert.match(target.textContent,/Earth\.html.*same folder/);
  for (const [ms,east,north,zoom] of rows) {
    ctx.receive({data:{kind:'frame',ms,east,north,zoom}});
    const time=Math.min(ms,Date.UTC(2100,0,1)-1);
    const lat=Math.round(1e6*(41.387+north/1000/111061));
    const lon=Math.round(1e6*(2.17+east/1000/83641));
    const alt=Math.round(near/(zoom/1000));
    assert.equal(target.href,dest+'#view='+[time,lat,lon,alt,0].join(','));
    earth.location=new URL(target.href);
    assert.equal(earth.onhashchange(),true);
    assert.equal(vm.runInContext('JSON.stringify([stamp,weather,commands])',earth),
      JSON.stringify([time,false,[[1,lat,lon,alt,0,0]]]));
  }
}
for (const [alt,accepted] of [[49,false],[50,true],[15600000,true],[15600001,false]]) {
  earth.location.hash='view=1798623000000,41387000,2170000,'+alt+',0';
  assert.equal(earth.onhashchange(),accepted);
}
for (const ms of [Date.UTC(2020,0,1)-1,Date.UTC(2100,0,1)]) {
  earth.location.hash='view='+ms+',41387000,2170000,3007,0';
  assert.equal(earth.onhashchange(),false);
}
console.log(rows.length,'Barcelona views matched Earth offline and hosted, altitude limits passed');
