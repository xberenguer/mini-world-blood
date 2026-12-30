'use strict';
// The clock advances only when the viewer changes it. Gesture events and
// camera requests are delivered to the shared Blood projector in order.
const $ = id => document.getElementById(id);
const canvas = $('canvas'), main = canvas.parentElement;
const clamp = (v,lo,hi) => Math.max(lo,Math.min(hi,v));
const places = {
  home:[35000000,-117000000,11700000],mojave:[35100000,-117000000,560000],
  la:[34053762,-118242921,450000],vegas:[36114200,-115172800,450000],
  pacific:[51000000,-180000000,2800000],andes:[-16000000,-66000000,9700000],
  barcelona:[41387000,2170000,9000],catalonia:[41387000,2170000,125000],
  placa:[41387000,2170000,580],sagrada:[41404032,2174917,985],
  portvell:[41377276,2181956,2200],tibidabo:[41422512,2119020,2600],
  diagonal:[41384569,2097906,1769],
  adossat:[41352289,2174161,2148],
  prat:[41291197,2084276,2148],
  mataro:[41541888,2441051,3342],
  sabadell:[41548686,2104996,3418],
  terrassa:[41564020,2015100,3234],
  granollers:[41606843,2287873,2506],
  badalona:[41449992,2247295,2734],
  santcugat:[41472989,2081527,2506],
  europe:[51000000,9000000,4500000],africa:[4000000,19000000,9300000],
  asia:[35000000,100000000,8700000],australia:[-26000000,134000000,5900000],
  north:[90000000,0,9200000],south:[-90000000,0,9200000]
};
const first = Date.UTC(2020,0,1), last = Date.UTC(2100,0,1)-1;
const hosted = !!document.querySelector('script[data-archive]');
const bundled = !!document.querySelector('script[data-hour]') || document.querySelectorAll('script[data-size]').length >= 5;
let stamp = clamp(Date.now(),first,last), altitude = places.home[2], weather = true;
let latest = true;
let observed = false, ready = false, busy = false, dirty = false, draft = false;
let worker, context, settle, pending, frame = 0, commands = [];
// Only an explicit click sends the selected UTC second to this worker.
const forecastScript = $('current').dataset.worker;
const canDownload = hosted && /^[0-9a-f]{64}$/.test(forecastScript);
const firstModel = Date.UTC(2021,2,22,12);
let downloader, deadline, model, replays = [];
function comparison(ms) {
  if (!observed) return;
  // The exact menu selections stay reproducible. Between them, keep
  // the latest eligible observation without moving the user's clock.
  for (let i=replays.length-1;i>=0;i--) {
    const r=replays[i];
    if (ms>=r.ms && ms<(r.valid+3600)*1000) return r;
  }
}
function inForecast(ms) {
  return !!model && ms>=(model.archive ? model.valid : model.request)*1000 &&
    ms<(model.valid+3600)*1000 && comparison(ms)?.ms!==ms;
}
function updateDownload() {
  const button = $('current');
  const pinned = comparison(stamp)?.ms===stamp;
  button.disabled = !!downloader || pinned || stamp<firstModel || stamp>Date.now();
  button.title = pinned ? 'GFS forecast and GOES observations included for this time' :
    'Load one global NOAA GFS field and available GOES-West observations for the selected time (about 1.5 MB)';
}
function stopDownload() {
  downloader?.terminate();
  downloader = undefined;
  clearTimeout(deadline);
  $('current').textContent = 'NOAA clouds · ~1.5 MB';
  updateDownload();
}
function loadModel() {
  if (!canDownload || downloader || comparison(stamp)?.ms===stamp || stamp<firstModel || stamp>Date.now()) return;
  const selected = stamp, request = Math.floor(stamp/1000), asOf = latest;
  $('current').disabled = true;
  $('current').textContent = 'Loading NOAA…';
  let active;
  const unavailable = () => {
    if (active!==downloader) return;
    stopDownload();
    $('source').textContent = 'NOAA unavailable · view unchanged';
  };
  try {
    const url = new URL('./'+forecastScript+'.js',location.href);
    active = downloader = new Worker(url,{credentials:'omit'});
    deadline = setTimeout(unavailable,20000);
    active.onerror = unavailable;
    active.onmessage = ({data}) => {
      if (active!==downloader || selected!==stamp) return;
      const now = Date.now();
      if (data?.kind!=='model' || !(data.data instanceof Uint8Array) || data.data.length!==1038308 ||
          ![data.request,data.cycle,data.valid,data.arrival,data.indexed,data.received].every(Number.isSafeInteger) ||
          data.request!==request || data.valid!==Math.floor(request/3600)*3600 ||
          data.received*1000>now || now-data.received*1000>30000 ||
          data.archive!==(data.valid+3600<=data.received) ||
          (!data.archive && Math.floor(now/3600000)!==data.valid/3600)) return unavailable();
      const sky=data.satellite;
      if (sky && (!(sky.fine instanceof Uint8Array) || sky.fine.length!==983172 ||
          (sky.west && (!(sky.west instanceof Uint8Array) || sky.west.length!==61508)) ||
          ![sky.observed,sky.arrival,sky.received].every(Number.isSafeInteger) ||
          sky.observed<1672855200 || sky.arrival<sky.observed || sky.latest!==asOf ||
          sky.arrival>sky.received || sky.received*1000>now || now-sky.received*1000>30000 ||
          sky.observed>request || selected-sky.observed*1000>1200000 ||
          (asOf && (sky.arrival>request || now-sky.observed*1000>1200000)))) data.satellite=undefined;
      stopDownload();
      model = data;
      weather = true;
      setTime(selected,asOf);
    };
    active.postMessage({request,latest:asOf});
  } catch {unavailable();}
}
$('current').onclick = loadModel;
function sourceNote(f) {
  const source = $('source');
  const utc = seconds=>new Date(1000*seconds).toISOString().slice(0,19).replace('T',' ')+' UTC';
  function satellite(name,sky) {
    const local=f.goes&2 ? ' · '+(f.goes>>2)+'% cloud nearby' : ' where observed';
    source.textContent+=' · '+name+' '+utc(sky.observed).slice(11)+local;
    source.title+=(source.title ? ' · ' : '')+'GOES-18 scan ended '+utc(sky.observed)+
      ' · Posted '+utc(sky.arrival)+(sky.received ? ' · Retrieved '+utc(sky.received) : '')+
      ' · GFS outside observed coverage';
  }
  source.title = '';
  if (f.weather===-2) {
    source.textContent = 'Cloud archive unavailable · Try this time again';
  } else if (f.weather<0) {
    model = undefined;
    controls();
    source.textContent = 'GFS model unavailable';
  } else if (f.weather===2 || f.weather===3) {
    const lead = (model.valid-model.cycle)/3600;
    const field = lead ? '+'+lead+' h forecast' : 'analysis';
    const hour = new Date(model.valid*1000).toISOString().slice(11,13);
    source.textContent = (f.weather===3 ? 'GFS archive' : 'GFS model')+' · '+field+' · '+hour+':00 UTC';
    source.title = 'Valid '+utc(model.valid)+' · Cycle '+utc(model.cycle)+
      ' · Product posted '+utc(model.arrival)+' · Index posted '+utc(model.indexed)+
      ' · Retrieved '+utc(model.received);
    const sky=model.satellite;
    if (sky && f.goes) satellite('GOES-West',sky);
    else {
      source.textContent+=' · Model only';
      source.title+=' · No eligible satellite measurement for this view';
    }
  } else if (inForecast(f.ms) || comparison(f.ms)) {
    source.textContent = !weather ? 'Clouds off' : !f.weather ? 'Below the cloud layer' : 'GFS model';
    const sky = comparison(f.ms);
    if (sky && f.weather) {
      const lead = (sky.valid-sky.cycle)/3600;
      source.title = 'GFS '+(lead ? '+'+lead+' h forecast' : 'analysis')+' valid '+utc(sky.valid)+
        ' · Cycle '+utc(sky.cycle)+' · Posted '+utc(sky.posted);
      if (f.goes) satellite(sky.received ? 'GOES-18 replay' : 'GOES-18',sky);
      else {
        source.textContent+=' · Model only';
        source.title+=' · No eligible satellite measurement for this view';
      }
    }
  } else if (canDownload && (f.ms<firstModel || f.ms>Date.now())) {
    source.textContent = f.ms<firstModel ? 'GFS starts 22 Mar 2021 at 12 UTC' : 'Select a past or current UTC time';
  } else {
    source.textContent = !observed && bundled ? 'Cloud archive unavailable' : 'No observations at this time';
  }
}

