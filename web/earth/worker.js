'use strict';
// The worker moves only clocks, gestures and complete frames across the
// boundary. Blood owns geography, surface sampling, light and every glyph.
const sizes = [0,58321092,8306464,492064,7865376,3264068,12288068,6303814,231596235,58320068];
const reliefDigest = "4b1cfc66afb3cf18c9f75534afe2228c091891b48ae6457a591941a7d7b21ae0";
const detailDigest = "39c8dd6d2d246b55f56c6714d7cf7bc1399efc3a3efc33c362477a99d0c07968";
let wasm, stack, layers, current, display, started, stopped = false;
const env = {
  earth_web_read(part, pointer, length) {
    if (part===10 && length===0) return bandMask() ? (generation<<2)|bandMask() : 0;
    if (part>=0x10000000) return readBand(part,pointer,length);
    if (part===8 && length===0) return current?.period?.length || 0;
    if ((part===7 || part===9 || part===11 || part===12 || part===13) && length===0) return layers[part] ? 1 : 0;
    const field = part===4 ? 'model' : part===5 ? 'fine' : part===6 ? 'west' : part===8 ? 'period' : null;
    const bytes = field ? current?.[field] : layers[part];
    if (!bytes || length !== bytes.length) return 0;
    new Uint8Array(wasm.memory.buffer,pointer,length).set(bytes);
    if (field) current[field] = null;
    else layers[part] = null;
    return 1;
  },
  earth_web_step(pointer, length) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (length !== 197 || !current) return 0;
    const {ms,weather,draft,commands,model,fine,west} = current;
    if (commands.length > 32 || commands.some(c => c.length !== 6)) return 0;
    new Int32Array(wasm.memory.buffer,pointer,length).set([
      Math.floor(ms/86400000),ms%86400000,+weather|(model ? 4 : 0)|(fine ? 8 : 0)|(west ? 16 : 0)|(current.refresh ? 32 : 0),
      +draft,commands.length,...commands.flat()
    ]);
    return 1;
  },
  earth_web_show(pointer, length, lat, lon, alt, east, north, vegasX, vegasY, weather, goes) {
    if (length !== 2560*1664) throw new Error('Invalid Earth projection.');
    const rgba = new Uint8ClampedArray(wasm.memory.buffer,pointer,4*length);
    const {ms,draft} = current;
    previousPose = [lat,lon,alt];
    const info = {kind:'frame',ms,draft,detail:detailState,lat,lon,alt,east,north,vegasX,vegasY,weather,goes};
    if (display) display.putImageData(new ImageData(rgba,2560,1664),0,0);
    else info.bytes = rgba.slice();
    info.elapsed = performance.now()-started;
    postMessage(info,info.bytes ? [info.bytes.buffer] : []);
  }
};

function resume() {
  const result = wasm.earth_web_run();
  if (wasm.asyncify_get_state() !== 1) {
    throw new Error(result === 1 ? 'Invalid Earth survey.' :
      result === 2 ? 'Invalid cloud records.' : 'Could not draw Earth.');
  }
  wasm.asyncify_stop_unwind();
}

// Invert assemble.planes before the complete SHA-256 and EAR1 checks.
// Each raster index has 12 monthly palette entries and four other bytes.
function unpackEarth(bytes) {
  const cells = 2700*1350;
  if (bytes.length !== 1088+16*cells+4 ||
      new DataView(bytes.buffer,bytes.byteOffset).getUint32(0,true) !== 0x31524145) {
    throw new Error('Invalid Earth header.');
  }
  const out = new Uint8Array(bytes.length);
  out.set(bytes.subarray(0,1088));
  out.set(bytes.subarray(-4),bytes.length-4);
  let height = 0;
  for (let i=1088, pos=1088; i<1088+cells; i++,pos+=16) {
    let month = 0;
    for (let k=0; k<12; k++) out[pos+k] = (month ^= bytes[i+k*cells]);
    out[pos+12] = bytes[i+12*cells];
    const code = bytes[i+13*cells] | bytes[i+14*cells]<<8;
    height = (height+((code>>>1)^-(code&1)))&65535;
    out[pos+13] = height;
    out[pos+14] = height>>>8;
    out[pos+15] = bytes[i+15*cells];
  }
  return out;
}

