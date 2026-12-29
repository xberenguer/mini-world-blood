'use strict';
const $ = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d',{alpha:false});
const end = 427323740, first = 1577865600000, last = Date.UTC(2099,11,31,8)-1;
const base = 'https://xberenguer.github.io/mini-world-blood/';
const clamp = (v,lo,hi) => Math.max(lo, Math.min(v,hi));
const timeZone = 'America/Los_Angeles';
const time = new Intl.DateTimeFormat('en-US',{timeZone,hour:'numeric',minute:'2-digit'});
const date = new Intl.DateTimeFormat('en-CA',{timeZone,year:'numeric',month:'2-digit',day:'2-digit',
  hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
const parts = ms => Object.fromEntries(date.formatToParts(ms).map(x => [x.type,x.value]));
const miles = mm => (mm/1609344).toFixed(1);
function details(ms) {
  const p = parts(ms);
  return [p.year+'-'+p.month+'-'+p.day,p.hour+':'+p.minute];
}
function pacific(d,t) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(d) || !/^\d{2}:\d{2}$/.test(t)) return null;
  for (const offset of [7,8]) {
    const instant = Date.parse(d+'T'+t+':00-0'+offset+':00');
    if (!Number.isFinite(instant) || instant<first || instant>last) continue;
    const [actual,clock] = details(instant);
    if (actual===d && clock===t) return instant;
  }
  return null;
}
function segment(d,stage) {
  const km = d/1000000;
  if (d===end) return 'Los Angeles · Civic Center';
  if (stage===0) return 'Flamingo Road';
  if (stage===1) return 'On-ramp · I-15 south';
  if (stage===3) return 'Ontario · I-10 connector';
  if (stage===4) return 'I-10 west · Los Angeles';
  if (stage===5) return 'Approach to US 101';
  if (stage===6) return 'Exit 2C · Spring Street';
  if (stage===7) return km<426.74 ? 'Spring Street' : km<426.86 ? 'Arcadia Street' : 'North Broadway';
  if (km<20) return 'I-15 south · Las Vegas';
  if (km<51) return 'I-15 south · Jean';
  if (km<63) return 'I-15 south · Primm';
  if (km>=63.8 && km<68.7) return 'I-15 south · Ivanpah Dry Lake';
  if (km<72.7) return 'I-15 south · California';
  if (km<73.8) return 'Mountain Pass inspection';
  if (km>=110.5 && km<112.5) return 'I-15 south · Halloran Summit';
  if (km<115) return 'I-15 south · Mojave Desert';
  if (km<159) return 'I-15 south · Baker';
  if (km<219) return 'I-15 south · Mojave Desert';
  if (km<259) return 'I-15 south · Barstow';
  if (km<302) return 'I-15 south · Victorville';
  if (km>=337.4 && km<338) return 'I-15 south · Cajon Wash';
  if (km<338) return 'I-15 south · Cajon Pass';
  return 'I-15 south · Ontario';
}
let worker, loaded=false, inflight=false, next, sequence=0, stopped=false;
let lastFrame, playing=false, timer, anchor, offset=0, lastRequest, bookmark, wantPlay=false;
let start, zoom, origin, baker=false;
let sectionWarning=false;
const online=!!document.querySelector('script[data-archive]');
const bundled=document.querySelectorAll('script[data-size]').length===12;
const weather=weatherControl({online,button:$('weather'),status:$('weather-status'),
  file:$('weather-file'),pick:$('weather-pick'),redraw:()=>{
    if (!loaded || !lastRequest || stopped) return;
    // Switching off a replay may remove a long closure from the
    // timetable. Seek to the visible car, never hours further down I-15.
    if (lastFrame && lastRequest.archived && !weather.isArchive()) {
      const mm=next?.seek ? next.position : lastFrame.metres;
      jump(mm);
      return;
    }
    if (playing || next) return;
    const request=lastRequest;
    queueMicrotask(()=>{
      if (!playing && !next && !stopped && request===lastRequest) paint(request.position,request.seek);
    });
  }});