function replay() {
  const m = /^#view=(\d{13}),(-?\d{1,8}),(-?\d{1,9}),(\d{1,8})(?:,([01]))?$/.exec(location.hash);
  if (!m) return false;
  const [ms,lat,lon,alt] = m.slice(1,5).map(Number);
  if (ms<first || ms>last || Math.abs(lat)>90000000 || Math.abs(lon)>180000000 ||
      alt<50 || alt>15600000) return false;
  if (downloader) stopDownload();
  latest = false;
  stamp = ms;
  weather = m[5] !== '0';
  const view = [lat,lon,alt];
  const name = Object.keys(places).find(k=>places[k].every((v,i)=>v===view[i])) || 'custom';
  jump(name,view);
  return true;
}

function controls() {
  const date = new Date(stamp).toISOString();
  $('date').value = date.slice(0,10);
  $('clock').value = date.slice(11,16);
  const archived = comparison(stamp);
  if (canDownload) updateDownload();
  $('archive').value = archived?.ms===stamp ? String(stamp) : '';
  const available = archived || inForecast(stamp);
  $('clouds').hidden = !observed && !model;
  $('clouds').disabled = !available;
  $('clouds').setAttribute('aria-pressed',String(available && weather));
  $('scale').textContent = altitude < 1000 ? Math.round(altitude)+' m' :
    (altitude/1000).toLocaleString('en-US',{maximumFractionDigits:altitude<10000 ? 1 : 0})+' km';
  $('in').disabled = altitude<=50;
  $('out').disabled = altitude>=15600000;
}
// Keep a saved view still on open. The optional clock advances without
// moving the camera. One in-flight frame at a time, including on resume.
let playing=false, timer=0, playStamp=0, playStart=0;
const clockTime=()=>Math.min(last,playStamp+Math.round(performance.now()-playStart));
function stopClock() {
  clearTimeout(timer);
  playing=false;
  $('play').textContent='Play';
  $('play').setAttribute('aria-pressed','false');
}
function tick() {
  clearTimeout(timer);
  if (!playing || document.hidden || busy || dirty || !ready) return;
  stamp=clockTime();
  if (stamp===last) stopClock();
  if (document.activeElement!==$('clock') && document.activeElement!==$('date')) controls();
  request(false);
}
$('play').onclick=()=>{
  if (playing) {
    stopClock();
    return setTime(clockTime());
  }
  if (stamp===last) return;
  playStamp=stamp;
  playStart=performance.now();
  playing=true;
  $('play').textContent='Pause';
  $('play').setAttribute('aria-pressed','true');
  tick();
};
function setTime(ms,asOf=false) {
  stopClock();
  if (downloader) stopDownload();
  latest = asOf;
  if (Number.isFinite(ms)) stamp = clamp(ms,first,last);
  controls();
  request(false);
}
$('date').onchange = $('clock').onchange = () => {
  if (!$('date').value || !$('clock').value || !$('date').validity.valid || !$('clock').validity.valid) {
    return controls();
  }
  setTime(Date.parse($('date').value+'T'+$('clock').value+'Z'));
};
$('now').onclick = () => setTime(Date.now(),true);
$('archive').onchange = () => {
  if (!$('archive').value) return controls();
  weather = true;
  setTime(Number($('archive').value));
};
$('clouds').onclick = () => { weather = !weather; setTime(stamp,latest); };
$('about').onclick = () => $('info').showModal();
$('close').onclick = () => $('info').close();

