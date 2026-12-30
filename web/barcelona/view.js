'use strict';
const $ = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
const main = document.querySelector('main');
const earth = $('earth');
// The standalone pair can sit anywhere, including a folder with spaces.
// Hosted builds have an external survey and keep their public Earth URL.
if (!document.querySelector('script[data-archive]')) {
  earth.href = new URL('Earth.html',location.href).href;
  earth.textContent = 'Open this view in Earth.html (same folder)';
}
// Metres above Earth at 1×, from PLANET_NEAR in src/planetlens.blood.
const earthAtOne = 3007.477477295165;
const clamp = (x,lo,hi) => Math.min(hi,Math.max(lo,x));
const first = 1577836800000, last = 4102444800000;
const locations = {
  centre:[0,0,1000], blocks:[-150000,950000,1700], basilica:[411300,1891600,3050],
  gothic:[620000,-507000,2800], mar:[1529000,-1054000,4200], bogatell:[3118000,749000,12000], port:[771000,-1600000,900],
  diagonal:[-6030000,-270000,1700],
  adossat:[348000,-3855000,1400],
  prat:[-7170000,-10640000,1400],
  mataro:[22671000,17202000,900],
  sabadell:[-5437000,17957000,880],
  terrassa:[-12956000,19660000,930],
  granollers:[9859000,24416000,1200],
  badalona:[6465000,6996000,1100],
  santcugat:[-7400000,9550000,1200],
  summit:[-4264000,3944000,1100], bus:[-117200,54000,19000], city:[-2200000,540000,295]
};
let live=true, paused=false, stamp=Date.now(), start=performance.now(), zoom=1000, pose;
let worker, ready=false, waiting=false, dirty=true, timer, display, stopped=false, commands=[];
const readTime = () => live ? Date.now() : clamp(Math.round(stamp+(paused?0:performance.now()-start)),first,last);
const civil = new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Madrid',hourCycle:'h23',
  year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'});
function parts(ms) {
  const p = Object.fromEntries(civil.formatToParts(ms).map(field=>[field.type,field.value]));
  return [p.year+'-'+p.month+'-'+p.day,p.hour+':'+p.minute];
}
function showTime(ms) {
  const [d,t] = parts(ms);
  if (document.activeElement!==$('date')) $('date').value=d;
  if (document.activeElement!==$('clock')) $('clock').value=t;
  $('now').setAttribute('aria-pressed',String(live));
  $('pause').textContent=paused ? 'Play' : 'Pause';
}
function setTime(ms,freeze=paused,now=false) {
  stamp=clamp(ms,first,last);
  start=performance.now();
  live=now;
  paused=freeze;
  showTime(stamp);
  request();
}
$('date').onchange=$('clock').onchange=()=>{
  const d=$('date').value, t=$('clock').value;
  const wall=Date.parse(d+'T'+t+'Z');
  if (!Number.isFinite(wall) || !$('date').validity.valid) return;
  // The earlier occurrence wins on an autumn overlap. On a spring gap
  // advance to the first valid hour while preserving the requested minutes.
  const early=wall-7200000;
  const [date,time]=parts(early);
  setTime(date===d && time===t ? early : wall-3600000);
};
$('earlier').onclick=e=>setTime(readTime()-(e.shiftKey?60:15)*60000);
$('later').onclick=e=>setTime(readTime()+(e.shiftKey?60:15)*60000);
$('now').onclick=()=>setTime(Date.now(),false,true);
$('pause').onclick=()=>setTime(readTime(),!paused);
$('options').onclick=()=>$('about').showModal();
$('close').onclick=()=>$('about').close();