$('history').disabled=$('history').hidden=!bundled;
if (online) $('weather-note').textContent=weather.note;
$('weather-file').addEventListener('change',()=> $('time').close());
// #drive seeks by distance. #trip and #section keep the exact clock
// even when the driver has been waiting at one point for hours.
function linkedTrip(hash) {
  const match=/^#(drive|trip|section)=(\d{13}),(\d{1,9})(?:,(\d{1,8}))?,(\d{4,5})(,wx)?(,baker)?$/.exec(hash);
  if (!match) return;
  const [,kind,stamp,value,elapsed,scale,wx,town]=match;
  const section=kind==='section', seek=kind==='drive';
  if (section!==(elapsed!==undefined)) return;
  const start=+stamp, origin=section ? +value : 0, position=section ? +elapsed : +value, zoom=+scale;
  if (start<first || start>last || zoom<1500 || zoom>14000 ||
      (section && (origin<=0 || origin>=end)) || position>(seek ? end : 86400000)) return;
  return {start,origin,position,zoom,seek,archive:!!wx,baker:!!town};
}
function startView(view,linked=false) {
  if (stopped) return;
  pause();
  clearTimeout(bookmark);
  if ($('time').open) $('time').close();
  sectionWarning=false;
  // Dropping the old request also suppresses its weather redraw. The
  // new request replaces any queued seek while a worker frame finishes.
  lastRequest=null;
  start=view.start;
  origin=view.origin || 0;
  zoom=view.zoom;
  baker=!!view.baker;
  if (view.archive && bundled) weather.archive();
  else if (linked || weather.isArchive()) weather.reset();
  else weather.seek(); // Keep a local file or an opted-in online source.
  paint(view.position,view.seek);
}
function openLink(event) {
  // Several fragment navigations can arrive before the first render.
  if (event?.newURL && new URL(event.newURL).hash!==location.hash) return;
  const view=linkedTrip(location.hash);
  if (event && !view && location.hash && !/^#(?:drive|trip|section)=/.test(location.hash)) return;
  startView(view || {start:1798389000000,position:0,zoom:7000,seek:true},true);
}
function send(data) {
  if (stopped || !loaded) return;
  if (inflight) { next=data; return; }
  inflight=true;
  worker.postMessage({...data,...weather.command(null)});
}
function paint(position,seek=false) {
  lastRequest={kind:'render',id:++sequence,start,origin,zoom,seek,baker,position:Math.round(position),
    archived:weather.isArchive()};
  send(lastRequest);
}
function storePoint() {
  if (!lastFrame || location.protocol==='file:' || stopped) return;
  // Pauses at the same distance can be several seconds apart. Save elapsed
  // time for exact replays. Bound URL changes during a long slider drag.
  clearTimeout(bookmark);
  const from=location.hash;
  bookmark=setTimeout(()=>{
    if (playing || stopped || !lastFrame || location.hash!==from) return;
    const f=lastFrame;
    if (f.id!==sequence) return;
    const link=f.origin ? '#section='+[f.start,f.origin,f.elapsed,f.zoom].join(',')
      : '#trip='+[f.start,f.elapsed,f.zoom].join(',');
    const key=link+(f.weather?.[0]===2?',wx':'')+(f.baker?',baker':'');
    if (key!==location.hash) {
      try {history.replaceState(null,'',key);} catch { /* A restricted history still permits driving. */ }
    }
  },180);
}
function playback() {
  $('play').textContent=playing ? 'Pause' : lastFrame?.metres===end ? 'Replay' : lastFrame?.elapsed ? 'Resume' : 'Drive';
  $('play').setAttribute('aria-pressed',String(playing));
}
function pause() {
  playing=false;wantPlay=false;
  cancelAnimationFrame(timer);
  playback();
  storePoint();
}
function target() {
  return Math.min(lastFrame.total,Math.round(offset+(performance.now()-anchor)*Number($('rate').value)));
}
function run() {
  if (!playing || stopped) return;
  if (!inflight) paint(target());
  timer=requestAnimationFrame(run);
}
function toggle() {
  if (!lastFrame || stopped) return;
  if (playing) {pause();return;}
  if (next || lastFrame.id!==sequence) {wantPlay=!wantPlay;return;}
  wantPlay=false;
  if (lastFrame.metres===end) weather.seek();
  anchor=performance.now();offset=lastFrame.metres===end ? 0 : lastFrame.elapsed;
  playing=true;playback();run();
}
function jump(mm) {
  if (!lastFrame || stopped) return;
  sectionWarning=false;
  weather.seek();
  pause();paint(clamp(Math.round(mm),origin,end),true);
}
function scale(z) {
  if (!lastFrame || stopped) return;
  zoom=clamp(Math.round(z),1500,14000);
  if (next) {next.zoom=zoom;return;}
  if (!playing && inflight) paint(lastRequest.position,lastRequest.seek);
  else if (!playing) paint(lastFrame.elapsed);
}
function clocks(f) {
  const ms=f.start+f.elapsed;
  $('start').textContent=time.format(f.start);
  const departure=f.origin ? 'Start at mile '+miles(f.origin) : 'Departure from Las Vegas';
  $('time').querySelector('h2').textContent=departure;
  $('depart').title=departure+' · '+date.format(f.start)+' Pacific';
  const reset=f.origin ? 'Restart at mile '+miles(f.origin) : 'Restart at Flamingo';
  $('restart').title=reset;
  $('restart').setAttribute('aria-label',reset);
  $('clock').dateTime=new Date(ms).toISOString();
  $('clock').textContent=time.format(ms);
  $('clock').title=date.format(ms)+' Pacific';
  const left=Math.ceil((f.total-f.elapsed)/60000);
  $('eta').textContent=left ? (Math.floor(left/60) ? Math.floor(left/60)+'h ' : '')+left%60+'m left' : 'Arrived';
}
function locationLinks(f) {
  const ms=f.start+f.elapsed;
  const nearby=$('destination');
  nearby.hidden=true;
  const suffix=f.weather[0]===2?',wx':'';
  $('earth').href=base+'earth/#view='+[ms,f.lat,f.lon,560000,1].join(',');
  $('vegas').href=base+'#view='+f.start+',321,190'+suffix;
  $('la').href=base+'la/#view='+(f.start+f.total)+',-223710,9180,3100'+suffix;
  if (f.metres===0) {
    nearby.href=$('vegas').href;nearby.textContent='Explore the Strip';nearby.hidden=false;
  } else if (f.east>320000 && f.east<448000 && f.north>3712000 && f.north<3808000) {
    nearby.href=base+'la/#view='+[ms,(f.east-385288)*1000,(f.north-3768814)*1000,Math.min(7000,f.zoom)].join(',')+suffix;
    nearby.textContent='Explore here';nearby.hidden=false;
  }
}
function receive(f) {
  if (f.kind==='error') {fail(f.message);return;}
  if (f.kind==='ready') {loaded=true;send(lastRequest);return;}
  if ((f.kind!=='frame' && f.kind!=='blocked') || stopped) return;
  inflight=false;
  if (next) {const q=next;next=null;send(q);return;}
  if (f.kind==='blocked') {
    // A historical stop may occupy the requested origin. Keep the worker
    // usable and start the full route at that time, before any closures.
    pause();
    sectionWarning=true;
    origin=0;
    paint(0);
    return;
  }
  ctx.putImageData(new ImageData(f.pixels,2560,1664),0,0);
  delete f.pixels;
  if (!lastFrame) {
    $('message').hidden=true;
    for (const el of document.querySelectorAll('button,select,input')) el.disabled=false;
  }
  lastFrame=f;
  for (const key of ['id','start','elapsed','total','metres','speed','stage','east','north','zoom','height']) {
    canvas.dataset[key]=f[key];
  }
  $('scale').textContent=(f.zoom/1000).toFixed(1).replace(/\.0$/,'')+'×';
  canvas.dataset.origin=String(f.origin);
  canvas.dataset.camera=f.town ? 'baker' : 'car';
  $('progress').min=String(f.origin);
  $('progress').value=String(f.metres);
  $('progress').setAttribute('aria-valuetext',miles(f.metres)+' miles of '+miles(end));
  const incident=['','Halloran · southbound closed','Halloran · reopening','Barstow · northbound merge',
    'Primm · wind closure','Primm · traffic restarting','Primm · second closure',
    'Jean · flood diversion','Jean · traffic restarting'][f.incident];
  $('placeName').textContent=sectionWarning ? 'Section closed · starting in Las Vegas'
    : f.town ? 'Baker Blvd · car on I-15'
    : incident || (f.origin && !f.elapsed ? 'Start · '+segment(f.metres,f.stage) : segment(f.metres,f.stage));
  sectionWarning=false;
  const replay=f.incident>=7 ? 'September 2023 flood · waiting place and restart time estimated'
    : f.incident>=4 ? 'February 2023 replay · reopening times and vehicle movements estimated'
    : 'February 2024 replay · vehicle movements estimated';
  $('placeName').title=f.town ? 'The camera follows Baker Boulevard. Speed and distance follow the freeway car.'
    : incident ? incident+' · '+replay : '';
  canvas.dataset.incident=String(f.incident || 0);
  $('distance').textContent=miles(f.metres)+' / '+miles(end)+' mi';
  $('speed').textContent=Math.round(f.speed*0.00223693629)+' mph';
  $('elev').textContent=Math.round(f.height*3.28084).toLocaleString('en-US')+' ft';
  $('elev').title='Approximate terrain elevation';
  clocks(f);locationLinks(f);
  const ms=f.start+f.elapsed;
  weather.follow(ms);
  weather.show({ms,weather:f.weather,temperature:f.temperature,version:f.version});
  if (f.elapsed>=f.total && playing) pause();
  if (!playing && f.id===sequence) storePoint();
  playback();
  if (wantPlay && !playing) toggle();
}
function fail(message) {
  if (stopped) return;
  weather.dispose();
  stopped=true;playing=false;cancelAnimationFrame(timer);worker?.terminate();
  $('message').textContent=message;
  $('message').hidden=false;
  canvas.hidden=true;
  for (const el of document.querySelectorAll('button,select,input')) el.disabled=true;
}
$('play').onclick=toggle;
$('restart').onclick=()=>jump(0);
$('rate').onchange=()=>{if (playing && lastFrame) {offset=lastFrame.elapsed;anchor=performance.now();}};
$('stop').onchange=event=>{
  const value=event.target.value;
  const replays={
    'primm-dust':[1677044459241,5750000,7000],
    'primm-vicinity':[1677056099241,5750000,7000],
    'jean-dry':[1693090466798,39553500,14000],
    'jean-rain':[1693695266798,39553500,14000],
    'jean-clear':[1694300066798,39553500,14000],
    'rio':[1707155352111,407991200,7000],
    'rio-week':[1707760152111,407991200,7000],
    'ford-rain':[1707109961109,332499700,1500],
    'desert-rain':[1707150697747,135999900,2220],
    'wash-rain':[1707150697747,337770120,5200],
    'wash-sun':[1707755497747,337770120,5200],
    'pass-snow':[1707500414516,88400000,7000],
    'pass-feb9':[1707500399968,88800000,3500],
    'pass-feb12':[1707759599968,88800000,3500]
  };
  // Distance alone is ambiguous while a car is stopped. Select the
  // indicated moment of a historical closure by elapsed milliseconds.
  const timed={
    'primm-approach':[1677054173073,2264927],
    'primm-letgo':[1677054173073,16673927,7000],
    'ivanpah-lull':[1677054566262,1833738,7000],
    'ivanpah-count':[1677054757152,1833738,7000],
    'primm-again':[1677073200000,2340000],
    'jean-lull':[1693701103391,1696609,7000],
    'jean-held':[1693701103391,3636609,14000],
    'jean-later':[1693703111867,1628133,7000],
    'jean-restart':[1693701103391,26899809,14000],
    'barstow-flood':[1707245610000,8520000],
    'halloran-hold':[1707392700000,4530000],
    'halloran-go':[1707392700000,13379000]
  };
  if (bundled && (value==='edge-wet' || value==='edge-dry')) {
    startView({start:1693704740000,origin:value==='edge-wet' ? 85415950 : 85417950,
      position:0,zoom:3500,archive:true});
  } else if (bundled && Object.hasOwn(timed,value)) {
    const [start,position,zoom=14000]=timed[value];
    startView({start,position,zoom,archive:true});
  } else if (bundled && Object.hasOwn(replays,value)) {
    const [start,position,zoom]=replays[value];
    startView({start,position,zoom,seek:true,archive:true});
  } else if (value==='ivanpah-bare' || value==='ivanpah-pools') {
    // Departure plus 2,324,950 ms reaches each actual Sentinel-2A overpass.
    startView({start:value==='ivanpah-bare' ? 1693245348364 : 1694109347983,
      position:64250000,zoom:3500,seek:true});
  } else if (value==='wash' || value==='washdry') {
    startView({start:value==='wash' ? 1707150697747 : 1707755497747,
      position:337770120,zoom:14000,seek:true});
  } else if (value==='baker') {
    // Preserve the departure and active weather source like the freeway stops.
    origin=0;
    baker=true;
    zoom=14000;
    jump(142004660);
  } else if (/^\d+$/.test(value)) {
    // Route waypoints keep the active source and use the full timetable.
    origin=0;
    baker=false;
    jump(Number(value));
  }
  event.target.selectedIndex=0;
};
$('progress').oninput=e=>jump(Number(e.target.value));
$('progress').onkeydown=e=>{
  if (['ArrowLeft','ArrowRight','ArrowDown','ArrowUp'].includes(e.key)) {
    e.preventDefault();
    const sign=['ArrowLeft','ArrowDown'].includes(e.key)?-1:1;
    jump(Number(e.target.value)+sign*(e.shiftKey?1000000:100000));
  }
};
$('out').onclick=()=>scale(zoom/1.4);
$('in').onclick=()=>scale(zoom*1.4);
$('scale').onclick=()=>scale(7000);
canvas.addEventListener('wheel',e=>{
  if (e.ctrlKey || e.metaKey || !e.deltaY) return;
  e.preventDefault();
  scale(zoom*Math.exp(-clamp(e.deltaY,-120,120)*0.003));
},{passive:false});
function setFields(ms) {
  [$('date').value,$('hours').value]=details(ms);
  $('invalid').hidden=true;
}
$('depart').onclick=()=>{pause();setFields(start);$('time').showModal();};
$('now').onclick=()=>setFields(Date.now());
$('cancel').onclick=()=>$('time').close();
$('apply').onclick=()=>{
  // The fields only display minutes. Confirming them unchanged must
  // preserve sub-minute observations and elapsed time during a hold.
  const [day,clock]=details(start);
  if ($('date').value===day && $('hours').value===clock) {
    $('time').close();
    return;
  }
  const ms=pacific($('date').value,$('hours').value);
  if (ms===null) {
    $('invalid').textContent='Choose a valid Pacific date and time between 2020 and 2099.';
    $('invalid').hidden=false;return;
  }
  start=ms;$('time').close();jump(lastFrame.metres);
};
window.addEventListener('keydown',e=>{
  if (!lastFrame || stopped || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey ||
      $('time').open || e.target.closest?.('select,input,button,a')) return;
  const diff=e.shiftKey ? 60000 : 10000;
  if (e.code==='Space') toggle();
  else if (e.key==='ArrowLeft' || e.key==='ArrowRight') {
    const from=inflight && !lastRequest.seek ? lastRequest.position : lastFrame.elapsed;
    weather.seek();
    pause();paint(clamp(from+(e.key==='ArrowLeft' ? -diff : diff),0,lastFrame.total));
  } else if (e.key==='Home') jump(0);
  else if (e.key==='End') jump(end);
  else if (e.key==='+' || e.key==='=') scale(zoom*1.4);
  else if (e.key==='-') scale(zoom/1.4);
  else return;
  e.preventDefault();
});
document.addEventListener('visibilitychange',()=>{if (document.hidden && playing) pause();});
window.addEventListener('hashchange',openLink);
openLink();
async function init() {
  if (!ctx || !globalThis.DecompressionStream || !crypto.subtle) throw new Error('Use a recent browser with WebAssembly and gzip support.');
  const nodes=document.querySelectorAll('script[type="application/octet-stream"]');
  // The full historical sky can be larger than the terrain. Validate
  // each layer against the exact edition selected by the assembler.
  if (nodes.length!==driveSizes.length) throw new Error('Missing drive layer.');
  const files=Array.from(nodes,(el,i)=>{
    const {size,digest,archive,share,codec}=el.dataset;
    if (codec!==undefined && (!archive ||
        !((i===2 && codec==='land') || (i===5 && codec==='height')))) {
      throw new Error('Invalid terrain layout.');
    }
    if (share!==undefined && (share!=='la' || !bundled || !archive || (i!==9 && i!==10))) {
      throw new Error('Invalid shared layer.');
    }
    if (!/^[a-f0-9]{64}$/.test(digest) || size!==String(driveSizes[i])) {
      throw new Error('Invalid layer manifest.');
    }
    if (archive) {
      if (!/^[a-f0-9]{64}$/.test(archive) || el.textContent) throw new Error('Invalid survey path.');
      const url=new URL((share?'../la/':'./')+archive+'.gz',location.href);
      if (url.origin!==location.origin) throw new Error('Invalid survey origin.');
      return {size:+size,digest,href:url.href,codec};
    }
    const text=atob(el.textContent.trim()), bytes=new Uint8Array(text.length);
    for(let i=0;i<bytes.length;i++) bytes[i]=text.charCodeAt(i);
    el.remove();
    return {size:+size,digest,bytes:bytes.buffer};
  });
  const blob=URL.createObjectURL(new Blob([$('worker').textContent],{type:'text/javascript'}));
  worker=new Worker(blob);
  worker.onerror=()=>fail('Unable to start the drive. Reload in a recent browser.');
  worker.onmessage=({data})=>{
    URL.revokeObjectURL(blob);
    try {receive(data);} catch(error) {fail(error.message);}
  };
  worker.postMessage({kind:'load',files},files.filter(f=>f.bytes).map(f=>f.bytes));
}
init().catch(e=>fail(e.message));