function links(f) {
  if (!hosted) return;
  const {ms,east,north,vegasX:x,vegasY:y} = f;
  const when = ms >= Date.UTC(2020,0,1,8) && ms < Date.UTC(2099,11,31,8);
  const covered = east>=320000 && east<448000 && north>=3712000 && north<3808000;
  // A city handoff is explicit. Open the shared district at the target
  // point and carry tight Earth zoom into LA's approximately 0.38 px/m lens.
  const zoom = clamp(Math.round(970000/(0.38*f.alt)),380,32000);
  const city = covered ? [(east-385288)*1000,(north-3768814)*1000,zoom] : [0,0,3300];
  const valley = x>=-37888 && x<=25088 && y>=-21504 && y<=19840;
  const strip = valley ? [x,y] : [321,190];
  $('la').textContent = when && covered ? 'Open here in LA' : 'Los Angeles';
  $('vegas').textContent = when && valley ? 'Open here in Vegas' : 'Las Vegas';
  // Descending below the visible cloud deck keeps the selected replay
  // active on the ground. A downloaded globe forecast is a separate feed.
  const suffix = weather && comparison(ms) && !inForecast(ms) ? ',wx' : '';
  $('la').href = '../la/'+(when ? '#view='+[ms,...city].join(',')+suffix : '');
  $('vegas').href = '../'+(when ? '#view='+[ms,...strip].join(',')+suffix : '');
  $('drive').href = '../drive/'+(when ? '#drive='+[ms,0,7000].join(',')+suffix : '');
  // A hosted Mojave page can take the same absolute UTM east/north here.
  for (const name of ['la','vegas','drive']) $(name).hidden = false;
}

