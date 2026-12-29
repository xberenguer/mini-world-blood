'use strict';
// node web/la/check.cjs /path/to/Los-Angeles.html [directory of native .sha files]
// Optional LA_PERSONAL points to two *local* wallpapers. No screenshots are taken.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const [file, checks] = process.argv.slice(2);
const hosted = process.env.LA_HOSTED === '1';
const requested = new Set();
let url = pathToFileURL(file).href;
// Exercise the deployed directory through an isolated loopback origin.
// Only serve the assembled HTML and hash-named layers next to it.
async function serve() {
  const {createServer} = require('node:http');
  const {createReadStream} = require('node:fs');
  const {dirname} = require('node:path');
  const app = createServer((req,res) => {
    const layer = /^\/la\/([0-9a-f]{64}\.gz)$/.exec(req.url);
    if (req.method !== 'GET' || (!layer && req.url !== '/la/')) {
      res.writeHead(404).end();
      return;
    }
    const stream = createReadStream(layer ? join(dirname(file),layer[1]) : file);
    stream.on('error', () => res.destroy());
    res.setHeader('Content-Type',layer ? 'application/gzip' : 'text/html; charset=utf-8');
    if (layer) {
      requested.add(layer[1]);
      // Both pre-decompressed responses and actual archives must work.
      if (parseInt(layer[1][0],16) < 8) res.setHeader('Content-Encoding','gzip');
      res.setHeader('Cache-Control','public, max-age=86400, immutable');
    }
    stream.pipe(res);
  });
  await new Promise((resolve,reject) => app.once('error',reject).listen(0,'127.0.0.1',resolve));
  url = 'http://127.0.0.1:'+app.address().port+'/la/';
  return app;
}
const samples = {
  hall:[1798408836217,0,0,3300], noon:[1798408836217,-560700,203800,1100],
  night:[1798426884121,-560700,203800,1350], lake:[1798408836217,-1600000,2200000,2800],
  station:[1798408836217,-677355,-259460,16000], junction:[1798473600000,-532000,992000,5000],
  park:[1798426884121,-206000,157000,4300],
  nyela:[1798790395000,-206000,157000,4300],
  civic:[1798790400000,62000,43000,6500],
  post:[1798790520000,62000,43000,6500],
  skyline:[1798408836217,-1057000,-265000,2350],
  broadway:[1798408836217,-242000,-11000,11000],
  bank:[1798408836217,-1057000,-172000,5200],
  wilshire:[1798408836217,-1580000,-271000,5400],
  wells:[1798408836217,-830000,-10000,6100],
  arena:[1798408836217,-2265000,-1166000,3800],
  ramp:[1798426884121,-2892000,-1700000,3000],
  usc:[1798408836217,-3937000,-3430000,4100],
  bowl:[1798408836217,-4203000,-4353000,5200],
  trains:[1798606482000,755000,242000,25000],
  depart:[1798606573000,755000,242000,15000],
  big:[1798408836217,-1288000,-8814000,19],
  core:[1798408836217,-1288000,-814000,38],
  nightwide:[1798430436217,-1288000,-8814000,19],
  metro:[1798408836217,-4800000,-2400000,79],
  santamonica:[1798408836217,-23449000,-4540000,280],
  lax:[1798408836217,-15417000,-12240000,435],
  hills:[1798408836217,-7165000,9000000,340],
  longbeach:[1798408836217,4328000,-32076000,380],
  port:[1798426884121,-706000,-34733000,175],
  wilson:[1798408836217,17356000,18795000,147],
  holiday:[1798428735000,-2136000,-1032000,20000],
  ice:[1798515135000,-2136000,-1032000,28000],
  off:[1799379135000,-2136000,-1032000,28000],
  west:[1798513200000,-17647000,-2258000,1000],
  cove:[1798408836217,-3200000,-300000,3300],
  highland:[1798408836217,-6800000,5400000,1720],
  middle:[1798408836217,-1600000,-800000,240],
  palms:[1798408836217,-16270000,-5480000,2520],
  sea:[1798408836217,-23449000,-4540000,880],
  bridge:[1798408836217,-406000,-34600000,1140],
  long:[1798408836217,4328000,-32076000,1540],
  laxdark:[1798430436217,-15417000,-12240000,435],
  jan8:[1799465535000,-2136000,-1032000,20000],
  icemax:[1798428735000,-2136000,-1032000,32000],
  games:[1793501280000,-4207000,-4353000,7000],
  gates:[1793501280000,-4207000,-4353000,2350],
  empty:[1798574835000,-4207000,-4353000,6000],
  lanes:[1798513200000,-17647000,-2258000,4000],
  oclow:[1798408836217,34280000,-35176000,2850],
  ocbay:[1798408836217,16653000,-37055000,4750],
  ocam:[1798390800000,34280000,-35176000,2850],
  ocnight:[1798428735000,34280000,-35176000,2850],
  laxday:[1798478546000,-15417000,-12240000,435],
  laxnight:[1798514508000,-15417000,-12240000,435],
  laxterminal:[1798514508000,-15300000,-12000000,1600],
  laxtakeoff:[1798514508000,-15021000,-12709000,5000],
  vermont:[1778872035000,-3730000,-3690000,2350],
  bloom:[1778872035000,-4571000,-3649000,7000],
  jefferson:[1778872035000,-3995000,-3197000,7000],
  jeffwinter:[1768075635000,-3995000,-3197000,7000],
  jefffall:[1796674035000,-3995000,-3197000,7000],
  grands:[1798574835000,-590000,155000,2350],
  sunset:[1798770600000,-590000,155000,5000],
  westam:[1798390800000,-3200000,-300000,3300],
  westpm:[1798412400000,-3200000,-300000,3300],
  westnight:[1798428735000,-3200000,-300000,3300],
  glendale:[1798408836217,-2500000,12500000,4500],
  glendam:[1798390800000,-2500000,12500000,4500],
  glendpm:[1798412400000,-2500000,12500000,4500],
  glendnight:[1798428735000,-2500000,12500000,4500],
  pasadena:[1798408836217,12500000,11500000,4410],
  pasam:[1798390800000,12500000,11500000,4410],
  westlate:[1798412400000,-7480000,-45000,5200],
  westearly:[1798390800000,-7480000,-45000,5200],
  civicshow:[1790394000000,-302000,242000,2350],
  civicquiet:[1790480400000,-302000,242000,2350],
  music:[1783741200000,-490000,392000,2350],
  dance:[1783741200000,-490000,392000,7000],
  fountain:[1783136400000,-490000,392000,7000],
  winterlights:[1796089680000,-490000,392000,7000],
  concert:[1798408836217,-590000,155000,5450],
  nightconcert:[1798574835000,-590000,155000,5450],
  deck:[1798478546000,-17634000,-2260000,12500],
  bridgepm:[1798514508000,-17634000,-2260000,12500],
  resid:[1798478546000,-3583000,-5500000,3700],
  resid2:[1798478546000,2208000,2186000,3700],
  marina:[1798408836217,-19814000,-10050000,1530],
  holly:[1798408836217,-9600000,5320000,1600],
  santa:[1798390800000,-23142800,-4138100,3550],
  housewinter:[1798389000000,-7480000,-45000,5200],
  housesummer:[1782068400000,-7480000,-45000,5200],
  danceclose:[1783741200000,-490000,392000,14000]
};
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
const wait = (p, expected) => p.waitForFunction(expected,null,{timeout:15000});
async function test(browser) {
  const errors = [];
  const ctx = await browser.newContext({viewport:{width:1250,height:820},offline:!hosted});
  ctx.on('request',req => {
    if (/^https?:/.test(req.url()) && !(hosted && req.url().startsWith(url))) {
      errors.push('external network request');
    }
  });
  async function open(fragment = '') {
    const p = await ctx.newPage();
    p.on('pageerror',e => errors.push(e.message));
    await p.goto(url+fragment);
    await wait(p,() => document.querySelector('canvas').dataset.frame ||
      document.getElementById('note').textContent.includes('Could not'));
    assert.equal(await p.textContent('#note'),'');
    return p;
  }
  if ((readFileSync(file,'utf8').match(/ data-size=/g) || []).length===24) {
    // Reference hashes are whole native PPM frames including the final
    // printable cell pass. Never open the weather service for a replay.
    const shots = [
      ['cabrillo-posts',1707242400000,'57f9f03208141b5e4a2c40913a039bac63e6ad1d2bc2a30e9fca7cb4f0d965d1'],
      ['cabrillo-reach',1773698400000,'20cc6b0a899bec5164107d36cf4ec96d5b43c27ba2e83931a4ce6050785f5f31'],
      ['buena-rain',1707170160000,'eac66170408f2a507f2b05dc04aab3a7472e11d071b8c47dc7bfa51543334b30'],
      ['buena',1707774960000,'c379bead019849284eac4336c72b7351c1f41be7dfce06473b2b69c5a992e97b'],
      ['griffith-empty',1707069616000,'47cb30b23688ee59f6288e9fb8ad691d84e3b363401dc753dd21ada0f37a16db'],
      ['griffith-field',1709488816000,'a537b2e1b15aa62e55d0dcb428534b54713e0689b958ae8cded7ddc37274576d'],
      ['griffith-back',1709490715000,'a3d4ba52ecaf55f1b784c6c82968b1e892f1395f030cc6139e470b23c40a17cc'],
      ['stough-open',1773698400000,'869113b3e5fe30dd40b63de60a19deb7281cd694897027f3cdab92ee54cb0db9'],
      ['stough-closed',1774044000000,'49735a968d99bca6e3da24417a0372b81f4547f54d85ca2f57693949f158a920'],
      ['rio-before',1707083760000,'63f2171f9fec4449f577c02d45494e6bb192321a26b3fcdf49c4e0131b3bccb3'],
      ['rio',1707170160000,'568e8e1ab7803a72551e9b2d398a064a3255d12ce17adbac491470e9cecd6492'],
      ['rio-week',1707774960000,'046c8f3d8a8949e91509dec0fa498ca3e922aac07adfb8a2292037e683657039'],
      ['wiseburn-rain',1707162960000,'d716207d796e4a96c5ad5df110c9261e0436e7b878e83b0a5fde1728fd167621'],
      ['wiseburn',1707767760000,'7fc72e5337f51f42d1803e8bb81ccbd3859b78656c5a5f8adb1273d9eaf19c88'],
      ['alameda',1707113710000,'a90fa2635a11a3e822191ee71e4e5803a8b9f75c39e9bde4a171094c93b5c527'],
      ['arcadia',1707235200000,'18fc7447957a467ef1b0a12c7fa5f5a79e11894fdca1cbfbd22d6d7d8af04b99'],
      ['villa-rain',1707242400000,'c9ff7ca63355d4f1522a5e30cf72f17eb478e20bbe77a39d5dadb4417f5e4cef'],
      ['villa',1707847200000,'82292d375f20adbd8cb9f27527cb40ee3c86d509a0cf4e207823e456b727aa5b'],
      ['deluge',1707170160000,'cd7862d6640ca7dfc7e6c0cb9bda8b613ce040f82944f9851330e73272a415b8'],
      ['sunbreak',1707774960000,'d8c8b952ca892bdb2586cc0eee33b6af38988103ff90c2cc72feedf07b6c4334'],
      ['shower',1707094560000,'1f867087a21cee92c3731efb7c3cc9fcb0f0dede5e4455a9c25bfde698c89dec'],
      ['sawtelle',1707109920000,'81bcc70d3dd53e3fdf8922989670e51b4af3ff92b7039c966576bfbb7ebcfcd7'],
      ['ballona',1707170160000,'3afb7673e181d18345cc2ca46dd1f3e648de0a3238c34aeeddb194d3448245f3'],
      ['sandbags',1707092700000,'fb7d5011d7d20e43ddfd950671191371729a2f4d6cdd057d05000130e0cad163'],
      ['sandbags-night',1707105390000,'cf4de7272619f7a093091580b42d7ebd5a160a04a5581dbbdbc1bab496b05347'],
      ['clash',1707012960000,'ea47ec8a2f416a2e7157ccb541edc9a4373b85b7612ab6a0a392a2bba9188d39'],
      ['rainout',1707099360000,'d387cb527fa5a3601aca46fcb9b8128b21aefd89a5fd22ae1950133301386b42'],
      ['riverlow',1706996700000,'dd8ca883b9370a5e86c3fdfcf3006e7584c832a931da907075f3ccf34084ef81'],
      ['riverpeak',1707145200000,'cff914ae8fb2f0e1e04b1c3f55474efcf76813bdb9412c85fcab69fdc0ec9bf8'],
      ['channel',1707169500000,'661f5b410746a6838092c3cf0457d6275b75748c3099b61a3b494dc95263a253'],
      ['laxwide',1707099657000,'52362d6f76d27d807b4582783b173bcba0154dfb233a7549225ab23d1bd744a6'],
      ['laxrain',1707099661000,'dc176f2ca547b9e80addc87b744cb38efc2019ae8f487f2ebb56243074f60a7b']
    ];
    const tab=await open('#view='+samples.hall.join(','));
    for (const [id,ms,expected] of shots) {
      await tab.selectOption('#place',id);
      await tab.waitForFunction(t=>Number(document.querySelector('canvas').dataset.ms)===t,ms);
      assert.equal(await tab.textContent('#pause'),'Play');
      assert.equal(await tab.getAttribute('#weather','aria-pressed'),'true');
      assert.ok(await tab.isVisible('#weather-status'));
      assert.equal(await digest(tab),expected,id);
      if (id.startsWith('stough-')) {
        const label=await tab.getAttribute('#weather-status','title');
        const reading=id==='stough-open'?'91.0':'97.0';
        assert.ok(label.includes('Station air at BUR, 4.9 km away, '+reading+' °F'),label);
        assert.ok(label.includes(new Date(ms-420000).toISOString().slice(0,16)+'Z'),label);
      }
      assert.match(await tab.getAttribute('#drive','href'),/,wx$/);
    }
    assert.ok((await tab.getAttribute('#earth','href')).endsWith(
      '/earth/#view=1707099661000,33934134,-118414610,450000,1'));
    const hash='#view=1707099661000,-16030000,-13060000,6800,wx';
    if (hosted) await tab.waitForFunction(want=>location.hash===want,hash);
    await tab.close();
    const direct=await open(hash);
    assert.equal(await digest(direct),shots.at(-1)[2]);
    await direct.click('#pause');
    await wait(direct,()=>Number(document.querySelector('canvas').dataset.ms)>1707099661320);
    assert.notEqual(await digest(direct),shots.at(-1)[2]);
    await direct.click('#now');
    await wait(direct,()=>document.getElementById('weather-status').hidden);
    assert.equal(await direct.getAttribute('#weather','aria-pressed'),'false');
    await direct.close();
    console.log(shots.length,'dated LA replays, exact landing link, animation and return to live passed');
  }
  let first;
  for (const [name, v] of Object.entries(samples)) {
    const p = await open('#view='+v.join(','));
    const {ms,east,north,zoom,frame} = await state(p);
    assert.deepEqual([ms,east,north,zoom].map(Number),v);
    assert.equal(frame,'1');
    const hash = await digest(p);
    if (checks) assert.equal(hash, readFileSync(join(checks,'atlas-'+name+'.sha'),'utf8').trim(),name);
    if (name === 'hall') first = hash;
    console.log(name,hash);
    await p.close();
  }
  let p = await open('#view='+samples.hall.join(','));
  assert.equal(await digest(p),first);
  const initial = Number((await state(p)).ms);
  await p.click('#later');
  await wait(p,() => document.querySelector('canvas').dataset.frame === '2');
  assert.equal(+(await state(p)).ms, initial+900000);
  await p.click('#earlier',{modifiers:['Shift']});
  await wait(p,() => document.querySelector('canvas').dataset.frame === '3');
  assert.equal(+(await state(p)).ms, initial-2700000);
  await p.fill('#date','2026-07-04');
  await p.fill('#clock','21:07');
  await wait(p,() => +document.querySelector('canvas').dataset.ms === Date.UTC(2026,6,5,4,7));
  await p.click('#in');
  await wait(p,() => +document.querySelector('canvas').dataset.zoom > 3300);
  await p.click('#out');
  await wait(p,() => +document.querySelector('canvas').dataset.zoom === 3300);
  await p.click('#home');
  const box = await p.locator('canvas').boundingBox();
  const x = Math.round(box.x+box.width/2), y = Math.round(box.y+box.height/2);
  for (const [dx,dy] of [[52,0],[-52,0],[0,52],[0,-52]]) {
    const before = await state(p);
    await p.mouse.move(x,y);
    await p.mouse.down();
    await p.mouse.move(x+dx,y+dy);
    await p.mouse.up();
    await p.waitForFunction(prev => document.querySelector('canvas').dataset.east !== prev,before.east);
  }
  const back = await state(p);
  assert(Math.abs(+back.east) <= 2 && Math.abs(+back.north) <= 2);
  await p.mouse.click(x-101,y+12);
  await wait(p,() => Math.abs(+document.querySelector('canvas').dataset.east)>1000);
  await p.mouse.wheel(0,-180);
  await wait(p,() => +document.querySelector('canvas').dataset.zoom > 3300);
  await p.selectOption('#place','region');
  await wait(p,() => +document.querySelector('canvas').dataset.zoom === 19);
  const wide = await state(p);
  assert.deepEqual([wide.east,wide.north],['-1288000','-8814000']);
  for (let i=0;i<6;i++) await p.mouse.wheel(0,-4);
  await wait(p,() => +document.querySelector('canvas').dataset.zoom === 20);
  await p.selectOption('#place','longbeach');
  await wait(p,() => document.querySelector('canvas').dataset.north === '-32076000');
  await p.mouse.move(x,y);
  await p.mouse.down();
  await p.mouse.move(x-58,y+30);
  await p.mouse.up();
  await wait(p,() => document.querySelector('canvas').dataset.east !== '4328000');
  await p.selectOption('#place','houses');
  await wait(p,() => document.querySelector('canvas').dataset.east === '-7480000');
  await p.selectOption('#place','terminal');
  await wait(p,() => document.querySelector('canvas').dataset.east === '-15300000');
  await p.selectOption('#place','skyline');
  await wait(p,() => document.querySelector('canvas').dataset.east === '-1057000');
  await p.selectOption('#place','boats');
  await wait(p,() => +document.querySelector('canvas').dataset.zoom === 15000);
  for (const width of [1440,1000,820,768,486,393,360,320]) {
    await p.setViewportSize({width,height:760});
    await wait(p,() => {
      const b = document.querySelector('canvas').getBoundingClientRect();
      return b.width > 200 && b.width <= window.innerWidth + 1 && Math.abs(b.width/b.height-2560/1664)<.001;
    });
    const overflow = await p.evaluate(() => document.documentElement.scrollWidth-innerWidth);
    assert(overflow<=1,'horizontal overflow '+width+' by '+overflow);
  }
  await p.setViewportSize({width:1100,height:740});
  for (const [name,clock,east] of [['houseam',1798390800000,-7480000],
      ['housepm',1798412400000,-7480000],['jet',1798514506500,-15021000],
      ['dance',1783741200000,-490000]]) {
    await p.selectOption('#place',name);
    await p.waitForFunction(({clock,east}) => {
      const data = document.querySelector('canvas').dataset;
      return +data.east === east && +data.ms >= clock && +data.ms < clock + 20000;
    },{clock,east},{timeout:15000});
  }
  await p.selectOption('#place','countdown');
  await wait(p,() => document.querySelector('canvas').dataset.zoom === '6500');
  const replay = await state(p);
  assert(+replay.ms >= 1798790394000 && +replay.ms < 1798790410000);
  assert.equal(await p.textContent('#pause'),'Pause');
  await p.click('#now');
  await wait(p,() => Math.abs(+document.querySelector('canvas').dataset.ms-Date.now())<5000);
  assert.equal(await p.getAttribute('#now','aria-pressed'),'true');
  await p.close();
  p = await open();
  await wait(p,() => +document.querySelector('canvas').dataset.frame >= 6);
  assert.equal((await state(p)).east,'0');
  assert.equal((await state(p)).north,'0');
  await p.selectOption('#place','freeway');
  await wait(p,() => document.querySelector('canvas').dataset.zoom === '12000');
  const a = await p.locator('canvas').screenshot();
  const n = Number((await state(p)).frame);
  await p.waitForFunction(count => +document.querySelector('canvas').dataset.frame >= count+5,n);
  const b = await p.locator('canvas').screenshot();
  assert(!a.equals(b),'no visible animation');
  await p.click('#pause');
  await p.waitForTimeout(600);
  const stopped = await state(p);
  await p.waitForTimeout(280);
  assert.deepEqual(await state(p),stopped);
  await p.reload();
  await wait(p,() => document.querySelector('canvas').dataset.zoom === '3300');
  await p.close();
  console.log((hosted ? 'hosted' : 'offline')+', LA summer and winter, live time, pause, pan, zoom, click, animation, resize and restart passed');
  p = await open('#view='+samples.hall.join(','));
  await p.click('#options');
  await p.setInputFiles('#files',{name:'unrelated.jpg',mimeType:'image/jpeg',buffer:Buffer.from('invalid')});
  await wait(p,() => document.getElementById('local').textContent.startsWith('Choose'));
  assert.equal(await digest(p),first);
  if (process.env.LA_PERSONAL) {
    await p.setInputFiles('#files',[2,1].map(i => join(process.env.LA_PERSONAL,'la-city-'+i+'.jpg')));
    await wait(p,() => document.querySelector('canvas').dataset.personal === 'true');
    assert.notEqual(await digest(p),first);
    await p.click('#remove');
    await wait(p,() => document.querySelector('canvas').dataset.personal === 'false');
    assert.equal(await digest(p),first);
    console.log('local images load and remove cleanly');
  }
  await p.close();
  await ctx.close();
  assert.deepEqual(errors,[]);
  if (hosted) assert.equal(requested.size,(readFileSync(file,'utf8').match(/ data-archive=/g) || []).length);
  console.log('no external requests or script errors');
}
(async () => {
  const browser = await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH || undefined,
    args:['--disable-extensions','--disable-background-networking','--disable-sync','--no-first-run']});
  let app;
  try {
    if (hosted) app = await serve();
    await test(browser);
  } finally {
    await browser.close();
    app?.close();
  }
})().catch(e => {console.error(e);process.exitCode = 1;});
