// Browser chrome and device events only. The worker sends completed Blood frames.
const byId = id => document.getElementById(id);
const city = byId('city'), status = byId('status'), clock = byId('clock');
const place = byId('place'), help = byId('help');
const zoom = byId('zoom');
let lastZoom;
const loading = byId('loading'), error = byId('error');
const dialog = byId('region'), stopRegion = byId('region-stop'), edgeButton = byId('region-edge');
const regionVersion = document.documentElement.dataset.region;
const region = ['20261228b','20261228c'].includes(regionVersion) && typeof dialog?.showModal === 'function';
const destinations = [
  [13, 'City tour', 3], [10, 'Central Strip', 1], [11, 'South Strip', 1],
  [14, 'The STRAT', 2], [22, 'Fontainebleau', 2], [15, 'Fremont Street', 2],
  [34, 'Circa - West Fremont', 2], [38, 'Four Queens - Fremont Street', 2],
  [40, 'Golden Nugget - Carson Tower', 2], [39, 'El Cortez - Fremont East', 2],
  [36, 'Gold Coast - Flamingo', 2],
  [37, 'The Orleans - Tropicana', 3],
  [12, 'Harry Reid Airport', 1], [25, 'Allegiant Stadium', 3], [24, 'UNLV', 2],
  [16, 'Town Square', 3], [17, 'Sunset Park', 3], [18, 'Silverton', 3],
  [19, 'South Point', 3], [33, 'Silverado Ranch Park', 3], [23, 'Cactus Garden', 3],
  [31, 'St John the Baptist', 3], [32, 'Spanish Trail', 4],
  [26, 'North Las Vegas Airport', 4], [27, 'Springs Preserve', 4], [28, 'Lake Sahara', 4],
  [29, 'Las Vegas Ballpark', 5], [35, 'Red Rock Resort Spa - Summerlin', 5], [30, 'Desert Shores', 5]
];
for (const [code, name] of destinations) place.add(new Option(name, code));

function addRegionStops() {
  const group = document.createElement('optgroup');
  group.label = 'Mountains & Lake Mead';
  for (const [code, name] of [
    [52, 'Cliff Shadows · 215'], [53, 'Alexander & Hualapai'],
    [54, 'Gilcrease Orchard'], [55, 'Las Vegas Motor Speedway'],
    [59, 'Highlands Gardens Park'], [60, 'Warm Springs & Racetrack'],
    [61, 'McCullough Vista Park'], [62, 'Bicentennial & Anthem Highlands'],
    [41, 'Red Rock · Calico Hills'], [42, 'Sandstone Quarry'], [43, 'High Point Overlook'],
    [44, 'Ice Box Canyon'], [45, 'Charleston Peak'], [46, 'Potosi Mountain'], [51, 'Jean'],
    [56, 'Railroad Pass'], [57, 'Hemenway Valley Park'], [58, 'Boulder Basin'],
    [47, 'Las Vegas Bay Overlook'], [48, 'Callville Bay'], [49, 'Boulder Beach'], [50, 'Hemenway Harbor'],
    [63, 'Sloan Bend · I-15'], [64, 'I-15 & Las Vegas Boulevard'],
    [65, 'Apex/Garnet · I-15 & US 93']
  ]) {
    destinations.push([code, name, 6]);
    group.append(new Option(name, code));
  }
  place.append(group);
}
const dateOptions = {
  timeZone: 'America/Los_Angeles', month: 'short', day: 'numeric',
  timeZoneName: 'short'
};
const format = new Intl.DateTimeFormat('en-US', dateOptions);
const previewDate = new Intl.DateTimeFormat('en-US', { ...dateOptions, year: 'numeric' });
const localTime = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'America/Los_Angeles', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
});
const reportTime = new Intl.DateTimeFormat('en-US', {
  timeZone: 'America/Los_Angeles', month: 'short', day: 'numeric', timeZoneName: 'short',
  hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
});
const controls = document.querySelectorAll('.controls :is(button, select, input)');
const enable = on => controls.forEach(el => { el.disabled = !on; });
enable(false);
let requested = 1, layer = 0, waiting = 0, frames = 0, pointer, deferred, fallback, lastMinute, errorTimer;
let maxLayer = 4;
// Preserve legacy cameras and replay times without changing the artwork.
const startupURL = new URL(location.href);
if (startupURL.searchParams.has('map')) {
  startupURL.searchParams.delete('map');
  history.replaceState(history.state, '', startupURL);
}
const lotEdition = region && regionVersion === '20261228c' ? document.documentElement.dataset.lots : undefined;
const observations = document.documentElement.dataset.observations;
const wash = region && observations ? document.documentElement.dataset.wash : undefined;
const detailTag = region && regionVersion === '20261228c' ? document.documentElement.dataset.details : undefined;
const detailEdition = /^mountain-details-[0-9a-f]{64}$/.test(detailTag) ? detailTag : undefined;
const streetTag = region && regionVersion === '20261228c' ? document.documentElement.dataset.streets : undefined;
const streetEdition = /^mountain-streets-[0-9a-f]{64}$/.test(streetTag) ? streetTag : undefined;
const infillTag = streetEdition && lotEdition ? document.documentElement.dataset.infill : undefined;
const infillEdition = /^mountain-infill-[0-9a-f]{64}$/.test(infillTag) ? infillTag : undefined;
const colorTag = infillEdition ? document.documentElement.dataset.roofs : undefined;
const colorEdition = /^mountain-roofs-[0-9a-f]{64}$/.test(colorTag) ? colorTag : undefined;
const cityTag = document.documentElement.dataset.cityHomes;
const cityEdition = /^city-homes-[0-9a-f]{64}$/.test(cityTag) ? cityTag : undefined;
const groundTag = document.documentElement.dataset.cityGround;
const groundEdition = /^city-ground-[0-9a-f]{64}$/.test(groundTag) ? groundTag : undefined;
const pavementTag = document.documentElement.dataset.cityPavement;
const pavementEdition = /^city-pavement-[0-9a-f]{64}$/.test(pavementTag) ? pavementTag : undefined;
const build = document.documentElement.dataset.build;
const revision = /^[0-9a-f]{24}$/.test(build) ? build : undefined;
// The earlier residential release used a flat, content-named VST1
// instead of the public base file. Only that marked page can request it.
const priorStreets = region && !streetEdition && !revision &&
  !!document.querySelector?.('script[src="./view.js?v=20261228f"]');