function fail(message) {
  ready = false;
  worker?.terminate();
  clearTimeout(settle);
  canvas.hidden = true;
  $('note').textContent = 'Could not open Earth. '+message;
}
function pump() {
  if (pending || !ready || busy || !dirty || document.hidden) return;
  pending = requestAnimationFrame(() => {
    pending = null;
    if (!ready || document.hidden) return;
    const batch = commands.splice(0,32);
    dirty = commands.length>0;
    busy = true;
    const mode = !weather ? 0 : inForecast(stamp) ? 2 : 1;
    const packet = mode===2 ? model.data : undefined;
    const sky = packet && model.satellite;
    const transfer = [packet,sky?.fine,sky?.west].filter(Boolean).map(x=>x.buffer);
    worker.postMessage({kind:'view',ms:stamp,weather:mode,model:packet,fine:sky?.fine,west:sky?.west,
      draft:draft || dirty,commands:batch},transfer);
    if (packet) {
      model.data = undefined;
      if (sky) sky.fine = sky.west = undefined;
    }
  });
}
function request(moving) {
  dirty = true;
  draft = moving;
  clearTimeout(settle);
  if (moving) settle = setTimeout(() => request(false),135);
  pump();
}
// Keep the eight named comparisons at the top. Add the other recorded
// instants once, in time order, without inventing an observation cadence.
function addComparisons() {
  const menu=$('archive'), named=new Set([...menu.options].map(o=>o.value));
  const fmt=new Intl.DateTimeFormat('en-GB',{month:'short',day:'numeric',timeZone:'UTC'});
  let day;
  for (const {ms} of replays) {
    if (named.has(String(ms))) continue;
    const date=new Date(ms);
    const label=fmt.format(date)+' '+date.getUTCFullYear()+' · UTC';
    if (!day || day.label!==label) {
      day=document.createElement('optgroup');
      day.label=label;
      menu.append(day);
    }
    const clock=date.toISOString().slice(11,ms%60000 ? 19 : 16);
    day.append(new Option(fmt.format(date)+' · '+clock,String(ms)));
  }
}

