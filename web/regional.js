'use strict';
// Transport only. Every station, cloud, wind and replay decision runs
// in the same Blood code as the native viewer. No stored preferences,
// no geolocation and no transfer of the camera or any selected file.
function weatherControl({online, redraw, button, status, file, pick}) {
  const stations = 'LAX,SMO,CQT,VNY,BUR,LGB,HHR,FUL,SNA,ONT,POC,RAL,SBD,RIV,EMT,CNO,VCV,DAG,BYS,EDW,PMD,L35,TOA,AJO,CCB,WHP,SLI,HND,LAS,VGT,LSV,BVU'.split(',');
  const fields = 'skyc1,skyc2,skyc3,skyc4,skyl1,skyl2,skyl3,skyl4,wxcodes,sknt,drct,gust,tmpf,vsby,p01i'.split(',');
  const cap = 524288, day = 86400000, refresh = 900000;
  const cache = new Map();
  let enabled = false, local = false, serial = 0, requested, delivered, transfer;
  let waiting, active, failure = '', nextRequest = 0;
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
  function reset() {
    invalidate();
    cache.clear();
    enabled = local = false;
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
      failure = error.name==='AbortError' ? 'Weather timed out' : 'Weather unavailable';
      if (error.message==='Weather service busy') failure = error.message;
      label(failure,'Turn weather off and on to try again. Existing reports expire after 90 minutes.');
      nextRequest = Math.max(nextRequest,Date.now()+120000);
    } finally {
      clearTimeout(timeout);
      if (active===job) active = undefined;
    }
  }
  function follow(ms) {
    if (!online || !enabled || local || document.hidden || !Number.isFinite(ms)) return;
    const key = Math.floor(ms/day)*day;
    const row = cache.get(key);
    const now = Date.now();
    if (key !== requested) {
      invalidate();
      requested = key;
      if (key !== delivered && ms <= now+60000) deliver(key,row?.bytes);
    }
    if (ms > now+60000) {
      if (active || waiting !== undefined) { invalidate(); requested = key; }
      if (delivered!==undefined) deliver(undefined,null);
      label('Future observations unavailable');
      return;
    }
    if (row && delivered!==key) deliver(key,row.bytes);
    if (row && (row.time>key+day+5400000 || now-row.time<refresh)) return;
    if (active || waiting!==undefined || (failure && now<nextRequest)) return;
    failure = '';
    if (!row) label('Loading weather…');
    waiting = setTimeout(() => download(key),Math.max(450,nextRequest-now));
  }
  function command(ms) {
    follow(ms);
    const reports = transfer;
    transfer = undefined;
    return {reports,version:serial};
  }
  function show({ms,weather,version}) {
    if (!enabled || version!==serial || !weather || failure) return;
    if (!local && ms>Date.now()+60000) return;
    const [state,index,metres,age,cloud,rain,snow,mist,thunder,total,rate,cover,top,radar,satellite] = weather;
    if (state===0) return;
    if (state===-1) return label('No usable reports','Check the date or choose a regional weather CSV.');
    const station = age>=0 && stations[index] || '';
    if (!station && rate<0 && cover<0) {
      return label(total ? 'No nearby report' : state===2 ? 'Outside the replay dates' : 'No reports at this time');
    }
    const kind = thunder>=80 ? 'Thunder' : snow>=20 ? 'Snow' :
      rain>=215 ? 'Heavy rain' : rain>=113 ? 'Rain' : rain>=24 ? 'Light rain' :
      mist>160 ? 'Fog' : mist>64 ? 'Mist' : cloud>1840 ? 'Overcast' :
      cloud>=1024 ? 'Cloudy' : cloud>0 ? 'Partly cloudy' : 'No rain reported';
    const details = ['Estimated at the viewer location.'];
    if (rate>=0) details.push('NOAA MRMS precipitation estimate '+(rate/100).toFixed(2)+' mm/h, '+radar+' s old.');
    if (cover>=0) details.push('GOES-West nearby cloud cover '+cover+'%'+
      (top>=0 ? ', cloud top '+(top/1000).toFixed(1)+' km' : '')+', '+satellite+' s old.');
    else details.push('Cloud shapes are simulated.');
    if (station) details.push('Closest report '+station+' was '+(metres/1000).toFixed(1)+' km away, '+age+
      ' min before the selected time. Source '+(state===2?'bundled Iowa Environmental Mesonet archive':
        local?'local file':'Iowa Environmental Mesonet')+'.');
    const source = (rate>=0 || cover>=0) ? 'NOAA' : station;
    const measure = rate>0 ? (rate/100).toFixed(2)+' mm/h' : cover>=0 ? cover+'% cloud' : age+' min';
    label(source+' · '+kind+' · '+measure,details.join(' '));
  }
  function archive() {
    invalidate();
    enabled = local = true;
    button.setAttribute('aria-pressed','true');
    label('Opening weather replay…');
    deliver('archive','archive');
  }
  function enable() {
    if (!online) return file.click();
    invalidate();
    local = false;
    enabled = true;
    button.setAttribute('aria-pressed','true');
    redraw();
  }
  button.title = online ? 'Use public weather reports from Iowa State for the selected date' :
    'Choose a local regional weather CSV. No network access.';
  button.onclick = () => enabled ? reset() : enable();
  pick.onclick = () => file.click();
  file.onchange = async () => {
    const source = file.files?.[0];
    file.value = '';
    if (!source) return;
    if (!source.size || source.size>cap) return label('Choose a CSV up to 512 KiB');
    invalidate();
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
    if (document.hidden && (waiting!==undefined || active)) invalidate();
    else if (!document.hidden && enabled) redraw();
  });
  return {command,show,enable,archive,reset,follow,isArchive:()=>delivered==='archive'};
}
