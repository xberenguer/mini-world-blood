// The browser provides files, a clock, input and a place to present pixels.
// Blood owns a single long-lived city, including rendering and camera motion.
// Keep travel levels separate from the file identifiers in the Blood
// bridge. Solar data is optional at startup. Files 5–8 are local media
// and timetable inputs. File 10 is the optional KLAS observation.
const layers = [
  ['sun', 68008356, 4], ['south', 42467360, 1], ['north', 65667108, 2],
  ['valley', 87012388, 3], ['west', 84983844, 9], ['summerlin', 84983844, 11]
];
let wasm, stack, screen, running = false, hidden = false, timer, failed = false;
let level = 0, requested = 1, incoming = 0, loading = false;
let artwork, imageSource, localTimetable = false;
const maps = new Map(), events = [];
const streamed = new Set();
let transferring = 0, sliced = false, prepared = false;
// An optional file for the North transaction, never a travel level.
// The bridge probes part 12 only after accepting the solar file.
const northCast = ['northcast', 360036, 12];
let wantsCast = false;
let nextDraw = Infinity, replay;
// A weather bookmark asks only for the two already published LA files.
// The page can specify their gzip digests, never arbitrary paths. Check
// decoded hashes even on hosts that transparently decompress the files.
let historyFiles, historyJob, historyInstalled = false;
// An optional NOAA packet travels separately from KLAS and the paired
// replay files. Only an exact view is copied into the next Blood tick.
let gridDelivery = 0, gridRevision = 0;
function stageGrid(grid) {
  maps.delete(63);
  gridDelivery = grid === null ? 0 : -2;
  if (grid instanceof Uint8Array && grid.length === 983172) {
    maps.set(63, grid);
    gridDelivery = grid.length;
  }
}
const historicLayers = [
  [60, 611729, '0162347e823f3ac9bcd420def5eb9b8286bf120751186eb0c6b216d746b48541'],
  [61, 94384512, 'a2c743d4800ad20c7c9e79a97f87dd22c673fce5d9e6b6d72d2d3002004b58b6']
];
function cancelHistory() {
  if (!historyJob) return;
  historyJob.abort();
  historyJob = undefined;
  postMessage({ type: 'observations', loading: false });
}
// Keep the optional gauge separate. Even a missing file must never
// delay the clock, suppress rain or trigger a full-map download.
const gaugeDigest = 'ce22b7322c867c010ddec11bfe869d11dd478b90a847b8f2302ccbc79e0ec390';
let gaugeOffered = false, gaugeJob, gaugeReady = false, gaugeFailed = false;
async function readGauge() {
  if (!gaugeOffered || gaugeJob || gaugeReady || gaugeFailed) return;
  const job = gaugeJob = new AbortController();
  const timeout = setTimeout(() => job.abort(), 12000);
  try {
    const input = await editionBytes('wash-' + gaugeDigest + '.bin', 2540, gaugeDigest, job.signal);
    if (job !== gaugeJob || job.signal.aborted) return;
    maps.set(62, input);
    gaugeReady = true;
  } catch {
    if (job === gaugeJob) gaugeFailed = true;
  } finally {
    clearTimeout(timeout);
    if (job === gaugeJob) gaugeJob = undefined;
  }
}
function cancelGauge() {
  if (gaugeJob) gaugeJob.abort();
  gaugeJob = undefined;
}
async function beginView(view) {
  cancelHistory();
  gaugeFailed = false;
  if (view?.[3] !== 1 || historyInstalled || maps.has(61)) {
    replay = view;
    return;
  }
  if (!historyFiles) {
    replay = view.slice(0, 3);
    postMessage({ type: 'observations', missing: true });
    return;
  }
  // Request both grids before applying the linked clock. Manual input
  // while they are loading cancels the jump, including on slow links.
  replay = undefined;
  const job = historyJob = new AbortController();
  const timeout = setTimeout(() => job.abort(), 30000);
  postMessage({ type: 'observations', loading: true });
  try {
    const parts = await Promise.all(historicLayers.map(([, size, digest], i) =>
      editionBytes('la/' + historyFiles[i] + '.gz', size, digest, job.signal)));
    if (historyJob !== job) return;
    if (job.signal.aborted) throw new Error('Weather archive timed out');
    for (const [i, [part]] of historicLayers.entries()) maps.set(part, parts[i]);
    replay = view;
    postMessage({ type: 'observations', loading: false });
  } catch {
    if (historyJob !== job) return;
    job.abort();
    replay = view.slice(0, 3);
    postMessage({ type: 'observations', missing: true });
  } finally {
    clearTimeout(timeout);
    if (historyJob === job) historyJob = undefined;
  }
}

let bepisFetch;