let detailStatus;
function showDetail(state) {
  if (state===detailStatus) return;
  detailStatus=state;
  $('bandPick').hidden = state!=='ready';
  $('detailPick').hidden = state!=='local' && state!=='missing';
  $('detailNote').textContent = state==='ready' ? 'The 200 m detail survey is ready.' :
    state==='pending' ? 'The 200 m survey loads when approaching the region.' :
    state==='loading' ? 'Loading the 200 m survey…' :
    state==='missing' ? 'Using 800 m terrain. Choose a verified 200 m survey to retry.' : '';
}
$('detailFile').onchange = async e => {
  const input=e.target, item=input.files[0];
  if (!item) return;
  input.disabled=true;
  try {
    if (item.size!==12288068) throw new Error();
    const bytes=await item.arrayBuffer();
    worker.postMessage({kind:'attach',bytes},[bytes]);
  } catch {
    input.disabled=false;
    showDetail('missing');
  } finally {
    input.value='';
  }
};

$('bandFiles').onchange = e => {
  const files = Array.from(e.target.files);
  e.target.value = '';
  if (files.length) worker.postMessage({kind:'bands',files});
};
$('bandClear').onclick = () => worker.postMessage({kind:'bands',files:[]});
function showBands({state,mask,changed}) {
  const loaded = ['Using the 200 m survey.', '50 m relief ready.',
    '50 m ground colour ready.', '50 m relief and ground colour ready.'][mask];
  const note = {checking:'Checking the selected files… ',invalid:'Could not verify one or more files. ',
    lost:'A local file is unavailable. '}[state] || '';
  $('bandNote').textContent = note+loaded;
  $('bandClear').hidden = !mask && state!=='checking';
  if (changed) request(false);
}

