'use strict';
const $ = id => document.getElementById(id);
const canvas = $('canvas'), main = canvas.parentElement;
const places = {
  region:[-1288000,-8814000,19], basin:[-1288000,-814000,38], hills:[-7165000,9000000,335],
  lax:[-15417000,-12240000,435], santa:[-23449000,-4540000,280], port:[-706000,-34733000,185],
  pasadena:[9200000,10288000,220], valley:[-20742000,15386000,105], wilson:[17356000,18795000,147],
  longbeach:[4328000,-32076000,380], ana:[34315000,-34515000,195],
  hall:[0,0,3300], park:[-206000,157000,4300], center:[-560700,203800,1100], bunker:[-700000,95000,3600],
  skyline:[-1057000,-265000,2350], bank:[-1057000,-172000,5200], wells:[-830000,-10000,6100],
  wilshire:[-1580000,-271000,5400], broadway:[-242000,-11000,11000], arena:[-2265000,-1166000,3800],
  westside:[-3200000,-300000,3300], houses:[-7480000,-45000,5200],
  pier:[-23142800,-4138100,3550], terminal:[-15300000,-12000000,1600],
  grand:[-590000,155000,5450], glendale:[-2500000,12500000,4500],
  pasadenaclose:[12500000,11500000,4410], orange:[34280000,-35176000,2850],
  usc:[-3937000,-3430000,4100], bowl:[-4203000,-4353000,5200],
  flight:[-677355,-259460,16000], four:[-532000,992000,4000],
  freeway:[-532000,992000,12000], lake:[-1574000,2160000,4000],
  boats:[-1585000,2200000,15000], union:[651400,246600,5000]
};
const replays = {
  marina:[1798582744750,[-19060000,-8734000,13000]],
  catalina:[1798581666500,[3611000,-32477000,12500]],
  playasurf:[1798582662000,[-19732000,-10096000,7000]],
  berth404:[1798478546000,[-1599000,-35920000,6000]],
  pilot:[1798569698000,[-47000,-40520000,6600]],
  queen:[1798563838000,[5457000,-42235000,6600]],
  angels:[1798514508000,[-949000,-38165000,2700]],
  piere:[1798514508000,[2290000,-32900000,4500]],
  pacific:[1798604033000,[-23573000,-4705000,11200]],
  swash:[1798488000000,[-16020000,-18646000,15500]],
  houseam:[1798390800000,places.houses], housepm:[1798412400000,places.houses],
  jet:[1798514506500,[-15021000,-12709000,5000]],
  dance:[1783741200000,[-490000,392000,14000]],
  fountain:[1790394000000,[-302000,242000,2350]],
  jacaranda:[1778872035000,[-4571000,-3649000,7000]],
  decks:[1798478546000,[-17634000,-2260000,12500]],
  games:[1793501280000,[-4207000,-4353000,7000]],
  interchange:[1798513200000,[-17647000,-2258000,1700]],
  holiday:[1798428735000,[-2136000,-1032000,20000]],
  trains:[1798606482000,[755000,242000,25000]],
  wideNight:[1798430436217,places.region],
  nyela:[1798790390000,places.park],
  countdown:[1798790394000,[62000,43000,6500]],
  autumn:[1792893600000,places.park]
};
const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi,n));
const first = Date.UTC(2020,0,1,8), last = Date.UTC(2099,11,31,8)-1;
const fragment = /^#view=(\d{13}),(-?\d+),(-?\d+),(\d+)(,wx)?$/.exec(location.hash);
const replay = fragment && fragment.slice(1,5).map(Number);
let paused = !!replay, live = false, start = performance.now();
let stamp = replay ? clamp(replay[0],first,last) : 1798408836217;
let ready = false, busy = false, changed = true, timer, context;
let art = 0, plates, personal = false, serial = 0;
let zoom, continuousZoom, queue = [], worker;
const online = !!document.querySelector('script[data-archive]');
const weather = weatherControl({online,redraw:request,button:$('weather'),
  status:$('weather-status'),file:$('weather-file'),pick:$('weather-pick')});