async function decode({size,digest,href,bytes},index,signal) {
  if (!Number.isSafeInteger(size) || !/^[0-9a-f]{64}$/.test(digest) ||
      (index===-1 ? size < 2082988 || size > 9396224 :
       index ? size !== sizes[index] : size < 8 || size > 4*1024*1024)) {
    throw new Error('Invalid data manifest.');
  }
  let stream;
  if (href) {
    const url = new URL(href);
    if (!index || bytes || !/^https?:$/.test(url.protocol) || !/\/[0-9a-f]{64}\.gz$/.test(url.pathname) ||
        url.search || url.hash) throw new Error('Invalid grid request.');
    const response = await fetch(url,{mode:'same-origin',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal});
    if (!response.ok || !response.body) throw new Error('Could not load a grid.');
    stream = response.body;
    // A server may declare Content-Encoding and let the browser inflate.
    if (!response.headers.get('Content-Encoding')?.includes('gzip')) {
      stream = stream.pipeThrough(new DecompressionStream('gzip'));
    }
  } else {
    stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  }
  const reader = stream.getReader(), out = new Uint8Array(size);
  let pos = 0;
  for (;;) {
    const {value,done} = await reader.read();
    if (done) break;
    if (pos + value.length > size) {
      await reader.cancel();
      throw new Error('Grid exceeds its expected size.');
    }
    out.set(value,pos);
    pos += value.length;
  }
  if (pos !== size) throw new Error('Incomplete grid.');
  const raw = index === 1 ? unpackEarth(out) : out;
  return checked(raw,digest);
}

async function checked(raw,digest) {
  const sha = await crypto.subtle.digest('SHA-256',raw);
  const hex = Array.from(new Uint8Array(sha),v => v.toString(16).padStart(2,'0')).join('');
  if (digest !== hex) throw new Error('Grid verification failed.');
  return raw;
}

// The index is only for the menu and picking a file. Blood selects and
// verifies the actual observation again, including the exact UTC limits.
const historyHours = new Map();
let loadedHour = 0;
function historyIndex(hours) {
  if (!hours || hours.length===0) return [];
  const pinned = [];
  let previous = 0;
  try {
    if (!Array.isArray(hours) || hours.length!==57) throw Error();
    for (const file of hours) {
      const {hour,records,size}=file;
      if (!Number.isSafeInteger(hour) || hour%3600 || hour<=previous || hour>=4102444800 ||
          !Array.isArray(records) || !records.length || records.length>8 ||
          size!==1038240+1044748*records.length) throw Error();
      for (const row of records) {
        if (!Array.isArray(row) || row.length!==6 || !row.every(Number.isSafeInteger)) throw Error();
        const [at,observed,arrival,cycle,posted,received]=row;
        if (at<=previous || at<hour || at>=hour+3600 || cycle<=0 || cycle>posted ||
            posted>at || observed>at || at-observed>1200 || arrival<observed ||
            (arrival>at ? received<arrival || received>=4102444800 : received!==0)) throw Error();
        previous=at;
        pinned.push({ms:at*1000,observed,arrival,valid:hour,cycle,posted,received});
      }
      historyHours.set(hour,file);
    }
    if (pinned.length!==96) throw Error();
    return pinned;
  } catch {
    historyHours.clear();
    return [];
  }
}

// Verify the menu clocks against the exact bytes before attributing a scan.
function matchesIndex(bytes,{hour,records}) {
  const d = new DataView(bytes.buffer,bytes.byteOffset,bytes.length);
  const uint = p=>d.getUint32(p,true);
  return records.every(([at,observed,arrival,cycle,posted,received],i)=>{
    const g=1038240+i*1044748, b=g+68;
    return uint(g+32)===at && uint(g+36)===hour && uint(g+44)===cycle && uint(g+48)===posted &&
      uint(b+32)===at && uint(b+36)===observed && uint(b+48)===arrival &&
      (!received || uint(b+56)===received);
  });
}

async function selectHour(data) {
  const hour=Math.floor(data.ms/3600000)*3600, file=historyHours.get(hour);
  if (!file || data.ms<file.records[0][0]*1000) return;
  if (+data.weather===2 && !file.records.some(row=>row[0]*1000===data.ms)) return;
  data.weather=3;
  if (loadedHour===hour) return;
  loadedHour=0;
  data.refresh=true;
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),12000);
  try {
    const bytes=await decode(file,-1,controller.signal);
    if (matchesIndex(bytes,file)) {
      data.period=bytes;
      loadedHour=hour;
    }
  } catch {
    // An unavailable hour clears the previous one and leaves the map usable.
  } finally {
    clearTimeout(timer);
  }
}

