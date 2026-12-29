'use strict';
// node web/drive/check.cjs /path/to/I-15.html [native digest directory]
// Set DRIVE_HOSTED=1 for drive/index.html with its adjacent .gz layers.
// DRIVE_SECTIONS_ONLY=1 isolates Mountain Pass, Jean and navigation checks.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const [file, checks] = process.argv.slice(2);
const hosted = process.env.DRIVE_HOSTED === '1';
const focused = process.env.DRIVE_SECTIONS_ONLY === '1';
const requested = new Set();
let corrupt=false;
let url = pathToFileURL(file).href;
// Exercise the deployed directory through an isolated loopback origin.
// Only serve the assembled HTML and hash-named drive or shared LA layers.
async function serve() {
  const {createServer} = require('node:http');
  const {createReadStream} = require('node:fs');
  const {dirname} = require('node:path');
  const app = createServer((req,res) => {
    const layer = /^\/(drive|la)\/([0-9a-f]{64}\.gz)$/.exec(req.url);
    if (req.method !== 'GET' || (!layer && req.url !== '/drive/')) {
      res.writeHead(404).end();
      return;
    }
    if (corrupt && layer) { res.writeHead(200).end('broken'); return; }
    const stream = createReadStream(layer ? join(dirname(file),'..',layer[1],layer[2]) : file);
    stream.on('error', () => res.destroy());
    res.setHeader('Content-Type',layer ? 'application/gzip' : 'text/html; charset=utf-8');
    if (layer) {
      requested.add(req.url);
      // Both pre-decompressed responses and actual archives must work.
      if (parseInt(layer[2][0],16) < 8) res.setHeader('Content-Encoding','gzip');
      res.setHeader('Cache-Control','public, max-age=86400, immutable');
    }
    stream.pipe(res);
  });
  await new Promise((resolve,reject) => app.once('error',reject).listen(0,'127.0.0.1',resolve));
  url = 'http://127.0.0.1:'+app.address().port+'/drive/';
  return app;
}
const digest = page => page.evaluate(async () => {
  const canvas = document.querySelector('canvas');
  const rgba = canvas.getContext('2d').getImageData(0,0,2560,1664).data;
  const header = new TextEncoder().encode('P6\n2560 1664\n255\n');
  const ppm = new Uint8Array(header.length+2560*1664*3);
  ppm.set(header);
  for (let i=0,j=header.length;i<rgba.length;i+=4) {
    ppm[j++] = rgba[i];
    ppm[j++] = rgba[i+1];
    ppm[j++] = rgba[i+2];
  }
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256',ppm))]
    .map(v => v.toString(16).padStart(2,'0')).join('');
});
const state = page => page.evaluate(() => ({...document.querySelector('canvas').dataset}));
const cases = [
  ['strip',0,2400,1798389000000],
  ['ramp',875000,6500,1798389000000],
  ['jean',43824730,5200,1798389000000],
  ['jeanwide',42242210,1500,1798389000000],
  ['primm',62006220,2300,1798389000000],
  ['booth',73295000,8600,1798389000000],
  ['baker',142275810,7000,1798389000000],
  ['barstow',243698850,3200,1798389000000],
  ['cajon',325265300,1500,1798389000000],
  ['ontario',359867000,6600,1798389000000],
  ['freeway',399367000,9800,1798389000000],
  ['spring',426466150,6300,1798389000000],
  ['la',427323740,3100,1798389000000],
  ['max',49301450,14000,1798389000000],
  ['dark',46000100,7000,1798438000000],
  ['urban',393440200,4900,1798438000000],
  ['station',73330000,14000,1781640000000],
  ['late',73330000,14000,1790394000000],
  ['early',42242500,7000,1798389000000],
  ['edge',43826000,7000,1798389000000],
  ['pass',72550000,1500,1798389000000],
  ['primmnight',62200000,5300,1798438000000],
  ['exit',426779860,11000,1798389000000],
  ['freight',326650000,7000,1798389000000],
  ['freightwide',326650000,1500,1798389000000],
  ['freightlate',326650000,7000,1798434933568],
  ['thermo',142020000,5000,1798389000000],
  ['mine',86660000,1500,1798389000000],
  ['calico',225675000,2700,1798389000000],
  ['rise',328511000,1700,1798389000000],
  ['evening',328511000,1700,1798406500000],
  ['bank',329890000,7200,1798389000000],
  ['basin',140650000,1960,1798389000000],
  ['ridge',92392300,3500,1798389000000],
  ['rock',91825000,10000,1798389000000],
  ['storm',413929000,3620,1707158160000],
  ['trees',333440000,6500,1798389000000],
  ['primmfri',62210100,7000,1781902800000],
  ['rush',142275810,7000,1781902800000],
  ['bakerbridge',142275810,4100,1781902800000],
  ['nighttraffic',142275810,6100,1781937000000],
  ['striproad',3368500,5200,1781596800000],
  ['verge',49300000,13000,1798389000000],
  ['creek',332620000,1500,1707120000000],
  ['fords',332499700,1500,1707109961109],
  ['wash',337770120,14000,1707150697747],
  ['crest',337789320,14000,1707116922937],
  ['washdry',337770120,14000,1707755497747]
];
const END = 427323740;
const departure = 1798389000000;
const wait = (p,fn,arg) => p.waitForFunction(fn,arg,{timeout:18000});
const mover=p=>async fn=>{
  const old=await state(p);
  await fn();
  await wait(p,id=>+document.querySelector('canvas').dataset.id>id,+old.id);
  return state(p);
};