if (online) {
  $('weather-note').textContent = weather.note;
}
const river = [-20481000,12257000,12000];
const coast = [-1000000,-7900000,61];
const historic = {
  deluge:[1707170160000,coast], sunbreak:[1707774960000,coast],
  ballona:[1707170160000,[-19782000,-9907000,7000]],
  sandbags:[1707092700000,[9425000,-25150000,24000]],
  'sandbags-night':[1707105390000,[9425000,-25150000,24000]],
  clash:[1707012960000,[-4207000,-4353000,7000]],
  rainout:[1707099360000,[-4207000,-4353000,7000]],
  riverlow:[1706996700000,river], riverpeak:[1707145200000,river], channel:[1707169500000,river],
  laxrain:[1707099661000,[-16030000,-13060000,6800]],
  laxwide:[1707099657000,places.lax], shower:[1707094560000,[-1585000,2200000,7000]],
  'cabrillo-posts':[1707242400000,[-4163000,-38256000,7000]],
  'cabrillo-reach':[1773698400000,[-4163000,-38256000,7000]],
  'buena-rain':[1707170160000,[22136000,-23274000,4200]],
  'buena':[1707774960000,[22136000,-23274000,4200]],
  'griffith-empty':[1707069616000,[-3320000,8830000,7000]],
  'griffith-field':[1709488816000,[-3320000,8830000,7000]],
  'griffith-back':[1709490715000,[-3320000,8830000,7000]],
  'stough-open':[1773698400000,[-5710000,17775000,14000]],
  'stough-closed':[1774044000000,[-5710000,17775000,14000]],
  'rio-before':[1707083760000,[17858516,1758471,7000]],
  'rio':[1707170160000,[17858516,1758471,7000]],
  'rio-week':[1707774960000,[17858516,1758471,7000]],
  'wiseburn-rain':[1707162960000,[-13271000,-14659000,7000]],
  wiseburn:[1707767760000,[-13271000,-14659000,7000]],
  alameda:[1707113710000,[245000,-3268000,12500]],
  arcadia:[1707235200000,[17730000,10324000,12500]],
  'villa-rain':[1707242400000,[9308200,11071000,7000]],
  villa:[1707847200000,[9308200,11071000,7000]],
  sawtelle:[1707109920000,[-18252000,-1316000,4800]]
};
const bundled = document.querySelectorAll('script[data-size]').length===24;
$('history').hidden = $('history').disabled = $('weather-examples').hidden = !bundled;
let bookmark;
function worldLinks(f) {
  const archive = f.weather[0]===2;
  const suffix = archive ? ',wx' : '';
  const {ms,lat,lon,east,north,zoom} = f;
  const base = 'https://xberenguer.github.io/mini-world-blood/';
  $('earth').href = base+'earth/#view='+[ms,lat,lon,450000,1].join(',');
  $('vegas').href = base+'#view='+ms+',321,190'+suffix;
  $('drive').href = base+'drive/#drive='+ms+',0,7000'+suffix;
  clearTimeout(bookmark);
  if (!online || personal || (!archive && !location.hash.endsWith(',wx'))) return;
  // Only the bundled public archive goes into a weather shortcut. No
  // coordinates from a file picker and no permission for network access.
  bookmark = setTimeout(() => {
    if (!ready || busy || changed || queue.length || personal) return;
    const hash = '#view='+[ms,east,north,zoom].join(',')+suffix;
    if (hash!==location.hash) {
      try {history.replaceState(null,'',hash);} catch { /* Optional bookmark. */ }
    }
  },180);
}
$('weather-file').addEventListener('change', () => $('about').close());
const readTime = () => live ? Date.now() : clamp(Math.round(stamp + (paused ? 0 : performance.now()-start)),first,last);
const pacific = new Intl.DateTimeFormat('en-US', {timeZone:'America/Los_Angeles',
  hourCycle:'h23', year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'});
function parts(ms) {
  const fields = Object.fromEntries(pacific.formatToParts(ms).map(p => [p.type,p.value]));
  return [fields.year+'-'+fields.month+'-'+fields.day, fields.hour+':'+fields.minute];
}
function showTime(ms) {
  const [d,t] = parts(ms);
  if (document.activeElement !== $('date')) $('date').value = d;
  if (document.activeElement !== $('clock')) $('clock').value = t;
  $('now').setAttribute('aria-pressed', String(live));
  $('pause').textContent = paused ? 'Play' : 'Pause';
}
function setTime(ms,freeze = paused,now = false) {
  if (now!==live || Math.abs(ms-readTime())>50) weather.seek();
  stamp = clamp(ms,first,last);
  start = performance.now();
  live = now;
  paused = freeze;
  showTime(stamp);
  request();
}
function editTime() {
  const d = $('date').value, t = $('clock').value;
  if (!d || !t || !$('date').validity.valid) return;
  // Try the two Pacific offsets, including the missing hour on spring-forward day.
  const wall = Date.parse(d+'T'+t+'Z');
  if (!Number.isFinite(wall)) return;
  const early = wall+7*3600000;
  const [ed,et] = parts(early);
  setTime(ed===d && et===t ? early : early+3600000);
}
$('date').onchange = $('clock').onchange = editTime;
$('earlier').onclick = e => setTime(readTime()-(e.shiftKey ? 60 : 15)*60000);
$('later').onclick = e => setTime(readTime()+(e.shiftKey ? 60 : 15)*60000);
$('now').onclick = () => {
  if (weather.isArchive()) weather.reset();
  setTime(Date.now(),false,true);
};
$('pause').onclick = () => setTime(readTime(),!paused);
$('options').onclick = () => $('about').showModal();
$('close').onclick = () => $('about').close();

function fail(message) {
  ready = false;
  weather.dispose();
  clearTimeout(timer);
  worker?.terminate();
  $('note').textContent = 'Could not open this view. '+message;
}
let ground, grades;
const gradePick = $('grade-pick');
gradePick.onclick = () => {
  if (canvas.dataset.grades !== '1') return $('grade-file').click();
  gradePick.disabled = true;
  grades = null;
  request();
};
$('grade-file').onchange = async () => {
  const file = $('grade-file').files[0];
  $('grade-file').value = '';
  if (!file || gradePick.disabled) return;
  gradePick.disabled = true;
  try {
    if (file.size !== 171976) throw Error();
    const bytes = new Uint8Array(await file.arrayBuffer());
    const sha = await crypto.subtle.digest('SHA-256', bytes);
    const hex = Array.from(new Uint8Array(sha), n => n.toString(16).padStart(2,'0')).join('');
    if (hex !== '7f0305e2ebb6e1884f7afe2050da0a8dd00117bb25a8034b711b4b5cf129db62') throw Error();
    grades = bytes;
    request();
  } catch {
    gradePick.disabled = false;
    $('grade-info').textContent = 'Could not verify this overpass survey. The view is unchanged.';
  }
};
$('ground-pick').onclick = () => $('ground-file').click();
$('ground-file').onchange = () => {
  const file = $('ground-file').files[0];
  $('ground-file').value = '';
  if (!file) return;
  ground = file;
  $('ground-info').textContent = 'Checking local terrain…';
  request();
};
$('ground-clear').onclick = () => { ground = null; request(); };
function request() {
  changed = true;
  clearTimeout(timer);
  if (ready && !busy) timer = setTimeout(draw,0);
}
function draw() {
  if (!ready || busy || document.hidden || (!changed && !queue.length && paused)) return;
  const camera = queue.shift() || [0,0,0,0,0,0,0,0];
  const transfer = plates ? plates.map(p => p.buffer) : [];
  busy = true;
  changed = false;
  const ms = readTime();
  if (grades) transfer.push(grades.buffer);
  worker.postMessage({kind:'view',ms,camera,art,plates,ground,grades,...weather.command(ms,live)},transfer);
  grades = undefined;
  ground = undefined;
  if (art) personal = art === 1;
  plates = undefined;
  art = 0;
}
function receive({data}) {
  if (data.kind === 'error') return fail(data.message);
  if (data.kind === 'ready') {
    ready = true;
    return request();
  }
  if (data.kind !== 'frame') return;
  if (data.bytes) context.putImageData(new ImageData(data.bytes,2560,1664),0,0);
  for (const field of ['ms','east','north','zoom','day']) canvas.dataset[field] = data[field];
  weather.show(data);
  if (data.gradeChange) {
    gradePick.disabled = false;
    canvas.dataset.grades = data.gradeChange === 1 ? '1' : '0';
    gradePick.textContent = data.gradeChange === 1 ? 'Remove overpass survey' : 'Open overpass survey';
    $('grade-info').textContent = data.gradeChange === 1 ? 'Additional overpasses are on.' :
      data.gradeChange === 2 ? '' : 'The renderer rejected this overpass survey.';
  }
  const material = String(data.material || 0);
  if (data.groundError || data.material<0 || material !== canvas.dataset.material ||
      $('ground-info').textContent === 'Checking local terrain…') {
    canvas.dataset.material = material;
    $('ground-clear').hidden = data.material !== 1 && data.material !== -2;
    $('ground-info').textContent = data.groundError ? 'Choose the original LA terrain ZIP. The current view is unchanged.' :
      data.material === -1 ? 'Invalid ground layer. Using the base survey.' :
      data.material === -2 ? 'Missing or damaged detail tile. Using 8 m ground.' :
      data.material === 1 ? 'Local terrain is on. Zoom in to see 2 m surface detail.' : '';
  }
  canvas.dataset.frame = ++serial;
  canvas.dataset.personal = String(personal);
  $('note').textContent = '';
  $('scale').textContent = Number((data.zoom/1000).toFixed(data.zoom < 100 ? 3 : 2))+'×';
  const near = data.zoom >= 210 && data.east >= -4750000 && data.east <= 2000000 &&
    data.north >= -4750000 && data.north <= 4250000;
  $('edition').textContent = near ? (personal && data.day > 56 && data.zoom < 9500 ?
    'Personal + survey' : 'Street survey') : 'Greater LA';
  showTime(readTime());
  busy = false;
  if (!changed && !queue.length) worldLinks(data);
  if (changed || queue.length) request();
  else if (!paused && !document.hidden) timer = setTimeout(draw,1000/24);
}
document.onvisibilitychange = () => {
  clearTimeout(timer);
  if (!document.hidden) request();
};
function jump(name,view = places[name]) {
  $('place').value = name;
  continuousZoom = zoom = view[2];
  queue = [[1,...view,0,0,0,0]];
  request();
}
function move(x,y,dx,dy,factor = 1) {
  $('place').value = 'personal';
  // Preserve sub-step wheel motion at the widest scale.
  continuousZoom = clamp(continuousZoom*factor,16,32000);
  const z = Math.round(continuousZoom);
  const prior = queue.at(-1);
  const cmd = [2,0,0,z,...[x,y,dx,dy].map(n => Math.round(n*1000))];
  // Merge same-scale drags while the last frame is still painting.
  if (prior?.[0] === 2 && z === zoom && prior[3] === z) {
    prior[6] += cmd[6];
    prior[7] += cmd[7];
  } else if (prior?.[0] === 2 && !dx && !dy && prior[4] === cmd[4] && prior[5] === cmd[5]) {
    prior[3] = z;
  } else queue.push(cmd);
  zoom = z;
  request();
}
$('place').onchange = () => {
  const name = $('place').value;
  const replay = replays[name];
  if (bundled && historic[name]) {
    setTime(historic[name][0],true);
    jump(name,historic[name][1]);
    weather.archive();
  } else if (replay) {
    if (weather.isArchive()) weather.reset();
    setTime(replay[0],false);
    jump(name,replay[1]);
  } else jump(name);
};
$('home').onclick = () => jump('hall');
$('in').onclick = () => move(640,416,0,0,1.35);
$('out').onclick = () => move(640,416,0,0,1/1.35);
function point(e) {
  const b = canvas.getBoundingClientRect();
  return [(e.clientX-b.left)*1280/b.width,(e.clientY-b.top)*832/b.height];
}
const touches = new Map();
let tap;
function pinch() {
  const [[x,y],[a,b]] = [...touches.values()];
  return [(x+a)/2,(y+b)/2,Math.max(1,Math.hypot(a-x,b-y))];
}
canvas.onpointerdown = e => {
  if (e.button || touches.size >= 2) return;
  canvas.setPointerCapture(e.pointerId);
  canvas.focus({preventScroll:true});
  touches.set(e.pointerId,point(e));
  tap = touches.size === 1 ? [e.clientX,e.clientY] : null;
};
canvas.onpointermove = e => {
  if (!touches.has(e.pointerId)) return;
  if (tap && Math.hypot(e.clientX-tap[0],e.clientY-tap[1]) < 3) return;
  tap = null;
  const [x,y,d] = touches.size === 1 ? touches.get(e.pointerId) : pinch();
  touches.set(e.pointerId,point(e));
  const [a,b,r] = touches.size === 1 ? point(e) : pinch();
  move(x,y,a-x,b-y,d ? r/d : 1);
};
canvas.onpointerup = e => {
  if (tap && touches.has(e.pointerId)) {
    const [x,y] = point(e);
    move(x,y,640-x,416-y);
  }
  touches.delete(e.pointerId);
  tap = null;
};
canvas.onlostpointercapture = canvas.onpointercancel = e => {
  touches.delete(e.pointerId);
  tap = null;
};
canvas.onwheel = e => {
  e.preventDefault();
  const delta = e.deltaY*(e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1);
  move(...point(e),0,0,Math.exp(clamp(-delta*(e.ctrlKey ? 0.012 : 0.002),-0.65,0.65)));
};
document.onkeydown = e => {
  if ($('about').open || e.metaKey || e.altKey || e.ctrlKey || e.target.matches('select,input,button,a')) return;
  const delta = {ArrowLeft:[120,0],ArrowRight:[-120,0],ArrowUp:[0,90],ArrowDown:[0,-90]};
  if (delta[e.key]) move(640,416,...delta[e.key]);
  else if (['+','='].includes(e.key)) $('in').click();
  else if (e.key === '-') $('out').click();
  else if (e.key === 'Home') jump('hall');
  else if (e.key === ' ') $('pause').click();
  else return;
  e.preventDefault();
};
new ResizeObserver(() => {
  const s = Math.min(main.clientWidth/2560,main.clientHeight/1664);
  canvas.style.width = 2560*s+'px';
  canvas.style.height = 1664*s+'px';
}).observe(main);

// Local, optional and never persisted. Reject unrelated images before decoding.
const originals = [
  [22426418,'f259bb21d87766a4d1dba612ee461c92c8037a4b46a7773aad7ccebc744ac99e'],
  [24471365,'c9d01f0d270f00f9473474c2457e54f53049d9727a69dfc549eb059cb2ae4731']
];
async function unpack(file) {
  const bitmap = await createImageBitmap(file,{resizeWidth:3840,resizeHeight:2160,resizeQuality:'high'});
  const layer = document.createElement('canvas');
  layer.width = 3840;
  layer.height = 2160;
  const ctx = layer.getContext('2d');
  ctx.drawImage(bitmap,0,0,3840,2160);
  bitmap.close();
  const pixels = ctx.getImageData(0,0,3840,2160).data;
  const packed = new Uint32Array(3840*2160);
  for (let i=0,j=0;i<packed.length;i++,j+=4) {
    packed[i] = (pixels[j]<<16)|(pixels[j+1]<<8)|pixels[j+2];
  }
  return packed;
}
$('choose').onclick = () => $('files').click();
$('files').onchange = async () => {
  const files = [...$('files').files];
  $('files').value = '';
  if (!files.length) return;
  $('choose').disabled = $('remove').disabled = true;
  $('local').textContent = 'Checking both files locally…';
  try {
    if (files.length !== 2) throw new Error();
    const ordered = [];
    for (const [size,hash] of originals) {
      const file = files.find(f => f.size === size);
      if (!file) throw new Error();
      const digest = new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer()));
      if ([...digest].map(b => b.toString(16).padStart(2,'0')).join('') !== hash) throw new Error();
      ordered.push(file);
    }
    const pair = [];
    for (const file of ordered) pair.push(await unpack(file));
    plates = pair;
    art = 1;
    $('choose').hidden = true;
    $('remove').hidden = false;
    $('local').textContent = 'Both files loaded locally. Try City Hall or Echo Park Lake in daylight.';
    request();
  } catch {
    $('local').textContent = 'Choose the two original 8K desktop JPEGs for Los Angeles, City 1 and City 2.';
  } finally {
    $('choose').disabled = $('remove').disabled = false;
  }
};
$('remove').onclick = () => {
  plates = undefined;
  art = 2;
  $('choose').hidden = false;
  $('remove').hidden = true;
  $('local').textContent = 'The personal wallpapers have been removed.';
  request();
};