// Level 6 is opt-in. Blood owns validation, staging and the final atlas.
// Keep this separate from ordinary automatic travel through level 5.
// Keep the base offer and travel level 6 compatible with six-file sites.
// The c protocol negotiates traffic and lamps. Details have a separate
// capability and never require the newer lots file.
const rimFiles = [
  ['mountain-traffic-bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004', 10646156, 26],
  ['mountain-lamps-19cbe4cf43e3401464c3e74d974788fd2943f73dfecbba51c102d974b6d00b88', 31704, 31],
];
let offerRim = false, supportsRim = false, rimProbes = 0, rimEOF = 0;
const lots = ['lots', 8482508, 24];
// Decoded VLT1 pins. Keep the root asset for every previous client.
// Stage verifies SHA-256. Blood checks the directory, counts and CRC32C.
const nextLots = {
  bytes: 9160756,       // LOT_START + 8 * LOT_NEXT_SPANS
  crc32c: 0x768290ac,      // LOT_NEXT_CRC, unsigned
  sha256: '77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef',     // lowercase raw SHA-256, also the directory suffix
};
// Opt-in only. An unmarked site and a mismatched bridge retain the root file.
const infillLots = {
  bytes: 9204708,
  crc32c: 0x80c6f2b5,
  sha256: '18146620de1ed79a98517a1ef59f8cac4b8a6c050eb50679c157b61c2cf6a608',
};
let newerLots, offeredHomes;
// Keep these three pins in sync with RIM_DETAILS, RIM_DETAIL_CRC and
// the data-details suffix. Only this locally pinned digest forms the path.
// The SHA-256 covers decoded bytes. Blood checks the same edition and layout.
const detailFile = {
  bytes: 23180,
  crc32c: 0xec70b081,
  sha256: 'f87797b44e6cfedf0f73fb472ea114b23e31ba94f157a3e767196ffdf370db20',
};
let offeredDetails, detailProbe = 38, supportsDetails = false;
function detailAdvertised() {
  const { bytes, crc32c, sha256 } = detailFile;
  return offerRim && Number.isInteger(bytes) && bytes > 0 && bytes < 200 * 1024 &&
    Number.isInteger(crc32c) && crc32c > 0 && crc32c <= 0xffffffff &&
    typeof sha256 === 'string' && /^[0-9a-f]{64}$/.test(sha256) &&
    offeredDetails === 'mountain-details-' + sha256;
}
// VST1 changes the third survey file only. Keep the six-file URL intact
// for older publications, low-memory browsers and rejected downloads.
const streetFile = {
  bytes: 2567228,
  crc32c: 0xd7fc0694,
  sha256: 'c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f',
};
let offeredStreets, streetProbe = 43, supportsStreets = false;
function streetAdvertised() {
  const { bytes, crc32c, sha256 } = streetFile;
  return offerRim && Number.isInteger(bytes) && bytes > 1665044 && bytes <= 6300000 &&
    (bytes - 1665044) % 12 === 0 && Number.isInteger(crc32c) && crc32c > 0 &&
    crc32c <= 0xffffffff && /^[0-9a-f]{64}$/.test(sha256) &&
    offeredStreets === 'mountain-streets-' + sha256;
}
// VLB1 is supplemental. Require the surveyed streets and lots that
// the preparation masks were checked against, including after fallback.
const infillFile = {
  bytes: 536028,
  crc32c: 0xf8ddebc7,
  sha256: 'b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e',
};
let offeredInfill, infillProbe = 48, supportsInfill = false;
function infillAdvertised() {
  const { bytes, crc32c, sha256 } = infillFile;
  return streetAdvertised() && offeredHomes === 'lots-' + nextLots.sha256 &&
    Number.isInteger(bytes) && bytes > 43044 && bytes <= 1048576 && (bytes - 43044) % 8 === 0 &&
    Number.isInteger(crc32c) && crc32c > 0 && crc32c <= 0xffffffff &&
    /^[0-9a-f]{64}$/.test(sha256) && offeredInfill === 'mountain-infill-' + sha256;
}
// Measured roof tones index a specific pair of regional span streams.
// City roofs carry their own tones and compact night data. Loading them
// neither requests the outer atlas nor grants consent for that download.
const colorFile = {
  bytes: 600733,
  crc32c: 0x57a1acb2,
  sha256: '5b6dca9cb5c23d0ff99592dd7fdc901d65bc0a861ad191d6e121e21660b3ee65',
};
const cityFile = {
  bytes: 2422456,
  crc32c: 0x0bea837c,
  sha256: 'a5b4924677bdf85d35ecfb849933a1d866b7c6607c9be1e86224e9857ee901f3',
};
const pavementFile = {
  bytes: 1466928,
  crc32c: 0xd0d90eb8,
  sha256: '3119a94db010eb7c8a63c622da39e80310fdbd67f2a0e54ec99e59f82707b571',
};
const groundFile = {
  bytes: 2655920,
  crc32c: 0xf3c813f9,
  sha256: '3c47e267af70bbd1b9bdd2abf2b1ddd6405daa5bb7e8c36d2f23d232f8b2f2a4',
};
let offeredColors, colorProbe = 53, supportsColors = false, offeredCity, offeredPavement, offeredGround, buildRevision;
function groundAdvertised() {
  const { bytes, crc32c, sha256 } = groundFile;
  return Number.isInteger(bytes) && bytes > 19524 && bytes <= 3 * 1048576 && (bytes - 19524) % 4 === 0 &&
    Number.isInteger(crc32c) && crc32c > 0 && crc32c <= 0xffffffff &&
    /^[0-9a-f]{64}$/.test(sha256) && offeredGround === 'city-ground-' + sha256;
}
function pavementAdvertised() {
  const { bytes, crc32c, sha256 } = pavementFile;
  return Number.isInteger(bytes) && bytes > 52960 && bytes <= 2 * 1048576 && (bytes - 52960) % 8 === 0 &&
    Number.isInteger(crc32c) && crc32c > 0 && crc32c <= 0xffffffff &&
    /^[0-9a-f]{64}$/.test(sha256) && offeredPavement === 'city-pavement-' + sha256;
}
function releasePath(url, build) {
  if (!/^[0-9a-f]{24}$/.test(build)) return url;
  return url + (url.includes('?') ? '&' : '?') + 'build=' + build;
}
function colorsAdvertised() {
  const { bytes, crc32c, sha256 } = colorFile;
  return infillAdvertised() && Number.isInteger(bytes) && bytes > 64 && bytes <= 1048576 &&
    bytes + infillFile.bytes + 30 * 256 * 256 * 4 <= 9 * 1048576 &&
    Number.isInteger(crc32c) && crc32c > 0 && crc32c <= 0xffffffff &&
    /^[0-9a-f]{64}$/.test(sha256) && offeredColors === 'mountain-roofs-' + sha256;
}
function cityAdvertised() {
  const { bytes, crc32c, sha256 } = cityFile;
  return Number.isInteger(bytes) && bytes > 99640 && bytes <= 4 * 1048576 && (bytes - 99640) % 8 === 0 &&
    Number.isInteger(crc32c) && crc32c > 0 && crc32c <= 0xffffffff &&
    /^[0-9a-f]{64}$/.test(sha256) && offeredCity === 'city-homes-' + sha256;
}
// The earlier 20261228f site shipped a single flat residential file.
// Its name, size and native CRC differ from both public street options.
const priorStreetFile = ['mountain-streets-416178196b9d13c6f96c47749f69b781bfb2a34e14803f3224b7338fb918d04e', 2534420, 67];
let priorStreets = false;
const regionFiles = [
  ['season', 4149144, 16], ['mountain-roads', 2149888, 17],
  ['mountain-streets', 1665044, 18], ['ridge', 352548900, 19], ['basin', 401313492, 20],
  lots
];
const regionTotal = regionFiles.reduce((n, file) => n + file[1], 0);
const priorRegionTotal = regionTotal + priorStreetFile[1] - regionFiles[2][1];
const MiB = 1024 * 1024;
let offerRegion = false, offeredLots = false, supportsRegion = false, wantRegion = false, regionJob, regionAck;

// The worker invokes the suspended Blood loop synchronously. Keep only
// this chunk until it has been copied. A missing chunk discards a short
// or failed transfer. Normal input and presentation resume on the timer.
function transfer(part, chunk) {
  if (chunk) maps.set(part, chunk);
  transferring = part;
  try {
    wasm.asyncify_start_rewind(stack);
    suspend();
  } catch (error) {
    stop(error);
  } finally {
    transferring = 0;
    maps.delete(part);
  }
}

let weatherGeneration = 0, weatherOptIn = 0, weatherDelivery = 0, weatherFetch;

// Blood supplies the byte cap and poll schedule. This fixed station GET
// sends no credentials, page URL, coordinates or local input.
async function readWeather(limit) {
  if (!weatherOptIn || weatherFetch || hidden) return;
  const job = weatherFetch = new AbortController();
  const timeout = setTimeout(() => job.abort(), 12000);
  try {
    const response = await fetch('https://api.weather.gov/stations/KLAS/observations/latest', {
      signal: job.signal, mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer',
      redirect: 'error', headers: { Accept: 'application/geo+json' }
    });
    if (response.status !== 200 || !response.body) throw new Error();
    const reader = response.body.getReader();
    const bytes = new Uint8Array(limit);
    let used = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (value.length > limit - used) throw new Error();
      bytes.set(value, used);
      used += value.length;
    }
    if (!used || job.signal.aborted) throw new Error();
    if (weatherFetch === job) {
      maps.set(10, bytes.subarray(0, used));
      weatherDelivery = used;
    }
  } catch {
    job.abort();
    if (weatherFetch === job) weatherDelivery = -1;
  } finally {
    clearTimeout(timeout);
    if (weatherFetch === job) weatherFetch = undefined;
  }
}

function cancelWeather() {
  if (!weatherFetch) return;
  weatherFetch.abort();
  weatherFetch = undefined;
  weatherDelivery = -2;
}

async function readLayer(index, signal, activity, file = layers[index]) {
  const [name, size, part] = file;
  const partial = streamed.has(part);
  // Blood advertises part 11 only after accepting a matching v2 west.
  // Never fetch a full Summerlin file for an older survey or viewer.
  if (part === 11 && !partial) throw new Error('No matching western survey.');
  const companion = part === 12;
  const response = await fetch('./' + name + '.bin.gz', companion
    ? { signal, mode: 'same-origin', redirect: 'error' } : { signal, priority: part === 1 ? 'high' : 'auto' });
  if (!response.ok) throw new Error('Could not load ' + name + ' map.');
  // Some HTTP hosts decode gzip themselves. Use the decoded bytes in that case.
  let stream = response.body;
  if (!response.headers.get('Content-Encoding')?.includes('gzip')) {
    stream = stream.pipeThrough(new DecompressionStream('gzip'));
  }
  const reader = stream.getReader();
  // The sunlight file has a variable-length table of ground corrections.
  // Grow only as needed and enforce the Blood decoder's upper bound.
  const variable = part === 4 || companion;
  let bytes = partial ? null : new Uint8Array(companion ? 8192 : variable ? 22 * 1024 * 1024 : size);
  let used = 0, last = -1, ended = false, yieldAfter = 0;
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) {
        ended = true;
        break;
      }
      if (used + value.length > size) throw new Error('Unexpected map size.');
      if (partial) {
        if (value.length) transfer(part, value);
        if (failed) return;
      } else {
        if (used + value.length > bytes.length) {
          const next = new Uint8Array(Math.min(size, Math.max(used + value.length, bytes.length * 2)));
          next.set(bytes);
          bytes = next;
        }
        bytes.set(value, used);
      }
      used += value.length;
      // A long run of immediately available chunks can starve the draw
      // timer. Give it a turn if due, then allow at least 8 ms of loading
      // before yielding again, even when a slow draw misses its budget.
      if (running && !hidden && performance.now() >= Math.max(nextDraw, yieldAfter)) {
        await new Promise(resolve => setTimeout(resolve, 0));
        yieldAfter = performance.now() + 8;
      }
      const progress = Math.floor(100 * used / size);
      if (!variable && progress !== last) {
        activity?.();
        postMessage({ type: 'progress', index, progress });
      }
      last = progress;
    }
  } finally {
    // Reaching the byte cap is not EOF. A slow cancel must not delay
    // discarding partial map data or accepting an explicit retry.
    if (!ended) reader.cancel().catch(() => {});
    reader.releaseLock();
  }
  if (companion) {
    // Blood checks the CRC, both surveys and every record. Never publish
    // from an asynchronous callback that could outlive a failed North.
    if (used < 76 || (used - 36) % 20) return;
    const head = new DataView(bytes.buffer);
    if (head.getUint32(0, true) !== 0x3153434e || head.getUint32(4, true) !== 1) return;
    return bytes.subarray(0, used);
  }
  if (variable ? used < 14008356 : used !== size) throw new Error('Incomplete map.');
  if (!partial) maps.set(part, bytes.subarray(0, used));
}