// Don't reuse the old zoom-only worker with the weather-aware frame layout.
const workerPath = priorStreets ? './worker.js?v=20261228f&bridge=68' : groundEdition || pavementEdition ? './worker.js?v=20261229v' : cityEdition || colorEdition ? './worker.js?v=20261229i' : infillEdition ? './worker.js?v=20261229h' : streetEdition ? './worker.js?v=20261229a' : detailEdition ? './worker.js?v=20261228e' : lotEdition ? './worker.js?v=20261228d' :
  regionVersion === '20261228c' ? './worker.js?v=20261228c' : './worker.js';
// A code-only update can leave every map hash unchanged.
const workerScript = revision ? workerPath + (workerPath.includes('?') ? '&' : '?') + 'build=' + revision : workerPath;
const workerURL = new URL(workerScript, import.meta.url);
workerURL.searchParams.set('strip', 'city1');
const worker = new Worker(workerURL);
const tell = data => worker.postMessage(data);
const households = byId('households');
const weather = byId('weather'), weatherTip = byId('weather-tip');
const weatherOff = weatherTip.textContent;
const archiveNote = byId('history-note');
const weatherViews = byId('weather-views');
if (weatherViews && observations) weatherViews.disabled = weatherViews.hidden = false;
let worldPoint, loadingArchive = false;
const stormViews = {
  rain:'#view=1707170160000,384,302,wx',
  clear:'#view=1707774960000,384,302,wx',
  wind:'#view=1641009613500,384,302,wx',
  dust:'#view=1677044760000,3365,1715,wx',
  'dust-later':'#view=1677056400000,3365,1715,wx',
  connector:'#view=1707149566900,4474,1456,wx',
  'aviators-rain':'#view=1693620300000,-9728,3780,wx',
  'aviators-sides':'#view=1693697275740,-9728,3780,wx',
  'aviators-gap':'#view=1693702800000,-9728,3780,wx',
  'garden-quiet':'#view=1693615800000,-1304,-2454,wx',
  garden:'#view=1694220600000,-1304,-2454,wx'
};
if (region && observations) {
  for (const [id,hash] of [
    ['stadium-pass','#view=1707694196600,1280,1344,wx'],
    ['stadium-field','#view=1707496350000,1280,1344,wx'],
    ['puebla','#view=1693696258500,-1604,-8354,wx'],
    ['kyle','#view=1694111672000,-31829,9715,wx'],
    ['kyle-leave','#view=1694301749000,-31829,9715,wx']
  ]) {
    const option = byId(id);
    if (!option) continue;
    option.hidden = option.disabled = false;
    stormViews[id] = hash;
  }
}
if (wash) {
  for (const [id,when] of [['wash-low',1706996700000],['wash-peak',1707159329000]]) {
    const option = byId(id);
    if (!option) continue;
    option.hidden = option.disabled = false;
    stormViews[id] = '#view='+when+',4069,-4620,wx';
  }
}
function describeHistory(data) {
  if (!archiveNote || loadingArchive) return;
  const flags = data.history || 0;
  const site = String(data.station ?? '');
  if (city.dataset.weather===String(flags) && city.dataset.station===site) return;
  city.dataset.weather = String(flags);
  city.dataset.station = site;
  if (flags < 1) {
    clock.title = 'Las Vegas local time';
    archiveNote.hidden = !flags;
    if (flags) archiveNote.textContent = flags === -1 ? 'Replay data unavailable. Showing simulated weather.' :
      'No observations for this time and place. Showing simulated weather.';
    return;
  }
  const station = ['HND','LAS','VGT','LSV','BVU'][data.station-27];
  const sources = [];
  if (flags & 1) sources.push(station ? 'near K'+station : 'station reports');
  if (flags & 2) sources.push('NOAA radar');
  if (flags & 4) sources.push('GOES-West clouds');
  if (flags & 8) sources.push('USGS flow');
  const note = 'Weather replay · '+sources.join(' · ');
  if (archiveNote.textContent!==note) archiveNote.textContent=note;
  archiveNote.hidden=false;
  clock.title=note;
}
let lastReport = 0;
weather.checked = false;
weather.onchange = () => {
  lastReport = 0;
  weatherTip.textContent = weather.checked ? 'Waiting for the city clock…' : weatherOff;
  tell({ type: 'weather', enabled: weather.checked });
};

