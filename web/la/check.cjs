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
  marina:[1798582744750,-19060000,-8734000,13000],
  catalina:[1798581666500,3611000,-32477000,12500],
  playasurf:[1798582662000,-19732000,-10096000,7000],
  berth404:[1798478546000,-1599000,-35920000,6000],
  pilot:[1798569698000,-47000,-40520000,6600],
  queen:[1798563838000,5457000,-42235000,6600],
  angels:[1798514508000,-949000,-38165000,2700],
  piere:[1798514508000,2290000,-32900000,4500],
  pacific:[1798604033000,-23573000,-4705000,11200],
  swash:[1798488000000,-16020000,-18646000,15500],
  huntFoam:[1784406247240,19479812,-42295020,32000],
  huntPause:[1784406325950,19547758,-42355286,32000],
  huntSplash:[1784406100025,19591762,-42401168,32000],
  huntReach:[1784406300000,19527325,-42340238,1650],
  huntNight:[1784437800000,19527325,-42340238,4200],
  hqBoard:[1784393355940,-14993306,-21108598,24500],
  hqFlip:[1784393364800,-14989894,-21115036,32000],
  hqWatch:[1784406300000,-15003366,-21107633,32000],
  hqNight:[1784437800000,-14995679,-21107050,20100],
  huntLow:[1794176640000,19592300,-42395300,9000],
  huntHigh:[1794153600000,19592300,-42395300,9000],
  huntHistory:[1758211200000,19479812,-42295020,32000],
  huntBreak:[1784406250340,19576800,-42410900,17400],
  passportQueue:[1797624620400,4205083,-33406644,32000],
  passportDwell:[1797624634000,4205083,-33406644,32000],
  passportNight:[1797657034000,4205083,-33406644,32000],
  passportSat:[1797711034000,4205083,-33406644,32000],
  passportClosed:[1798229434000,4205083,-33406644,32000],
  bolsaLive:[1784413500000,16350834,-38423159,15000],
  bolsaStage:[1784413500000,16349377,-38424529,32000],
  bolsaOrder:[1784413492000,16368004,-38439958,32000],
  bolsaFire:[1784427800000,16346463,-38427270,23000],
  bolsaClosed:[1770486796000,16352291,-38421789,15000],
  strandLeash:[1784406310670,-14961001,-21027692,32000],
  pierMorning:[1784382120400,-15307178,-21161432,30000],
  pierLights:[1784433500000,-15304264,-21160710,29000],
  pierPlaza:[1784406300000,-14862868,-21068128,15000],
  hennessey:[1797738240800,-14932000,-21100500,32000],
  southTurn:[1784406021700,-14772813,-21138085,32000],
  manhattanWalk:[1784405807500,-15748153,-18542284,32000],
  rescueTenth:[1784418423500,-14992000,-21281000,32000],
  hermosaBikes:[1784405809900,-14953959,-20992809,32000],
  claremont:[1784147687000,9649000,-33497000,28500],
  claremontRinse:[1784146411020,9667000,-33463000,32000],
  aquaBus:[1781893459000,4301200,-32597200,32000],
  dualDeparture:[1781906431000,4300000,-33314000,14600],
  marinaRocks:[1798582662000,-20460000,-10030000,6000],
  villagePier:[1795059840000,-23496000,-4632000,13700],
  strandSniff:[1784406315370,-14961001,-21027692,32000],
  pierEmpty:[1784438100000,-15304264,-21160710,29000],
  southQueue:[1784406043800,-14772813,-21138085,13700],
  rescueLeaves:[1784418475500,-14995000,-21288000,18300],
  villageEnd:[1797747360000,-23504000,-4639000,22400],
  aquaOpenSea:[1781897832000,6292720,-33703487,14600],
  rosiesFetch:[1784406259650,9020000,-33195000,32000],
  lifeguardPickup:[1784404461300,-19564835,-10188692,32000],
  veniceAtv:[1784402056800,-21938126,-6610694,32000],
  lookout41:[1784406300000,-19573000,-10193000,32000],
  playaArrival:[1784404494000,-19620000,-10163000,32000],
  volleyball:[1784406298572,-19440000,-10269000,32000],
  belmontWings:[1790709011200,8312000,-33181000,13800],
  larsonWash:[1701806415000,-2788000,-35443000,32000],
  depotService:[1790708778000,1906000,-30143000,32000],
  fanfare:[1790737811200,-3810000,-33870000,12200],
  sandLunch:[1784406300000,-24976900,-2999900,32000],
  gauchoTerrace:[1784434380000,5176210,-32150620,28000],
  whalerRoof:[1784436875000,-20763000,-8023900,25800],
  beachPath:[1784404712397,-23367710,-4714340,32000],
  veniceRamp:[1784402059000,-21991110,-6664690,32000],
  veniceHollow:[1784402059000,-21965000,-6600000,11200],
  stackLift:[1798663070241,-1216775,-36359983,7100],
  stackHaul:[1798662984241,-1272149,-36086405,20000],
  veniceDeep:[1784402075000,-21571000,-7092000,32000],
  veniceSnake:[1784402059000,-21564000,-7111000,32000],
  hermosaHigh:[1794153600000,-15054800,-21241700,7000],
  hermosaLow:[1794176640000,-15054800,-21241700,7000],
  rosiesFetchMoved:[1784406260850,9020000,-33195000,32000],
  veniceAtvMoved:[1784402058000,-21938126,-6610694,32000],
  gauchoTerraceMoved:[1784434381200,5176210,-32150620,28000],
  beachPathMoved:[1784404713597,-23367710,-4714340,32000],
  stackLiftMoved:[1798663087741,-1216775,-36359983,7100],
  veniceDeepMoved:[1784402076200,-21571000,-7092000,32000],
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
  laxpush:[1798645183000,-14578000,-12378000,15000],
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
  marinaEntrance:[1798408836217,-19814000,-10050000,1530],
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
      ['cabrillo-posts',1707242400000,'502b6cb9b907e81c5dfe31b5ff2cff07cd2e381f555cef6eedff7bed8e1ae360'],
      ['cabrillo-reach',1773698400000,'88136fef1ac88e7caaf1de6a788b9629beb852182b30720d7af2811d5b68e852'],
      ['buena-rain',1707170160000,'820fa090a6082bc93d8b20fcaa497f06292111967eef63548b878ad67f3388c9'],
      ['buena',1707774960000,'009dd89b55bb91b9cfb891c466a05a3ae830e2943e43a018720d87a655b33592'],
      ['griffith-empty',1707069616000,'d985c7f301488e5dec414f353d0e2d09870e26df0a8ff2056b89c1346169619d'],
      ['griffith-field',1709488816000,'7ca7f3a17a02c0ca519f8fe224a803411caee2b9aaa6e44c97fd65cdc0348977'],
      ['griffith-back',1709490715000,'5d17831ae5de126d5e545e5bbb67aacf491b23db94a842f85e314036cc0dc763'],
      ['stough-open',1773698400000,'6aaeb2937e8763edeff8a8cfc57a89b256826af52d15dbeb63af7954eb68c7bf'],
      ['stough-closed',1774044000000,'411bc0b1cbe2001975894a478885dec0d526f0841d4d9d2a298d4eb5bd1209f7'],
      ['rio-before',1707083760000,'b1eeb4ec6ff780f6426919a256bfd935d590ed00f1b29067a88bc1427dfb14f2'],
      ['rio',1707170160000,'05fc5c41b2a1507411f9ff6c5072d47b5560f7fe1c8b027e71288cc7c57e988a'],
      ['rio-week',1707774960000,'f3975aa187500353e71912b3c57b2907ea7cefa24b60f0d5a5e12a3462821ac8'],
      ['wiseburn-rain',1707162960000,'e94a1125e7ac2911ed708bd6e24db262b39d2958edcd9805299455457522d416'],
      ['wiseburn',1707767760000,'eb5b1cd5b2d052ca89d3e997197a52596378b720d39bacf591c7e643c65e090a'],
      ['alameda',1707113710000,'6e9af419442d1a6417710cfac45086045e22815882f6c663a591ce35fd8fb7a3'],
      ['arcadia',1707235200000,'729f4babbf78011ebbc8c6dc11cc5fa395364533edc0d457116a3cb58cc2024f'],
      ['villa-rain',1707242400000,'d45f071b2d8d85189f7fd4ad13a8f9a1da00ac6ff05bee201d59651289dd6f83'],
      ['villa',1707847200000,'4f72e963dbeac798d69640babde430be3325f0b2c20349629b1228c6b0dbfe4f'],
      ['deluge',1707170160000,'038c61c4fb23fdc03657d7c69f57057bc530c87e555f545e554b5e612a1ba781'],
      ['sunbreak',1707774960000,'10b2dfce02696a371d0af8961eef7dcbb85af06cb16d6d864c2d8493a4397e91'],
      ['shower',1707094560000,'8a7993a51c3ce14b2d2dbdc011c20f78ed1bfd5ef2a9bb82784b94cb49ba8b16'],
      ['sawtelle',1707109920000,'8b1104871556589b38e822ded4794a5bb18b34a61578ce126495bebffe8c3e2f'],
      ['ballona',1707170160000,'3213d3f9d4a401a46b3f8ecfe297d276666aed1123aad780c520a689a57af34c'],
      ['sandbags',1707092700000,'0d8f996b21d3debaf91c68b7e6bf84fe6163118c0531792db4f9f100d6c0a7fb'],
      ['sandbags-night',1707105390000,'ff9b3c8901eb81895018635a8f1e5e1b4193cbfd0dcdabd92fb035e15db6b3d6'],
      ['clash',1707012960000,'868bc652263e1724c5c528433f3035a5e145c3105a1b17a0870955b05d716ab4'],
      ['rainout',1707099360000,'c080aea92fefee853638cd430b18469f800c56a070979a1f3d04d99a670db980'],
      ['riverlow',1706996700000,'cf7d390c98fa79edfe111bf99529a54344032050a4e68603470e7dc82c05bd00'],
      ['riverpeak',1707145200000,'6ae181b8a67b7d63e382442a40f75d2e89806a765aacd90bc617982b7e3a2367'],
      ['channel',1707169500000,'25f7e825e94b4685faa1803f43da00ee1ef549edbd657a5e1a00420ecfa82bd8'],
      ['laxwide',1707099657000,'528bb67df4f7f98b896df110cb5fe174693f5dc85b359a681def47d9911c995d'],
      ['laxrain',1707099661000,'7fc8e853c85061f74b23091488384a079f3230d0fc9969b42eb87d3abdce5bdf']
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
      ['dance',1783741200000,-490000],
      ['marina',1798582744750,-19060000],
      ['catalina',1798581666500,3611000],
      ['playasurf',1798582662000,-19732000],
      ['berth404',1798478546000,-1599000],
      ['pilot',1798569698000,-47000],
      ['queen',1798563838000,5457000],
      ['angels',1798514508000,-949000],
      ['piere',1798514508000,2290000],
      ['pacific',1798604033000,-23573000],
      ['swash',1798488000000,-16020000]]) {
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