function receive({data:f}) {
  if (f.kind==='barcelona') {
    const panel=$('bcnNote');
    panel.dataset['part'+f.slot]=f.state;
    const state=slot=>({ready:'ready',missing:'unavailable'})[panel.dataset['part'+slot]] || 'on approach';
    panel.textContent='Regional terrain '+state(11)+' · City streets '+state(12)+'.';
    if (f.state==='ready') request(false);
    return;
  }
  if (f.kind==='bands') return showBands(f);
  if (f.detail) showDetail(f.detail);
  if (f.kind==='detail') {
    $('detailFile').disabled=false;
    if (f.detail==='ready') request(false);
    return;
  }
  if (f.kind === 'error') return fail(f.message);
  if (f.kind === 'ready') {
    ready = true;
    $('reliefInfo').textContent = f.relief ?
      'Global terrain and Natural Earth shorelines at 2 arc minutes (3.7 km at the equator).' :
      'Using the original global terrain at 8 arc minutes (14.8 km at the equator).';
    observed = f.weather;
    replays = f.pinned;
    addComparisons();
    $('terrainInfo').hidden = !f.mojave;
    document.querySelector('.compare').hidden = !observed && !canDownload;
    $('weatherInfo').hidden = $('archive').hidden = !observed;
    $('current').hidden = $('modelInfo').hidden = !canDownload;
    controls();
    return pump();
  }
  if (f.kind !== 'frame') return;
  if (f.bytes) context.putImageData(new ImageData(f.bytes,2560,1664),0,0);
  canvas.hidden = false;
  $('note').textContent = '';
  for (const key of ['ms','lat','lon','alt','draft','weather','goes','elapsed']) canvas.dataset[key] = f[key];
  canvas.dataset.frame = ++frame;
  busy = false;
  if (f.draft || dirty) return pump();
  const angle = (v,a,b) => (Math.abs(v)/1e6).toFixed(3)+'° '+(v<0 ? b : a);
  $('location').textContent = angle(f.lat,'N','S')+'   '+angle(f.lon,'E','W');
  sourceNote(f);
  links(f);
  const fragment = '#view='+[f.ms,f.lat,f.lon,f.alt,+weather].join(',');
  if (playing) {
    clearTimeout(timer);
    timer=setTimeout(tick,f.lat>41230000 && f.lat<41680000 && f.lon>1900000 &&
        f.lon<2580000 && f.alt<25000 ? 16 : 950);
  } else if (location.hash !== fragment) history.replaceState(null,'',fragment);
}
document.onvisibilitychange = () => {
  if (document.hidden && downloader) stopDownload();
  if (!document.hidden && playing) tick();
  pump();
};
window.onhashchange = replay;
function jump(name,view = places[name]) {
  $('place').value = name;
  altitude = view[2];
  commands = [[1,...view,0,0]];
  controls();
  request(false);
}
function move(x,y,tx,ty,factor = 1) {
  const next = clamp(altitude*factor,50,15600000);
  const old = altitude;
  altitude = next;
  if (x===tx && y===ty && Math.round(old)===Math.round(next)) return;
  $('place').value = 'custom';
  const c = [2,...[x,y,tx,ty].map(v=>Math.round(v*1000)),Math.round(next)];
  const prior = commands.at(-1);
  if (prior?.[0]===2 && prior[3]===c[1] && prior[4]===c[2] &&
      Math.hypot(prior[1]-c[3],prior[2]-c[4])<120000) prior.splice(3,3,...c.slice(3));
  else commands.push(c);
  controls();
  request(true);
}
function coordinates() {
  const {lat,lon,alt} = canvas.dataset;
  $('lat').value = Number(lat ?? places.home[0])/1e6;
  $('lon').value = Number(lon ?? places.home[1])/1e6;
  $('alt').value = alt ?? places.home[2];
  $('coordinates').showModal();
}
$('position').onsubmit = e => {
  e.preventDefault();
  const lat = Math.round($('lat').valueAsNumber*1e6), lon = Math.round($('lon').valueAsNumber*1e6);
  const alt = $('alt').valueAsNumber;
  if (![lat,lon,alt].every(Number.isSafeInteger)) return;
  $('coordinates').close();
  jump('custom',[lat,lon,alt]);
};
$('cancel').onclick = () => $('coordinates').close();
$('location').onclick = coordinates;
$('place').onchange = () => {
  const name = $('place').value;
  if (name!=='target') return jump(name);
  $('place').value = Object.keys(places).find(k=>places[k].every((v,i)=>
    v===Number(canvas.dataset[['lat','lon','alt'][i]]))) || 'custom';
  coordinates();
};
$('home').onclick = () => jump('home');
$('in').onclick = () => move(640,416,640,416,1/1.42);
$('out').onclick = () => move(640,416,640,416,1.42);
const touches = new Map();
let tap;
function point(e) {
  const rect = canvas.getBoundingClientRect();
  return [(e.clientX-rect.left)*1280/rect.width,(e.clientY-rect.top)*832/rect.height];
}
function gesture() {
  const [[x,y],other] = touches.values();
  if (!other) return [x,y,1];
  const [u,v] = other;
  return [(x+u)/2,(y+v)/2,Math.max(1,Math.hypot(x-u,y-v))];
}
canvas.onpointerdown = e => {
  if (e.button || touches.size>=2) return;
  canvas.focus({preventScroll:true});
  canvas.setPointerCapture(e.pointerId);
  touches.set(e.pointerId,point(e));
  tap = touches.size===1 ? [e.clientX,e.clientY] : null;
};
canvas.onpointermove = e => {
  if (!touches.has(e.pointerId)) return;
  if (tap && Math.hypot(e.clientX-tap[0],e.clientY-tap[1])<3) return;
  tap = null;
  const [x,y,before] = gesture();
  touches.set(e.pointerId,point(e));
  const [tx,ty,after] = gesture();
  move(x,y,tx,ty,before/after);
};
canvas.onpointerup = e => {
  if (tap && touches.has(e.pointerId)) {
    const [x,y] = point(e);
    $('place').value = 'custom';
    commands.push([3,Math.round(x*1000),Math.round(y*1000),0,0,0]);
    request(false);
  }
  touches.delete(e.pointerId);
  tap = null;
};
canvas.onlostpointercapture = canvas.onpointercancel = e => {
  touches.delete(e.pointerId);
  tap = null;
};
canvas.addEventListener('wheel',e => {
  e.preventDefault();
  const [x,y] = point(e);
  const delta = e.deltaY*(e.deltaMode===1 ? 16 : e.deltaMode===2 ? 400 : 1);
  move(x,y,x,y,Math.exp(clamp(delta*(e.ctrlKey ? 0.012 : 0.002),-0.65,0.65)));
},{passive:false});
document.onkeydown = e => {
  if ($('info').open || $('coordinates').open || e.metaKey || e.altKey || e.ctrlKey || e.target.matches('input,select,button,a')) return;
  const dest = {ArrowLeft:[740,416],ArrowRight:[540,416],ArrowUp:[640,496],ArrowDown:[640,336]};
  if (Object.hasOwn(dest,e.key)) move(640,416,...dest[e.key]);
  else if (['+','='].includes(e.key)) $('in').click();
  else if (e.key==='-') $('out').click();
  else if (e.key==='Home') jump('home');
  else if (e.key==='[' || e.key===']') setTime(stamp+(e.key==='[' ? -1 : 1)*3600000);
  else return;
  e.preventDefault();
};
new ResizeObserver(() => {
  const scale = Math.min(main.clientWidth/2560,main.clientHeight/1664);
  canvas.style.width = 2560*scale+'px';
  canvas.style.height = 1664*scale+'px';
}).observe(main);

