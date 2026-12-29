'use strict';
const $ = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
// Preserve the entire native Blood frame. The second surface only fits
// it to the monitor, using area filtering when many font rows fall on
// one physical pixel. Never draw terrain or labels in the presenter.
const nativeFrame = document.createElement('canvas');
nativeFrame.width = 2560;
nativeFrame.height = 1664;
const scene = nativeFrame.getContext('2d', { alpha: false });
const levels = [];
const screenView = canvas.getContext('2d', { alpha: false });
function fitScreen() {
  const box = canvas.getBoundingClientRect();
  const width = Math.max(1, Math.min(2560, Math.round(box.width * devicePixelRatio)));
  const height = Math.max(1, Math.min(1664, Math.round(box.height * devicePixelRatio)));
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }
  // Some GPUs only sample four neighbours even with "high" quality,
  // producing false bands where the five-by-seven pattern repeats.
  // Exact half steps retain coverage before fitting the final fraction.
  let source = nativeFrame;
  for (let level = 0; level < 4 && source.width >= 2 * width; level++) {
    if (!levels[level]) {
      const half = document.createElement('canvas');
      half.width = source.width / 2;
      half.height = source.height / 2;
      levels.push(half);
    }
    const half = levels[level];
    half.getContext('2d', { alpha: false }).drawImage(source, 0, 0, half.width, half.height);
    source = half;
  }
  screenView.imageSmoothingQuality = 'high';
  screenView.drawImage(source, 0, 0, width, height);
}
new ResizeObserver(fitScreen).observe($('scene'));
const pacific = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/Los_Angeles', year: 'numeric', month: '2-digit',
  day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  timeZoneName: 'short'
});
const names = ['Tree cover', 'Shrubland', 'Grassland', 'Cropland', 'Built area', 'Bare ground',
  'Snow or ice', 'Water', 'Wetland', 'Mangroves', 'Moss and lichen'];
const scales = [300, 240, 200, 150, 100, 75, 50, 35, 25];
const view = { kind: 'view', ms: 1768507200000, east: 512000, north: 3886000,
  scale: 300, metre: -1, route: false, serial: 0 };
