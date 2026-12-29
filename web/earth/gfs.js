'use strict';
// Transport decoder for one NOAA GFS field. GRIB2 templates 3.0, 4.0,
// 5.3 and 7.3 only, at 0.25 degrees with 0.1 percent precision. The
// weather clock, geographical interpolation and rendering stay in Blood.
const cells = 1440*721;
const firstCycle = Date.UTC(2021,2,22,12)/1000; // First instantaneous TCDC in GFS v16.
function requireGrid(condition) {
  if (!condition) throw new Error('Unexpected GFS field.');
}

function decodeCloud(b,cycle,lead) {
  const view = new DataView(b.buffer,b.byteOffset,b.length);
  const u16 = n=>view.getUint16(n);
  const u32 = n=>view.getUint32(n);
  const end = b.length-4;
  requireGrid(b.length>=214 && b.length<=2097152 && u32(0)===0x47524942 &&
    b[6]===0 && b[7]===2 && u32(8)===0 && u32(12)===b.length && u32(end)===0x37373737);
  for (const [i,section,len] of [[16,1,21],[37,3,72],[109,4,34],[143,5,49],[192,6,6],[198,7,end-198]]) {
    requireGrid(u32(i)===len && b[i+4]===section);
  }
  const ref = new Date(cycle*1000);
  requireGrid(u16(21)===7 && u16(28)===ref.getUTCFullYear() && b[30]===ref.getUTCMonth()+1 &&
    b[31]===ref.getUTCDate() && b[32]===ref.getUTCHours() && u16(33)===0);
  const g = 37;
  requireGrid(b[g+5]===0 && u32(g+6)===cells && u32(g+10)===0 && u32(g+30)===1440 &&
    u32(g+34)===721 && u32(g+38)===0 && u32(g+42)===0xffffffff &&
    u32(g+46)===90000000 && u32(g+50)===0 && u32(g+55)===0x80000000+90000000 &&
    u32(g+59)===359750000 && u32(g+63)===250000 && u32(g+67)===250000 && b[g+71]===0);
  const p = 109;
  // Whole-atmosphere total cloud cover, instantaneous for this UTC hour.
  // NCEP Table A identifies GFS analysis (81) and GFS forecast (96).
  requireGrid(u32(p+5)===0 && b[p+9]===6 && b[p+10]===1 && b[p+13]===(lead ? 96 : 81) &&
    b[p+17]===1 && u32(p+18)===lead && b[p+22]===10 && b[p+28]===255);
  const d = 143;
  requireGrid(u32(d+5)===cells && u16(d+9)===3 && u32(d+11)===0 && u16(d+15)===0 &&
    u16(d+17)===1 && b[d+20]===0 && b[d+21]===1 && b[d+22]===0 &&
    b[d+47]===2 && b[d+48]===2 && b[197]===255);
  const groups = u32(d+31), last = u32(d+42);
  const refBits=b[d+19], widthBits=b[d+36], lengthBits=b[d+46];
  requireGrid(groups>0 && groups<=131072 && last>0 && last<=cells &&
    refBits<=16 && widthBits<=8 && lengthBits<=16 && b[d+41]>0);
  const refs = 209;
  const widths = refs+Math.ceil(refBits*groups/8);
  const lengths = widths+Math.ceil(widthBits*groups/8);
  const start = lengths+Math.ceil(lengthBits*groups/8);
  requireGrid(start<=end);
  // Big-endian, most significant bit first. One read spans at most three
  // bytes. The final GRIB sentinel provides two harmless look-ahead bytes.
  function bits(bit,n) {
    const i=bit>>>3;
    const value=(b[i]<<16)|(b[i+1]<<8)|b[i+2];
    return (value>>>(24-n-(bit&7)))&((1<<n)-1);
  }
  const minimum = (u16(207)&32767)*(b[207]&128 ? -1 : 1);
  const data = new Uint8Array(cells);
  let count=0, bit=start*8, older=0, prior=0;
  for (let j=0; j<groups; j++) {
    const x = bits(refs*8+refBits*j,refBits);
    const width = b[d+35]+bits(widths*8+widthBits*j,widthBits);
    const n = j===groups-1 ? last : u32(d+37)+b[d+41]*bits(lengths*8+lengthBits*j,lengthBits);
    requireGrid(n>0 && count+n<=cells && width<=16 && bit+n*width<=8*end);
    for (let i=0; i<n; i++,count++,bit+=width) {
      const v = count<2 ? u16(203+2*count) : 2*prior-older+minimum+x+bits(bit,width);
      requireGrid(v>=0 && v<=1000);
      older=prior;
      prior=v;
      // GDAL's 0..360 to -180..180 row rotation, then round ties to even.
      const at = count%1440<720 ? count+720 : count-720;
      data[at] = (((v+5)/10)|0)-(v%20===5 ? 1 : 0);
    }
  }
  requireGrid(count===cells && Math.ceil(bit/8)===end);
  for (let i=1; i<1440; i++) requireGrid(data[0]===data[i] && data[cells-1440]===data[cells-1440+i]);
  return data;
}

