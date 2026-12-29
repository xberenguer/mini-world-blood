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
  europe:[51000000,9000000,4500000],africa:[4000000,19000000,9300000],
  asia:[35000000,100000000,8700000],australia:[-26000000,134000000,5900000],
  north:[90000000,0,9200000],south:[-90000000,0,9200000]
};
const epochs = [1707170160000,1707774960000];
const first = Date.UTC(2020,0,1), last = Date.UTC(2100,0,1)-1;
const hosted = !!document.querySelector('script[data-archive]');
const bundled = document.querySelectorAll('script[data-size]').length === 5;
let stamp = clamp(Date.now(),first,last), altitude = places.home[2], weather = true;
let observed = false, ready = false, busy = false, dirty = false, draft = false;
let worker, context, settle, pending, frame = 0, commands = [];
// Only this explicit click can launch the separate network worker. It gets
// the word "now", with no page URL, camera, chosen date or local inputs.
const forecastScript = $('current').dataset.worker;
const canDownload = hosted && /^[0-9a-f]{64}$/.test(forecastScript);
let downloader, deadline, model;
function inForecast(ms) {
  return !!model && ms>=model.request*1000 && ms<(model.valid+3600)*1000;
}
function stopDownload() {
  downloader?.terminate();
  downloader = undefined;
  clearTimeout(deadline);
  $('current').disabled = false;
  $('current').textContent = 'NOAA now · ~1 MB';
}
function loadCurrent() {
  if (!canDownload || downloader) return;
  $('current').disabled = true;
  $('current').textContent = 'Loading NOAA…';
  const unavailable = () => {
    stopDownload();
    $('source').textContent = 'NOAA unavailable · view unchanged';
  };
  try {
    const url = new URL('./'+forecastScript+'.js',location.href);
    downloader = new Worker(url,{credentials:'omit'});
    deadline = setTimeout(unavailable,20000);
    downloader.onerror = unavailable;
    downloader.onmessage = ({data}) => {
      const now = Date.now();
      if (data?.kind!=='model' || !(data.data instanceof Uint8Array) || data.data.length!==1038308 ||
          ![data.request,data.cycle,data.valid,data.arrival].every(Number.isSafeInteger) ||
          data.request*1000>now || now-data.request*1000>30000 || Math.floor(now/3600000)!==data.valid/3600) {
        return unavailable();
      }
      stopDownload();
      model = data;
      weather = true;
      setTime(model.request*1000);
    };
    downloader.postMessage('now');
  } catch {unavailable();}
}
$('current').onclick = loadCurrent;
function sourceNote(f) {
  const source = $('source');
  source.title = '';
  if (f.weather<0) {
    model = undefined;
    controls();
    source.textContent = 'GFS model unavailable';
  } else if (f.weather===2) {
    const utc = seconds=>new Date(1000*seconds).toISOString().slice(0,16).replace('T',' ')+' UTC';
    source.textContent = 'GFS model · '+utc(model.valid);
    source.title = 'Cycle '+utc(model.cycle)+' · Published '+utc(model.arrival);
  } else if (inForecast(f.ms) || (observed && epochs.includes(f.ms))) {
    source.textContent = !weather ? 'Clouds off' : !f.weather ? 'Below the cloud layer' :
      'GFS model · GOES-18 where observed';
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
  const archived = observed && epochs.includes(stamp);
  $('archive').value = archived ? String(stamp) : '';
  const available = archived || inForecast(stamp);
  $('clouds').hidden = !observed && !model;
  $('clouds').disabled = !available;
  $('clouds').setAttribute('aria-pressed',String(available && weather));
  $('scale').textContent = altitude < 1000 ? Math.round(altitude)+' m' :
    (altitude/1000).toLocaleString('en-US',{maximumFractionDigits:altitude<10000 ? 1 : 0})+' km';
  $('in').disabled = altitude<=50;
  $('out').disabled = altitude>=15600000;
}
function setTime(ms) {
  if (downloader) stopDownload();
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
$('now').onclick = () => setTime(Date.now());
$('archive').onchange = () => {
  if (!$('archive').value) return controls();
  weather = true;
  setTime(Number($('archive').value));
};
$('clouds').onclick = () => { weather = !weather; setTime(stamp); };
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
  $('la').href = '../la/'+(when ? '#view='+[ms,...city].join(',') : '');
  $('vegas').href = '../'+(when ? '#view='+[ms,...strip].join(',') : '');
  $('drive').href = '../drive/'+(when ? '#drive='+[ms,0,7000].join(',') : '');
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
    worker.postMessage({kind:'view',ms:stamp,weather:mode,model:packet,draft:draft || dirty,
      commands:batch},packet ? [packet.buffer] : []);
    if (packet) model.data = undefined;
  });
}
function request(moving) {
  dirty = true;
  draft = moving;
  clearTimeout(settle);
  if (moving) settle = setTimeout(() => request(false),135);
  pump();
}
function receive({data:f}) {
  if (f.kind === 'error') return fail(f.message);
  if (f.kind === 'ready') {
    ready = true;
    observed = f.weather;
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
  for (const key of ['ms','lat','lon','alt','draft','weather','elapsed']) canvas.dataset[key] = f[key];
  canvas.dataset.frame = ++frame;
  busy = false;
  if (f.draft || dirty) return pump();
  const angle = (v,a,b) => (Math.abs(v)/1e6).toFixed(3)+'° '+(v<0 ? b : a);
  $('location').textContent = angle(f.lat,'N','S')+'   '+angle(f.lon,'E','W');
  sourceNote(f);
  links(f);
  const fragment = '#view='+[f.ms,f.lat,f.lon,f.alt,+weather].join(',');
  if (location.hash !== fragment) history.replaceState(null,'',fragment);
}
document.onvisibilitychange = pump;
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
  const size = Number(t.dataset.size), body = t.textContent.trim();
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
  const transfer = files.filter(f => f.bytes).map(f => f.bytes);
  const message = {kind:'start',files};
  if (!replaying && canvas.transferControlToOffscreen && typeof OffscreenCanvas !== 'undefined') {
    message.canvas = canvas.transferControlToOffscreen();
    transfer.push(message.canvas);
  } else context = canvas.getContext('2d',{alpha:false});
  worker.postMessage(message,transfer);
}
try {openViewer();} catch (e) {fail(e.message);}