// Let a visible draw run between short Blood preparation steps. A
// transfer tick leaves user input and the replay clock alone. The
// largest sheet needs fewer than 360 ticks at current chunk sizes.
async function prepareLayer() {
  prepared = false;
  let yieldAfter = 0;
  for (let i = 0; i < 512 && !failed; i++) {
    if (!hidden && performance.now() >= Math.max(nextDraw, yieldAfter)) {
      await new Promise(resolve => setTimeout(resolve, 0));
      if (failed) return;
      yieldAfter = performance.now() + 8;
    }
    transfer(13, null);
    if (prepared) return;
  }
  if (!failed) stop(new Error('Unable to finish map preparation.'));
}

// A late reader must never clear, append to or publish a newer attempt.
// The last file may have finished while a presentation is still queued.
function cancelRegion() {
  wantRegion = false;
  rimEOF = 0;
  if (!regionJob && incoming !== 6) return;
  if (incoming === 6) incoming = 0;
  if (regionJob) {
    const job = regionJob;
    regionJob = undefined;
    clearTimeout(job.timeout);
    job.controller.abort();
  }
  if (!failed) transfer(15, null);
}

// A failed optional street download must leave the original survey
// available. Check decoded length, complete gzip EOF and digest before
// sending *any* bytes to Blood. Once sending has started, any bad ACK
// rejects the transaction like a bad core file.
async function readStreets(job, original) {
  const signal = job.controller.signal;
  const controller = new AbortController();
  const abort = () => controller.abort();
  const stale = () => signal.aborted || job !== regionJob || failed;
  if (stale()) return;
  signal.addEventListener('abort', abort, { once: true });
  const timeout = setTimeout(abort, 15000);
  let bytes;
  try {
    const expired = new Promise(resolve =>
      controller.signal.addEventListener('abort', () => resolve(undefined), { once: true }));
    bytes = await Promise.race([
      readPinnedRegion(job, controller.signal, 'mountain-streets', streetFile), expired
    ]);
  } catch {
    controller.abort();
  } finally {
    signal.removeEventListener('abort', abort);
    clearTimeout(timeout);
  }
  if (stale()) return;
  if (!bytes) {
    job.total -= streetFile.bytes - original[1];
    return readRegionFile(job, original);
  }
  for (let start = 0; start < bytes.length; start += MiB) {
    const chunk = bytes.subarray(start, start + MiB);
    regionAck = 0;
    transfer(42, chunk);
    const done = start + chunk.length === bytes.length;
    if (failed || regionAck !== (done ? 21 : 0)) throw new Error('Rejected street survey');
    job.loaded += chunk.length;
  }
  job.streets = true;
  job.last = performance.now();
  job.reported = job.loaded;
  postMessage({ type: 'progress', layer: 6, loaded: job.loaded, total: job.total });
}

// d1 uses four independent byte lanes in 65,536-sample blocks.
// d2 uses 24 complete rows per block. The first row starts each lane,
// then we add the row above. Lane zero also differences adjacent slopes.
// Neither representation changes the bytes verified by Blood at EOF.
let reliefPacked = false;
function ridgeDecoder(size, rows = false) {
  const stride = 8195 * 4;
  const limit = rows ? 24 * stride : 65536 * 4;
  const packed = new Uint8Array(limit);
  const restored = new Uint8Array(limit);
  let used = 0, remaining = size;
  return function* decode(bytes) {
    if (bytes.length > remaining - used) throw new Error('Oversize region');
    for (let i = 0; i < bytes.length;) {
      const target = Math.min(limit, remaining);
      const n = Math.min(bytes.length - i, target - used);
      packed.set(bytes.subarray(i, i + n), used);
      i += n;
      used += n;
      if (used !== target) continue;
      if (target % 4) throw new Error('Misaligned relief');
      let j = 0;
      for (let lane = 0; lane < 4; lane++) {
        let previous = 0;
        const first = rows ? Math.min(target, stride) : target;
        for (let k = lane; k < first; k += 4) {
          previous = (previous + packed[j++]) & 255;
          restored[k] = previous;
        }
        if (lane === 0) {
          for (let k = first; k < target; k += 4) {
            previous = (previous + packed[j++]) & 255;
            restored[k] = restored[k - stride] + previous;
          }
        } else {
          for (let k = first + lane; k < target; k += 4) {
            restored[k] = restored[k - stride] + packed[j++];
          }
        }
      }
      remaining -= target;
      used = 0;
      // transfer() copies synchronously before the next block reuses this view.
      yield restored.subarray(0, target);
    }
  };
}

// d3 keeps the d2 block boundaries. Heights use two signed-residual
// planes. The four exact land-cover fields use interleaved rANS streams
// with one distribution per pair of previous and north neighbours.
// Frequencies sum to 256. Each lookup packs the shifted field value,
// start of its interval and 256 minus its frequency into a single word.
function reliefTables(header, size) {
  if (header.getUint32(0, true) !== 0x00334452 || header.getUint32(4, true) !== size) {
    throw new Error('Invalid d3 header');
  }
  let p = 8;
  return [[16, 0], [32, 4], [16, 9], [8, 13]].map(([count, shift]) => {
    const table = new Uint32Array(count * count * 256);
    for (let row = 0; row < table.length; row += 256) {
      let base = 0;
      for (let value = 0; value < count; value++) {
        const frequency = header.getUint16(p, true);
        p += 2;
        if (!frequency) continue;
        if (base + frequency > 256) throw new Error('Oversize d3 interval');
        const word = (256 - frequency) << 24 | base << 16 | value << shift;
        table.fill(word, row + base, row + base + frequency);
        base += frequency;
      }
      if (base !== 256) throw new Error('Incomplete d3 interval');
    }
    return table;
  });
}

// Four independent states avoid a serial dependency across the fields.
// On every step a state in [2^15,2^31) needs at most one u16 refill.
function reliefFields(data, output, samples, tables) {
  let p = 0;
  let a = data[p++] | data[p++] << 16;
  let b = data[p++] | data[p++] << 16;
  let c = data[p++] | data[p++] << 16;
  let d = data[p++] | data[p++] << 16;
  if (a < 32768 || b < 32768 || c < 32768 || d < 32768) throw new Error('Invalid d3 state');
  const cover = tables[0], rock = tables[1], green = tables[2], light = tables[3];
  const mul = Math.imul;
  let left = 0;
  for (let i = 1; i < 2 * samples; i += 2) {
    const north = i > 2 * 8195 ? output[i - 2 * 8195] : 0;
    // Index = (previous * alphabet + north) * 256 + low state byte.
    const x = cover[((left & 15) << 12) | ((north & 15) << 8) | (a & 255)];
    const y = rock[((left & 496) << 9) | ((north & 496) << 4) | (b & 255)];
    const u = green[((left & 7680) << 3) | ((north & 7680) >>> 1) | (c & 255)];
    const v = light[((left & 57344) >>> 2) | ((north & 57344) >>> 5) | (d & 255)];
    left = (x | y | u | v) & 65535;
    output[i] = left;
    // Equivalent to floor(state / 256) * frequency + low byte - base.
    a -= mul(a >>> 8, x >>> 24) + ((x >>> 16) & 255);
    b -= mul(b >>> 8, y >>> 24) + ((y >>> 16) & 255);
    c -= mul(c >>> 8, u >>> 24) + ((u >>> 16) & 255);
    d -= mul(d >>> 8, v >>> 24) + ((v >>> 16) & 255);
    if (a < 32768) a = (a << 16) | data[p++];
    if (b < 32768) b = (b << 16) | data[p++];
    if (c < 32768) c = (c << 16) | data[p++];
    if (d < 32768) d = (d << 16) | data[p++];
  }
  if (p !== data.length || a !== 32768 || b !== 32768 || c !== 32768 || d !== 32768) {
    throw new Error('Incomplete d3 stream');
  }
}