async function testJumps(p,wetFrame) {
  const move=mover(p);
  const link=hash=>move(()=>p.evaluate(value=>{location.hash=value;},hash));
  const source=async(enabled,archive=enabled)=>{
    assert.equal(await p.getAttribute('#weather','aria-pressed'),String(enabled));
    assert.equal((await p.getAttribute('#la','href')).endsWith(',wx'),archive);
    if (!enabled) assert.ok(await p.isHidden('#weather-status'));
  };
  // These are same-document visits. The worker and the loaded survey
  // must survive Back and Forward, even at a multi-hour stop.
  const held='#trip=1693701103391,3636609,14000,wx';
  const free='#drive=1693701103391,42300000,7000';
  let f=await link('#section=1693704740000,85415950,0,3500,wx');
  assert.deepEqual([+f.origin,+f.elapsed,+f.incident],[85415950,0,0]);
  assert.equal(await digest(p),wetFrame);
  await source(true);
  f=await link(held);
  assert.deepEqual([+f.origin,+f.elapsed,+f.metres,+f.speed,+f.incident],[0,3636609,42300000,0,7]);
  const waiting=await digest(p);
  f=await link(free);
  assert.deepEqual([+f.elapsed,+f.metres,+f.speed,+f.incident],[1794327,42299985,29921,0]);
  await source(false);
  const moving=await digest(p);
  f=await move(()=>p.evaluate(()=>history.back()));
  assert.deepEqual([+f.elapsed,+f.incident],[3636609,7]);
  assert.equal(await digest(p),waiting);
  await source(true);
  await move(()=>p.evaluate(()=>history.forward()));
  assert.equal(await digest(p),moving);
  await source(false);
  f=await link(free+',wx');
  assert.deepEqual([+f.elapsed,+f.metres,+f.speed,+f.incident],[1913392,42300000,0,7]);
  await source(true);

  // Supersede a blocked origin before the worker can answer. The new
  // preset must see neither the diversion notice nor its weather.
  const before=+f.id;
  f=await move(()=>p.evaluate(()=>{
    window.addEventListener('hashchange',()=>{
      const select=document.querySelector('#stop');
      select.value='wash';
      select.dispatchEvent(new Event('change'));
    },{once:true});
    location.hash='#section=1693704740000,42300000,0,7000,wx';
  }));
  assert.deepEqual([+f.id,+f.start,+f.origin,+f.zoom,+f.incident],[before+2,1707150697747,0,14000,0]);
  assert.equal(await p.textContent('#placeName'),'I-15 south · Cajon Wash');
  await source(false);
  const bridge=await digest(p);
  await link('#drive=1707150697747,337770120,14000');
  assert.equal(await digest(p),bridge);
  for (const name of ['washdry','ivanpah-bare','ivanpah-pools']) {
    await move(()=>p.selectOption('#stop','edge-wet'));
    await source(true);
    await move(()=>p.selectOption('#stop',name));
    await source(false);
  }

  // An ordinary waypoint keeps the current weather. An explicit link
  // chooses its own source, including when a local CSV was active.
  await move(()=>p.selectOption('#stop','edge-dry'));
  f=await move(()=>p.selectOption('#stop','810000'));
  assert.ok(+f.origin===0 && Math.abs(+f.metres-810000)<25);
  await source(true);
  await link('#drive='+departure+',0,7000');
  await source(false);
  const header='station,valid,skyc1,skyc2,skyc3,skyc4,skyl1,skyl2,skyl3,skyl4,wxcodes,sknt,drct,gust,tmpf,vsby,p01i';
  const empty=['LAS','2026-12-27 16:30',...Array(15).fill('M')].join(',');
  await p.setInputFiles('#weather-file',{name:'station.csv',mimeType:'text/csv',
    buffer:Buffer.from(header+'\n'+empty+'\n')});
  await wait(p,()=>document.querySelector('#weather-status').title.includes('LAS'));
  await move(()=>p.selectOption('#stop','810000'));
  await source(true,false);
  assert.match(await p.getAttribute('#weather-status','title'),/LAS/);
  await move(()=>p.selectOption('#stop','wash'));
  await source(true,false);
  await link('#section=1693704740000,85415950,0,3500');
  await source(false);
  assert.notEqual(await digest(p),wetFrame);
  // A malformed elapsed link must not opt into the bundled archive.
  f=await link('#trip=1693701103391,86400001,14000,wx');
  assert.deepEqual([+f.start,+f.origin,+f.elapsed,+f.zoom],[departure,0,0,7000]);
  await source(false);
}