// The optional module lives on this site. Only an explicit check imports
// it. A replay link carries neither consent nor an online observation.
const gridOption = byId('grid-option'), noaa = byId('noaa'), gridTip = byId('grid-tip');
const gridKey = document.documentElement.dataset.noaa;
const offersGrid = gridOption && noaa && gridTip && /^[0-9a-f]{64}$/.test(gridKey) &&
  /^[0-9a-f]{64}:[0-9a-f]{64}$/.test(observations);
let grid, activation = 0, gridRevision = 0;
function gridStatus(text) {
  if (gridTip.textContent !== text) gridTip.textContent = text;
  gridTip.hidden = !text;
}
function gridDelivery() {
  const data = grid?.take();
  if (data !== undefined) tell({type:'grid',grid:data,revision:++gridRevision});
}
function stopGrid() {
  if (!offersGrid) return;
  ++activation;
  lastReport = 0;
  noaa.checked = false;
  grid?.stop();
  gridDelivery();
  gridStatus('');
}
function seekGrid() {
  if (!noaa?.checked || !grid) return;
  grid.seek();
  gridDelivery();
  gridStatus('Waiting for the selected time…');
}
function frameGrid(data, preview) {
  if (!offersGrid || data.grid === undefined) return;
  gridOption.hidden = false;
  noaa.disabled = loadingArchive || !!data.history;
  if (!noaa.checked) return;
  if (noaa.disabled) { stopGrid(); return; }
  if (!grid || document.hidden || activeSeek || data.grid < 0 || data.view > 1) return;
  // A frame queued before a seek or a refresh cannot pair its values
  // with a newer acquisition time.
  if (data.gridRevision !== gridRevision) return;
  grid.follow(data.now, !preview);
  if (data.gridRevision !== gridRevision) return;
  const {message,observation} = grid.state();
  const parts = [];
  if (message) parts.push(message);
  if (observation) {
    if ((data.grid & 2) && observation.radar) {
      const rate = ((data.grid >>> 3) & 65535) / 100;
      parts.push('MRMS ' + rate.toFixed(2) + ' mm/h · ' + reportTime.format(observation.radar*1000));
    }
    if ((data.grid & 4) && observation.cloud) {
      const cover = (data.grid >>> 19) & 127;
      parts.push('GOES-West ' + cover + '% cloud · ' + reportTime.format(observation.cloud*1000));
    }
    if (data.grid === 1) parts.push('No local reading');
    if (data.grid === 0) parts.push('No valid NOAA data');
  }
  gridStatus(parts.join(' · ') || 'Checking NOAA…');
}
if (noaa) {
  noaa.checked = false;
  noaa.onchange = async () => {
    if (!noaa.checked) { stopGrid(); return; }
    if (!offersGrid || noaa.disabled || !layer) { noaa.checked=false; return; }
    const id = ++activation;
    lastReport = 0;
    gridStatus('Loading NOAA…');
    try {
      if (!grid) {
        const url = new URL('./weather-' + gridKey + '.js', import.meta.url);
        const {weatherGrid} = await import(url);
        if (id !== activation || !noaa.checked) return;
        grid = weatherGrid({change:gridDelivery,createGridWorker:()=>new Worker(url,{type:'module'})});
      }
      seekGrid();
    } catch {
      if (id !== activation) return;
      stopGrid();
      gridStatus('The NOAA reader is unavailable.');
    }
  };
}

function notice(message, fatal = false) {
  clearTimeout(errorTimer);
  error.textContent = message;
  error.hidden = false;
  loading.hidden = true;
  if (fatal) {
    byId('retry').hidden = false;
    if (dialog?.open) dialog.close();
    stopGrid();
    if (noaa) noaa.disabled = true;
    worker.terminate();
    if (households) households.disabled = true;
    weather.disabled = true;
    enable(false);
    status.textContent = 'Stopped';
    status.dataset.state = 'loading';
  } else {
    errorTimer = setTimeout(() => { error.hidden = true; }, 5500);
  }
}

function send(code, a, b = 0, time = performance.now()) {
  if (code === 4 || code === 6) seekGrid();
  if ((code === 4 || code === 6) && (waiting || deferred)) cancelPending();
  // A left step can be clipped at the exact end of a linked west view.
  if ((code === 5 && a === 100) || (code === 1 && a < 1280)) entry = undefined;
  tell({ type: 'input', event: [code, a, b, Math.round(time)] });
}