function reliefDecoder(size) {
  if (!Number.isSafeInteger(size) || size <= 0 || size % 4) throw new Error('Invalid d3 size');
  const capacity = 8195 * 24;
  const packed = new Uint8Array(4 * capacity + 20);
  const header = new DataView(packed.buffer);
  const codes = new Uint16Array(packed.buffer);
  const bytes = new Uint8Array(4 * capacity);
  const restored = new Uint16Array(bytes.buffer);
  const littleEndian = new Uint8Array(Uint16Array.of(1).buffer)[0] === 1;
  const swap = (a, from, to) => {
    for (let i = from; i < to; i++) a[i] = (a[i] << 8) | (a[i] >>> 8);
  };
  let tables, used = 0, remaining = size;
  let target = 8 + 2 * (16 ** 3 + 32 ** 3 + 16 ** 3 + 8 ** 3);
  return function* decode(chunk) {
    for (let i = 0; i < chunk.length;) {
      if (!remaining) throw new Error('Oversize d3 region');
      const n = Math.min(chunk.length - i, target - used);
      packed.set(chunk.subarray(i, i + n), used);
      i += n;
      used += n;
      if (used !== target) continue;
      if (!tables) {
        tables = reliefTables(header, size);
        used = 0;
        target = 4;
        continue;
      }
      const samples = Math.min(capacity, remaining / 4);
      if (target === 4) {
        target = 4 + header.getUint32(0, true);
        if (target % 2 || target < 20 + 2 * samples || target > packed.length ||
            target > 20 + 10 * samples) throw new Error('Invalid d3 block length');
        continue;
      }
      let slope = 0;
      for (let j = 0; j < samples; j++) {
        const q = packed[4 + j] | packed[4 + samples + j] << 8;
        slope = (slope + ((q >>> 1) ^ -(q & 1))) & 65535;
        restored[2 * j] = (j < 8195 ? 0 : restored[2 * (j - 8195)]) + slope;
      }
      if (!littleEndian) swap(codes, 2 + samples, target / 2);
      reliefFields(codes.subarray(2 + samples, target / 2), restored, samples, tables);
      if (!littleEndian) swap(restored, 0, 2 * samples);
      remaining -= 4 * samples;
      used = 0;
      target = 4;
      // transfer() copies synchronously, as with d2.
      yield bytes.subarray(0, 4 * samples);
    }
  };
}

// b1 names frequent BSN1 material triplets with one or two bytes.
// 254 escapes one triplet, 255 a u16le-sized literal run. Network
// chunks may split the dictionary, either escape or any payload.
// Yield the final bytes only at a complete token so the ordinary
// length, Blood ACK and stream EOF checks also reject truncated codes.
function basinDecoder(size) {
  const table = new Uint8Array(3 * (128 + 126 * 256));
  const block = new Uint8Array(256 * 1024);
  let filled = 0, used = 0, remaining = size;
  let prefix = 0, low = -1, literals = 0;
  return function* decode(bytes) {
    let i = 0;
    if (filled < table.length) {
      i = Math.min(bytes.length, table.length - filled);
      table.set(bytes.subarray(0, i), filled);
      filled += i;
    }
    while (i < bytes.length) {
      if (!remaining) throw new Error('Oversize region');
      if (literals) {
        const n = Math.min(literals, bytes.length - i, block.length - used);
        block.set(bytes.subarray(i, i + n), used);
        i += n;
        used += n;
        literals -= n;
        remaining -= n;
      } else {
        const code = bytes[i++];
        if (prefix === 255) {
          if (low < 0) {
            low = code;
          } else {
            literals = low + code * 256;
            if (!literals || literals > remaining) throw new Error('Invalid basin run');
            low = -1;
            prefix = 0;
          }
          continue;
        }
        if (!prefix && code >= 128) {
          if (code === 254) {
            if (remaining < 3) throw new Error('Oversize region');
            literals = 3;
          } else {
            prefix = code;
          }
          continue;
        }
        if (remaining < 3) throw new Error('Oversize region');
        const p = 3 * (prefix ? 128 + (prefix - 128) * 256 + code : code);
        prefix = 0;
        block[used++] = table[p];
        block[used++] = table[p+1];
        block[used++] = table[p+2];
        remaining -= 3;
      }
      if (!remaining || used > block.length - 3) {
        yield block.subarray(0, used);
        used = 0;
      }
    }
  };
}

function* regionChunks(bytes) {
  for (let i = 0; i < bytes.length; i += MiB) yield bytes.subarray(i, i + MiB);
}

async function readRegionFile(job, [name, size, part], cache = 'default') {
  const packed = part === 19 && reliefPacked;
  const rows = packed === 'd2' || packed === 'd2b1';
  const d3 = packed === 'd3b1';
  const basin = part === 20 && (reliefPacked === 'd2b1' || reliefPacked === 'd3b1');
  const decode = basin ? basinDecoder(size) : d3 ? reliefDecoder(size)
    : packed ? ridgeDecoder(size, rows) : undefined;
  const reliefPath = d3 ? './ridge-d3.bin.gz' : rows ? './ridge-d2.bin.gz' : './ridge-d1.bin.gz';
  const path = basin ? './basin-b1.bin.gz' : packed ? reliefPath : './' + name + '.bin.gz';
  const signal = job.controller.signal;
  const stale = () => job !== regionJob || signal.aborted;
  let response;
  try {
    response = await fetch(path, {
      signal, mode: 'same-origin', credentials: 'omit', redirect: 'error', cache
    });
  } catch (error) {
    // A network failure before headers can still leave a verified original
    // in the HTTP cache. Do not issue another network request or retry a
    // canceled job. A damaged stream below still rejects the whole batch.
    if ((part !== 32 && part !== 66) || stale() || error?.name !== 'TypeError') throw error;
    job.total -= size - lots[1];
    return readRegionFile(job, lots, 'only-if-cached');
  }
  if (!stale() && (part === 32 || part === 66) && response.status === 404) {
    response.body?.cancel().catch(() => {});
    job.total -= size - lots[1];
    return readRegionFile(job, lots);
  }
  if (stale() || response.status !== 200 || !response.body) throw new Error('Missing region');
  let stream = response.body;
  if (!response.headers.get('Content-Encoding')?.includes('gzip')) {
    stream = stream.pipeThrough(new DecompressionStream('gzip'));
  }
  const reader = stream.getReader();
  let used = 0, ended = false;
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (stale()) return;
      if (done) {
        ended = true;
        if (used !== size) throw new Error('Incomplete region');
        if (part === 32) job.homes = true;
        return;
      }
      if (!basin && !d3 && value.length > size - used) throw new Error('Oversize region');
      for (const chunk of decode ? decode(value) : regionChunks(value)) {
        regionAck = 0;
        transfer(part, chunk);
        used += chunk.length;
        // Exactly one acceptance on the last byte, followed by real EOF.
        if (failed || regionAck !== (used === size ? 21 : 0)) throw new Error('Invalid region');
        job.loaded += chunk.length;
        if (used === size || job.loaded - job.reported >= MiB) {
          job.reported = job.loaded;
          postMessage({ type: 'progress', layer: 6, loaded: job.loaded, total: job.total });
        }
        const now = performance.now();
        // Keep the draw timer and queued cancellation responsive even if
        // an entire cached stream is immediately available.
        job.last = now;
        if (now >= job.yieldAfter) {
          await new Promise(resolve => setTimeout(resolve, 0));
          if (stale()) return;
          job.yieldAfter = performance.now() + 8;
        }
      }
    }
  } finally {
    if (!ended) reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}

// All small versioned files are verified before any state changes.
// Use the local pin to form the path, never a string from the page.
async function readPinnedRegion(job, signal, name, pin) {
  const file = name + '-' + pin.sha256 + '/' + name + '.bin.gz';
  const response = await fetch('./' + file, {
    signal, mode: 'same-origin', credentials: 'omit', redirect: 'error', referrerPolicy: 'no-referrer'
  });
  if (job !== regionJob || signal.aborted || response.status !== 200 || !response.body) {
    response.body?.cancel().catch(() => {});
    throw new Error('Missing regional file');
  }
  return decodeEdition(response, file, pin.bytes, pin.sha256, signal);
}

async function readSmallSupplement(job, signal, file) {
  const infill = file === infillFile;
  const name = infill ? 'mountain-infill' : file === colorFile ? 'mountain-roofs' : 'mountain-details';
  const bytes = await readPinnedRegion(job, signal, name, file);
  if (job !== regionJob || signal.aborted || failed) return;
  regionAck = 0;
  transfer(infill ? 47 : file === colorFile ? 52 : 37, bytes);
  if (failed || regionAck !== 21) throw new Error('Rejected ' + name);
  job.loaded += bytes.length;
  postMessage({ type: 'progress', layer: 6, loaded: job.loaded, total: job.total });
}

