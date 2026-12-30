'use strict';
// Optional Playwright check on a fresh, temporary browser context.
// node tests/earth-browser.cjs /path/to/Earth.html (or the staged index.html)
const assert = require('node:assert/strict');
const {readFileSync,createReadStream} = require('node:fs');
const {createServer} = require('node:http');
const {dirname,join} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const {fixture} = require('./earth-gfs.cjs');
const satellite = require('./weather-goes-fixture.cjs');
const file = process.argv[2], html = readFileSync(file,'utf8');
const archives = [...html.matchAll(/data-archive="([a-f0-9]{64})"/g)].map(m => m[1]+'.gz');
const hosted = archives.length>0;
const script = html.match(/data-worker="([a-f0-9]*)"/)[1]+'.js';
// Read just the index tags, without extracting the offline base64 payloads.
const hours = [...html.matchAll(/data-hour="(\d+)" data-records="(\[[\d,\[\]]+\])"[^>]*>/g)]
  .map(m=>({hour:+m[1],rows:JSON.parse(m[2]),file:archiveName(m[0])}));
function archiveName(tag) {
  const id=tag.match(/data-archive="([a-f0-9]{64})"/);
  return id && id[1]+'.gz';
}
const extended = hours.length>0;
const weather = extended || html.includes('data-size="8306464"');
const mojave = html.includes('data-size="3264068"');
const period = ms => hours.find(h=>h.hour===Math.floor(+ms/3600000)*3600).file;
const hourly = new Set(hours.map(h=>h.file));
const extra=html.match(/data-detail data-bytes="12288068"[^>]*>/);
const supplement=extra && archiveName(extra[0]);
const startup = archives.filter(name=>name!==supplement && !hourly.has(name));
let url = pathToFileURL(file).href;
const seen = new Set();
const pulls = [];
let block = '';
async function serve() {
  const app = createServer((req,res) => {
    const folder = '/earth/', name = req.url.slice(folder.length);
    if (hourly.has(name)) pulls.push(name); // includes intentionally blocked hours
    if (req.method !== 'GET' || !req.url.startsWith(folder) ||
        (name && ((!archives.includes(name) && name!==script) || name===block))) return res.writeHead(404).end();
    const stream = createReadStream(name ? join(dirname(file),name) : file);
    stream.on('error',()=>res.destroy());
    res.setHeader('Content-Type',name===script ? 'application/javascript' : name ? 'application/gzip' : 'text/html; charset=utf-8');
    if (name) {
      seen.add(name);
      // Exercise both pre-decoded and ordinary gzip responses.
      if (archives.indexOf(name)%2===0) res.setHeader('Content-Encoding','gzip');
    }
    stream.pipe(res);
  });
  await new Promise((resolve,reject)=>app.once('error',reject).listen(0,'127.0.0.1',resolve));
  url = 'http://127.0.0.1:'+app.address().port+'/earth/';
  return app;
}
const digest = page => page.evaluate(async () => {
  const rgba = document.querySelector('canvas').getContext('2d').getImageData(0,0,2560,1664).data;
  const header = new TextEncoder().encode('P6\n2560 1664\n255\n');
  const ppm = new Uint8Array(header.length+2560*1664*3);
  ppm.set(header);
  for (let i=0,j=header.length; i<rgba.length; i+=4) {
    ppm[j++]=rgba[i]; ppm[j++]=rgba[i+1]; ppm[j++]=rgba[i+2];
  }
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256',ppm))]
    .map(v=>v.toString(16).padStart(2,'0')).join('');
});
const state = p => p.evaluate(()=>({...document.querySelector('#canvas').dataset}));
async function settle(p,prev=0) {
  await p.waitForFunction(last=>{
    const d=document.querySelector('#canvas').dataset;
    return (+d.frame>last && d.draft==='false') || document.querySelector('#note').textContent.includes('Could not');
  },prev,{timeout:20000});
  assert.equal(await p.textContent('#note'),'');
  return state(p);
}
async function change(p,action) {
  const f = +(await state(p)).frame;
  await action();
  return settle(p,f);
}
const epoch='1707170160000', control='1707774960000', late='1707169500000';
// Native Mojave captures at the eight original comparison times.
const skyViews = new Map([
  ['1677044760000','cbb1b084d3fd4d75ef7df95e7559e76af92ae7c91f364e23b179120162f09bb8'],
  ['1693092120000','b30316c83a7172095416556952c6b87f7ea3b81e178dfa403616acc98c72aa4a'],
  ['1693696920000','83914ddbbbad880dc9b5249de34ae24b0e03fc7c421e72399c6f483bd9767d31'],
  ['1694301720000','bb7700bd29bc8b7c0082ff3b840aaa05840a3b4c21e82c4b6ddce0f6ceca3f4a'],
  ['1707159329000','ba85bf58a70339bbdb1f36159e0d2a08b23e2f4f6aa2ac4e53923150a7daab32'],
  ['1707170160000','7dbd0a0354183258bd6316d9c541c3766ab81268b7cdb0139aaa596b5331b0e2'],
  ['1707242400000','dd83657c3973c48ffe30cb2445e78e1377ab370fedea73a06ad4600515d72828'],
  ['1707774960000','43185f33c7ea094bd5517e7e29813e5b923752f5fd86cfa3351aa8facdebe34e']
]);
const start = '#view='+epoch+',35000000,-117000000,11700000,1';
const base = '85a40f7ae2cc343ec7bbe8944d1a47718c56ad5c2ed3688be8cb6c4d684851ec';
// A known screen ray intersects the same ground point after a wheel step.
function ray(view,x,y) {
  const rad=Math.PI/180, h=+view.alt/6371008.8, d=h*(2+h), a=+view.lat*rad/1e6;
  const u=(x-640)/970, v=(416-y)/970, t=d/(1+h+Math.sqrt(1-d*(u*u+v*v)));
  const localX=t*u, localY=t*v, z=1+h-t;
  return [Math.asin(Math.sin(a)*z+Math.cos(a)*localY)/rad,
    +view.lon/1e6+Math.atan2(localX,Math.cos(a)*z-Math.sin(a)*localY)/rad];
}
async function test(browser) {
  const errors = [];
  const ctx = await browser.newContext({viewport:{width:1280,height:832},offline:!hosted,hasTouch:true});
  // Intercept every NOAA call in the browser test. The real provider is
  // never contacted by the automated checks, even during the opt-in path.
  const provider='https://noaa-gfs-bdp-pds.s3.amazonaws.com/';
  const goes='https://noaa-goes18.s3.amazonaws.com/';
  const remote=[];
  const lists=[];
  let opted=false,damage=false,pause;
  const {raw,source}=satellite({whole:true,index:0});
  await ctx.route(goes+'**',async route=>{
    const req=route.request(), u=new URL(req.url()), h=await req.allHeaders();
    if (!opted || req.method()!=='GET' || h.cookie || h.authorization || h.referer) {
      errors.push('Unexpected satellite request');
      return route.abort();
    }
    const headers={'Access-Control-Allow-Origin':'*'};
    if (u.pathname==='/') {
      const prefix=u.searchParams.get('prefix');
      lists.push(prefix);
      if (pause) {
        await pause;
        return route.abort().catch(()=>{});
      }
      if (prefix!=='ABI-L2-ACMC/2024/036/21/') return route.fulfill({status:503,headers});
      // End 21:53:54.3, posted 21:55:08. This is a retrospective scan
      // at the selected 21:55:00, never an as-of publication.
      const body='<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'+
        '<Name>noaa-goes18</Name><Prefix>'+prefix+'</Prefix><KeyCount>1</KeyCount>'+
        '<MaxKeys>32</MaxKeys><IsTruncated>false</IsTruncated><Contents><Key>'+source.key+
        '</Key><LastModified>2024-02-05T21:55:08.000Z</LastModified><Size>'+raw.length+
        '</Size></Contents></ListBucketResult>';
      return route.fulfill({status:200,headers,body});
    }
    const span=/^bytes=(\d+)-(\d+)$/.exec(h.range);
    if (u.pathname!=='/'+source.key || !span || +span[2]>=raw.length || +span[2]-span[1]>=131072) {
      errors.push('Unexpected satellite range');
      return route.abort();
    }
    headers['Last-Modified']=new Date(source.arrival*1000).toUTCString();
    return route.fulfill({headers,status:206,body:raw.subarray(+span[1],+span[2]+1)});
  });
  await ctx.route(provider+'**',async route=>{
    const req=route.request(), path=req.url().slice(provider.length);
    const m=/^gfs\.(\d{8})\/(\d{2})\/atmos\/gfs\.t\2z\.pgrb2\.0p25\.f(\d{3})(\.idx)?$/.exec(path);
    if (!opted || !m || req.method()!=='GET') {
      errors.push('Unexpected weather request');
      return route.abort();
    }
    const h=req.headers();
    if (h.cookie || h.authorization || h.referer) errors.push('Unexpected request headers');
    const {index,b}=fixture(m[1]+m[2],Number(m[3]));
    const day=m[1], cycle=Date.UTC(+day.slice(0,4),+day.slice(4,6)-1,+day.slice(6),+m[2]);
    const headers={'Access-Control-Allow-Origin':'*','Last-Modified':new Date(cycle+12345000).toUTCString()};
    remote.push(path);
    if (m[4]) return route.fulfill({headers,status:200,body:index});
    if (h.range!=='bytes=5000-5216') errors.push('Unexpected GFS range');
    return route.fulfill({headers,status:damage ? 200 : 206,body:b});
  });
  ctx.on('request',req => {
    if (opted && (req.url().startsWith(provider) || req.url().startsWith(goes))) return;
    if (/^https?:/.test(req.url()) && !(hosted && req.url().startsWith(url))) errors.push('external request');
  });
  const open = async fragment => {
    const p = await ctx.newPage();
    p.on('pageerror',e=>errors.push(e.message));
    await p.goto(url+fragment);
    await settle(p);
    return p;
  };
  let p = await open(start);
  const first = await state(p);
  assert.equal(first.ms,epoch);
  assert.equal(first.weather,weather ? '1' : '0');
  assert.equal(first.frame,'1');
  if (supplement) assert(!seen.has(supplement),'A world visit must not fetch the close survey');
  const overcast='3e3b3a28cd363c817a83f56e689c6542e68aab5d040fe27424d56f20ed34c7f1';
  assert.equal(await digest(p),weather ? overcast : base);
  let earlierBase;
  if (extended) {
    const rows=hours.flatMap(h=>h.rows), times=rows.map(r=>String(r[0]*1000));
    assert.equal(new Set(hours.map(h=>h.hour)).size,57);
    assert.equal(hours.length,57);
    assert.equal(rows.length,96);
    assert.equal(new Set(times).size,96);
    assert.equal(rows.filter(r=>r[5]).length,36);
    const menu=await p.locator('#archive').evaluate(el=>[...el.options].map(o=>o.value).filter(Boolean));
    assert.deepEqual(menu,[...skyViews.keys(),...times.filter(t=>!skyViews.has(t))]);
    if (hosted) {
      assert.equal(hourly.size,57);
      assert.deepEqual(seen,new Set([...startup,period(epoch)]));
      assert.deepEqual(pulls,[period(epoch)]);
    }
    // Both selections use one file. The earlier GOES scan was posted
    // twelve seconds after its comparison time and must be labelled replay.
    let earlier;
    for (const ms of [late,epoch,late,epoch]) {
      const replay=await change(p,()=>p.selectOption('#archive',ms));
      assert.equal(replay.ms,ms);
      assert.equal(replay.weather,'1');
      assert.equal(await p.inputValue('#clock'),ms===late ? '21:45' : '21:56');
      assert.equal(new URL(p.url()).hash,start.replace(epoch,ms));
      if (hosted) {
        assert(await p.isDisabled('#current'));
        for (const name of ['la','vegas','drive']) {
          const link=await p.getAttribute('#'+name,'href');
          assert(link.includes((name==='drive'?'#drive=':'#view=')+ms+',') && link.endsWith(',wx'));
        }
      }
      if (ms===late) {
        assert.match(await p.textContent('#source'),/GOES-18 replay 21:43:54 UTC/);
        assert.match(await p.getAttribute('#source','title'),/Posted 2024-02-05 21:45:12 UTC · Retrieved /);
        const hash=await digest(p);
        assert.notEqual(hash,overcast);
        if (earlier) assert.equal(hash,earlier);
        else {
          earlier=hash;
          // Even the unclouded globe changes with the Sun. Save the
          // matching minute as a control for the unavailable file below.
          await change(p,()=>p.click('#clouds'));
          earlierBase=await digest(p);
          assert.notEqual(earlierBase,hash);
        }
      } else {
        assert.doesNotMatch(await p.getAttribute('#source','title'),/Retrieved/);
        assert.equal(await digest(p),overcast);
      }
    }
    assert.deepEqual(pulls,hosted ? [period(epoch)] : []);
  }
  if (weather) {
    assert.match(await p.textContent('#source'),/GOES-18 21:53:54 UTC where observed/);
    if (hosted) {
      for (const name of ['la','vegas','drive']) {
        assert.ok((await p.getAttribute('#'+name,'href')).endsWith(',wx'));
      }
    }
    await change(p,()=>p.click('#clouds'));
    assert.equal(await digest(p),base);
    const dry = await change(p,()=>p.selectOption('#archive',control));
    assert.equal(dry.ms,control);
    assert.match(await p.textContent('#source'),/GOES-18 21:53:55 UTC/);
    assert.equal(await digest(p),'515a389bf13886c1d2d030082e86d15c58fa60ff61442eb15c09d7cd431508d7');
    const clear=await change(p,()=>p.selectOption('#place','vegas'));
    assert.equal(clear.goes,'3');
    if (mojave) assert.equal(await digest(p),'83a5ef41ebc93eb30fa0697d5b674dfbca369c3401813a4ebdfb5bd2e89dd396');
    assert.match(await p.textContent('#source'),/ · 0% cloud nearby/);
    // Keep the Mojave camera parked through all eight named comparisons.
    const desert=await change(p,()=>p.selectOption('#place','mojave'));
    for (const [utc,sha] of skyViews) {
      const view=await change(p,()=>p.selectOption('#archive',utc));
      assert.equal(view.ms,utc);
      assert.equal(view.weather,'1');
      for (const field of ['lat','lon','alt']) assert.equal(view[field],desert[field]);
      if (mojave) assert.equal(await digest(p),sha,'Mojave '+utc);
      assert.match(await p.textContent('#source'),/GOES-18/);
      assert.match(await p.getAttribute('#source','title'),/GFS .* valid .* UTC .*Cycle .*Posted .*GOES-18/);
      if (hosted) assert(await p.isDisabled('#current'));
    }
    // A non-menu second keeps its exact clock and camera. Orbit and
    // low altitude share a clock even below the cloud deck.
    const seek=(ms,alt=560000)=>change(p,()=>p.evaluate(([t,h])=>{
      location.hash='#view='+t+',35100000,-117000000,'+h+',1';
    },[ms,alt]));
    const last=1707243534000;
    const measured=await seek(last);
    assert.equal(+measured.ms,last);
    assert.equal(measured.weather,'1');
    assert.equal(+measured.goes&3,3);
    assert.match(await p.textContent('#source'),/GOES-18 17:58:54 UTC/);
    assert.equal(await p.inputValue('#archive'),'');
    assert.equal((await seek(last+1)).goes,'0');
    assert.match(await p.textContent('#source'),/Model only/);
    assert.doesNotMatch(await p.getAttribute('#source','title'),/17:58:54/);
    assert.equal((await seek(1707246000000)).weather,'0');
    assert.equal(await p.isDisabled('#clouds'),true);
    assert.equal((await seek(last,12500)).weather,'0');
    assert.match(await p.textContent('#source'),/Below the cloud layer/);
    if (hosted) assert.ok((await p.getAttribute('#drive','href')).endsWith(',wx'));
    await change(p,()=>p.click('#clouds'));
    if (hosted) assert.ok(!(await p.getAttribute('#drive','href')).endsWith(',wx'));
    await change(p,()=>p.selectOption('#archive',epoch));
    await change(p,()=>p.selectOption('#place','mojave'));
    assert.equal(await digest(p),mojave ?
      '7dbd0a0354183258bd6316d9c541c3766ab81268b7cdb0139aaa596b5331b0e2' :
      '9146b5b03648772b6df259b28bfed74a920f0c6ba0921a7883511275b2b9d93e');
  }
  if (extended) {
    // Feb 6 now has a recording from 21:15:30. Its satellite expires
    // before 21:56, but its GFS field remains valid for the hour.
    const later=await change(p,()=>p.fill('#date','2024-02-06'));
    assert.equal(+later.ms,Date.UTC(2024,1,6,21,56));
    assert.equal(later.weather,'1');
    assert.equal(later.goes,'0');
    assert.match(await p.textContent('#source'),/Model only/);
    assert.equal(await p.inputValue('#archive'),'');
    if (hosted) assert.equal(await p.getAttribute('#drive','href'),'../drive/#drive='+later.ms+',0,7000,wx');
  }
  // Leave the local archive for the opt-in NOAA test.
  await change(p,()=>p.fill('#date','2024-02-07'));
  assert.equal((await state(p)).weather,'0');
  assert.match(await p.textContent('#source'),/No observations/);
  assert.equal(await p.isVisible('#la'),hosted);
  if (hosted) {
    const city = await change(p,()=>p.selectOption('#place','la'));
    assert.equal(await p.getAttribute('#la','href'),'../la/#view='+city.ms+',0,0,380');
    const vegas = await change(p,()=>p.selectOption('#place','vegas'));
    assert.equal(await p.getAttribute('#vegas','href'),'../#view='+vegas.ms+',382,196');
    assert.equal(await p.getAttribute('#drive','href'),'../drive/#drive='+vegas.ms+',0,7000');
    if (extended) {
      const visited=[...skyViews.keys(),Date.UTC(2024,1,6,21,56)].map(period);
      assert.deepEqual(seen,new Set([...startup,...visited,...(supplement?[supplement]:[])]));
      assert.deepEqual(new Set(pulls),new Set(visited));
    } else assert.equal(seen.size,archives.length);
  }
  await change(p,()=>p.click('#home'));
  await p.focus('#canvas');
  const right = await change(p,()=>p.keyboard.press('ArrowRight'));
  assert(+right.lon>-117000000);
  await change(p,()=>p.keyboard.press('Home'));
  const box = await p.locator('#canvas').boundingBox();
  await p.evaluate(()=>{
    const canvas=document.getElementById('canvas');
    canvas.addEventListener('wheel',e=>{
      const b=canvas.getBoundingClientRect();
      window.anchor=[(e.clientX-b.left)*1280/b.width,(e.clientY-b.top)*832/b.height];
    },{once:true});
  });
  await p.mouse.move(box.x+box.width*.60,box.y+box.height*.48);
  const zoom = await change(p,()=>p.mouse.wheel(0,-180));
  assert(+zoom.alt<11700000 && +zoom.lon>-117000000,JSON.stringify(zoom));
  const anchor = await p.evaluate(()=>window.anchor);
  const a = ray(first,...anchor), b = ray(zoom,...anchor);
  assert(Math.hypot(a[0]-b[0],a[1]-b[1])<.0001,JSON.stringify({a,b,anchor,zoom}));
  const drag = await change(p,async()=>{
    await p.mouse.down();
    await p.mouse.move(box.x+box.width*.68,box.y+box.height*.49,{steps:8});
    await p.mouse.up();
  });
  assert(+drag.lon<+zoom.lon);
  assert(p.url().endsWith('#view='+[drag.ms,drag.lat,drag.lon,drag.alt,1].join(',')));
  const afterDrag = await digest(p);
  await p.reload();
  await settle(p);
  assert.equal(await digest(p),afterDrag);
  const cdp = await ctx.newCDPSession(p);
  const touch = (type,d)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:d ?
    [1,-1].map((sign,id)=>({id,x:box.x+box.width/2+sign*d,y:box.y+box.height/2})) : []});
  const pinch = await change(p,async()=>{
    await touch('touchStart',40);
    await touch('touchMove',60);
    await touch('touchEnd',0);
  });
  await cdp.detach();
  assert(+pinch.alt<+drag.alt);
  await p.selectOption('#place','target');
  assert(await p.isVisible('#coordinates'));
  await p.fill('#lat','90.001');
  assert(!await p.locator('#position').evaluate(form=>form.checkValidity()));
  await p.fill('#lat','-3.141592');
  await p.fill('#lon','180');
  await p.fill('#alt','9000000');
  const chosen = await change(p,()=>p.click('#position button[type=submit]'));
  assert.deepEqual([+chosen.lat,+chosen.lon,+chosen.alt],[-3141592,-180000000,9000000]);
  const fit = () => p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>{
    const b=document.querySelector('canvas').getBoundingClientRect();
    resolve(document.body.scrollWidth<=innerWidth && b.height>=140 && b.x>=-1 &&
      b.right<=innerWidth+1 && b.top>0 && b.bottom<innerHeight && Math.abs(b.width/b.height-1280/832)<.002);
  }))));
  for (const [width,height] of [[320,560],[390,844],[571,480],[844,390],[980,680],[1280,800]]) {
    await p.setViewportSize({width,height});
    assert(await fit(),'Layout at '+width+'×'+height);
  }
  assert.equal(await p.isVisible('#current'),hosted);
  assert.equal(seen.has(script),false);
  assert.equal(remote.length,0);
  assert.deepEqual(lists,[]);
  if (hosted) {
    opted=true;
    const snapshot=await change(p,()=>p.click('#current'));
    assert.equal(snapshot.weather,'3');
    assert.equal(snapshot.goes,'0');
    assert.match(await p.textContent('#source'),/Model only/);
    assert.equal(snapshot.lon,chosen.lon);
    assert.equal(snapshot.ms,chosen.ms);
    assert.match(remote[0],/^gfs\.20240207\/18\/.*f003\.idx$/);
    assert.match(await p.textContent('#source'),/GFS archive · \+3 h forecast · 21:00 UTC/);
    assert(seen.has(script));
    assert.equal(remote.length,2);
    const before=await digest(p);
    damage=true;
    await p.click('#current');
    await p.waitForFunction(()=>document.querySelector('#source').textContent.includes('NOAA unavailable'));
    assert.equal(remote.length,4);
    assert.equal(await digest(p),before);
    opted=false;
    await p.focus('#canvas');
    assert.equal((await change(p,()=>p.keyboard.press(']'))).weather,'0');
    assert.equal((await change(p,()=>p.keyboard.press('['))).weather,'3');
    assert.equal(await digest(p),before);
    await p.reload();
    const again=await settle(p);
    assert.equal(again.weather,'0');
    assert.equal(again.ms,snapshot.ms);
    assert.equal(remote.length,4);
    const choose = ms=>change(p,()=>p.evaluate(t=>{
      location.hash='#view='+t+',35000000,-117000000,11700000,1';
    },ms));
    for (const unsupported of [Date.UTC(2021,2,22,12)-1,Date.UTC(2099,11,31)]) {
      assert.equal((await choose(unsupported)).weather,'0');
      assert(await p.isDisabled('#current'));
    }
    assert.equal(remote.length,4);
    damage=false;
    const leap=Date.UTC(2024,1,29), selected=leap+3599999;
    await choose(selected);
    assert.equal(remote.length,4);
    opted=true;
    const analysis=await change(p,()=>p.click('#current'));
    opted=false;
    assert.equal(analysis.weather,'3');
    assert.equal(+analysis.ms,selected);
    assert.match(remote[4],/^gfs\.20240229\/00\/.*f000\.idx$/);
    assert.match(await p.textContent('#source'),/GFS archive · analysis · 00:00 UTC/);
    assert.match(await p.getAttribute('#source','title'),/Product posted 2024-02-29 03:25:45 UTC/);
    assert.equal((await choose(selected+1)).weather,'0');
    assert.equal((await choose(leap)).weather,'3');
    assert.equal((await choose(leap-1)).weather,'0');
    assert.equal(remote.length,6);
    if (weather) {
      const preceding=await choose(+epoch-60000);
      if (extended) {
        assert.equal(preceding.weather,'1');
        assert.equal(preceding.goes,'1');
        assert.match(await p.textContent('#source'),/GOES-18 replay 21:43:54 UTC/);
        assert.equal(await p.inputValue('#archive'),'');
        assert.equal(await p.isDisabled('#current'),false);
        assert.equal(remote.length,6);
        assert.equal(await p.getAttribute('#drive','href'),'../drive/#drive='+preceding.ms+',0,7000,wx');
      }
      opted=true;
      const paired=await change(p,()=>p.click('#current'));
      opted=false;
      assert.equal(paired.weather,'3');
      assert.equal(paired.goes,'1');
      assert.equal(await p.getAttribute('#drive','href'),'../drive/#drive='+paired.ms+',0,7000');
      assert.match(await p.textContent('#source'),/GOES-West 21:53:54 UTC/);
      assert.match(await p.getAttribute('#source','title'),/Posted 2024-02-05 21:55:08 UTC/);
      const requests=lists.length;
      const local=await change(p,()=>p.selectOption('#place','mojave'));
      assert.equal(+local.goes,3|(100<<2));
      assert.match(await p.textContent('#source'),/100% cloud nearby/);
      await p.setViewportSize({width:320,height:560});
      assert(await fit(),'Narrow layout with active western and regional observations');
      await p.setViewportSize({width:1280,height:800});
      const hidden=await change(p,()=>p.click('#clouds'));
      assert.equal(hidden.goes,'0');
      assert.equal((await change(p,()=>p.click('#clouds'))).goes,local.goes);
      await change(p,()=>p.selectOption('#place','home'));
      assert.equal((await choose(+epoch-60001)).goes,'0'); // before the selected acquisition
      assert.equal((await choose(+epoch-60000)).goes,'1');
      assert.equal(lists.length,requests);
      for (const ms of [epoch,control]) {
        assert.equal((await change(p,()=>p.selectOption('#archive',ms))).weather,'1');
        assert(await p.isDisabled('#current'));
        assert.match(await p.textContent('#source'),/GOES-18/);
        assert.equal(await digest(p),ms===epoch ? overcast :
          '515a389bf13886c1d2d030082e86d15c58fa60ff61442eb15c09d7cd431508d7');
      }
    }
    const present=await change(p,()=>p.click('#now'));
    assert.equal(present.weather,'0');
    const count=remote.length;
    opted=true;
    const current=await change(p,()=>p.click('#current'));
    opted=false;
    assert.equal(current.weather,'2');
    assert.equal(current.ms,present.ms);
    assert.match(await p.textContent('#source'),/GFS model/);
    assert.equal(remote.length,count+2);
    assert.equal((await choose(selected)).weather,'0');
    assert.equal(remote.length,count+2);
    // Leave a NOAA listing in flight and seek away. A delayed answer must
    // never switch on a model or overwrite the new clock's source label.
    let release;
    pause=new Promise(resolve=>release=resolve);
    opted=true;
    const pending=p.waitForRequest(r=>r.url().startsWith(goes));
    await p.click('#current');
    await pending;
    const moved=await choose(selected+7200000);
    release();
    pause=undefined;
    assert.equal(await p.isDisabled('#current'),false);
    await p.waitForTimeout(100);
    opted=false;
    assert.deepEqual(await state(p),moved);
    assert.equal(moved.goes,'0');
    assert.match(await p.textContent('#source'),/No observations/);
  }
  await p.click('#about');
  assert(await p.isVisible('#info'));
  assert.equal(await p.isVisible('#terrainInfo'),mojave);
  await p.click('#close');
  await p.close();
  // The default path uses the worker-owned canvas where available.
  p = await open('');
  const idle = await state(p);
  assert.deepEqual([idle.lat,idle.lon,idle.alt],['35000000','-117000000','11700000']);
  await p.waitForTimeout(400);
  assert.deepEqual(await state(p),idle);
  await change(p,()=>p.click('#in'));
  await p.close();
  if (hosted && weather) {
    const mark=pulls.length;
    block = extended ? period(epoch) : archives[2];
    p = await open(start);
    assert.equal(await digest(p),base);
    assert.match(await p.textContent('#source'),/unavailable/);
    assert.equal(await p.getAttribute('#terrainInfo','hidden')===null,mojave);
    if (extended) {
      assert.equal((await state(p)).weather,'-2');
      assert.deepEqual(pulls.slice(mark),[period(epoch)]);
      // An unrelated hour still opens. Retry the missing hour on the
      // same page, without showing the previous hour or calling NOAA.
      const other=await change(p,()=>p.selectOption('#archive',control));
      assert.equal(other.weather,'1');
      assert.match(await p.textContent('#source'),/GOES-18 21:53:55 UTC/);
      const missing=await change(p,()=>p.selectOption('#archive',late));
      assert.equal(missing.weather,'-2');
      assert.equal(missing.goes,'0');
      assert.match(await p.textContent('#source'),/unavailable/);
      assert.equal(await digest(p),earlierBase);
      block='';
      const recovered=await change(p,()=>p.selectOption('#archive',epoch));
      assert.equal(recovered.weather,'1');
      assert.match(await p.textContent('#source'),/GOES-18 21:53:54 UTC/);
      assert.equal(await digest(p),overcast);
      assert.deepEqual(pulls.slice(mark),[epoch,control,late,epoch].map(period));
    }
    await p.close();
  }
  if (mojave) {
    // Both the optional package and the original deployment use the
    // same stationary night camera. Return by URL to verify a reverse zoom.
    block='';
    const view='#view=1798513200000,36114200,-115172800,';
    const cases=[
      [98000,'3a2c37613e5a022771f5f929a6555af2217efc24815bdbfb614afa90219f72b3',
             '81da85548c8ccbd508058e64b33fa411c48be64285eb7640084bbc24c9368579'],
      [212000,'231d7df24b048dddf040aa845223aaf3d36acdf64824fdfef81d5ea53db9ddc6',
             '782e16132a91e77a45443fe790ca5865f7201dff2805166bd406598d2b646433'],
      [560000,'da96629bf173a1ce38ebd6619e901f90b5afecef09a7231a298b554a5abab327',
             'da96629bf173a1ce38ebd6619e901f90b5afecef09a7231a298b554a5abab327'],
    ];
    p=await open(view+'98000,0');
    for (const [altitude,fine,coarse] of [...cases,...cases.slice(0,2).reverse()]) {
      const target=view+altitude+',0';
      if (new URL(p.url()).hash!==target) {
        await change(p,()=>p.evaluate(hash=>{location.hash=hash;},target));
      }
      assert.equal(await digest(p),extra ? fine : coarse,'night altitude '+altitude);
    }
    await p.close();
  }
  if (extra) {
    const close='#view=1798480800000,34289000,-117646000,86000,0';
    const fine='c799d1b24caccf74bbcf17ee7a1730d1ad5ddc5c7ca9c63daa60fe847cde2f59';
    const coarse='5575aee76091c435eaff3b5cdd40609205d630c5140c328780b583ccbda81d92';
    block='';
    p=await open(close);
    assert.equal(await digest(p),fine);
    assert.match(await p.textContent('#detailNote'),/200 m detail survey is ready/);
    await p.close();
    if (process.argv[3]==='--bands') {
      const folder=process.argv[4], zoom='#view=1780344000000,35266336,-115318755,8000,0';
      const base='47774ddcb8d7ed34bc64adea6aee4e9f1d084b724f4ff091c0d821f29d56f29f';
      const both='c9acad6072f776cf897abb595270f36551097b5a3ed76d09988dafde06dde4bc';
      p=await open(zoom);
      assert.equal(await digest(p),base);
      await p.click('#about');
      await p.click('#bandPick summary');
      assert(await p.isVisible('#bandFiles'));
      await p.setInputFiles('#bandFiles',{name:'invalid.bin',mimeType:'application/octet-stream',buffer:Buffer.alloc(8)});
      await p.waitForFunction(()=>document.querySelector('#bandNote').textContent.includes('Could not verify'));
      assert.equal(await digest(p),base);
      const load=paths=>change(p,()=>p.setInputFiles('#bandFiles',paths.map(name=>join(folder,'mojave-'+name+'.bin'))));
      await load(['relief']);
      assert.equal(await digest(p),'1bac5978b3fad06f089b8fb000d6833941b9a0bd81fabb7d270ddb1a91f8c049');
      await load(['material']);
      assert.equal(await digest(p),both);
      await p.setViewportSize({width:360,height:612});
      assert(await p.evaluate(()=>document.querySelector('#info').scrollWidth<=document.querySelector('#info').clientWidth));
      await change(p,()=>p.click('#bandClear'));
      assert.equal(await digest(p),base);
      await load(['material','relief']);
      assert.equal(await digest(p),both);
      await p.click('#close');
      assert.equal(new URL(p.url()).hash,zoom,'same camera and clock');
      await p.reload();
      await settle(p);
      assert.equal(await digest(p),base,'files do not persist across reloads');
      await p.close();
      console.log('Local Mojave relief, colour, removal, replacement and reload passed');
    }
    if (supplement) {
      block=supplement;
      p=await open(close);
      assert.equal(await digest(p),coarse);
      await p.click('#about');
      assert(await p.isVisible('#detailFile'));
      assert(!await p.isVisible('#bandPick'));
      const input={name:'earth-mojave-200.bin',mimeType:'application/octet-stream'};
      await p.setInputFiles('#detailFile',{...input,buffer:Buffer.alloc(8)});
      assert.equal(await digest(p),coarse);
      const raw=require('node:zlib').gunzipSync(readFileSync(join(dirname(file),supplement)));
      await change(p,()=>p.setInputFiles('#detailFile',{...input,buffer:raw}));
      assert.equal(await digest(p),fine);
      assert(!await p.isVisible('#detailFile'));
      assert.equal(new URL(p.url()).hash,close);
      await p.close();
    }
  }
  if (hosted && mojave) {
    block = archiveName(html.match(/data-size="3264068"[^>]*>/)[0]);
    p = await open(start);
    await change(p,()=>p.selectOption('#place','mojave'));
    if (weather) assert.equal(await digest(p),'9146b5b03648772b6df259b28bfed74a920f0c6ba0921a7883511275b2b9d93e');
    await p.click('#about');
    assert(!await p.isVisible('#terrainInfo'));
    await p.close();
  }
  await ctx.close();
  assert.deepEqual(errors,[]);
  console.log('Earth browser controls, stationary camera, replay and sizing passed.',
    hosted?'Hosted':'Offline',weather?'with clouds':'without clouds');
}
(async()=>{
  const app = hosted && await serve();
  try {
    const browser = await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH});
    try {await test(browser);} finally {await browser.close();}
  } finally {if (app) app.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