async function openViewer() {
  showTime(stamp);
  if (bundled && fragment?.[5]) weather.archive();
  if (replay) jump('personal',[clamp(replay[1],-65288000,62712000),
    clamp(replay[2],-56814000,39186000),clamp(replay[3],16,32000)]);
  else jump('hall');
  if (!window.DecompressionStream || !window.Worker || !window.WebAssembly) {
    throw new Error('Open this file in a current browser with WebAssembly and gzip support.');
  }
  const url = URL.createObjectURL(new Blob([$('host').textContent],{type:'text/javascript'}));
  worker = new Worker(url);
  URL.revokeObjectURL(url);
  worker.onerror = e => fail(e.message || 'Unable to load the renderer.');
  worker.onmessage = receive;
  const files = [...document.querySelectorAll('script[data-size]')].map(t => {
    const size = Number(t.dataset.size), encoded = t.textContent.trim();
    t.remove();
    if (t.dataset.archive) {
      const {archive,codec,digest} = t.dataset;
      if (!/^[0-9a-f]{64}$/.test(archive) || encoded) throw new Error('Invalid survey URL.');
      const url = new URL('./'+archive+'.gz', location.href);
      return {size,href:url.href,codec,digest};
    }
    if (Uint8Array.fromBase64) return {size,bytes:Uint8Array.fromBase64(encoded).buffer};
    const raw = atob(encoded), bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return {size,bytes:bytes.buffer};
  });
  const transfer = files.filter(f => f.bytes).map(f => f.bytes);
  const message = {kind:'start',files};
  if (!replay && canvas.transferControlToOffscreen && typeof OffscreenCanvas !== 'undefined') {
    message.canvas = canvas.transferControlToOffscreen();
    transfer.push(message.canvas);
  } else context = canvas.getContext('2d',{alpha:false});
  worker.postMessage(message,transfer);
}
openViewer().catch(e => fail(e.message));