// A hung or rejected supplement cannot invalidate the six reviewed layers.
// A late read holds the old signal even after we start the next file.
async function readSupplement(job, file) {
  const controller = job.controller = new AbortController();
  const small = file === detailFile || file === infillFile || file === colorFile;
  let timeout;
  try {
    const deadline = new Promise(resolve => {
      controller.signal.addEventListener('abort', () => resolve(false), { once: true });
      if (small) {
        timeout = setTimeout(() => controller.abort(), 5000);
        return;
      }
      // Count a stall, not a slow connection. One timer per file is
      // sufficient. Progress earns another interval within two minutes.
      const started = performance.now();
      let previous = job.loaded;
      function stalled() {
        if (controller.signal.aborted) return;
        if (job.loaded === previous || performance.now() - started >= 120000) {
          controller.abort();
          return;
        }
        previous = job.loaded;
        timeout = setTimeout(stalled, 15000);
      }
      timeout = setTimeout(stalled, 15000);
    });
    return await Promise.race([
      (small ? readSmallSupplement(job, controller.signal, file) : readRegionFile(job, file))
        .then(() => job === regionJob && !controller.signal.aborted),
      deadline,
    ]);
  } catch {
    controller.abort();
    return false;
  } finally {
    clearTimeout(timeout);
  }
}

// Reserve only on demand. A successful grow may replace memory.buffer,
// so never retain a typed view across this boundary.
let lensBytes = 0;
function reserveBytes(bytes) {
  const memory = wasm.memory;
  const pages = Math.ceil((bytes - memory.buffer.byteLength) / 65536);
  try {
    if (pages > 0) memory.grow(pages);
    return memory.buffer.byteLength >= bytes;
  } catch { return false; }
}

async function loadRegion() {
  const job = regionJob = { controller: new AbortController(), loaded: 0, reported: 0, reserved: false };
  rimEOF = 0;
  job.total = priorStreets ? priorRegionTotal : regionTotal;
  function expire() {
    if (job !== regionJob) return;
    const left = job.last + 90000 - performance.now();
    if (left > 0) job.timeout = setTimeout(expire, left);
    else {
      cancelRegion();
      unavailable(6, { reason: 'download' });
    }
  }
  try {
    // Reserve before the first request. WebAssembly linear memory cannot
    // shrink, but a canceled allocation can be reused on a later attempt.
    if (!reserveBytes(1408 * MiB + lensBytes)) throw new Error('Insufficient memory');
    job.reserved = true;
    // The three bounded vectors, outgoing crop and lot bits fit 16 MiB.
    // Preserve the six-file fallback even after a previous zoom.
    const extras = supportsRim && reserveBytes(1424 * MiB + lensBytes);
    if (extras) job.total += rimFiles[0][1] + rimFiles[1][1];
    const details = extras && supportsDetails && detailAdvertised();
    if (details) job.total += detailFile.bytes;
    let roofs = lots;
    if (extras && newerLots) {
      const delta = newerLots.bytes - lots[1];
      if (reserveBytes(1424 * MiB + lensBytes + delta)) {
        roofs = ['lots-' + newerLots.sha256 + '/lots', newerLots.bytes, newerLots === infillLots ? 66 : 32];
        job.total += delta;
      }
    }
    let streets = false;
    if (extras && supportsStreets) {
      const delta = streetFile.bytes - regionFiles[2][1];
      streets = reserveBytes(1424 * MiB + lensBytes + roofs[1] - lots[1] + delta);
      if (streets) job.total += delta;
    }
    // Only a fully matched pair can earn the extra reservation. The
    // shared city cache is allocated lazily on the first occupied view.
    let infill = false;
    if (streets && roofs[2] === 32 && supportsInfill) {
      const budget = (1424 + 9) * MiB + lensBytes + roofs[1] - lots[1] + streetFile.bytes - regionFiles[2][1];
      infill = reserveBytes(budget);
      if (infill) job.total += infillFile.bytes + (supportsColors ? colorFile.bytes : 0);
    }
    job.last = job.yieldAfter = performance.now();
    expire();
    postMessage({ type: 'progress', layer: 6, loaded: 0, total: job.total });
    for (const file of regionFiles) {
      if (streets && file[2] === 18) await readStreets(job, file);
      else if (priorStreets && file[2] === 18) await readRegionFile(job, priorStreetFile);
      else await readRegionFile(job, file === lots ? roofs : file);
      if (job !== regionJob) return;
    }
    clearTimeout(job.timeout);
    if (extras) {
      let accepted = 0;
      for (let i = 0; i < rimFiles.length; i++) {
        const ok = await readSupplement(job, rimFiles[i]);
        if (job !== regionJob || failed) return;
        if (ok) accepted |= 1 << i;
      }
      if (details) {
        const ok = await readSupplement(job, detailFile);
        if (job !== regionJob || failed) return;
        if (ok) accepted |= 4;
      }
      if (infill) {
        const ok = job.streets && job.homes && await readSupplement(job, infillFile);
        if (job !== regionJob || failed) return;
        if (ok) accepted |= 8;
        else {
          job.total -= infillFile.bytes;
          postMessage({ type: 'progress', layer: 6, loaded: job.loaded, total: job.total });
        }
      }
      if (infill && supportsColors) {
        const ok = (accepted & 8) && await readSupplement(job, colorFile);
        if (job !== regionJob || failed) return;
        if (ok) accepted |= 16;
        else {
          job.total -= colorFile.bytes;
          postMessage({ type: 'progress', layer: 6, loaded: job.loaded, total: job.total });
        }
      }
      // The last chunk alone cannot prove that gzip and HTTP both ended.
      rimEOF = accepted;
    }
    incoming = 6;
    wantRegion = false;
    regionJob = undefined;
  } catch {
    if (job !== regionJob) return;
    cancelRegion();
    if (!failed) unavailable(6, { reason: job.reserved ? 'download' : 'memory' });
  } finally {
    clearTimeout(job.timeout);
  }
}

function unavailable(index, reason) {
  requested = level;
  replay = undefined;
  if (index === 6 || wantRegion) reason = { layer: 6, reason: 'download', ...reason };
  wantRegion = false;
  postMessage({ type: 'unavailable', index, ...reason });
}

async function extend() {
  const target = wantRegion && supportsRegion ? 6 : requested;
  if (!running || hidden || loading || incoming || regionJob || level === 0 || level >= target) return;
  const index = level + 1;
  if (index === 6) return loadRegion();
  const part = layers[index][2];
  // Blood advertises west after accepting matching survey and sunlight
  // files, and Summerlin after a v2 west. Older programs without the
  // preparation handshake may still need west in one whole buffer.
  if (part === 9 && sliced && !streamed.has(part)) return unavailable(index, { missingSurvey: true });
  if (part === 11 && !streamed.has(part)) return unavailable(index, { oldWest: true });
  loading = true;
  const job = new AbortController();
  let timeout;
  // A dropped connection can leave a reader open without another chunk.
  // Keep long transfers alive while their progress advances.
  function activity() {
    clearTimeout(timeout);
    timeout = setTimeout(() => job.abort(), 90000);
  }
  const optional = index === 2 && wantsCast ? new AbortController() : null;
  let grace;
  try {
    activity();
    // Start the companion first. Only commit the pair on this attempt,
    // before announcing North. A timeout or failed fetch is ordinary North.
    const proof = optional && readLayer(index, optional.signal, undefined, northCast).catch(() => {});
    await readLayer(index, job.signal, activity);
    clearTimeout(timeout);
    if (proof && !failed) {
      const bytes = await Promise.race([proof, new Promise(resolve => {
        grace = setTimeout(resolve, 250);
      })]);
      if (bytes && !failed) maps.set(12, bytes);
    }
    // A preparation tick may need both North inputs. Never publish a partial sheet.
    if (sliced && !failed) await prepareLayer();
    if (!failed) incoming = index;
  } catch {
    job.abort();
    if (streamed.has(part) && !failed) transfer(part, null);
    if (failed) return;
    unavailable(index, { oldWest: false });
  } finally {
    // A failed preparation has no presentation to release unread input.
    if (failed) {
      maps.delete(part);
      if (index === 2) maps.delete(12);
    }
    clearTimeout(grace);
    optional?.abort();
    clearTimeout(timeout);
    loading = false;
  }
}