let worker, busy = false, ready = false;
const size = 73728068, reliefSize = 6647616;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
function local(ms) {
  const p = Object.fromEntries(pacific.formatToParts(new Date(ms)).map(x => [x.type, x.value]));
  return [p.year + '-' + p.month + '-' + p.day, p.hour + ':' + p.minute, p.timeZoneName];
}
const navigationHint = $('tip').textContent;
function syncClock() {
  $('tip').textContent = navigationHint;
  const [date, time, zone] = local(view.ms);
  $('date').value = date;
  $('time').value = time;
  $('clock').querySelector('label').textContent = zone;
}
function setTime(ms) {
  view.ms = clamp(ms, 1577865600000, 4102387140000);
  syncClock();
  request();
}
function readTime() {
  const d = $('date').value, t = $('time').value;
  if (!$('date').validity.valid || !$('time').validity.valid || !d || !t) return syncClock();
  const wall = Date.parse(d + 'T' + t + ':00Z');
  // Select the earlier occurrence in a repeated hour. Reject a spring gap.
  for (const offset of [7, 8]) {
    const ms = wall + offset * 3600000, [date, time] = local(ms);
    if (d === date && t === time) return setTime(ms);
  }
  syncClock();
  $('tip').textContent = 'That local time is skipped when daylight saving time begins.';
}
function busyState(status, message, failed = false) {
  $('cover').hidden = false;
  $('status').textContent = status;
  $('message').textContent = message;
  $('choose').hidden = !failed;
  $('progress').hidden = failed;
}
function unavailable(reason) {
  if (worker) worker.terminate();
  busy = ready = false;
  busyState('Open the terrain survey', reason, true);
}
function send() {
  if (busy || !ready) return;
  busy = true;
  worker.postMessage(view);
}
function request() {
  view.serial++;
  $('scale').textContent = +(view.scale * 1.28).toFixed(1) + ' km';
  $('plus').disabled = view.scale === 25;
  $('minus').disabled = view.scale === 300;
  $('road').setAttribute('aria-pressed', String(view.route));
  $('road').textContent = view.route ? 'Hide road' : 'Show road';
  $('track').value = Math.max(0, view.metre);
  $('km').textContent = view.metre === -1 ? '433 km' : (view.metre / 1000).toFixed(1) + ' km';
  send();
}
function display(data) {
  if (data.kind === 'error') return unavailable(data.message);
  if (data.kind === 'ready') {
    ready = true;
    return send();
  }
  if (data.kind !== 'picture') return;
  busy = false;
  if (data.serial !== view.serial) return send();
  if (data.bytes) scene.putImageData(new ImageData(data.bytes, 2560, 1664), 0, 0);
  fitScreen();
  $('cover').hidden = true;
  view.east = data.east;
  view.north = data.north;
  const altitude = data.height.toLocaleString('en-US') + ' m';
  const extra = data.snow > 0 ? ' · recurring snow signal' : '';
  const detail = data.months === 12 ? '' : data.months ? ' · ' + data.months + '/12 months' : ' · no vegetation estimate';
  $('land').textContent = names[data.land] + ' · ' + altitude + extra + (data.land === 7 ? '' : detail);
  $('point').textContent = '11N  ' + data.targetE + ' E  ' + data.targetN + ' N';
}
const unpack = s => {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s);
  const raw = atob(s), a = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) a[i] = raw.charCodeAt(i);
  return a;
};
function start(pack, compressed, relief = null) {
  if (worker) worker.terminate();
  ready = busy = false;
  busyState('Opening the survey', 'Checking the local measurements and preparing sunlight.');
  try {
    const script = URL.createObjectURL(new Blob([$('engineHost').textContent], { type: 'text/javascript' }));
    worker = new Worker(script);
    URL.revokeObjectURL(script);
    worker.onmessage = ({ data }) => display(data);
    worker.onerror = e => unavailable(e.message || 'Cannot open the local survey worker.');
    const module = unpack($('engine').textContent);
    const transfer = [module.buffer, pack.buffer];
    if (relief) transfer.push(relief.buffer);
    worker.postMessage({ kind: 'load', module, pack, compressed, relief }, transfer);
  } catch (e) {
    unavailable(e.message);
  }
}
$('choose').onclick = () => $('file').click();
$('file').onchange = async () => {
  const files = Array.from($('file').files);
  if (!files.length) return;
  $('file').value = '';
  const file = files.find(f => f.size === size);
  const relief = files.find(f => f.size === reliefSize);
  if (!file || files.length !== (relief ? 2 : 1)) {
    return unavailable('Select mojave.bin, optionally together with mojave-relief.bin.');
  }
  try {
    start(new Uint8Array(await file.arrayBuffer()), false,
          relief ? new Uint8Array(await relief.arrayBuffer()) : null);
  }
  catch (e) { unavailable(e.message); }
};
function manual(east, north, scale = view.scale) {
  view.east = clamp(Math.round(east), 320000 + 640 * scale, 704000 - 640 * scale);
  view.north = clamp(Math.round(north), 3712000 + 416 * scale, 4032000 - 416 * scale);
  view.scale = scale;
  view.metre = -1;
  $('where').value = '-2';
  request();
}
function home() {
  view.metre = -1;
  view.east = 512000;
  view.north = 3886000;
  view.scale = 300;
  $('where').value = '-1';
  request();
}
function routePlace(metre) {
  view.metre = metre;
  view.scale = Math.min(view.scale, 50);
  request();
}
function zoom(direction, fx = 0, fy = 0) {
  const next = scales[clamp(scales.indexOf(view.scale) + direction, 0, scales.length - 1)];
  if (next === view.scale) return;
  if (fx || fy) {
    const delta = view.scale - next;
    manual(view.east + fx * delta, view.north + fy * delta, next);
  } else {
    view.scale = next;
    if (view.metre === -1) $('where').value = '-2';
    request();
  }
}
$('where').onchange = () => {
  const metre = Number($('where').value);
  if (metre === -1) home();
  if (metre >= 0) routePlace(metre);
};
$('track').oninput = () => {
  $('where').value = '-3';
  routePlace(Number($('track').value));
};
$('road').onclick = () => {
  view.route = !view.route;
  request();
};
$('plus').onclick = () => zoom(1);
$('minus').onclick = () => zoom(-1);
$('home').onclick = home;
$('date').onchange = readTime;
$('time').onchange = readTime;
$('more').onclick = () => setTime(view.ms + 3600000);
$('less').onclick = () => setTime(view.ms - 3600000);
$('now').onclick = () => setTime(Math.floor(Date.now() / 60000) * 60000);
$('info').onclick = () => $('notes').showModal();
$('dismiss').onclick = () => $('notes').close();
let drag, lastWheel = -Infinity;
canvas.onpointerdown = e => {
  if (!ready || drag || e.button !== 0 || !e.isPrimary) return;
  canvas.setPointerCapture(e.pointerId);
  drag = { id: e.pointerId, x: e.clientX, y: e.clientY, east: view.east,
    north: view.north, scale: view.scale, moved: false };
};
function move(e) {
  if (!drag || e.pointerId !== drag.id) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (!drag.moved && Math.hypot(dx, dy) < 4) return;
  drag.moved = true;
  const factor = drag.scale * 1280 / canvas.getBoundingClientRect().width;
  manual(drag.east - dx * factor, drag.north + dy * factor, drag.scale);
}
canvas.onpointermove = move;
canvas.onlostpointercapture = canvas.onpointercancel = e => {
  if (drag && drag.id === e.pointerId) drag = null;
};
canvas.onpointerup = e => {
  if (!drag || e.pointerId !== drag.id) return;
  move(e);
  if (!drag.moved) {
    const box = canvas.getBoundingClientRect();
    const dx = ((e.clientX - box.left) / box.width - 0.5) * view.scale * 1280;
    const dy = ((e.clientY - box.top) / box.height - 0.5) * view.scale * 832;
    manual(view.east + dx, view.north - dy, view.scale === 300 ? 150 : view.scale);
  }
  drag = null;
};
canvas.addEventListener('wheel', e => {
  if (!ready || e.ctrlKey || e.metaKey || !e.deltaY) return;
  e.preventDefault();
  if (e.timeStamp - lastWheel < 110) return;
  lastWheel = e.timeStamp;
  const box = canvas.getBoundingClientRect();
  zoom(e.deltaY < 0 ? 1 : -1, ((e.clientX - box.left) / box.width - 0.5) * 1280,
       (0.5 - (e.clientY - box.top) / box.height) * 832);
}, { passive: false });
addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || $('notes').open ||
      ['INPUT', 'SELECT'].includes(e.target.tagName)) return;
  const step = view.scale * (e.shiftKey ? 270 : 82);
  switch (e.key) {
    case 'ArrowLeft': manual(view.east-step, view.north); break;
    case 'ArrowRight': manual(view.east+step, view.north); break;
    case 'ArrowUp': manual(view.east, view.north+step); break;
    case 'ArrowDown': manual(view.east, view.north-step); break;
    case '+': case '=': zoom(1); break;
    case '-': zoom(-1); break;
    case '[': setTime(view.ms-3600000); break;
    case ']': setTime(view.ms+3600000); break;
    case 'Home': home(); break;
    default: return;
  }
  e.preventDefault();
});
syncClock();
request();
const embedded = $('pack');
if (embedded.textContent.length) {
  try {
    const bytes = unpack(embedded.textContent);
    const detail = $('relief');
    const relief = detail.textContent.length ? unpack(detail.textContent) : null;
    embedded.remove();
    detail.remove();
    start(bytes, true, relief);
  } catch (e) { unavailable(e.message); }
} else {
  unavailable('Select mojave.bin, optionally with mojave-relief.bin. Both files stay on this device.');
}