// Index offsets identify one instantaneous field. Never download a complete
// forecast file, a level field, or a multi-hour average.
function record(index,run) {
  const {date,lead} = run;
  const step = lead ? lead+' hour fcst' : 'anl';
  requireGrid(index.length<=131072 && /^[\x20-\x7e\r\n]+$/.test(index));
  const rows = index.trim().split('\n').map(s=>s.split(':'));
  const hits = rows.flatMap((r,i)=>r[2]==='d='+date && r[3]==='TCDC' &&
    r[4]==='entire atmosphere' && r[5]===step ? [i] : []);
  const i = hits[0];
  requireGrid(hits.length===1 && i+1<rows.length);
  const a=rows[i], b=rows[i+1];
  requireGrid([a[0],a[1],b[0],b[1]].every(s=>/^\d{1,10}$/.test(s)) && +b[0]===+a[0]+1);
  const first=+a[1], length=+b[1]-first;
  requireGrid(first>0 && +b[1]<2147483648 && length>=214 && length<=2097152);
  return {first,length};
}

function cycleAt(request,prior=false,archive=false) {
  // Prefer analysis at 00, 06, 12 and 18 UTC. For a live clock give
  // each new run time to publish, and require both objects to exist then.
  const cycle = Math.floor((request-(archive ? 0 : 12600))/21600)*21600-(prior ? 21600 : 0);
  const valid = Math.floor(request/3600)*3600;
  const lead = (valid-cycle)/3600;
  const date = new Date(cycle*1000).toISOString().replace(/\D/g,'').slice(0,10);
  return {cycle,valid,lead,date};
}

function packet(field,run,request,arrival,received=0,indexed=0) {
  const {cycle,valid,lead} = run;
  const archive = received!==0;
  requireGrid([cycle,valid,lead,request,arrival,received,indexed].every(Number.isSafeInteger) &&
    field.length===cells && cycle>=firstCycle && cycle%21600===0 && lead>=0 && lead<=11 &&
    arrival>=cycle && valid===cycle+lead*3600 && valid<=request && request<valid+3600 &&
    request<4102444800 && (archive ? received<4102444800 && received>=valid+3600 &&
      arrival<=received && indexed>=cycle && indexed<=received : arrival<=request && indexed===0));
  const body = new Uint8Array(cells+68);
  const view = new DataView(body.buffer);
  // Never backdate a later analysis into a publication-aware ECL1 record.
  const header = [archive ? 0x31524345 : 0x314c4345,body.length,4326,1440,721,4,1,1,
    request,valid,valid+3600,cycle,arrival,archive ? 2 : 1,received,indexed];
  header.forEach((value,i)=>view.setUint32(4*i,value,true));
  body.set(field,64);
  return sealCloudPacket(body);
}

function sealCloudPacket(body) {
  const view=new DataView(body.buffer,body.byteOffset,body.length);
  const table = new Uint32Array(256);
  for (let i=0; i<256; i++) {
    let crc=i;
    for (let j=0; j<8; j++) crc=(crc>>>1)^((crc&1) ? 0x82f63b78 : 0);
    table[i]=crc;
  }
  let crc=0xffffffff;
  for (let i=0; i<body.length-4; i++) crc=table[(crc^body[i])&255]^(crc>>>8);
  view.setUint32(body.length-4,~crc,true);
  return body;
}

