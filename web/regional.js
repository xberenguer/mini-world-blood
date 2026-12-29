'use strict';
// Transport only. Every station, cloud, wind and replay decision runs
// in the same Blood code as the native viewer. No stored preferences,
// no geolocation and no transfer of the camera or any selected file.
function weatherControl({online, redraw, button, status, file, pick, createGridWorker}) {
  const stations = 'LAX,SMO,CQT,VNY,BUR,LGB,HHR,FUL,SNA,ONT,POC,RAL,SBD,RIV,EMT,CNO,VCV,DAG,BYS,EDW,PMD,L35,TOA,AJO,CCB,WHP,SLI,HND,LAS,VGT,LSV,BVU'.split(',');
  const fields = 'skyc1,skyc2,skyc3,skyc4,skyl1,skyl2,skyl3,skyl4,wxcodes,sknt,drct,gust,tmpf,vsby,p01i'.split(',');
  const cap = 524288, day = 86400000, refresh = 900000;
  const cache = new Map();
  let enabled = false, local = false, serial = 0, requested, delivered, transfer;
  let waiting, active, failure = '', nextRequest = 0;
  const grid = online && typeof weatherGrid === 'function' ? weatherGrid({createGridWorker,
    change:() => {serial++; redraw();}}) : null;
  const utc = time => new Date(time).toISOString().slice(0,16)+'Z';
  function endpoint(key) {
    const url = new URL('https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py');
    url.searchParams.set('station', stations.join(','));
    for (const field of fields) url.searchParams.append('data', field);
    const params = {sts:utc(key-5400000),ets:utc(key+day),tz:'Etc/UTC',
      format:'onlycomma',latlon:'no',elev:'no',missing:'M',trace:'T',direct:'no',report_type:'3,4'};
    for (const [name,value] of Object.entries(params)) url.searchParams.set(name,value);
    return url;
  }
  function label(text, detail = '') {
    if (status.textContent !== text) status.textContent = text;
    status.hidden = !text;
    status.title = detail;
  }
  function invalidate() {
    clearTimeout(waiting);
    waiting = undefined;
    active?.abort();
    active = undefined;
    requested = undefined;
    failure = '';
    serial++;
  }
  function deliver(key,bytes) {
    delivered = key;
    transfer = bytes || null;
    serial++;
    redraw();
  }
  function dispose() {
    invalidate();
    grid?.stop();
    cache.clear();
    enabled = local = false;
    transfer = delivered = undefined;
  }
  function reset() {
    dispose();
    button.setAttribute('aria-pressed','false');
    label('');
    deliver(undefined,null);
  }
  async function download(key) {
    waiting = undefined;
    if (key !== requested || !enabled || local || document.hidden) return;
    const job = active = new AbortController();
    const timeout = setTimeout(() => job.abort(),18000);
    nextRequest = Date.now()+12000;
    try {
      const response = await fetch(endpoint(key), {signal:job.signal, mode:'cors',
        credentials:'omit', redirect:'error', referrerPolicy:'no-referrer', cache:'no-store'});
      if (response.status === 429) {
        const retry = Number(response.headers.get('retry-after'));
        nextRequest = Date.now()+1000*Math.max(120,Number.isFinite(retry) ? retry : 0);
        throw new Error('Weather service busy');
      }
      if (!response.ok || !response.body) throw new Error('Weather unavailable');
      const buf = new Uint8Array(cap);
      const stream = response.body.getReader();
      let count = 0;
      while (true) {
        const {done,value} = await stream.read();
        if (done) break;
        if (count+value.length>cap) {
          await stream.cancel();
          throw new Error('Report too large');
        }
        buf.set(value,count);
        count+=value.length;
      }
      if (!count) throw new Error('No reports');
      if (job !== active || key !== requested) return;
      const record = {bytes:buf.slice(0,count),time:Date.now()};
      cache.set(key,record);
      if (cache.size>3) cache.delete(cache.keys().next().value);
      failure = '';
      deliver(key,record.bytes);
    } catch (error) {
      if (job !== active) return;
      failure = error.name==='AbortError' ? 'Iowa timed out' : 'Iowa unavailable';
      if (error.message==='Weather service busy') failure = 'Iowa busy';
      serial++;
      redraw();
      nextRequest = Math.max(nextRequest,Date.now()+120000);
    } finally {
      clearTimeout(timeout);
      if (active===job) active = undefined;
    }
  }
  function follow(ms,live=false) {
    if (!online || !enabled || local || document.hidden || !Number.isFinite(ms)) return;
    grid?.follow(ms,live);
    const key = Math.floor(ms/day)*day;
    const row = cache.get(key);
    const now = Date.now();
    if (key !== requested) {
      invalidate();
      requested = key;
      if (key !== delivered && ms <= now) deliver(key,row?.bytes);
    }
    if (ms > now) {
      if (active || waiting !== undefined) { invalidate(); requested = key; }
      if (delivered!==undefined) deliver(undefined,null);
      label('Future observations unavailable');
      return;
    }
    if (row && delivered!==key) deliver(key,row.bytes);
    if (row && (row.time>key+day+5400000 || now-row.time<refresh)) return;
    if (active || waiting!==undefined || (failure && now<nextRequest)) return;
    failure = '';
    if (!row) label('Loading NOAA + Iowa…');
    waiting = setTimeout(() => download(key),Math.max(450,nextRequest-now));
  }
  function seek() {
    if (!online || !enabled || local) return;
    invalidate();
    grid?.seek();
    delivered = undefined;
    transfer = null;
    label('Loading NOAA + Iowa…');
  }
  function command(ms, live = false) {
    follow(ms,live);
    const reports = transfer;
    transfer = undefined;
    return {reports,grid:grid?.take(),version:serial};
  }
  // Blood has already selected one reading and rejected mismatched clocks.
  // Never imply the thermometer is on the road or in a radar pixel.
  function airLabel(t,ms,station,index,metres,age,state) {
    if (state<=0 || !t || t.length!==4 || !t.every(Number.isInteger)) return;
    const [site,tenths,distance,seconds]=t;
    if (distance<0 || seconds<0 || tenths===-9999) return;
    const scan=site===stations.length;
    if (scan) {
      if (!local || delivered!=='archive' || state!==2 || seconds>=3600) return;
    } else if (!station || site!==index || metres!==distance || age!==Math.floor(seconds/60) || seconds>5400) return;
    const at=(Math.floor(ms/1000)-seconds)*1000;
    const f=(tenths/10).toFixed(1)+' °F';
    const c=((tenths/10-32)*5/9).toFixed(1)+' °C';
    const range=(distance/1000).toFixed(1)+' km';
    const name=scan ? 'Shadow Mtns' : station;
    const source=scan ? ' (USDA SCAN 2186, 3,580 ft)' : '';
    const end=scan ? ' Reading expires at '+utc(at+3600000)+'.' : '';
    return {short:name+' '+f, value:f, range, scan,
      detail:'Station air at '+name+source+', '+range+' away, '+f+' ('+c+') at '+utc(at)+'.'+end};
  }
  function show({ms,weather,version,temperature}) {
    if (!enabled || version!==serial || !weather) return;
    if (!local && ms>Date.now()) return;
    const [state,index,metres,age,cloud,rain,snow,mist,thunder,total,rate,cover,top,radar,satellite] = weather;
    const station = state>0 && age>=0 && stations[index] || '';
    const measured = rate>=0 || cover>=0;
    const air = airLabel(temperature,ms,station,index,metres,age,state);
    function reading(text,detail,hasStation=false) {
      if (!air) return label(text,detail);
      const note=hasStation && !air.scan ? air.value : air.short;
      label(text+' · '+note,detail+' '+air.detail);
    }
    const remote = !local && grid?.state();
    const stationsBusy = active || waiting!==undefined;
    if (!station && !measured) {
      if (local) {
        if (air) return label(air.short+' · '+air.range,air.detail+' No airport, radar or cloud reading here.');
        if (state===0) return;
        if (state===-1) return label('No usable reports','Check the date or choose a regional weather CSV.');
        return label(total ? 'No nearby report' : state===2 ? 'Outside the replay dates' : 'No reports at this time');
      }
      const loading = remote?.message==='Loading NOAA';
      const gridStatus = remote?.message || 'No NOAA reading';
      const stationStatus = stationsBusy ? 'Loading Iowa' : failure || (total ? 'No station nearby' : 'No Iowa report');
      const status = loading && stationsBusy ? 'Loading NOAA + Iowa…' :
        !loading && !stationsBusy && failure ? 'NOAA + Iowa unavailable' :
        gridStatus+' · '+stationStatus;
      return label(status,gridStatus+'. '+stationStatus+'. Turn Weather off to cancel.');
    }
    const kind = thunder>=80 ? 'Thunder' : snow>=20 ? 'Snow' :
      rain>=215 ? 'Heavy rain' : rain>=113 ? 'Rain' : rain>=24 ? 'Light rain' : rate>0 ? 'Precipitation' :
      mist>160 ? 'Fog' : mist>64 ? 'Mist' : cloud>1840 ? 'Overcast' :
      cloud>=1024 ? 'Cloudy' : cloud>0 ? 'Partly cloudy' :
      'No rain reported';
    const details = ['Estimated at the viewer location.'];
    if (remote?.observation && measured) details.push(remote.observation.live ?
      'Published NOAA observations available at the requested time.' :
      'Retrospective NOAA observations can include later publications.');
    if (rate>=0) details.push('NOAA MRMS precipitation estimate '+(rate/100).toFixed(2)+' mm/h, '+radar+' s old.');
    else details.push('No radar estimate at this location.');
    if (cover>=0) details.push('GOES-West nearby cloud cover '+cover+'%'+
      (top>=0 ? ', cloud top '+(top/1000).toFixed(1)+' km' : '')+', '+satellite+' s old.');
    else details.push('Cloud shapes are simulated.');
    if (remote?.message) details.push(remote.message+'.');
    if (station) details.push('Closest report '+station+' was '+(metres/1000).toFixed(1)+' km away, '+age+
      ' min before the selected time. Source '+(state===2?'bundled Iowa Environmental Mesonet archive':
        local?'local file':'Iowa Environmental Mesonet')+'.');
    else if (remote) details.push((stationsBusy ? 'Loading Iowa State reports' :
      failure || 'No local Iowa State station report')+'.');
    const measure = rate>0 ? (rate/100).toFixed(2)+' mm/h' : cover>=0 ? cover+'% cloud' :
      rate===0 ? '0 mm/h' : age+' min';
    if (remote) {
      const source = rate>=0 && cover>=0 ? 'NOAA' : rate>=0 ? 'Radar' : cover>=0 ? 'GOES' : '';
      if (!source) return reading('Station only · '+station+' · '+kind,details.join(' '),true);
      return reading(source+(station ? ' + '+station : ' only')+' · '+measure,details.join(' '),true);
    }
    if (!station && rate<0) return reading('GOES · '+measure+' · Radar unavailable',details.join(' '));
    reading((measured ? 'NOAA' : station)+' · '+kind+' · '+measure,details.join(' '),!measured);
  }
  function archive() {
    invalidate();
    grid?.stop();
    enabled = local = true;
    button.setAttribute('aria-pressed','true');
    label('Opening weather replay…');
    deliver('archive','archive');
  }
  function enable() {
    if (!online) return file.click();
    invalidate();
    grid?.seek();
    local = false;
    enabled = true;
    label('Loading NOAA + Iowa…',button.title);
    button.setAttribute('aria-pressed','true');
    redraw();
  }
  button.title = online ? 'Load NOAA radar and cloud observations plus Iowa State station reports for this time (about 1 MB). Click again to turn off.' :
    'Choose a local regional weather CSV. No network access.';
  if (online) button.setAttribute('aria-label','Weather. '+button.title);
  button.onclick = () => enabled ? reset() : enable();
  pick.onclick = () => file.click();
  file.onchange = async () => {
    const source = file.files?.[0];
    file.value = '';
    if (!source) return;
    if (!source.size || source.size>cap) return label('Choose a CSV up to 512 KiB');
    invalidate();
    grid?.stop();
    local = true;
    label('Opening station file…');
    deliver(undefined,null);
    const version = serial;
    try {
      const bytes = new Uint8Array(await source.arrayBuffer());
      if (version!==serial) return;
      enabled = local = true;
      button.setAttribute('aria-pressed','true');
      deliver('file',bytes);
    } catch {
      if (version===serial) label('Unable to read this file');
    }
  };
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      grid?.cancel();
      if (waiting!==undefined || active) invalidate();
    }
    else if (!document.hidden && enabled) redraw();
  });
  const note = 'Weather requests NOAA radar and cloud data (about 1 MB) and Iowa State station reports for the selected time. '+
    'These services see your IP address and the requested dates. No camera position, device location or files are sent. '+
    'With the clock running, NOAA checks every five scene minutes and stations every 15 minutes. '+
    'Fast playback can outrun the available measurements. '+
    'Some readings can be missing. Past observations can include later publications. '+
    'Click Weather again to stop. Bundled replays and local CSV files work offline.';
  return {command,show,enable,archive,reset,seek,follow,dispose,note,isArchive:()=>delivered==='archive'};
}