async function testSections(open) {
  const start=1693704740000, wet=85415950, dry=85417950;
  // A malformed link cannot opt in. A valid link inside a closure
  // starts at Flamingo with the requested archive still selected.
  const invalid=await open('#section='+[start,END,0,3500,'wx'].join(','));
  let f=await state(invalid);
  assert.deepEqual([+f.start,+f.origin,+f.elapsed,+f.zoom],[departure,0,0,7000]);
  assert.equal(await invalid.getAttribute('#weather','aria-pressed'),'false');
  const bundled=await invalid.locator('#history').evaluate(el=>!el.disabled);
  await invalid.close();
  if (focused) assert.ok(bundled,'Section replays require the bundled weather archive');
  if (!bundled) return;
  const p=await open('#section='+[start,42300000,0,7000,'wx'].join(','));
  const move=mover(p);
  f=await state(p);
  assert.deepEqual([+f.start,+f.origin,+f.metres,+f.elapsed],[start,0,0,0]);
  assert.ok(+f.total>30000000);
  assert.match(await p.textContent('#placeName'),/Section closed/);
  assert.match(await p.getAttribute('#la','href'),/,wx$/);
  const wetFrame='7a1b12decbaed6eaad38dd0ee8ca3790c85006b98606b3633d02b2786b5a5a92';
  for (const [key,origin,rate,sha] of [
    ['edge-dry',dry,'0.00','bec871d867fe3a77954d1fc1a13c65b73518c55572c7b35c934578c0c9b64e47'],
    ['edge-wet',wet,'7.20',wetFrame]
  ]) {
    f=await move(()=>p.selectOption('#stop',key));
    assert.deepEqual([+f.start,+f.origin,+f.metres,+f.elapsed,+f.zoom],[start,origin,origin,0,3500]);
    assert.equal(await p.getAttribute('#progress','min'),String(origin));
    assert.equal(await p.getAttribute('#clock','datetime'),new Date(start).toISOString());
    assert.equal(await p.textContent('#play'),'Drive');
    const note=await p.getAttribute('#weather-status','title');
    assert.ok(note.includes('MRMS precipitation estimate '+rate+' mm/h, 20 s old.'));
    assert.match(note,/GOES-West nearby cloud cover 100%/);
    assert.equal(await digest(p),sha,key);
  }
  await p.focus('canvas');
  f=await move(()=>p.keyboard.press('ArrowLeft'));
  assert.deepEqual([+f.elapsed,+f.metres],[0,wet]);
  f=await move(()=>p.keyboard.press('ArrowRight'));
  assert.equal(+f.elapsed,10000);
  assert.ok(+f.metres>wet);
  if (hosted) {
    await wait(p,key=>location.hash===key,'#section='+[start,wet,10000,3500,'wx'].join(','));
    const same=await digest(p);
    await p.reload();
    await wait(p,()=>document.querySelector('canvas').dataset.id);
    assert.equal(await digest(p),same);
  }
  await p.click('#depart');
  assert.match(await p.textContent('#time h2'),/Start at mile/);
  await p.click('#apply');
  f=await move(()=>p.click('#in'));
  assert.deepEqual([+f.start,+f.origin,+f.elapsed,+f.zoom],[start,wet,10000,4900]);
  // Queue two seeks and a zoom while the first request is in flight.
  // The final absolute station and scale must win together.
  const before=+f.id;
  f=await move(()=>p.locator('#progress').evaluate(el=>{
    for (const target of [85426500,91000000,90000000]) {
      el.value=String(target);
      el.dispatchEvent(new Event('input'));
    }
    el.ownerDocument.querySelector('#out').click();
  }));
  assert.deepEqual([+f.id,+f.origin,+f.zoom],[before+3,wet,3500]);
  assert.ok(Math.abs(+f.metres-90000000)<=17 && +f.elapsed>100000);
  await p.focus('canvas');
  f=await move(()=>p.keyboard.press('End'));
  assert.deepEqual([+f.origin,+f.metres,+f.elapsed],[wet,END,+f.total]);
  f=await move(()=>p.click('#restart'));
  assert.deepEqual([+f.origin,+f.metres,+f.elapsed],[wet,wet,0]);
  assert.equal(await digest(p),wetFrame);
  await p.click('#depart');
  await p.fill('#hours','18:40');
  f=await move(()=>p.click('#apply'));
  assert.deepEqual([+f.start,+f.origin,+f.elapsed],[Date.parse('2023-09-03T01:40:00Z'),wet,0]);

  // A named replay leaves the section. Distance alone cannot identify
  // a particular minute of Jean's wait off the freeway.
  const early=1693701103391;
  for (const [key,from,t,metres,incident,speed,sha] of [
    ['jean-lull',early,1696609,39553504,7,29804,'4876dcf880399978bcfb8869874b19636571142c33fab4e01b5277c4beefd848'],
    ['jean-later',1693703111867,1628133,39553498,7,29804,'6889bc42c1fcffb1be7f3ef0819f0a642857e39caf5f29af3901bdeb48248377'],
    ['jean-held',early,3636609,42300000,7,0,'659276c5ec7f363f249a8a44cd051fd62bfcfdd8a2ecbb91b3960290087f80fd'],
    ['jean-restart',early,26899809,42301252,8,786,'417c9aa31ba2172ff396a22ddf6aa34bf360e5316534f41f9bfab51d36166b13']
  ]) {
    f=await move(()=>p.selectOption('#stop',key));
    assert.deepEqual([+f.start,+f.origin,+f.elapsed,+f.metres,+f.incident,+f.speed],[from,0,t,metres,incident,speed],key);
    assert.equal(await p.getAttribute('#progress','min'),'0');
    assert.match(await p.getAttribute('#placeName','title'),/September 2023 flood/);
    assert.equal(await digest(p),sha,key);
    if (key==='jean-held') {
      if (hosted) await wait(p,key=>location.hash===key,'#trip='+[early,t,14000,'wx'].join(','));
      await p.click('#depart');
      await p.click('#apply');
      f=await move(()=>p.click('#out'));
      assert.deepEqual([+f.start,+f.elapsed,+f.metres,+f.speed],[early,t,metres,0]);
      f=await move(()=>p.click('#weather'));
      assert.deepEqual([+f.incident,+f.total,+f.speed],[0,15906364,29921]);
      assert.ok(Math.abs(+f.metres-metres)<25);
    }
  }
  await p.focus('canvas');
  f=await move(()=>p.keyboard.press('ArrowLeft'));
  assert.deepEqual([+f.incident,+f.metres,+f.speed],[7,42300000,0]);
  f=await move(()=>p.keyboard.press('ArrowRight'));
  assert.deepEqual([+f.incident,+f.metres,+f.speed],[8,42301252,786]);
  f=await move(()=>p.click('#restart'));
  assert.deepEqual([+f.origin,+f.elapsed,+f.metres],[0,0,0]);
  await testJumps(p,wetFrame);
  await p.close();
}