// Only transport decimal integers that fit the bridge. Blood checks the
// Las Vegas calendar, the survey limits and the required map coverage.
function linkedView() {
  const pattern = region ? /^#view=(\d{13}),([+-]?\d{1,5}),([+-]?\d{1,5})$/
    : /^#view=(\d{13}),(-1\d{4}|-?\d{1,4}),(-?\d{1,4})$/;
  const archive = location.hash.endsWith(',wx');
  const match = pattern.exec(archive ? location.hash.slice(0,-3) : location.hash);
  if (!match) return;
  const view = match.slice(1).map(Number);
  if (archive) view.push(1);
  return view;
}

let entry = linkedView(), edgeLoad = false;
// Choose the local hour before assigning src. Load only one Home capture.
const stripPreview = byId('strip-preview');
const vegasHour = Number(new Intl.DateTimeFormat('en-US', {
  timeZone: 'America/Los_Angeles', hour: 'numeric', hourCycle: 'h23'
}).format(entry?.[0] ?? Date.now()));
stripPreview.onload = () => {
  if (!layer) stripPreview.hidden = false;
};
stripPreview.src = vegasHour >= 7 && vegasHour < 17
  ? './gallery/sun-blocks-view.webp' : './gallery/vegas.webp';
byId('retry').onclick = () => location.reload();
let activeLink = !!entry;
// The README can open the same one-time prompt as the toolbar. A link
// still cannot download the region. A replay has its own map request.
let offerOnArrival = region && !entry && new URL(location.href).searchParams.get('region') === 'full';
const regionReady = byId('region-ready');

function regionPending() {
  return region && (waiting === 6 || deferred?.required === 6);
}

function offerRegion(reason) {
  help.open = false;
  // A temporary file notice must not obscure the progress Cancel button.
  clearTimeout(errorTimer);
  error.hidden = true;
  loading.hidden = true;
  stopRegion.hidden = true;
  const issue = byId('region-error');
  issue.hidden = !reason;
  issue.textContent = !reason ? '' : reason === 'memory'
    ? 'Your browser couldn’t reserve enough memory. Close other tabs and try again, or keep exploring the city.'
    : 'The map couldn’t be downloaded or verified. You can retry or keep exploring the city.';
  byId('region-load').textContent = reason ? 'Retry' : 'Load map';
  dialog.showModal();
}

if (region) {
  const cancel = () => {
    cancelPending();
    city.focus({ preventScroll: true });
  };
  dialog.oncancel = e => { e.preventDefault(); cancel(); };
  byId('region-cancel').onclick = stopRegion.onclick = cancel;
  if (edgeButton) edgeButton.onclick = () => {
    if (layer < 6 && !waiting && !deferred) navigate(null, 6);
  };
  byId('region-load').onclick = () => {
    if (!dialog.open || !regionPending()) return;
    dialog.close();
    loading.hidden = false;
    stopRegion.hidden = false;
    stopRegion.focus({ preventScroll: true });
    byId('message').textContent = 'Preparing the city…';
    byId('progress').removeAttribute('value');
    // The worker discards a pending replay on a failed download. A
    // retry must still open the exact instant in the original link.
    if (waiting) tell({ type: 'view', view: entry });
    requested = 6;
    tell({ type: 'layers', count: 6, region: true });
  };
}

function cancelPending() {
  // A frame posted before Home can arrive after the cancellation. Only
  // opening a link may let a waiting frame request more maps again.
  activeLink = false;
  if (waiting || deferred) {
    tell({ type: 'view' });
    requested = layer;
  }
  if (dialog?.open) dialog.close();
  if (stopRegion) stopRegion.hidden = true;
  waiting = 0;
  deferred = null;
  edgeLoad = false;
  if (layer) loading.hidden = true;
}

// Ask only once while travelling along an edge. Failed transfers stay
// paused until a destination is explicitly selected again.
function explore(count, retry = false) {
  if (count > 5 || count <= layer || (!retry && count <= requested)) return;
  requested = count;
  tell({ type: 'layers', count });
}

function loadDestination(required) {
  // A cached worker can still navigate its original maps. It silently
  // clamps requests to its last sheet, so don't wait on a newer one.
  if (required > maxLayer || (required === 6 && !region)) {
    cancelPending();
    notice((required === 6 ? 'The full valley' : 'Summerlin') + ' needs an updated viewer. Reload to try again.');
    return;
  }
  if (required === 6) return offerRegion();
  loading.hidden = false;
  byId('message').textContent = 'Loading more of Las Vegas…';
  byId('progress').removeAttribute('value');
  explore(required, true);
}

function navigate(code, required = 1) {
  cancelPending();
  if (layer >= required) send(5, code);
  else {
    deferred = { code, required };
    loadDestination(required);
  }
}