const env = {
  vegas_web_data(part, pointer, length) {
    if (part >= 69 && part <= 77) return householdData(part, pointer, length);
    // A wider view also needs three temporary city surfaces. Reserve
    // each tier once, even if the regional map was already requested.
    if ((part === 64 || part === 65) && length === 0) {
      const bytes = (37 + (part === 65 ? 29 : 0)) * MiB;
      if (lensBytes >= bytes) return 1;
      if (!reserveBytes(wasm.memory.buffer.byteLength + bytes - lensBytes)) {
        postMessage({ type: 'zoom-unavailable' });
        return 0;
      }
      lensBytes = bytes;
      return 1;
    }
    if (part === 68 && length === 0) return priorStreets ? priorStreetFile[1] : 0;
    // Keep 13 separate from the North cast length probe on 12.
    // Modern Blood asks once at startup and acknowledges the final
    // step after decoding, validating and indexing an extension.
    if (part === 13 && length === 0) {
      if (transferring === 13) prepared = true;
      else sliced = true;
      return 1;
    }
    if (part === 12 && length === 0) {
      wantsCast = true;
      return maps.get(12)?.length ?? 0;
    }
    // Only the six-file bridge checks the decoded lots size before it
    // confirms part 15. An older bridge probes 15 alone and stays in town.
    if (part === 25 && length === 0) {
      offeredLots = offerRegion && sliced;
      return offeredLots ? lots[1] : 0;
    }
    if (part === 15 && length === 0) {
      supportsRegion = offeredLots;
      return +supportsRegion;
    }
    if (length === 0 && (part === 27 || part === 30)) {
      if (!supportsRegion || !offerRim) return 0;
      const i = part === 27 ? 0 : 1;
      rimProbes |= 1 << i;
      return rimFiles[i][1];
    }
    if (part === 29 && length === 0) {
      supportsRim = supportsRegion && offerRim && rimProbes === 3;
      return +supportsRim;
    }
    // Probe only after the c bridge confirms both supplements. No I/O.
    if (length === 0 && part >= 33 && part <= 36) {
      const pin = offeredHomes === 'lots-' + infillLots.sha256 ? infillLots : nextLots;
      const { bytes, crc32c, sha256 } = pin;
      if (!supportsRim || offeredHomes !== 'lots-' + sha256 || !Number.isInteger(bytes) || bytes <= lots[1] || bytes > 0x7fffffff ||
          (bytes - lots[1]) % 8 || !Number.isInteger(crc32c) || crc32c <= 0 || crc32c > 0xffffffff ||
          !/^[0-9a-f]{64}$/.test(sha256)) return 0;
      if (part === 33) return bytes;
      if (part === 34) return crc32c & 65535;
      if (part === 35) return crc32c >>> 16;
      newerLots = pin;
      return 1;
    }
    // Independently of the lots edition, require all four probes in order.
    if (length === 0 && part >= 38 && part <= 41) {
      if (!supportsRim || !detailAdvertised() || part !== detailProbe) return 0;
      detailProbe++;
      if (part === 38) return detailFile.bytes;
      if (part === 39) return detailFile.crc32c & 65535;
      if (part === 40) return detailFile.crc32c >>> 16;
      supportsDetails = true;
      return 1;
    }
    if (length === 0 && part >= 43 && part <= 46) {
      if (!supportsRim || !streetAdvertised() || part !== streetProbe) return 0;
      streetProbe++;
      if (part === 43) return streetFile.bytes;
      if (part === 44) return streetFile.crc32c & 65535;
      if (part === 45) return streetFile.crc32c >>> 16;
      supportsStreets = true;
      return 1;
    }
    if (length === 0 && part >= 48 && part <= 51) {
      if (!supportsStreets || newerLots !== nextLots || !infillAdvertised() || part !== infillProbe) return 0;
      infillProbe++;
      if (part === 48) return infillFile.bytes;
      if (part === 49) return infillFile.crc32c & 65535;
      if (part === 50) return infillFile.crc32c >>> 16;
      supportsInfill = true;
      return 1;
    }
    if (length === 0 && part >= 53 && part <= 56) {
      if (!supportsInfill || !colorsAdvertised() || part !== colorProbe) return 0;
      colorProbe++;
      if (part === 53) return colorFile.bytes;
      if (part === 54) return colorFile.crc32c & 65535;
      if (part === 55) return colorFile.crc32c >>> 16;
      supportsColors = true;
      return 1;
    }
    if (part === 28 && length === 0) {
      const checked = supportsRim ? rimEOF : 0;
      rimEOF = 0;
      return checked;
    }
    if (length === 0 && ((transferring >= 16 && transferring <= 20) ||
        transferring === 24 || transferring === 26 || transferring === 31 || transferring === 32 || transferring === 37 ||
        transferring === 42 || transferring === 47 || transferring === 52 || transferring === 66 || transferring === 67)) {
      if (part === 23) return regionJob?.reserved ? 1 : 0;
      if (part === 21 || part === 22) {
        regionAck = part;
        return 1;
      }
      if (part === transferring) return maps.get(part)?.length ?? 0;
    }
    const bytes = maps.get(part);
    if ((part === 9 || part === 11) && length === 0) {
      // An older bridge probed 11 for North lighting at startup and
      // during North. Accept it only while committing West, before
      // vegas_web_present changes the last published level from 3 to 4.
      if (part === 9 || level === 3) streamed.add(part);
      return bytes?.length ?? (transferring === part ? -1 : 0);
    }
    if ((part === 4 || part === 2 || part === 14 || part === 57 || part === 58 || part === 59) && length === 0) return bytes?.length ?? 0;
    // Only the two fixed-size raster decoders can request subspans.
    const span = part === 2 || (part === 3 && transferring === 13);
    if (!bytes || length > bytes.length || (!span && length !== bytes.length)) return 0;
    new Uint8Array(wasm.memory.buffer, pointer, length).set(bytes.subarray(0, length));
    if (length === bytes.length) maps.delete(part);
    else maps.set(part, bytes.subarray(length));
    return 1;
  },
  vegas_web_plates(day, n, margins, m) {
    if (!artwork || artwork[0].length !== n || artwork[1].length !== m) return 0;
    new Uint32Array(wasm.memory.buffer, day, n).set(artwork[0]);
    new Uint32Array(wasm.memory.buffer, margins, m).set(artwork[1]);
    return 1;
  },
  vegas_web_next(pointer, length) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (transferring >= 15) return transferring;
    if (transferring) return transferring === 13 ? 3 : 2;
    const words = new Int32Array(wasm.memory.buffer, pointer, length);
    const now = Date.now();
    words.fill(0);
    words[0] = Math.floor(now / 86400000);
    words[1] = now % 86400000;
    words[2] = Math.floor(performance.now());
    words[3] = Math.min(64, events.length);
    words[4] = incoming;
    // Slot 5 stays zero. The registered Strip cannot be replaced by messages.
    words[6] = maps.get(6)?.length ?? 0;
    words[7] = maps.get(5)?.length ?? 0;
    if (length >= 266) {
      words[264] = maps.get(7)?.length ?? 0;
      words[265] = maps.get(8)?.length ?? 0;
    }
    if (length >= 268) {
      words[266] = weatherOptIn;
      words[267] = weatherDelivery;
      weatherDelivery = 0;
    }
    // Like the wall clock, a linked instant travels as two exact i32s.
    // Resubmit only while Blood is waiting for a checked map extension.
    if (length >= 274 && maps.has(62)) words[273] = 1;
    if (length >= 275) {
      words[274] = gridDelivery;
      gridDelivery = -1;
    }
    if (length >= 272 && replay) {
      const [at, x, y] = replay;
      words.set([Math.floor(at / 86400000), at % 86400000, x, y], 268);
      if (length >= 273 && replay[3] === 1) words[272] = 1;
    }
    incoming = 0;
    for (let i = 0; i < words[3]; i++) words.set(events.shift(), 8 + 4 * i);
    return 1;
  },
  vegas_web_present(pointer, length, now, x, y, shift, place, layer, art, leds, trips, walls = 0, request, observed, viewState = 0, history = 0, site, lat, lon, grid, zoomPercent) {
    // Blood can re-register the plates when North arrives. Check every
    // frame before touching either the transferred canvas or fallback pixels.
    if (art !== 1 || imageSource !== 'city1') throw new Error('Illustrated Strip registration failed.');
    if (length !== 2560 * 1664) throw new Error('Unexpected frame size.');
    // A WebAssembly allocation can replace its memory buffer between frames.
    const view = new Uint8ClampedArray(wasm.memory.buffer, pointer, length * 4);
    const frame = { type: 'frame', now: Number(now), shift: Number(shift), x, y, place, layer, art, leds, trips, walls, imageSource };
    frame.maxLayer = supportsRegion ? 6 : layers.length - 1;
    if (viewState <= 1) replay = undefined;
    frame.view = viewState;
    // A cached unversioned zoom-only renderer used slot 16 for percent.
    // It has neither station data nor the current zoom reservation probes.
    if (arguments.length === 16) history = 0;
    if (zoomPercent !== undefined) frame.zoomPercent = zoomPercent;
    if (history > 0 || history === -2) historyInstalled = true;
    if (history === -1) { historyInstalled = false; maps.delete(60); maps.delete(61); }
    if (history) { frame.history = history; frame.station = site; }
    if (grid !== undefined) {
      frame.grid = grid;
      frame.gridRevision = gridRevision;
      maps.delete(63);
    }
    if (historyInstalled && history !== 0 && history !== -1 && layer === 6) {
      if (!gaugeReady && !gaugeFailed && !gaugeJob && gaugeOffered) readGauge();
    } else if (gaugeJob) cancelGauge();
    if (lat !== undefined) { frame.lat = lat; frame.lon = lon; }
    if (request < 0) cancelWeather();
    if (request > 0) readWeather(request);
    if (observed !== undefined) frame.observed = Number(observed);
    if (screen) {
      screen.putImageData(new ImageData(view, 2560, 1664), 0, 0);
      postMessage(frame);
    } else {
      frame.pixels = view.slice();
      postMessage(frame, [frame.pixels.buffer]);
    }
    level = layer;
  },
};