async function testBaker(open) {
  const p=await open('#drive=1798389000000,142004660,14000');
  const move=mover(p);
  const link=hash=>move(()=>p.evaluate(value=>{location.hash=value;},hash));
  const car=await state(p);
  assert.equal(car.camera,'car');
  assert.equal(await digest(p),'5053ba337864f9c760aeb95a177e3c2b53440dfa63bbeb3b02bf0a3aa844c9aa');
  const f=await move(()=>p.selectOption('#stop','baker'));
  assert.equal(f.camera,'baker');
  for (const k of ['start','elapsed','metres','total','speed','stage']) assert.equal(f[k],car[k],k);
  assert.deepEqual([+f.east,+f.north],[584322,3903010]);
  assert.match(await p.textContent('#placeName'),/car on I-15/);
  const day=await digest(p);
  assert.equal(day,'b78d3e4baa11a540d97bd86062271e3a2ed97fdce5404d4e4af3099c8fe74ef3');
  if (hosted) await wait(p,()=>location.hash==='#trip=1798389000000,5227291,14000,baker');
  await link('#drive=1784174400000,142004660,14000,baker');
  assert.equal(await digest(p),'944d8589b471d97577076a65e42e09db83a2b6de7253ac066055986805fb5178');
  await link('#section=1798389000000,142004660,0,14000,baker');
  assert.equal(await digest(p),'7bc52aa4adddf59bc295f21dfedf8d3c94be10fcc6692fc06194e9173aad3e40');
  await link('#trip=1798389000000,5227803,14000,baker');
  assert.equal(await digest(p),'2aeb7796feb98668c00e0f70fca9da94435ec0555c48e2a6aff33a7c72d2d909');
  for (const mm of [138880000,144285000]) {
    const off=await link('#drive=1798389000000,'+mm+',1500,baker');
    assert.equal(off.camera,'car');
    const carFrame=await digest(p);
    await link('#drive=1798389000000,'+mm+',1500');
    assert.equal(await digest(p),carFrame);
  }
  await link('#trip=1798389000000,5227291,14000,baker');
  assert.equal(await digest(p),day);
  assert.equal((await move(()=>p.selectOption('#stop','142020000'))).camera,'car');
  await p.close();
  console.log('Baker Boulevard · native day, night, distance, elapsed, section, both joins and rewind');
}