function present(data) {
  // Protect the main-thread canvas even if a cached worker predates the gate.
  if (data.art !== 1 || data.imageSource !== 'city1') {
    notice('The illustrated Strip could not be verified.', true);
    return;
  }
  if (data.pixels) {
    fallback ??= city.getContext('2d', { alpha: false });
    fallback.putImageData(new ImageData(data.pixels, city.width, city.height), 0, 0);
  }
  if (!layer) {
    maxLayer = data.maxLayer ?? 4;
    if (region && maxLayer >= 6) addRegionStops();
    enable(true);
    if (households) {
      households.disabled = true;
      byId('household-status').textContent = region && maxLayer >= 6 ?
        'Load Full map first to enable the file picker.' : 'This version needs the regional map to load trips.';
    }
    weather.disabled = data.observed === undefined;
    loading.hidden = true;
    city.dataset.source = data.imageSource;
    city.dataset.art = '1';
    stripPreview.hidden = true;
  }
  // A cached worker or renderer may predate the zoom controls.
  if (zoom && data.zoomPercent > 0 && lastZoom !== data.zoomPercent) {
    if (!lastZoom) zoom.hidden = byId('zoom-help').hidden = false;
    lastZoom = data.zoomPercent;
    zoom.setAttribute('aria-label', `Map zoom, ${lastZoom}%`);
  }
  if (households && layer < 6 && data.layer === 6) {
    households.disabled = false;
    byId('household-status').textContent = '';
  }
  layer = data.layer;
  if (offerOnArrival) {
    offerOnArrival = false;
    if (maxLayer >= 6 && layer < 6) navigate(null, 6);
  }
  if (layer === 6 && stopRegion && !stopRegion.hidden) {
    stopRegion.hidden = true;
    city.focus({ preventScroll: true });
  }
  if (edgeLoad && (layer >= 5 || data.place !== 104 || data.x > -7110)) {
    edgeLoad = false;
    if (!deferred && !waiting) loading.hidden = true;
  }
  // Hold the original request across an error until an explicit retry
  // or cancel. Old frames arriving during that dialog must not reopen it.
  const needed = waiting === 6 && layer < 6 ? 6 : activeLink && data.view > 1 ? data.view : 0;
  if (needed !== waiting) {
    waiting = needed;
    if (waiting) loadDestination(waiting);
    else if (!deferred) loading.hidden = true;
  }
  if (data.history && weather.checked) {
    lastReport = 0;
    if (weatherTip.textContent!==weatherOff) weatherTip.textContent=weatherOff;
  } else if (weather.checked && data.observed && lastReport !== data.observed) {
    lastReport = data.observed;
    weatherTip.textContent = lastReport > 0
      ? 'NWS · KLAS observed ' + reportTime.format(lastReport) + '.'
      : noaa?.checked ? (lastReport === -3 ? 'Choose Now for airport observations.'
        : lastReport === -1 ? 'Checking KLAS.' : 'No recent KLAS report available.')
      : lastReport === -3 ? 'Preview uses simulated weather. Choose Now for airport observations.'
      : lastReport === -1 ? 'Checking KLAS. Showing simulated weather.'
      : 'No recent KLAS report available. Showing simulated weather.';
  }
  if (deferred && layer >= deferred.required) {
    // Expanding at a manually reached boundary never moves the camera.
    if (deferred.code === null) {
      deferred = null;
      loading.hidden = true;
    } else navigate(deferred.code);
  }
  // A stationary link near the edge (e.g. Fremont) isn't a request to
  // continue west. Start the normal edge prefetch when the camera moves.
  const atEntry = data.view === 1 && data.x === entry?.[1] && data.y === entry?.[2];
  if (region && edgeButton && maxLayer >= 6) {
    // Keep the same space while an expansion is pending or complete.
    // A null destination preserves the current camera and preview clock.
    const loaded = layer === 6;
    const blocked = !!waiting || !!deferred || edgeLoad;
    if (edgeButton.hidden !== loaded) edgeButton.hidden = loaded;
    if (edgeButton.disabled !== blocked) edgeButton.disabled = blocked;
    if (regionReady && regionReady.hidden === loaded) regionReady.hidden = !loaded;
  }
  if (!atEntry && !waiting && !regionPending()) {
    if (data.y >= 1200 || data.x >= 3900) explore(3);
    if (data.place === 104 && data.x <= -1450) explore(4);
    // Only manual travel to the old end, a chosen destination or a
    // checked replay may request Summerlin. A tour needs no extra map.
    if (data.place === 104 && layer === 4 && data.x === -7110 && maxLayer >= 5 && requested < 5 && !deferred) {
      edgeLoad = true;
      loadDestination(5);
    }
  }
  worldPoint = data;
  describeHistory(data);
  const minute = Math.floor(data.now / 60000);
  const preview = data.shift !== 0 || data.view === 1;
  frameGrid(data, preview);
  const mode = data.history>0 ? 'Replay' : preview ? 'Preview' : 'Live';
  if (!data.history && clock.title !== 'Las Vegas local time') clock.title = 'Las Vegas local time';
  if (minute !== lastMinute || status.textContent !== mode) {
    clock.dateTime = new Date(data.now).toISOString();
    clock.textContent = (preview ? previewDate : format).format(data.now);
    if (document.activeElement !== picker || !picker.value) picker.value = localTime.format(data.now);
    lastMinute = minute;
  }
  if (status.textContent !== mode) {
    status.dataset.state = preview ? 'preview' : 'live';
    status.textContent = mode;
    byId('live').hidden = !preview;
  }
  if (city.dataset.leds !== String(data.leds)) {
    city.dataset.leds = data.leds;
    if (data.leds === 1) byId('led-tip').textContent = 'Added your local recordings to Sphere playback.';
    if (data.leds === -1) notice('Invalid Sphere pack. Keeping the previous display.');
  }
  const walls = data.walls & 3;
  if (city.dataset.walls !== String(walls)) {
    city.dataset.walls = walls;
    if (walls) byId('wall-tip').textContent = [
      '', 'West wall loaded.', 'East wall loaded. The west loop continues.', 'Both walls loaded.'
    ][walls] + ' Files stay on this device.';
  }
  if (data.walls & 4) notice('Invalid tower pack. The affected wall kept its previous display.');
  if (city.dataset.trips !== String(data.trips)) {
    city.dataset.trips = data.trips;
    if (data.trips) byId('rtc-tip').textContent = 'Deuce timetable loaded. Bus positions follow the schedule.';
  }
  city.dataset.x = data.x;
  city.dataset.y = data.y;
  city.dataset.layer = layer;
  city.dataset.shift = data.shift;
  city.dataset.place = data.place;
  city.dataset.frames = ++frames;
}