function suspend() {
  const result = wasm.vegas_web_run();
  if (wasm.asyncify_get_state() !== 1) throw new Error('City stopped (' + result + ').');
  wasm.asyncify_stop_unwind();
}

function stop(error) {
  householdBatch = undefined;
  cancelHistory();
  cancelWeather();
  bepisFetch?.abort();
  maps.delete(14);
  running = false;
  failed = true;
  cancelRegion();
  clearTimeout(timer);
  postMessage({ type: 'error', message: error.message });
}

function draw() {
  if (!running || hidden) return;
  const start = performance.now();
  try {
    const candidate = incoming;
    wasm.asyncify_start_rewind(stack);
    suspend();
    // A rejected header, mismatched survey or v1 map may skip the read.
    if (candidate === 2) maps.delete(12);
    // A valid transfer may still be from a different survey. If Blood
    // rejected it, keep drawing and wait for an explicit retry.
    if (candidate > level) {
      if (candidate !== 6) maps.delete(layers[candidate][2]);
      unavailable(candidate);
    }
    extend();
    nextDraw = start + 1000 / 30;
    timer = setTimeout(draw, Math.max(0, nextDraw - performance.now()));
  } catch (error) {
    stop(error);
  }
}

// Published files are same-origin, have fixed decoded sizes and match
// the checked desktop release. Never install partial or unchecked bytes.
async function editionBytes(file, length, expected, signal) {
  const response = await fetch('./' + file, {
    signal, mode: 'same-origin', redirect: 'error', priority: file === 'strip.bin.gz' ? 'high' : 'auto'
  });
  if (!response.ok || !response.body) throw new Error('Missing city layer');
  return decodeEdition(response, file, length, expected, signal);
}

async function decodeEdition(response, file, length, expected, signal) {
  let stream = response.body;
  if (file.endsWith('.gz') && !response.headers.get('Content-Encoding')?.includes('gzip')) {
    stream = stream.pipeThrough(new DecompressionStream('gzip'));
  }
  const reader = stream.getReader();
  const bytes = new Uint8Array(length);
  let at = 0, yieldAfter = signal ? performance.now() + 8 : Infinity;
  try {
    while (true) {
      const chunk = await reader.read();
      if (signal && performance.now() >= yieldAfter) {
        await new Promise(resolve => setTimeout(resolve, 0));
        yieldAfter = performance.now() + 8;
      }
      if (signal?.aborted) throw new Error('Canceled edition');
      if (chunk.done) break;
      // Bound pathological fragmentation on bounded regional reads.
      if (signal && !chunk.value.length) throw new Error('Empty regional chunk');
      if (chunk.value.length > length - at) throw new Error('Oversize city layer');
      bytes.set(chunk.value, at);
      at += chunk.value.length;
    }
    if (at !== length) throw new Error('Incomplete city layer');
  } catch (error) {
    reader.cancel().catch(() => {});
    throw error;
  } finally {
    reader.releaseLock();
  }
  return checkedBytes(bytes, expected);
}

async function checkedBytes(bytes, expected) {
  const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  if (digest.length !== 32 || digest.some((n, i) => n !== parseInt(expected.slice(2 * i, 2 * i + 2), 16))) {
    throw new Error('Mismatched city layer');
  }
  return bytes;
}

// Local File objects only. Parts 69–75 are one matched edition, in order.
// Never put a selected name, byte or diagnostic into a request or UI message.
const householdFiles = [
  ['neighborhood-trips.bin', 47619388, 'd8f90904f804b0bcc31dd05a28275d9d83919b0ca60dbb239d9588130dda7907'],
  ['neighborhood-places.bin', 58472, '75b15e937ad92031b733631999bb4bb8ce852cf955e65b5cceef61d5ec7a6d56'],
  ['county-home.bin', 64304, '37d370ef5282dd6e2a39909aed073691ef6e1ed605c5895decf3e95b4604aa85'],
  ['county-errands.bin', 3712, '7d76f8d88b262311a3a93a66b0b2561a6a879d18a473be275787a8ae3fc0f236'],
  ['district-visits.bin', 26936, '0f850b0c84811803e1ff60a54513bccb95f35656242642d4e797cb51b61bdc4b'],
  ['resident-homes.bin', 768, 'b2cf1a689cf4fd955d4ff9d095162750bdb67c9d4e0ac47691ccb5c8eb869c36'],
  ['resident-passage.bin', 6032, 'ba22af5820708d7dedf656b1509aa5c2eb65bfce177f2eac0555bf836fae588d'],
];
let householdState, householdBatch, householdReserved = false;

function householdStatus(state) {
  householdState = state;
  postMessage({ type: 'households', state });
}

async function importHouseholds(files) {
  // One edition per worker. Never start a second large read or replace
  // an in-flight registration. A rejected batch may be retried.
  if (householdState === 'ready' || householdState === 'checking') {
    householdStatus(householdState);
    return;
  }
  householdStatus('checking');
  try {
    if (!Array.isArray(files) || files.length !== householdFiles.length) throw new Error();
    const selected = new Map(files.map(file => [file.name, file]));
    for (const [name, size] of householdFiles) {
      const file = selected.get(name);
      if (!(file instanceof File) || file.size !== size) throw new Error();
    }
    const batch = new Map();
    // Check the small companions first, one at a time. Publish atomically
    // only after the last digest, including the large route file, matches.
    for (let i = householdFiles.length - 1; i >= 0; i--) {
      const [name, size, hash] = householdFiles[i];
      const bytes = new Uint8Array(await selected.get(name).arrayBuffer());
      if (bytes.length !== size) throw new Error();
      batch.set(69 + i, await checkedBytes(bytes, hash));
      if (failed) return;
    }
    householdBatch = batch;
  } catch {
    if (!failed) householdStatus('error');
  }
}

// Blood polls 69 on ordinary ticks. Zero-length reads report sizes without
// consuming bytes. Only the bridge can acknowledge a registered fleet.
function householdData(part, pointer, length) {
  if (!householdBatch || transferring) return 0;
  if (part === 76 || part === 77) {
    if (length !== 0) return 0;
    const ready = part === 76 && householdBatch.size === 0;
    householdBatch = undefined;
    householdStatus(ready ? 'ready' : 'error');
    return +(ready || part === 77);
  }
  const bytes = householdBatch.get(part);
  if (!bytes) return 0;
  // A premature selection gets a size probe and a rejection from Blood,
  // without growing memory. Also handle a read on the publication tick
  // before the first level 6 frame has reached vegas_web_present.
  if (length === 0 && level < 6) return bytes.length;
  // Reserve once for routes, driver and calendar indexes, county register
  // and frame history. No other travel or zoom reservations are changed.
  if (!householdReserved) {
    const extra = 128 * MiB;
    if (!reserveBytes(wasm.memory.buffer.byteLength + extra)) {
      householdBatch = undefined;
      householdStatus('error');
      return 0;
    }
    householdReserved = true;
  }
  if (length === 0) return bytes.length;
  if (length !== bytes.length || (pointer >>> 0) > wasm.memory.buffer.byteLength - length) return 0;
  new Uint8Array(wasm.memory.buffer, pointer >>> 0, length).set(bytes);
  householdBatch.delete(part);
  return 1;
}

// Public ASCII show only. Blood probes file 14 on startup and on regular
// frames. A late delivery must never restart a link or replace local LEDs.
async function loadBepis() {
  const job = bepisFetch = new AbortController();
  const timeout = setTimeout(() => job.abort(), 60000);
  try {
    const bytes = await editionBytes('bepis.txt.gz', 10205966,
      'd4be7b3fe34fbd5a785982c9e34bf993247daefda946d90a0481f6e9f971588b', job.signal);
    if (!failed && !job.signal.aborted && bepisFetch === job) {
      maps.set(14, bytes);
      postMessage({ type: 'bepis' });
    }
  } catch {
    // Absent, interrupted or unverified shows leave the usual program intact.
    job.abort();
  } finally {
    clearTimeout(timeout);
    if (bepisFetch === job) bepisFetch = undefined;
  }
}