function jump(name,view=locations[name]) {
  if (!view) return;
  $('place').value=name;
  zoom=view[2];
  commands=[[1,view[0],view[1],0,0,zoom]];
  if (name==='bus') setTime(1798653478300,false);
  request();
}
function move(x,y,dx,dy,factor=1) {
  const z=clamp(Math.round(zoom*factor),250,32000);
  if (dx===0 && dy===0 && z===zoom) return;
  $('place').value='free';
  const row=[2,...[x,y,dx,dy].map(n=>Math.round(n*1000)),z];
  const prev=commands.at(-1);
  if (prev && prev[0]===2 && ((prev[5]===z && zoom===z) ||
      (!dx && !dy && !prev[3] && !prev[4] && prev[1]===row[1] && prev[2]===row[2]))) {
    prev[3]+=row[3];
    prev[4]+=row[4];
    prev[5]=z;
  } else commands.push(row);
  zoom=z;
  request();
}
$('place').onchange=()=>jump($('place').value);
$('home').onclick=()=>jump('centre');
$('in').onclick=()=>move(640,416,0,0,1.35);
$('out').onclick=()=>move(640,416,0,0,1/1.35);

function request() {
  dirty=true;
  clearTimeout(timer);
  if (!ready || waiting || stopped || document.hidden) return;
  waiting=true;
  requestAnimationFrame(()=>{
    if (stopped) return;
    const batch=commands.splice(0,32);
    dirty=commands.length>0;
    worker.postMessage({kind:'view',ms:readTime(),commands:batch});
  });
}
function fail(message) {
  stopped=true;
  clearTimeout(timer);
  worker?.terminate();
  $('state').hidden=false;
  $('state').textContent=message+' Reload to try again.';
}
function receive({data:f}) {
  if (f.kind==='error') return fail(f.message);
  if (f.kind==='ready') {
    ready=true;
    request();
    return;
  }
  if (f.kind!=='frame') return;
  if (f.bytes) display.putImageData(new ImageData(f.bytes,2560,1664),0,0);
  waiting=false;
  $('state').hidden=true;
  $('zoom').textContent=Number((f.zoom/1000).toFixed(2))+'×';
  pose=f;
  const lat=Math.round(41387000+f.north*1000/111061);
  const lon=Math.round(2170000+f.east*1000/83641);
  const alt=clamp(Math.round(earthAtOne*1000/f.zoom),50,15600000);
  // Earth accepts the last millisecond of 2099, Barcelona also accepts midnight.
  earth.hash='view='+[Math.min(f.ms,last-1),lat,lon,alt,0].join(',');
  if (dirty) return request();
  showTime(f.ms);
  if (!paused && !document.hidden) timer=setTimeout(request,45);
}
document.onvisibilitychange=()=>{
  clearTimeout(timer);
  if (!document.hidden) request();
};
function replay() {
  const m=/^#view=(\d{13}),(-?\d{1,8}),(-?\d{1,8}),(\d{1,5})$/.exec(location.hash);
  if (!m) return false;
  const [ms,e,n,z]=m.slice(1).map(Number);
  if (ms<first || ms>last || e< -20480000 || e>32768000 || n< -15360000 || n>30720000 || z<250 || z>32000) return false;
  jump('free',[e,n,z]);
  setTime(ms,true);
  return true;
}
window.onhashchange=replay;

function file(script) {
  const {size,digest,archive}=script.dataset;
  if (archive) {
    if (!/^[a-f0-9]{64}$/.test(archive)) throw new Error('Invalid archive.');
    return {size:+size,digest,href:new URL(archive+'.gz',location.href).href};
  }
  const text=atob(script.textContent);
  const bytes=new Uint8Array(text.length);
  for (let i=0;i<bytes.length;i++) bytes[i]=text.charCodeAt(i);
  script.remove();
  return {size:+size,digest,bytes:bytes.buffer};
}
try {
  if (!replay()) jump('centre');
  showTime(readTime());
  const files=[...document.querySelectorAll('script[data-size]')].map(file);
  const url=URL.createObjectURL(new Blob([$('worker').textContent],{type:'text/javascript'}));
  worker=new Worker(url);
  URL.revokeObjectURL(url);
  worker.onmessage=receive;
  worker.onerror=e=>fail(e.message || 'Unable to open Barcelona.');
  const transfer=files.map(f=>f.bytes).filter(Boolean);
  const message={kind:'start',files};
  if (canvas.transferControlToOffscreen) {
    message.canvas=canvas.transferControlToOffscreen();
    transfer.push(message.canvas);
  } else display=canvas.getContext('2d',{alpha:false});
  worker.postMessage(message,transfer);
} catch (e) { fail(e.message); }