worker.onmessage = ({ data }) => {
  if (data.type === 'households') return householdState(data.state);
  if (data.type === 'observations') {
    loadingArchive = !!data.loading;
    if (loadingArchive) notice('Loading weather replay…');
    else if (data.missing) notice('Weather data unavailable. Showing the scene without observations.');
    else if (error.textContent === 'Loading weather replay…') error.hidden = true;
    return;
  }
  if (data.type === 'bepis') byId('bepis-guide').hidden = false;
  if (data.type === 'frame') present(data);
  if (data.type === 'zoom-unavailable' && loading.hidden && !dialog?.open) {
    notice('Not enough memory to zoom. You can keep exploring at 1×.');
  }
  if (data.type === 'progress' && data.layer === 6) {
    if (!regionPending() || stopRegion.hidden) return;
    const progress = byId('progress');
    const value = data.loaded / data.total;
    const percent = Math.floor(value * 100);
    if (!data.loaded || percent !== Math.floor(progress.value * 100)) {
      byId('message').textContent = percent === 100 ? 'Opening the map…' : 'Loading the full valley… ' + percent + '%';
    }
    progress.value = value;
    return;
  }
  if (data.type === 'unavailable' && data.layer === 6) {
    if (regionPending() && !stopRegion.hidden) offerRegion(data.reason);
    return;
  }
  if (dialog?.open && (data.type === 'progress' || data.type === 'unavailable')) return;
  if (data.type === 'progress' && (!layer || deferred || waiting || edgeLoad)) {
    const names = ['', 'the Strip', 'Downtown', 'the valley', 'the west valley', 'Summerlin'];
    byId('message').textContent = 'Loading ' + names[data.index] + '…';
    byId('progress').value = data.progress / 100;
  }
  if (data.type === 'unavailable' && (deferred || waiting || edgeLoad)) {
    const retry = waiting ? 'Reload to retry this view.' : 'Select a destination to retry.';
    cancelPending();
    // Do not retry a failed edge automatically on every stationary frame.
    requested = data.index;
    notice(data.oldWest ? 'Summerlin needs a newer west map. Reload to check for an update.'
      : data.missingSurvey ? 'The west valley needs matching maps and sunlight data. Reload to try again.'
      : 'Map extension unavailable. ' + retry);
  }
  if (data.type === 'error') notice('Couldn’t start the city. ' + data.message, true);
};
worker.onerror = () => notice('The city worker stopped. Reload in a current browser to retry.', true);
const canvas = city.transferControlToOffscreen?.();
worker.postMessage({ type: 'start', canvas, edition: 'city1', illustrated: true, region: region && '20261228b',
  lots: lotEdition, details: detailEdition, streets: streetEdition, priorStreets, infill: infillEdition,
  relief: region && regionVersion === '20261228c' ? document.documentElement.dataset.relief : undefined,
  roofs: colorEdition, cityHomes: cityEdition, cityPavement: pavementEdition, cityGround: groundEdition, build: revision,
  supplements: region && regionVersion === '20261228c' ? regionVersion : undefined,
  hidden: document.hidden, observations, wash, view: entry }, canvas ? [canvas] : []);

function cancelPointer() {
  if (!pointer) return;
  pointer = null;
  send(5, 104);
}

city.addEventListener('pointerdown', e => {
  if (!layer || pointer || !e.isPrimary || e.button !== 0) return;
  help.open = false;
  cancelPending();
  city.focus({ preventScroll: true });
  city.setPointerCapture(e.pointerId);
  const r = city.getBoundingClientRect();
  // Portrait displays crop the landscape canvas. Normalize taps against the
  // visible edges, but preserve 1:1 native displacement for actual drags.
  const left = Math.max(0, r.left), top = Math.max(0, r.top);
  const width = Math.min(innerWidth, r.right) - left, height = Math.min(innerHeight, r.bottom) - top;
  const x = Math.min(2559, Math.max(0, Math.floor((e.clientX - left) * 2560 / width)));
  const y = Math.min(1663, Math.max(0, Math.floor((e.clientY - top) * 1664 / height)));
  pointer = { id: e.pointerId, x: e.clientX, y: e.clientY, sx: 2560 / r.width, sy: 1664 / r.height };
  if (layer < 2) explore(2);
  send(1, x, y, e.timeStamp);
});