// Only estimate whether a transfer is useful. Blood still computes the
// actual camera, footprint, colour and altitude blend. Do not start the
// extra survey on a global visit or make a gesture wait on a download.
let previousPose = [0,0,15600000], detailFile, detailFlight, detailState = 'none';
// Treat the two compressed city layers independently. Opening America
// never downloads either one. Start the regional fetch before the lens
// tips, then fetch the streets before the regional close-up. A rejected
// file leaves the other verified surveys available.
const cataloniaPins=[
  "1c8ddd95b46cf96662a85039241dad17c98a3c5d2cb9636e47981ad6ad86ee4a",
  "10fa1d84b9ff2c0b561d8fcbf5692649d85da8cbe8a18f4e643aa001accb37e9"
];
const catalonia=[];
async function selectBarcelona(data) {
  if (!catalonia.length) return;
  let [lat,lon,alt]=previousPose;
  for (const c of data.commands) {
    if (c[0]===1) [,lat,lon,alt]=c;
    else if (c[0]===2) alt=c[5];
  }
  const far=Math.abs(lat-41387000)>31000000 || Math.abs(lon-2170000)>40000000;
  if (far || alt>2800000) return;
  const pending=[];
  for (const sheet of catalonia) {
    const close=sheet.slot===12;
    if (sheet.done || (close && (alt>650000 || Math.abs(lat-41387000)>6000000 ||
        Math.abs(lon-2170000)>8000000))) continue;
    if (!sheet.loading) {
      const controller=new AbortController();
      const timer=setTimeout(()=>controller.abort(),45000);
      sheet.loading=decode(sheet.file,sheet.slot-4,controller.signal).then(raw=>{
        layers[sheet.slot]=raw;
        sheet.state='ready';
      },()=>{sheet.state='missing';}).finally(()=>{
        clearTimeout(timer);
        sheet.done=true;
        sheet.file=null;
        sheet.loading=null;
        postMessage({kind:'barcelona',slot:sheet.slot,state:sheet.state});
      });
    }
    if (!data.draft && alt<=(close ? 120000 : 1900000)) pending.push(sheet.loading);
  }
  await Promise.all(pending);
}

async function selectDetail(data) {
  if (!detailFile || detailState==='ready') return;
  let [lat,lon,alt] = previousPose;
  for (const c of data.commands) {
    if (c[0]===1) [,lat,lon,alt] = c;
    else if (c[0]===2) alt = c[5];
  }
  if (alt>=500000 || lat<29000000 || lat>41000000 || lon< -125000000 || lon> -109000000) return;
  if (!detailFlight) {
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(),8000);
    detailState = 'loading';
    detailFlight = decode(detailFile,6,controller.signal).then(raw=>{
      layers[9] = raw;
      detailState = 'ready';
    }).catch(()=>{
      detailState = 'missing';
    }).finally(()=>{
      clearTimeout(timer);
      detailFile = null;
      detailFlight = null;
    });
  }
  if (!data.draft && alt<320000) await detailFlight;
}

// User-selected Mojave survey files never leave this worker. Hash one at
// a time, then retain just the immutable File snapshots. Blood requests
// complete strips by offset and owns all projection and interpolation.
const bandPins = [
  [47893416,'9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511'],
  [98304064,'6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9']
];
const bands = [null,null];
let generation = 0, selection = 0, pending = Promise.resolve();
function bandMask() {
  return (bands[0] ? 1 : 0) | (bands[1] ? 2 : 0);
}
function bandStatus(state,changed=false) {
  if (changed) generation = (generation+1) & 0x1fffffff;
  postMessage({kind:'bands',mask:bandMask(),state,changed});
}

function chooseBands(files) {
  if (detailState!=='ready' || !Array.isArray(files)) return;
  const ticket = ++selection;
  if (!files.length) {
    bands.fill(null);
    return bandStatus('ready',true);
  }
  if (files.length>2 || typeof FileReaderSync!=='function') return bandStatus('invalid');
  bandStatus('checking');
  pending = pending.then(async () => {
    const additions = new Map();
    let rejected = false;
    for (const file of files) {
      if (selection!==ticket || stopped) return;
      try {
        const id = bandPins.findIndex(([size])=>file instanceof File && file.size===size);
        if (id<0 || additions.has(id)) throw new Error();
        const bytes = await file.arrayBuffer();
        if (bytes.byteLength!==file.size) throw new Error();
        await checked(new Uint8Array(bytes),bandPins[id][1]);
        additions.set(id,file);
      } catch {
        rejected = true;
      }
    }
    if (selection!==ticket || stopped) return;
    for (const [id,file] of additions) bands[id] = file;
    bandStatus(rejected ? 'invalid' : 'ready',additions.size>0);
  });
  return pending;
}

