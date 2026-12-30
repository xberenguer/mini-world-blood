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
const scales = [300, 240, 200, 150, 100, 75, 50, 35, 25, 20, 15, 10, 8];
// Keep the same stops while switching the survey off for comparison.
const closest = () => (layers & 4) ? 8 : 25;
const view = { kind: 'view', ms: 1768507200000, east: 512000, north: 3886000,
  scale: 300, metre: -1, route: false, serial: 0, choice: 0, roads: false, pins: [], enabled: 0 };
const landmarks = [[617169, 4014930], [491996, 4002697], [516234, 3773258],
  [529666, 3741657], [620295, 3816158], [516800, 4021600],
  [593746, 3946809], [633307, 3788310], [666078, 3814934],
  [367400, 4023552], [500220, 4026200], [691140, 3752784]];
let distance = 432981, required = 0;
let worker, busy = false, ready = false;
let queued = null, submitted = 0, layers = 0, fullRelief = false;
// Near the survey edge, the camera moves just enough to avoid empty
// borders. Keep its selected location through centre zooms and clock
// changes. Pointer panning still starts from the actual visible centre.
let focusPoint = null;
const size = 73728068, reliefSize = 6647616, wideSize = 47893416, networkSize = 1172868;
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
  $('add').disabled = true;
  busyState('Open the terrain survey', reason, true);
}
function layerControls() {
  $('add').disabled = !ready || !!queued || !!submitted;
  $('add').hidden = !fullRelief && layers === 11;
  $('ten').hidden = $('tenState').hidden = !(layers & 16);
  $('ten').disabled = !(view.enabled & 4);
  $('ten').setAttribute('aria-pressed', String((view.enabled & 20) === 20));
  $('ground').hidden = !(layers & 1);
  $('cover25').hidden = !(layers & 8);
  $('cover25').disabled = !(view.enabled & 1);
  $('cover25').setAttribute('aria-pressed', String((view.enabled & 9) === 9));
  $('fine').hidden = !(layers & 4);
  $('replay').hidden = $('weatherDates').hidden = !(layers & 2);
  $('ground').setAttribute('aria-pressed', String(!!(view.enabled & 1)));
  $('fine').setAttribute('aria-pressed', String(!!(view.enabled & 4)));
  $('replay').setAttribute('aria-pressed', String(!!(view.enabled & 2)));
}
function queueLayers(files) {
  if (!files.length || queued || submitted) return;
  const sections = files.filter(f => /\.mjz$/i.test(f.name));
  files = files.filter(f => !/\.mjz$/i.test(f.name));
  const material = files.find(f => f.size === 98304064);
  const cover25 = files.find(f => f.size === 98304080);
  const fine = files.find(f => f.size === 991296 || f.size === 176284256);
  const reports = files.find(f => f.size === 611729);
  const scans = files.find(f => f.size === 94384512);
  if (!!reports !== !!scans || files.length !== [material, fine, cover25, reports, scans].filter(Boolean).length) {
    $('layerState').textContent = 'Check the layer files. For weather, select both files together.';
    if (!$('notes').open) $('notes').showModal();
    return;
  }
  const mask = ((material ? 1 : 0) | (scans ? 2 : 0) | (fine ? 4 : 0) | (cover25 ? 8 : 0)) & ~layers;
  const selected = mask | (sections.length ? 16 : 0);
  if (!selected) {
    $('layerState').textContent = 'Already loaded. Use the buttons to compare layers.';
    return;
  }
  if (mask & 4) $('fine').textContent = fine.size === 176284256 ? '25 m terrain' : 'Black Mountains';
  queued = { material, reports, scans, fine, cover25, sections, mask:selected };
  view.enabled |= selected;
  $('layerState').textContent = 'Checking local files…';
  layerControls();
  if (ready) request();
}
function send() {
  if (busy || !ready) return;
  busy = true;
  // Keep the intermediate via point from becoming a temporary destination.
  const pins = view.pins.length < required ? view.pins.slice(0, 1) : view.pins;
  submitted = queued?.mask || 0;
  worker.postMessage({ ...view, ...focusPoint, pins, ...queued });
  queued = null;
}
function radius() {
  return Math.min(7500, view.scale * 20);
}
function showPath() {
  const picking = view.pins.length < required;
  const length = view.metre < 0 ? distance : view.metre;
  $('track').disabled = distance <= 0;
  $('track').max = Math.max(0, distance);
  $('track').value = Math.max(0, view.metre);
  $('track').setAttribute('aria-label', required ? 'Distance from first point' : 'Distance from Las Vegas');
  $('km').textContent = distance < 0 ? 'No path' : distance === 0 ? '—' :
    (length / 1000).toFixed(view.choice || view.metre >= 0 ? 1 : 0) + ' km';
  $('road').disabled = distance <= 0;
  $('roads').setAttribute('aria-pressed', String(view.roads));
  $('clear').hidden = !required;
  $('clear').disabled = !view.pins.length;
  canvas.classList.toggle('pick', picking);
  if (picking) {
    const next = !view.pins.length ? 'start' : view.pins.length + 1 === required ? 'end' : 'via point';
    $('hint').textContent = 'Pick the ' + next + ' within ' + radius() + ' m of a road vertex.';
  } else if (distance < 0) {
    $('hint').textContent = 'No connected path. Clear and try closer to the roads.';
  } else {
    $('hint').textContent = distance ? 'Map distances only. Use the slider to follow the line.' : 'Finding the path…';
  }
}
function choosePath(value) {
  view.choice = Math.min(value, 8);
  view.metre = -1;
  view.pins = [];
  required = value >= 8 ? value - 6 : 0;
  distance = value === 0 ? 432981 : 0;
  view.route = true;
  view.roads = true;
  $('choice').value = String(value);
}
function request() {
  view.serial++;
  $('scale').textContent = +(view.scale * 1.28).toFixed(1) + ' km';
  $('plus').disabled = view.scale === closest();
  $('minus').disabled = view.scale === 300;
  $('road').setAttribute('aria-pressed', String(view.route));
  $('road').textContent = view.route ? 'Hide road' : 'Show road';
  showPath();
  send();
}
function display(data) {
  if (data.kind === 'error') return unavailable(data.message);
  if (data.kind === 'ready') {
    fullRelief = data.wide;
    $('paths').hidden = $('pathNote').hidden = !data.network;
    $('detailNote').textContent = data.wide
      ? 'In daylight, ridges and gullies use 50 m measurements, averaged in pairs along each axis as you zoom out.'
      : data.relief ? 'The 50 m relief file adds detail near I-15 in close daylight views.' : '';
    view.roads = data.network;
    ready = true;
    layerControls();
    return request();
  }
  if (data.kind !== 'picture') return;
  busy = false;
  // A navigation command might already be waiting. Accept the result of
  // this one-time file read even when the picture itself is out of date.
  if (submitted) {
    layers = data.layers;
    const rejected = (submitted & ~layers) | (data.selectionError ? 16 : 0);
    submitted = 0;
    view.enabled &= layers;
    $('layerState').textContent = data.selectionError
      ? 'Choose distinct, unrenamed .mjz files in a browser with local worker file access.'
      : (rejected & 16)
      ? 'Open mojave-25m.bin with the full 50 m survey and your .mjz files.'
      : (rejected & 4) && !fullRelief
      ? 'The 25 m layer needs the full 50 m relief survey. Reopen with mojave-relief.bin.'
      : (rejected & 8) && !(layers & 1) && !(rejected & 1)
        ? 'Open mojave-material.bin with mojave-cover.bin for the 25 m colour layer.'
      : rejected ? 'A file is damaged or incompatible. Check the download and try again.'
      : (layers & 8) && !(view.enabled & 1) ? 'Turn on Ground colour to see 25 m colour.'
      : (layers & 16) ? 'Try Sierra Nevada, Panamint Range or Palen Pass area in daylight.'
      : 'Select a loaded layer to toggle it.';
    if (rejected && !$('notes').open) $('notes').showModal();
    layerControls();
  }
  if (data.serial !== view.serial) return send();
  if (layers & 16) {
    const info = (view.enabled & 20) !== 20 ? 'Turn on both terrain layers to compare.'
      : data.rejected ? data.rejected + ' damaged in view. Using 25 m there.'
      : data.active ? data.active + ' in view.'
      : 'Zoom in by daylight over a selected area.';
    $('tenState').textContent = data.registered + ' selected · ' + info;
  }
  if (data.bytes) scene.putImageData(new ImageData(data.bytes, 2560, 1664), 0, 0);
  fitScreen();
  $('cover').hidden = true;
  distance = data.distance;
  showPath();
  view.east = data.east;
  view.north = data.north;
  focusPoint = { east:data.targetE, north:data.targetN };
  const altitude = data.height.toLocaleString('en-US') + ' m';
  const extra = data.snow > 0 ? ' · recurring snow signal' : '';
  const detail = data.months === 12 ? '' : data.months ? ' · ' + data.months + '/12 months' : ' · no vegetation estimate';
  $('land').textContent = names[data.land] + ' · ' + altitude + extra + (data.land === 7 ? '' : detail);
  $('point').textContent = '11N  ' + data.targetE + ' E  ' + data.targetN + ' N';
  $('weatherState').hidden = !(view.enabled & 2);
  const observations = [];
  if (data.reports) observations.push(data.reports + (data.reports === 1 ? ' station' : ' stations'));
  if (data.observations & 3) observations.push('radar');
  if (data.observations & 28) observations.push('satellite');
  $('weatherState').textContent = observations.length ? observations.join(' · ') : 'No observations at this time';
}
const unpack = s => {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s);
  const raw = atob(s), a = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) a[i] = raw.charCodeAt(i);
  return a;
};
function start(pack, compressed, relief = null, network = null, files = []) {
  if (worker) worker.terminate();
  ready = busy = false;
  layers = view.enabled = submitted = 0;
  queued = null;
  $('layerState').textContent = '';
  layerControls();
  queueLayers(files);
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
    if (network) transfer.push(network.buffer);
    worker.postMessage({ kind: 'load', module, pack, compressed, relief, network }, transfer);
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
  const relief = files.find(f => f.size === reliefSize || f.size === wideSize);
  const network = files.find(f => f.size === networkSize);
  if (!file) {
    return unavailable('Select mojave.bin with optional mojave-relief.bin and mojave-network.bin.');
  }
  try {
    start(new Uint8Array(await file.arrayBuffer()), false,
          relief ? new Uint8Array(await relief.arrayBuffer()) : null,
          network ? new Uint8Array(await network.arrayBuffer()) : null,
          files.filter(f => f !== file && f !== relief && f !== network));
  }
  catch (e) { unavailable(e.message); }
};
function manual(east, north, scale = view.scale) {
  focusPoint = null;
  view.east = clamp(Math.round(east), 320000 + 640 * scale, 704000 - 640 * scale);
  view.north = clamp(Math.round(north), 3712000 + 416 * scale, 4032000 - 416 * scale);
  view.scale = scale;
  view.metre = -1;
  $('where').value = '-2';
  request();
}
function home() {
  focusPoint = null;
  view.metre = -1;
  view.east = 512000;
  view.north = 3886000;
  view.scale = 300;
  $('where').value = '-1';
  request();
}
function routePlace(metre) {
  focusPoint = null;
  view.metre = metre;
  view.scale = Math.min(view.scale, 50);
  request();
}
function zoom(direction, fx = 0, fy = 0) {
  const next = scales[clamp(scales.indexOf(view.scale) + direction, 0, scales.indexOf(closest()))];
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
  if (metre >= 0) {
    if (view.choice) choosePath(0);
    routePlace(metre);
  }
  if (metre <= -10) {
    // The three close terrain cameras also work with the base survey.
    manual(...landmarks[-10 - metre], metre <= -19 ? closest() : 25);
    $('where').value = String(metre);
  }
};
$('choice').onchange = () => {
  choosePath(Number($('choice').value));
  if (required) request();
  else home();
};
$('clear').onclick = () => {
  choosePath(Number($('choice').value));
  request();
};
$('roads').onclick = () => {
  view.roads = !view.roads;
  request();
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
$('add').onclick = () => $('layerFiles').click();
$('layerFiles').onchange = () => {
  queueLayers(Array.from($('layerFiles').files));
  $('layerFiles').value = '';
};
for (const [button, bit] of [['ground', 1], ['replay', 2], ['fine', 4], ['cover25', 8], ['ten', 16]]) {
  $(button).onclick = () => {
    view.enabled ^= bit;
    layerControls();
    request();
  };
}
for (const [button, ms] of [['storm', 1707170160000], ['clearer', 1707774960000]]) {
  $(button).onclick = () => {
    view.enabled |= 2;
    layerControls();
    $('notes').close();
    setTime(ms);
  };
}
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
    if (view.pins.length < required) {
      view.pins.push([Math.round(view.east + dx), Math.round(view.north - dy), radius()]);
      request();
    } else {
      manual(view.east + dx, view.north - dy, view.scale === 300 ? 150 : view.scale);
    }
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
    const lines = $('network');
    const network = lines.textContent.length ? unpack(lines.textContent) : null;
    embedded.remove();
    detail.remove();
    lines.remove();
    start(bytes, true, relief, network);
  } catch (e) { unavailable(e.message); }
} else {
  unavailable('Select mojave.bin and any relief and road files. They stay on this device.');
}