function motion(e) {
  if (e.pointerId !== pointer?.id) return;
  const dx = Math.round((e.clientX - pointer.x) * pointer.sx);
  const dy = Math.round((e.clientY - pointer.y) * pointer.sy);
  const release = e.type === 'pointerup';
  send(release ? 3 : 2, dx, dy, e.timeStamp);
  if (release) pointer = null;
}
city.addEventListener('pointermove', motion);
city.addEventListener('pointerup', motion);
city.addEventListener('pointercancel', cancelPointer);
city.addEventListener('lostpointercapture', cancelPointer);
window.addEventListener('blur', cancelPointer);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    grid?.cancel();
    cancelPointer();
  }
  tell({ type: 'visibility', hidden: document.hidden });
});

let activeSeek;
const picker = byId('picker');
function releaseSeek(owner) {
  if (!activeSeek || (owner !== undefined && activeSeek.owner !== owner)) return;
  send(4, activeSeek.direction, 1);
  delete activeSeek.button.dataset.pressed;
  activeSeek = null;
}
function pressSeek(direction, owner) {
  if (activeSeek?.owner === owner) return;
  releaseSeek();
  const button = byId(direction < 0 ? 'earlier' : 'later');
  button.dataset.pressed = '';
  activeSeek = { button, direction, owner };
  send(4, direction);
}
for (const [id, direction] of [['earlier', -1], ['later', 1]]) {
  const button = byId(id);
  button.onpointerdown = e => {
    if (!e.isPrimary || e.button !== 0) return;
    button.setPointerCapture(e.pointerId);
    pressSeek(direction, e.pointerId);
  };
  for (const kind of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    button.addEventListener(kind, e => releaseSeek(e.pointerId));
  }
  button.oncontextmenu = e => e.preventDefault();
  // Keyboard and assistive activation can dispatch click without pointer events.
  button.onclick = e => { if (e.detail === 0) send(4, direction, 2); };
}
window.addEventListener('blur', () => releaseSeek());
document.addEventListener('visibilitychange', () => { if (document.hidden) releaseSeek(); });
document.addEventListener('keyup', e => releaseSeek(e.code));
function openReplay() {
  const view = linkedView();
  if (!view) {
    if (regionPending()) cancelPending();
    return;
  }
  cancelPointer();
  releaseSeek();
  cancelPending();
  if (view[3] === 1) stopGrid();
  else seekGrid();
  entry = view;
  activeLink = true;
  tell({ type: 'view', view });
}
window.addEventListener('hashchange', openReplay);
// Clicking the same fragment again won't produce a hashchange.
function restartShow(e) {
  if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (location.hash === e.currentTarget.hash) {
    e.preventDefault();
    openReplay();
  }
  help.open = false;
  city.focus({ preventScroll: true });
}
for (const id of ['flushed', 'crying', 'bepis']) byId(id).onclick = restartShow;
byId('live').onclick = () => {
  releaseSeek();
  send(4, 0);
  entry = undefined;
  if (linkedView()) history.replaceState(history.state, '', location.pathname + location.search);
  city.focus({ preventScroll: true });
};
picker.onchange = () => {
  if (!picker.value) return;
  releaseSeek();
  const [h, m] = picker.value.split(':').map(Number);
  send(6, 60 * h + m);
};
picker.onblur = () => { lastMinute = undefined; };
// Native clicks cover touch, mouse, keyboard and assistive activation.
// Leave the time keys and browser zoom shortcuts alone.
if (zoom) {
  byId('zoom-in').onclick = () => send(7, 1);
  byId('zoom-reset').onclick = () => send(7, 0);
  byId('zoom-out').onclick = () => send(7, -1);
}
byId('home').onclick = () => navigate(10);
// Only an explicit selection leaves the city. At the south end of
// the valley, offer the same stretch of pavement across the old limit.
function driveLink() {
  const ms = worldPoint?.now ?? Date.parse(clock.dateTime);
  const atJean = Math.abs(Number(city.dataset.x) - 12425) < 1080 && Number(city.dataset.y) >= 18500;
  const start = atJean ? 42240000 : 0;
  return ms >= 1577865600000 && ms < 4102387200000 ? './drive/#drive=' + [ms, start, 7000].join(',') + archiveSuffix() : './drive/';
}
const archiveSuffix = () => worldPoint?.history>0 ? ',wx' : '';
function globeLink() {
  const f = worldPoint;
  if (!Number.isInteger(f?.lat) || !Number.isInteger(f?.lon)) return './earth/';
  return './earth/#view='+[f.now,f.lat,f.lon,450000,1].join(',');
}
const laLink = () => worldPoint ? './la/#view='+worldPoint.now+',0,0,3300'+archiveSuffix() : './la/';
for (const [key,link] of [['earth',globeLink],['la',laLink]]) {
  const anchor = byId(key);
  if (anchor) anchor.onclick = () => { anchor.href = link(); };
}
const tripLink = byId('drive');
if (tripLink) tripLink.onclick = () => { tripLink.href = driveLink(); };
place.onchange = () => {
  if (observations && Object.hasOwn(stormViews,place.value)) {
    stopGrid();
    const hash = stormViews[place.value];
    place.value = '';
    if (location.hash === hash) openReplay();
    else location.hash = hash;
    city.focus({ preventScroll: true });
    return;
  }
  if (['drive','earth','la'].includes(place.value)) {
    const link = place.value === 'drive' ? driveLink() : place.value === 'la' ? laLink() : globeLink();
    place.value = '';
    location.assign(link);
    return;
  }
  const chosen = destinations.find(row => row[0] === Number(place.value));
  if (chosen) navigate(chosen[0], chosen[2]);
  place.value = '';
  if (!dialog?.open) city.focus({ preventScroll: true });
};
const fullscreen = byId('fullscreen');
fullscreen.hidden = !document.fullscreenEnabled;
fullscreen.onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    notice('Fullscreen is unavailable in this browser.');
  }
};