function file(t) {
  const {archive,digest} = t.dataset;
  const size = Number(t.dataset.size || t.dataset.bytes), body = t.textContent.trim();
  t.remove();
  if (archive) {
    if (body || !/^[0-9a-f]{64}$/.test(archive)) throw new Error('Invalid archive name.');
    return {size,digest,href:new URL('./'+archive+'.gz',location.href).href};
  }
  if (Uint8Array.fromBase64) return {size,digest,bytes:Uint8Array.fromBase64(body).buffer};
  const raw = atob(body), bytes = new Uint8Array(raw.length);
  for (let i=0; i<raw.length; i++) bytes[i] = raw.charCodeAt(i);
  return {size,digest,bytes:bytes.buffer};
}
function openViewer() {
  const replaying = replay();
  if (!replaying) jump('home');
  if (!window.Worker || !window.DecompressionStream || !window.WebAssembly || !crypto.subtle) {
    throw new Error('Use a current browser with WebAssembly over HTTPS, localhost or a local file.');
  }
  const url = URL.createObjectURL(new Blob([$('host').textContent],{type:'text/javascript'}));
  worker = new Worker(url);
  URL.revokeObjectURL(url);
  worker.onerror = e => fail(e.message || 'Worker unavailable.');
  worker.onmessage = receive;
  const files = [...document.querySelectorAll('script[data-size]')].map(file);
  const history = [...document.querySelectorAll('script[data-hour]')].map(t=>{
    const hour=Number(t.dataset.hour);
    let records;
    try { records=JSON.parse(t.dataset.records); } catch { records=[]; }
    return {hour,records,...file(t)};
  });
  let detail;
  const supplement = document.querySelector('script[data-detail]');
  if (supplement) {
    try { detail=file(supplement); } catch { supplement.remove(); }
  }
  const terrain=document.querySelector('script[data-relief]');
  let relief;
  if (terrain) {
    try { relief=file(terrain); } catch { terrain.remove(); }
  }
  const barcelona=[];
  for (const t of document.querySelectorAll('script[data-barcelona]')) {
    const slot=Number(t.dataset.barcelona);
    try { barcelona.push({slot,...file(t)}); } catch { t.remove(); }
  }
  $('bcnInfo').hidden=$('bcnPlaces').hidden=!barcelona.length;
  const transfer = [...files,...history,detail,relief,...barcelona].filter(f => f?.bytes).map(f => f.bytes);
  const message = {kind:'start',files,history,detail,relief,barcelona};
  if (!replaying && canvas.transferControlToOffscreen && typeof OffscreenCanvas !== 'undefined') {
    message.canvas = canvas.transferControlToOffscreen();
    transfer.push(message.canvas);
  } else context = canvas.getContext('2d',{alpha:false});
  worker.postMessage(message,transfer);
}
try {openViewer();} catch (e) {fail(e.message);}