async function test(browser) {
  const ctx=await browser.newContext({offline:!hosted,viewport:{width:1280,height:800}});
  const errors=[];
  const allowed = new Set();
  if (hosted) {
    allowed.add(url);
    const entry = / data-archive="([0-9a-f]{64})"(?: data-share="(la)")?/g;
    for (const [,key,share] of readFileSync(file,'utf8').matchAll(entry)) {
      allowed.add(new URL((share?'../la/':'./')+key+'.gz',url).href);
    }
  }
  ctx.on('request',req=>{
    if (/^https?:/.test(req.url()) && !allowed.has(req.url().split('#')[0])) errors.push('external request');
  });
  async function open(fragment='') {
    const p=await ctx.newPage();
    p.on('pageerror',err=>errors.push(err.message));
    await p.goto(url+fragment);
    await wait(p,()=>document.querySelector('canvas').dataset.id || document.querySelector('canvas').hidden);
    assert.ok(await p.locator('canvas').isVisible(),await p.textContent('#message'));
    assert.equal(await p.textContent('#play')==='Pause',false);
    return p;
  }
  await testBaker(open);
  await testSections(open);
  if (focused) {
    await ctx.close();
    assert.deepEqual(errors,[]);
    console.log('PASS',hosted?'hosted':'offline','section links, controls, Jean replays and history');
    return;
  }
  for (const [name,mm,z,ms] of cases) {
    const p=await open('#drive='+[ms,mm,z].join(','));
    const f=await state(p);
    assert.deepEqual([+f.start,+f.zoom],[ms,z],name);
    assert.ok(Math.abs(+f.metres-mm)<=25,name+' missed station');
    const sha=await digest(p);
    if (checks) assert.equal(sha,readFileSync(join(checks,name+'.sha'),'utf8').trim(),name);
    console.log(name,sha);
    await p.close();
  }
  const p=await open('#drive=9999999999999,999999999,1500');
  let f=await state(p);
  assert.deepEqual([+f.start,+f.elapsed,+f.zoom,+f.total],[departure,0,7000,15883682]);
  const init=await digest(p);
  const move=mover(p);
  await p.focus('canvas');
  f=await move(()=>p.keyboard.press('ArrowRight'));
  assert.equal(+f.elapsed,10000);
  f=await move(()=>p.keyboard.press('Shift+ArrowRight'));
  assert.equal(+f.elapsed,70000);
  f=await move(()=>p.keyboard.press('ArrowLeft'));
  assert.equal(+f.elapsed,60000);
  f=await move(()=>p.keyboard.press('Home'));
  assert.equal(await digest(p),init);
  await p.evaluate(()=>{
    const el=document.querySelector('#progress');
    for (let i=0;i<140;i++) {el.value=43824100+i;el.dispatchEvent(new Event('input'));}
    document.querySelector('#in').click();
  });
  await wait(p,()=>document.querySelector('canvas').dataset.zoom==='9800');
  assert.ok(Math.abs(+(await state(p)).metres-43824239)<24);
  await move(()=>p.click('#scale'));
  assert.equal((await state(p)).zoom,'7000');
  await p.selectOption('#rate','5');
  await p.click('#play');
  await wait(p,()=>Number(document.querySelector('canvas').dataset.metres)>43895000);
  await p.click('#play');
  await p.waitForTimeout(350);
  f=await state(p);
  assert.equal(await p.textContent('#play'),'Resume');
  await p.waitForTimeout(240);
  assert.deepEqual(await state(p),f);
  if (hosted) {
    assert.ok(p.url().endsWith('#trip='+[f.start,f.elapsed,f.zoom].join(',')));
    const held=await digest(p);
    await p.reload();
    await wait(p,()=>document.querySelector('canvas').dataset.id);
    assert.equal(await digest(p),held);
  }
  await move(()=>p.selectOption('#stop','62006220'));
  assert.match(await p.textContent('#placeName'),/Primm/);
  await p.click('#depart');
  await p.fill('#date','2026-03-08');
  await p.fill('#hours','02:30');
  await p.click('#apply');
  assert.ok(await p.isVisible('#invalid'));
  await p.fill('#hours','03:30');
  f=await move(()=>p.click('#apply'));
  assert.equal(+f.start,Date.parse('2026-03-08T10:30:00Z'));
  assert.ok(Math.abs(+f.metres-62006220)<40);
  await p.click('#depart');
  await p.click('#now');
  await p.click('#cancel');
  assert.equal(+(await state(p)).start,+f.start);
  for (const [width,height] of [[360,760],[390,844],[844,390],[1280,800]]) {
    await p.setViewportSize({width,height});
    assert.ok(await p.evaluate(()=>{
      const c=document.querySelector('canvas'),r=c.getBoundingClientRect();
      return c.width===2560 && c.height===1664 && r.height>90 && r.width>260 &&
        document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+1;
    }),'layout '+width+'x'+height);
    assert.equal(+(await state(p)).elapsed,+f.elapsed);
  }
  await p.click('#depart');
  await p.fill('#date','2026-12-27');
  await p.fill('#hours','08:30');
  await move(()=>p.click('#apply'));
  await move(()=>p.click('#restart'));
  assert.equal(await digest(p),init);
  await p.selectOption('#rate','900');
  await p.click('#play');
  const trip=await p.evaluate(()=>new Promise((resolve,reject)=>{
    const el=document.querySelector('canvas');
    let frames=0,largest=0,last=-1,dist=-1,stages=new Set();
    const timeout=setTimeout(()=>reject(new Error('Arrival timeout')),36000);
    function step() {
      const f=el.dataset,t=+f.elapsed,d=+f.metres;
      if (t<last || d<dist) return reject(new Error('Clock or mileage reversed'));
      if (t>last) {frames++;largest=Math.max(largest,t-last);stages.add(+f.stage);}
      last=t;dist=d;
      if (t<+f.total) return requestAnimationFrame(step);
      clearTimeout(timeout);resolve({frames,largest,stages:[...stages],distance:d});
    }
    step();
  }));
  assert.equal(trip.distance,END);
  assert.ok(trip.frames>18 && trip.stages.includes(2) && trip.stages.includes(4));
  assert.equal(await p.textContent('#play'),'Replay');
  assert.equal(await p.textContent('#eta'),'Arrived');
  assert.match(await p.getAttribute('#destination','href'),/\/la\/#view=/);
  assert.equal(+(await state(p)).speed,0);
  await p.selectOption('#rate','1');
  await p.click('#play');
  await wait(p,()=>+document.querySelector('canvas').dataset.elapsed<2000);
  await p.click('#play');
  await p.waitForTimeout(250);
  await move(()=>p.click('#restart'));
  assert.equal(await digest(p),init);
  const playa=[
    ['ivanpah-bare',1693247673314,'144a855ba117330ad11a043015b1aa6b623b4af7a9743c3500b431700b4ea2d9'],
    ['ivanpah-pools',1694111672933,'5e583ae2db14f43256e8fb73cea6c44acfa0ce07d749fd2080fde9f0bec2e0ef']
  ];
  for (const [name,scan,sha] of [...playa,playa[0]]) {
    f=await move(()=>p.selectOption('#stop',name));
    assert.deepEqual([+f.start + +f.elapsed,+f.metres,+f.zoom],[scan,64249992,3500],name);
    assert.equal(await p.textContent('#placeName'),'I-15 south · Ivanpah Dry Lake');
    assert.equal(await p.getAttribute('#weather','aria-pressed'),'false');
    assert.equal(await digest(p),sha,name);
  }
  for (const [name,departure] of [['wash',1707150697747],['washdry',1707755497747]]) {
    f=await move(()=>p.selectOption('#stop',name));
    assert.equal(+f.start,departure);
    assert.equal(+f.zoom,14000);
    assert.equal(await p.textContent('#placeName'),'I-15 south · Cajon Wash');
    if (checks) assert.equal(await digest(p),readFileSync(join(checks,name+'.sha'),'utf8').trim());
  }
  if (!await p.locator('#history').evaluate(el=>el.disabled)) {
    const closures=[
      ['primm-approach',4,2264927,61203431,4133,'fe862e21db1dcb9ed4b589dedf78b06c81741af7fd889c95c5600456433b0fd8'],
      ['primm-letgo',5,16673927,61210000,0,'91475fa7901e5729daa25a57e51a59ddced1bb31dfc385de48f3c61d014c3528'],
      ['primm-again',6,2340000,61450000,0,'3b8c534392b13d9f0ceefb272a7a587794e43f234c7221c4371f00e869e09f20'],
      ['barstow-flood',3,8520000,242036258,25053,'970bef6625b8d6ff87d532ef6de098a00fc7f4b170eb64c811a82343904730f5'],
      ['halloran-hold',1,4530000,111810000,0,'0aeeb58db6384449fb7b9139a058bdf509842b9aaec2b6c9833f38a8e3bd11c0'],
      ['halloran-go',1,13379000,111810000,0,'418c8d970bd0290944c6d299e5e10eb941d384f90b41df888d46c5dec923a72b']
    ];
    for (const [key,incident,elapsed,metres,speed,sha] of closures) {
      f=await move(()=>p.selectOption('#stop',key));
      assert.deepEqual([+f.incident,+f.elapsed,+f.metres,+f.speed],[incident,elapsed,metres,speed],key);
      assert.match(await p.getAttribute('#placeName','title'),incident>=4 ? /February 2023 replay/ : /February 2024 replay/);
      assert.equal(await digest(p),sha,key);
    }
    if (hosted) {
      await wait(p,()=>location.hash==='#trip=1707392700000,13379000,14000,wx');
      const held=await open(new URL(p.url()).hash);
      assert.equal(await digest(held),closures.at(-1)[5]);
      await held.close();
    }
    await p.focus('canvas');
    f=await move(()=>p.keyboard.press('ArrowRight'));
    assert.deepEqual([+f.incident,+f.elapsed,+f.speed],[2,13389000,14400]);
    f=await move(()=>p.keyboard.press('ArrowLeft'));
    assert.equal(await digest(p),closures.at(-1)[5]);
    f=await move(()=>p.click('#weather'));
    assert.equal(f.incident,'0');
    assert.equal(+f.total,16558158);
    assert.ok(Math.abs(+f.metres-111810000)<25,'Opt-out preserves the displayed distance');
    assert.equal(await digest(p),'8a6caed87dc857d64607f942c49f68a3b7a8aa7a3c276de1ac26520088c78098');
    const archives=[
      ['primm-dust','100% cloud','3d16e4571c428e52bcb1953fe4977894838907a1768286a828e1148d322744b6'],
      ['ivanpah-lull','100% cloud','5f0632226c5ee85628d7a448d7d3794e65b0d5f848473834705e1103a20912a4'],
      ['ivanpah-count','100% cloud','7e99779aa7cfcbce91e7f58e3eebd297f52de0b980f671e78253f51b40388292'],
      ['rio','1.80 mm/h','f1a39e1347be8483242a84efd2ddcd48945822c9ffbc4c11f902d02d05250522'],
      ['rio-week','0% cloud','69f34f4cea8998be130c58fefd9fd8c5773088c68998b06be87d643638a5d8f4'],
      ['primm-vicinity','0% cloud','b4283ade587e616d4d34a10a91638ae3465b94c9f0f3c75ad9d6b85e66766f7a'],
      ['jean-dry','0% cloud','e46ca495c69d0d27daf4a90d2fb41ff99bb8c555edefb7f1a1aa057f0df32ee1'],
      ['jean-rain','13.00 mm/h','7c5c4c1ec020e2f3fb6fa4806908b4532aa51ff9aaa55a8d426ba228444abc2b'],
      ['jean-clear','0% cloud','9c4043b7efde486dae3e93205446b3e073c79ff8da2305546767ba1eddb07eb8'],
      ['ford-rain','4.90 mm/h','410c98a0fd20b69acc194d690e53ee603bf1e8824218e6fd521d2c21660ef3c7'],
      ['desert-rain','0.80 mm/h','a56ccb662504970e06650d616b74e5e380c76aab880c3a386455b3e6f529ac7f'],
      ['pass-snow','100% cloud','65d4e58297bc76770772aa61c1c409b17c7bff940fdc361583209d8e7c20d2bd'],
      ['pass-feb9','100% cloud','ec558b5c7da906dbbfe63ee17433b5c35b4a043067a32236f25284f6ee74bb5d'],
      ['pass-feb12','NOAA','c5f80f2e6d7408b3cc501a8509b4bbea6548ddca91c0043ceba2f477bfa19992'],
      ['wash-sun','0% cloud','3eafaa8a3931944009ff42d9f5e615630998546a8763d1d2cddab452a795965e'],
      ['wash-rain','4.00 mm/h','f7b5e95c886a792e0d61bc7a2ac384f8c4a58964a2b6b3cf71eb06c73437d9b2']
    ];
    for (const [key,rate,sha] of archives) {
      await move(()=>p.selectOption('#stop',key));
      await wait(p,rate=>document.querySelector('#weather-status').textContent.includes(rate),rate);
      assert.equal(await digest(p),sha,key);
      const f=await state(p);
      assert.match(await p.getAttribute('#earth','href'),new RegExp('/earth/#view='+
        (+f.start + +f.elapsed)+',3[3-6]\\d{6},-11[4-8]\\d{6},560000,1$'));
      assert.match(await p.getAttribute('#la','href'),/,wx$/);
    }
    assert.equal(await p.getAttribute('#weather','aria-pressed'),'true');
    for (const [width,height] of [[360,760],[420,844],[844,390],[1280,800]]) {
      await p.setViewportSize({width,height});
      assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth &&
        document.body.scrollHeight<=innerHeight+2 && document.querySelector('canvas').clientHeight>=130));
    }
    if (hosted) {
      await wait(p,()=>{
        const f=document.querySelector('canvas').dataset;
        return location.hash==='#trip='+[f.start,f.elapsed,f.zoom,'wx'].join(',');
      });
      const deep=await open(new URL(p.url()).hash);
      assert.equal(await digest(deep),archives.at(-1)[2]);
      await deep.close();
    }
    await move(()=>p.click('#weather'));
    assert.equal(await p.getAttribute('#weather','aria-pressed'),'false');
    assert.ok(await p.isHidden('#weather-status'));
    assert.notEqual(await digest(p),archives.at(-1)[2]);
  }
  await p.close();
  await ctx.close();
  assert.deepEqual(errors,[]);
  if (hosted) {
    assert.equal(requested.size,(readFileSync(file,'utf8').match(/ data-archive=/g) || []).length);
    corrupt=true;
    const bad=await browser.newPage();
    await bad.goto(url);
    await wait(bad,()=>document.querySelector('canvas').hidden);
    assert.ok(await bad.isDisabled('#play') && await bad.isVisible('#message'));
    await bad.close();
  }
  console.log('PASS',hosted?'hosted':'offline',cases.length,'frames, resize, seek, time, rewind, replay',JSON.stringify(trip));
}
(async()=>{
  const app=hosted ? await serve() : null;
  try {
    const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || undefined});
    try {await test(browser);} finally {await browser.close();}
  } finally {app?.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