const keys = new Map([['ArrowLeft', 100], ['ArrowRight', 101], ['ArrowUp', 102],
  ['ArrowDown', 103], ['Home', 10], [' ', 104]]);
document.addEventListener('keydown', e => {
  if (dialog?.open && e.key !== 'Home') return;
  if (e.key === 'Escape' && regionPending()) {
    e.preventDefault();
    stopRegion.click();
    return;
  }
  if (e.key === 'Escape') help.open = false;
  if (!layer || e.altKey || e.metaKey || e.ctrlKey || e.target.matches('input, select')) return;
  if (e.key === ' ' && e.target.matches('button, summary')) return;
  if (keys.has(e.key)) {
    const code = keys.get(e.key);
    navigate(code, code === 102 || code === 100 ? 2 : 1);
  } else if (['-', '_', '+', '=', '0'].includes(e.key)) {
    if (e.key === '0') byId('live').click();
    else if (!e.repeat) pressSeek('-_'.includes(e.key) ? -1 : 1, e.code);
  } else return;
  e.preventDefault();
});

byId('leds').onchange = async e => {
  const [file] = e.target.files;
  e.target.value = '';
  if (!file) return;
  if (!file.size || file.size > 64 * 1024 * 1024) return notice('Choose a valid Sphere pack up to 64 MiB.');
  try {
    const bytes = new Uint8Array(await file.arrayBuffer());
    worker.postMessage({ type: 'leds', bytes }, [bytes.buffer]);
    help.open = false;
  } catch {
    notice('Could not read the Sphere pack.');
  }
};

byId('walls').onchange = async e => {
  const files = Array.from(e.target.files);
  e.target.value = '';
  if (!files.length) return;
  const names = ['rwwest.bin', 'rweast.bin'];
  const sides = files.map(file => names.indexOf(file.name.toLowerCase()));
  if (new Set(sides).size !== files.length || sides.includes(-1) ||
      files.some(file => file.size < 20 || file.size > 32 * 1024 * 1024)) {
    return notice('Choose rwwest.bin, rweast.bin or both, up to 32 MiB each.');
  }
  try {
    const clips = await Promise.all(files.map(file => file.arrayBuffer()));
    clips.forEach((buffer, i) => worker.postMessage({
      type: 'wall', part: 7 + sides[i], bytes: new Uint8Array(buffer)
    }, [buffer]));
    help.open = false;
  } catch {
    notice('Could not read the tower files.');
  }
};

byId('timetable').onchange = async e => {
  const [file] = e.target.files;
  e.target.value = '';
  if (!file) return;
  if (file.name.toLowerCase() !== 'deuce.json' || file.size > 100000 || !file.size) {
    return notice('Choose a deuce.json timetable generated by the desktop tools.');
  }
  try {
    const bytes = new Uint8Array(await file.arrayBuffer());
    worker.postMessage({ type: 'timetable', bytes }, [bytes.buffer]);
    help.open = false;
  } catch {
    notice('Could not read the timetable.');
  }
};

function householdState(state) {
  if (!households) return;
  households.disabled = state === 'checking' || state === 'ready';
  byId('household-status').textContent = state === 'checking' ? 'Checking all seven files…' :
    state === 'ready' ? 'Trips loaded. Reload the page to clear them.' :
    'Trips need the regional traffic and lighting data plus seven matching files. Reload Full map and try again.';
}

if (households) households.onchange = () => {
  if (households.disabled) return;
  const files = Array.from(households.files);
  households.value = '';
  if (!files.length) return;
  if (files.length !== 7) return householdState('error');
  householdState('checking');
  try {
    // Pass File objects directly. Only the worker reads and verifies the set.
    tell({ type: 'households', files });
  } catch {
    householdState('error');
  }
};