async function loadStrip(signal) {
  const bytes = await editionBytes('strip.bin.gz', 8519680,
    '7da84bb022b871ec34c122495a11ea7492b2ff4504a0c0ddf4a54fb297486ca3', signal);
  const plane = 1280 * 832;
  const pixels = new Uint32Array(bytes.buffer);
  artwork = [pixels.subarray(0, plane), pixels.subarray(plane)];
  imageSource = 'city1';
}

async function loadTimetable(signal) {
  try {
    const bytes = await editionBytes('deuce.json', 60097,
      '27a9dff9511b168e3b19b031b7e1e7ff27112c11e3e7cb48b1ebc0e3d891e40a', signal);
    // Blood may already have consumed the user's own timetable.
    if (!signal.aborted && !failed && !localTimetable) maps.set(6, bytes);
  } catch { /* An unavailable timetable must not block the city. */ }
}

function loadCityHomes(signal) {
  if (cityAdvertised()) return loadCityLayer('city-homes', cityFile, 57, signal);
}
function loadCityPavement(signal) {
  if (pavementAdvertised()) return loadCityLayer('city-pavement', pavementFile, 58, signal);
}
function loadCityGround(signal) {
  if (groundAdvertised()) return loadCityLayer('city-ground', groundFile, 59, signal);
}
async function loadCityLayer(name, pin, part, signal) {
  const file = name + '-' + pin.sha256 + '/' + name + '.bin.gz';
  try {
    const response = await fetch('./' + file, {
      signal, mode: 'same-origin', credentials: 'omit', redirect: 'error', referrerPolicy: 'no-referrer'
    });
    if (signal.aborted || response.status !== 200 || !response.body) {
      response.body?.cancel().catch(() => {});
      return;
    }
    const bytes = await decodeEdition(response, file, pin.bytes, pin.sha256, signal);
    if (!signal.aborted) maps.set(part, bytes);
  } catch { /* The original city stays usable offline or after a failed validation. */ }
}

async function start(canvas, edition, linked) {
  screen = canvas?.getContext('2d', { alpha: false });
  if (canvas && !screen) throw new Error('City canvas unavailable.');
  const code = priorStreets ? './vegas.wasm?v=20261228f&bridge=68'
    : groundAdvertised() || pavementAdvertised() ? './vegas.wasm?v=20261229v'
    : cityAdvertised() || colorsAdvertised() ? './vegas.wasm?v=20261229i'
    : infillAdvertised() ? './vegas.wasm?v=20261229h'
    : streetAdvertised() ? './vegas.wasm?v=20261229a'
    : detailAdvertised() ? './vegas.wasm?v=20261228e'
    : offerRim && offeredHomes === 'lots-' + nextLots.sha256 ? './vegas.wasm?v=20261228d'
    : offerRim ? './vegas.wasm?v=20261228c' : './vegas.wasm';
  // Start all mandatory transfers before optional surveys and playback.
  const core = new AbortController();
  const loadCode = fetch(releasePath(code, buildRevision), { signal: core.signal, priority: 'high' }).then(async response => {
    if (!response.ok) throw new Error('Unable to load Blood.');
    if (WebAssembly.instantiateStreaming && response.headers?.get('Content-Type') === 'application/wasm') {
      return WebAssembly.instantiateStreaming(response, { env });
    }
    return WebAssembly.instantiate(await response.arrayBuffer(), { env });
  });
  const required = Promise.all([loadCode, loadStrip(core.signal), readLayer(1, core.signal)]);
  const optional = new AbortController();
  const sunlight = readLayer(0, optional.signal).catch(() => {});
  const streets = Promise.all([loadCityHomes(optional.signal), loadCityPavement(optional.signal), loadCityGround(optional.signal)]);
  const bus = edition === 'city1' ? loadTimetable(optional.signal) : Promise.resolve();
  const show = edition === 'city1' || edition === 'bepis' ? loadBepis() : null;
  const [{ instance }] = await required.catch(error => {
    core.abort();
    optional.abort();
    throw error;
  });
  // Solar and city materials are read once. Only a linked scene needs
  // the timetable and ASCII show on its first tick. Both can arrive late.
  let grace;
  const deadline = new Promise(resolve => {
    grace = setTimeout(() => { optional.abort(); resolve(); }, 2500);
  });
  await Promise.all([sunlight, Promise.race([streets, deadline]),
    linked && Promise.race([Promise.all([show, bus]), deadline])]);
  bus.then(() => clearTimeout(grace));
  wasm = instance.exports;
  wasm.__wasm_call_ctors?.();
  const bytes = 512 * 1024;
  stack = wasm.blood_alloc(bytes, 16) >>> 0;
  if (!stack) throw new Error('No memory for the city.');
  new Uint32Array(wasm.memory.buffer, stack, 2).set([stack + 8, stack + bytes]);
  suspend();
  // An older bridge or an unregistered map cannot keep these bytes.
  maps.delete(57);
  maps.delete(58);
  maps.delete(59);
  if (!supportsRegion) wantRegion = false;
  running = true;
  draw();
}

self.onmessage = ({ data }) => {
  if (failed) return;
  switch (data.type) {
    case 'start':
      offerRegion = data.region === '20261228b';
      offerRim = offerRegion && data.supplements === '20261228c';
      offeredHomes = data.lots;
      offeredDetails = data.details;
      priorStreets = offerRegion && !data.streets && !data.build &&
        (data.priorStreets === true || self.location?.search === '?v=20261228f');
      offeredStreets = data.streets;
      reliefPacked = offerRim && (data.relief === 'd2' || data.relief === 'd2b1' || data.relief === 'd3b1'
        ? data.relief : data.relief === 'd1');
      offeredInfill = data.infill;
      offeredColors = data.roofs;
      offeredCity = data.cityHomes;
      offeredPavement = data.cityPavement;
      offeredGround = data.cityGround;
      buildRevision = data.build;
      if (typeof data.observations === 'string' && /^[0-9a-f]{64}:[0-9a-f]{64}$/.test(data.observations)) {
        historyFiles = data.observations.split(':');
        gaugeOffered = data.wash === gaugeDigest;
      }
      hidden = data.hidden;
      start(data.canvas, data.edition, !!data.view).catch(stop);
      beginView(data.view);
      break;
    case 'visibility':
      hidden = data.hidden;
      if (hidden) cancelWeather();
      clearTimeout(timer);
      if (running && !hidden) draw();
      break;
    case 'grid':
      if (historyFiles && Number.isSafeInteger(data.revision) && data.revision > gridRevision) {
        gridRevision = data.revision;
        stageGrid(data.grid);
      }
      break;
    case 'weather':
      cancelWeather();
      maps.delete(10);
      weatherDelivery = 0;
      weatherOptIn = data.enabled === true ? ++weatherGeneration : 0;
      break;
    case 'view':
      stageGrid(null);
      beginView(data.view);
      // The active download can finish and stay useful. Do not start
      // further sheets for a canceled jump or restore its camera.
      if (!data.view) {
        requested = Math.max(level, 1);
        cancelRegion();
      }
      break;
    case 'input':
      if (data.event[0] === 4 || data.event[0] === 6) stageGrid(null);
      // Zoom does not change the selected place or clock. Keep both the
      // pending bookmark and its in-flight station/grid archive.
      if (data.event[0] !== 7) {
        cancelHistory();
        replay = undefined;
      }
      // A drag provides its full displacement, so only its latest sample is needed.
      if (data.event[0] === 2 && events.at(-1)?.[0] === 2) events.pop();
      events.push(data.event);
      break;
    case 'layers':
      if (data.count === 6) {
        if (!offerRegion || (running && !supportsRegion) || data.region !== true || level === 6 || incoming === 6) break;
        wantRegion = true;
      } else if (Number.isInteger(data.count) && data.count >= 1 && data.count < layers.length) {
        requested = Math.max(requested, data.count);
      } else break;
      extend();
      break;
    case 'households':
      importHouseholds(data.files);
      break;
    case 'timetable':
      localTimetable = true;
      maps.set(6, data.bytes);
      break;
    case 'leds':
      maps.set(5, data.bytes);
      break;
    case 'wall':
      if ((data.part === 7 || data.part === 8) && data.bytes.length >= 20 &&
          data.bytes.length <= 32 * 1024 * 1024) maps.set(data.part, data.bytes);
      break;
  }
};