function readBand(part,pointer,length) {
  if (!Number.isSafeInteger(part) || !Number.isSafeInteger(pointer) ||
      !Number.isSafeInteger(length) || pointer<0 || length<=0 || length>36*32*7680*2) return 0;
  const id = Math.floor(part/0x10000000)-1;
  if (id<0 || id>1) return 0;
  const file = bands[id], offset = part-(id+1)*0x10000000;
  if (!file || offset+length>file.size || pointer+length>wasm.memory.buffer.byteLength) return 0;
  try {
    const bytes = new FileReaderSync().readAsArrayBuffer(file.slice(offset,offset+length));
    if (bytes.byteLength!==length) throw new Error();
    new Uint8Array(wasm.memory.buffer,pointer,length).set(new Uint8Array(bytes));
    return 1;
  } catch {
    // A local file can be moved or deleted after verification. Drop just
    // that layer and request a settled redraw using the remaining data.
    bands[id] = null;
    bandStatus('lost',true);
    return 0;
  }
}

// A manually selected supplement stays in this worker for this tab only.
// On failure the verified survey still renders and another file can be tried.
async function attachDetail(bytes) {
  if (detailState!=='missing' && detailState!=='local') return;
  try {
    if (!(bytes instanceof ArrayBuffer) || bytes.byteLength!==sizes[6]) throw new Error();
    layers[9] = await checked(new Uint8Array(bytes),detailDigest);
    detailState = 'ready';
  } catch {
    detailState = 'missing';
  }
  postMessage({kind:'detail',detail:detailState});
}

self.onmessage = async ({data}) => {
  if (stopped) return;
  try {
    if (data.kind === 'start') {
      const count = data.files.length;
      if (layers || ![2,3,5,6].includes(count)) throw new Error('Invalid Earth package.');
      layers = [];
      if (data.canvas) display = data.canvas.getContext('2d',{alpha:false});
      // An unavailable regional survey must not hide the cloud archive
      // or vice versa. The two optional groups have independent hashes.
      const end = count>=5 ? 5 : 2;
      const jobs = data.files.slice(0,end).map((file,index)=>decode(file,index));
      const optional = Promise.all(jobs.slice(2)).catch(() => []);
      const land = count===end ? null : decode(data.files[end],5).catch(() => null);
      const relief = data.relief?.digest===reliefDigest ? decode(data.relief,9).catch(()=>null) : null;
      const [module,earth,clouds,mojave,shores] =
        await Promise.all([jobs[0],jobs[1],optional,land,relief]);
      layers = [earth,...clouds];
      layers[7] = mojave;
      layers[13] = shores;
      for (const file of data.barcelona || []) {
        const slot=file.slot;
        if (![11,12].includes(slot) || file.digest!==cataloniaPins[slot-11] ||
            file.size!==sizes[slot-4] || catalonia.some(b=>b.slot===slot)) continue;
        catalonia.push({file,slot});
      }
      if (mojave) {
        if (data.detail?.size===sizes[6] && data.detail.digest===detailDigest) detailFile=data.detail;
        detailState=detailFile ? 'pending' : 'local';
      }
      const init = await WebAssembly.instantiate(module,{env});
      wasm = init.instance.exports;
      wasm.__wasm_call_ctors?.();
      const size = 512*1024;
      stack = wasm.blood_alloc(size,16) >>> 0;
      if (!stack) throw new Error('Unable to allocate the view.');
      new Uint32Array(wasm.memory.buffer,stack,2).set([stack+8,stack+size]);
      resume();
      // Read only acquisition and posting times for attribution, after
      // full-file verification and Blood's packet checks in resume().
      const pinned = clouds.length === 3 ? Array.from({length:clouds[1].length/61508},(_,index)=>{
        const start = 61508*index;
        const b = new DataView(clouds[1].buffer,clouds[1].byteOffset+start,64);
        const g = new DataView(clouds[0].buffer,clouds[0].byteOffset+index*1038308,64);
        return {ms:1000*b.getUint32(32,true),observed:b.getUint32(36,true),arrival:b.getUint32(48,true),
          valid:g.getUint32(36,true),cycle:g.getUint32(44,true),posted:g.getUint32(48,true)};
      }) : historyIndex(data.history);
      postMessage({kind:'ready',relief:!!shores,weather:pinned.length > 0,pinned,mojave:!!mojave,detail:detailState});
    } else if (data.kind === 'attach' && wasm) {
      await attachDetail(data.bytes);
    } else if (data.kind === 'bands' && wasm) {
      await chooseBands(data.files);
    } else if (data.kind === 'view' && wasm) {
      await Promise.all([selectBarcelona(data),selectDetail(data),data.weather && historyHours.size ? selectHour(data) : null]);
      current = data;
      started = performance.now();
      wasm.asyncify_start_rewind(stack);
      resume();
    }
  } catch (e) {
    stopped = true;
    postMessage({kind:'error',message:e.message});
  }
};