async function read(url,signal,run,request,range) {
  const cap = range ? range.length : 131072;
  const headers = range ? {Range:'bytes='+range.first+'-'+(range.first+cap-1)} : {};
  const response = await fetch(url,{headers,mode:'cors',credentials:'omit',redirect:'error',
    cache:'no-store',referrerPolicy:'no-referrer',signal});
  const length = Number(response.headers.get('Content-Length'));
  const arrival = Date.parse(response.headers.get('Last-Modified'))/1000;
  // Content-Range is generally hidden from cross-origin JavaScript.
  // Require 206 plus exact length, then check all GRIB sections and clocks.
  const content = response.headers.get('Content-Range');
  const prefix = range && 'bytes '+range.first+'-'+(range.first+cap-1)+'/';
  if (!response.body || response.status!==(range ? 206 : 200) || !Number.isInteger(arrival) ||
      arrival<run.cycle || arrival>request || (range && content && !content.startsWith(prefix)) ||
      (range ? length!==cap : length>cap)) {
    await response.body?.cancel();
    throw new Error('Unavailable GFS cycle.');
  }
  const bytes = new Uint8Array(cap), reader=response.body.getReader();
  let at=0;
  for (;;) {
    const {done,value}=await reader.read();
    if (done) break;
    if (at+value.length>cap) {
      await reader.cancel();
      throw new Error('Oversized GFS response.');
    }
    bytes.set(value,at);
    at+=value.length;
  }
  requireGrid(at>0 && (!length || length===at));
  return {bytes:bytes.subarray(0,at),arrival};
}

async function hourCloud(signal,request) {
  const now=Math.floor(Date.now()/1000);
  requireGrid(Number.isInteger(request) && request>=firstCycle && request<=now && now<4102444800);
  const archive=Math.floor(request/3600)<Math.floor(now/3600);
  const cutoff=archive ? now : request;
  function product(run) {
    const hour=run.date.slice(8);
    return 'https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.'+run.date.slice(0,8)+'/'+
      hour+'/atmos/gfs.t'+hour+'z.pgrb2.0p25.f'+String(run.lead).padStart(3,'0');
  }
  let run=cycleAt(request,false,archive), index;
  try {
    index=await read(product(run)+'.idx',signal,run,cutoff);
  } catch (e) {
    // At most one earlier index, still targeting exactly this UTC hour.
    if (signal.aborted || run.lead>5 || run.cycle<=firstCycle) throw e;
    run=cycleAt(request,true,archive);
    index=await read(product(run)+'.idx',signal,run,cutoff);
  }
  const span=record(new TextDecoder().decode(index.bytes),run);
  const raw=await read(product(run),signal,run,cutoff,span);
  const field=decodeCloud(raw.bytes,run.cycle,run.lead);
  const received=Math.floor(Date.now()/1000);
  requireGrid(received>=now && (archive || Math.floor(received/3600)===run.valid/3600));
  const data=archive ? packet(field,run,request,raw.arrival,received,index.arrival)
    : packet(field,run,request,raw.arrival);
  return {kind:'model',data,archive,request,cycle:run.cycle,valid:run.valid,
    arrival:raw.arrival,indexed:index.arrival,received};
}

// The one-shot worker receives the UTC second and clock mode. No camera,
// location or station information enters this worker or any request.
self.onmessage = async ({data}) => {
  const {request,latest} = data || {};
  if (!Number.isSafeInteger(request) || typeof latest!=='boolean') return;
  self.onmessage=null;
  const abort=new AbortController();
  const timer=setTimeout(()=>abort.abort(),15000);
  try {
    const scan=earthObservation(request,latest,abort.signal).catch(()=>null);
    const result=await hourCloud(abort.signal,request);
    const satellite=await scan;
    const transfer=[result.data.buffer];
    if (satellite && (!latest || Date.now()-satellite.observed*1000<=1200000)) {
      result.satellite=satellite;
      transfer.push(satellite.fine.buffer);
      if (satellite.west) transfer.push(satellite.west.buffer);
    }
    postMessage(result,transfer);
  } catch {
    abort.abort();
    postMessage({kind:'unavailable'});
  } finally {
    clearTimeout(timer);
  }
};
