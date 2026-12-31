'use strict';
// node tests/vegas-observations.cjs /external/staged/site [--outer [--frames]]
// Only serve the public page, the core viewer and its nearby map assets.
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {createServer}=require('node:http');
const {createReadStream,readFileSync}=require('node:fs');
const {join}=require('node:path');
const [root,outerFlag,frameFlag,...extra]=process.argv.slice(2);
assert(root && !root.startsWith('--') && !extra.length &&
  (outerFlag===undefined || outerFlag==='--outer') &&
  (frameFlag===undefined || frameFlag==='--frames'),
  'Usage: node tests/vegas-observations.cjs SITE [--outer [--frames]]');
const outer=outerFlag==='--outer';
const comparePixels=frameFlag==='--frames';
const {chromium}=require('playwright');
const index=readFileSync(join(root,'index.html'),'utf8');
const pins=/data-observations="([0-9a-f]{64}):([0-9a-f]{64})"/.exec(index);
assert(pins,'Need a staged Vegas viewer with archived weather');
const tables=pins.slice(1).map(key=>'la/'+key+'.gz');
const gauge=/data-wash="([0-9a-f]{64})"/.exec(index);
const reader=/data-noaa="([0-9a-f]{64})"/.exec(index);
const readerName=reader && 'weather-'+reader[1]+'.js';
if (reader) assert.equal(createHash('sha256').update(readFileSync(join(root,readerName))).digest('hex'),reader[1]);
const fileGauge=gauge && 'wash-'+gauge[1]+'.bin';
let corrupt=false, countGauge=0, countModule=0;
const seen=[],errors=[];
const server=createServer((request,response)=>{
  const file=new URL(request.url,'http://localhost/').pathname.slice(1)||'index.html';
  const preview=file==='gallery/sun-blocks-view.webp' || file==='gallery/vegas.webp';
  const allowed=outer && (file===fileGauge ||
    /^(?:ridge-d[23]|basin-b1|lots|mountain-(?:roads|streets|(?:traffic|lamps)-[a-f0-9]{64}))\.bin\.gz$/.test(file) ||
    /^lots-[a-f0-9]{64}\/lots\.bin\.gz$/.test(file));
  if (request.method!=='GET' || (!preview && !allowed && file!==readerName && !tables.includes(file) &&
      !/^(?:index\.html|view\.(?:js|css)|worker\.js|vegas\.wasm|deuce\.json|bepis\.txt\.gz|(?:strip|sun|south|north|northcast|west|summerlin|valley|season)\.bin\.gz|(?:city|mountain)-[a-z]+-[0-9a-f]{64}\/[a-z-]+(?:\.bin)?\.gz)$/.test(file))) {
    errors.push('Unexpected file '+file);
    response.writeHead(404).end();
    return;
  }
  if (file===fileGauge) countGauge++;
  if (file===readerName) countModule++;
  if (tables.includes(file)) {
    seen.push(file);
    if (corrupt && file===tables[1]) {
      response.writeHead(200,{'Content-Type':'application/gzip'}).end('incomplete');
      return;
    }
    if (file===tables[0]) response.setHeader('Content-Encoding','gzip');
  }
  const mime={html:'text/html; charset=utf-8',js:'text/javascript',json:'application/json',
    webp:'image/webp',bin:'application/octet-stream',css:'text/css',wasm:'application/wasm',gz:'application/gzip'};
  response.setHeader('Content-Type',mime[file.split('.').at(-1)]);
  const stream=createReadStream(join(root,file));
  stream.on('error',()=>response.writeHead(404).end());
  stream.pipe(response);
});
const wait=(page,fn,arg)=>page.waitForFunction(fn,arg,{timeout:45000});
const state=p=>p.evaluate(()=>[document.querySelector('#status').textContent,
  document.querySelector('#clock').dateTime,document.querySelector('#history-note').textContent,
  {...document.querySelector('#city').dataset}]);
// Read the first exact replay millisecond. The regular test uses the offscreen
// canvas. Here we select the supported transferable byte path, which also
// allows the test to compare the Blood buffer before the clock advances.
function watchFrames(comparePixels) {
  if (comparePixels) Object.defineProperty(HTMLCanvasElement.prototype,'transferControlToOffscreen',{value:undefined});
  window.Worker=class extends Worker {
    constructor(url,options) {
      super(url,options);
      this.addEventListener('message',async ({data:f})=>{
        if (f?.type!=='frame') return;
        if (f.art!==1 || f.imageSource!=='city1') {
          throw new Error('Unregistered Vegas frame at '+f.now+' ('+f.art+', '+f.imageSource+')');
        }
        if (!window.targetFrame || !f.pixels || !(f.history>0)) return;
        const key=[f.now,f.x,f.y].join(',');
        if (key!==window.targetFrame) return;
        window.targetFrame=null;
        const head=new TextEncoder().encode('P6\n2560 1664\n255\n');
        const ppm=new Uint8Array(head.length+2560*1664*3);
        ppm.set(head);
        for (let i=0,j=head.length;i<f.pixels.length;i+=4) {
          ppm[j++]=f.pixels[i]; ppm[j++]=f.pixels[i+1]; ppm[j++]=f.pixels[i+2];
        }
        const hash=await crypto.subtle.digest('SHA-256',ppm);
        window.capturedFrame={key,sha:[...new Uint8Array(hash)].map(v=>v.toString(16).padStart(2,'0')).join('')};
      });
    }
  };
}

async function run(browser,url) {
  const ctx=await browser.newContext({viewport:{width:1120,height:780},serviceWorkers:'block'});
  let opted=false;
  const catalogs=[];
  // Fail closed. Even the optional failure test makes no external request.
  await ctx.route('**/*',async route=>{
    const req=route.request();
    if (req.url().startsWith(url)) return route.continue();
    const u=new URL(req.url()), headers=await req.allHeaders();
    if (!opted || req.method()!=='GET' || !/^https:\/\/noaa-(mrms-pds|goes18)\.s3\.amazonaws\.com$/.test(u.origin) ||
        u.pathname!=='/' || u.searchParams.get('list-type')!=='2' || headers.authorization ||
        headers.cookie || headers.referer) {
      errors.push('Unexpected external request');
      return route.abort();
    }
    catalogs.push(u.hostname);
    return route.fulfill({status:503,headers:{'Access-Control-Allow-Origin':'*'}});
  });
  ctx.on('request',req=>{
    if (!opted && /^https?:/.test(req.url()) && !req.url().startsWith(url)) errors.push('Unexpected external request');
  });
  ctx.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
  const p=await ctx.newPage();
  await p.addInitScript(watchFrames,comparePixels);
  try {
    await p.goto(url);
    await wait(p,()=>document.querySelector('#status').textContent==='Live');
    const opening=(await state(p))[3];
    assert.deepEqual([opening.art,opening.source],['1','city1'],'Illustrated opening frame');
    assert.equal(await p.locator('#art, #switch-map').count(),0,'No alternate Strip input');
    assert.equal(await p.evaluate(()=>document.querySelector('#artist').hidden),false,'City 1 credit');
    assert.deepEqual(seen,[]);
    for (const [id,date] of [['rain','2024-02-05T21:56'],['clear','2024-02-12T21:56'],
        ['wind','2022-01-01T04:00'],['rain','2024-02-05T21:56']]) {
      await p.selectOption('#place',id);
      await wait(p,at=>document.querySelector('#clock').dateTime.startsWith(at) &&
        document.querySelector('#status').textContent==='Replay',date);
      const [,stamp,note,v]=await state(p);
      assert.equal(v.x,'384');
      assert.equal(v.y,'302');
      assert.match(note,/K(LAS|VGT|HND|LSV|BVU)/);
      if (id==='wind') assert.doesNotMatch(note,/radar|GOES/);
      else assert.match(note,/NOAA radar.*GOES-West/);
      console.log(id,stamp,note);
    }
    assert.deepEqual([...seen].sort(),[...tables].sort());
    await p.click('#later');
    await wait(p,()=>document.querySelector('#clock').dateTime.startsWith('2024-02-05T21:57'));
    await p.click('#live');
    await wait(p,()=>document.querySelector('#status').textContent==='Live');
    assert.equal((await state(p))[3].weather,'0');
    assert(await p.isHidden('#history-note'));
    assert.equal(await p.isChecked('#weather'),false);
    await p.setViewportSize({width:384,height:670});
    await p.reload();
    await wait(p,()=>document.querySelector('#status').textContent==='Live');
    assert.equal(seen.length,2);
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    corrupt=true;
    await p.selectOption('#place','rain');
    await wait(p,()=>document.querySelector('#status').textContent==='Preview');
    assert.equal((await state(p))[3].weather,'0');
    corrupt=false;
    await p.selectOption('#place','rain');
    await wait(p,()=>document.querySelector('#status').textContent==='Replay');
    assert.equal(seen.length,6);
    await p.reload();
    await wait(p,()=>document.querySelector('#status').textContent==='Replay');
    assert.equal((await state(p))[3].weather,'7');
    assert.equal(seen.length,8);
    assert.equal(countGauge,0);
    if (outer) {
      assert(fileGauge);
      await p.setViewportSize({width:1120,height:780});
      await p.selectOption('#place','wash-low');
      await p.waitForSelector('#region[open]');
      assert.equal(countGauge,0);
      await p.click('#region-load');
      await p.waitForFunction(()=>document.querySelector('#history-note').textContent.includes('USGS flow') ||
        document.querySelector('#region').open || !document.querySelector('#error').hidden,null,{timeout:150000});
      for (const [id,date] of [['wash-low','2024-02-03T21:45'],['wash-peak','2024-02-05T18:55']]) {
        if (id!=='wash-low') await p.selectOption('#place',id);
        await wait(p,at=>document.querySelector('#clock').dateTime.startsWith(at),date);
        const [,stamp,note,v]=await state(p);
        assert.equal(v.x,'4069');
        assert.equal(v.y,'-4620');
        assert.match(note,/USGS flow/);
        console.log(id,stamp,note);
      }
      // SHA-256 of the 2560 × 1664 PPM from --weather-proof on both hosts.
      const trips=[
        ['dust',1677044760000,3365,1715,'4532e754898706224c4e058804c2c33783133b596ad983c2748ca1e392b32c50'],
        ['dust-later',1677056400000,3365,1715,'28ab4bc7840119a513e41abbd1a3cfc6575e8ad41c1e6416052fa542109b626c'],
        ['connector',1707149566900,4474,1456,'4e4744d9f755da8392767bfdc5df194e76734784697c72c05c9948b9d53ce46e'],
        ['aviators-rain',1693620300000,-9728,3780,'f43e2956e1aea1004fa20dc2f7dbe8a32a348f58419b0679a0f8d403ea20ba9a'],
        ['aviators-sides',1693697275740,-9728,3780,'8b68a6597e5f39963d4de8a9f4e0c440ba029d9680c165e25d69c297bbe77572'],
        ['aviators-gap',1693702800000,-9728,3780,'646a5b1b2408e8fc8a30ffb1abd67893b57490b88ca2c44d9ea214366cfad582'],
        ['garden-quiet',1693615800000,-1304,-2454,'0236baf6a266f71bb03121415bb129b4417627a29da7f7a01e2c49f387a74f54'],
        ['garden',1694220600000,-1304,-2454,'6acd3fcd03227248ba45e07709c4c2b26cbefd076f54109fd489e776895741a5'],
        ['stadium-pass',1707694196600,1280,1344,'3bba20ec42b2b0cb60622e7895ba822d436d9ad2e43a3905ea3496ec679e18b1'],
        ['stadium-field',1707496350000,1280,1344,'088c3969413ca209164277fb4e1e9d53695fd50c0ff8f3f53fad8d30cea7a3e9'],
        ['puebla',1693696258500,-1604,-8354,'0e4c9cad64fd9d29326f3da7c6bc1f0666a23f6edf8b7faac1c2285fbc2dc3f6'],
        ['kyle',1694111672000,-31829,9715,'d199ff9864649824546855cfdb5e0cfbe4afa66756257218900dd32c955fc5ec'],
        ['kyle-leave',1694301749000,-31829,9715,'0429cbbd0610ed2eb24cbd7e908ff1849970f6ad0c2d7ead8a725dbe61c41858']
      ];
      for (const [id,ms,x,y,sha] of trips) {
        const key=[ms,x,y].join(',');
        if (comparePixels) await p.evaluate(k=>{window.targetFrame=k},key);
        await p.selectOption('#place',id);
        await wait(p,at=>document.querySelector('#clock').dateTime.startsWith(at) &&
          document.querySelector('#status').textContent==='Replay',new Date(ms).toISOString().slice(0,19));
        const [,stamp,note,v]=await state(p);
        assert.deepEqual([+v.x,+v.y],[x,y],id);
        assert.match(note,/K(LAS|VGT|HND|LSV|BVU)/);
        assert.doesNotMatch(note,/USGS/);
        assert.deepEqual([v.art,v.source],['1','city1'],id);
        if (comparePixels) {
          await wait(p,k=>window.capturedFrame?.key===k,key);
          assert.equal(await p.evaluate(()=>window.capturedFrame.sha),sha,id);
          console.log('Matched native illustrated frame',id);
        }
        console.log(id,stamp,note);
      }
      assert.equal(countGauge,1);
      await p.selectOption('#place','rain');
      await wait(p,()=>document.querySelector('#city').dataset.x==='384');
      assert.doesNotMatch((await state(p))[2],/USGS/);
      await p.click('#live');
      await wait(p,()=>document.querySelector('#status').textContent==='Live');
      assert.equal((await state(p))[3].weather,'0');
    }
    assert.equal(countModule,0);
    assert.deepEqual(catalogs,[]);
    if (reader) {
      await p.evaluate(()=>{location.hash='#view=1707170160000,384,302'});
      await wait(p,()=>document.querySelector('#status').textContent==='Preview');
      await p.click('#help summary');
      assert.equal(await p.isChecked('#noaa'),false);
      assert.equal(countModule,0);
      opted=true;
      await p.check('#noaa');
      await wait(p,()=>document.querySelector('#grid-tip').textContent==='NOAA unavailable');
      assert.ok(countModule>0);
      assert.deepEqual(catalogs.sort(),['noaa-goes18.s3.amazonaws.com','noaa-mrms-pds.s3.amazonaws.com']);
      assert.equal(await p.isChecked('#weather'),false);
      assert.equal((await state(p))[3].weather,'0');
      opted=false;
      await p.selectOption('#place','rain');
      await wait(p,()=>document.querySelector('#status').textContent==='Replay');
      assert.equal(await p.isChecked('#noaa'),false);
      assert.equal(await p.isDisabled('#noaa'),true);
      assert.equal((await state(p))[3].weather,'7');
      assert.equal(catalogs.length,2);
    }
    assert.deepEqual(errors,[]);
    console.log('Vegas storm, clear sky, wind hold, clock, damage, retry, resize and restart passed');
  } catch (e) {
    console.error(await state(p),errors,seen.length,await p.textContent('#error'));
    throw e;
  } finally { await ctx.close(); }
}
(async()=>{
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  try {
    const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined});
    try {await run(browser,'http://127.0.0.1:'+server.address().port+'/');}
    finally {await browser.close();}
  } finally {server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
