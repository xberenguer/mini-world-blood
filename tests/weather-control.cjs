'use strict';
// Local clocks and synthetic hosts. No network, service credentials or scene data.
const {runInNewContext} = require('node:vm');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const assert = require('node:assert/strict');
const source = name=>readFileSync(join(__dirname,'../web',name),'utf8');
const bytes = 983172, T = 1707170160000;
const station = [1,0,5400,10,1800,210,0,0,0,12,-1,-1,-1,-1,-1];
const both = [1,0,5400,10,1800,210,0,0,0,12,10,78,-1,90,210];
const bare = [0,-1,0,-1,0,0,0,0,0,0,-1,-1,-1,-1,-1];
const ready = () => new Promise(r=>setImmediate(r));

function setup(online=true) {
  let now = T, redraws=0, jobs=0, listeners={}, created=0;
  const timers = new Map(), requests=[], messages=[], workers=[];
  const element = () => ({hidden:true,textContent:'',setAttribute(k,v){this[k]=v;}});
  const file = {...element(),files:[],clicks:0,click(){this.clicks++;}};
  const pick = element(), button=element(), status=element();
  const doc = {hidden:false,addEventListener(type,fn){listeners[type]=fn;}};
  const scope = {document:doc,URL,Uint8Array,AbortController,performance:{now:()=>now-T},
    Date:class extends Date {static now(){return now;}},
    fetch(url,opts) {
      return new Promise(resolve=>requests.push({url,opts,reply:(status=200)=>
        resolve(new Response(new Uint8Array([8,4,5]),{status}))}));
    },
    setTimeout(fn,ms) {timers.set(++jobs,{fn,time:now+ms}); return jobs;},
    clearTimeout(id) {timers.delete(id);}
  };
  const createGridWorker = ()=>{
    const worker = {id:++created,postMessage(m){messages.push({...m,worker});},
      terminate(){this.terminated=true;}};
    workers.push(worker);
    return worker;
  };
  runInNewContext((online ? source('weather/control.js')+'\n' : '')+source('regional.js'),scope);
  const ctrl = scope.weatherControl({online,button,status,file,pick,redraw:()=>redraws++,createGridWorker});
  function tick(ms) {
    now+=ms;
    for (const [k,{fn,time}] of timers) if (time<=now) {timers.delete(k);fn();}
  }
  function show(cmd,weather,ms=T) {ctrl.show({version:cmd.version,weather,ms});return status.textContent;}
  function answer(req, extra={}) {
    const when = Math.floor(req.ms/1000);
    req.worker.onmessage({data:{id:req.id,kind:'grid',mask:5,grid:new Uint8Array(bytes),
      when,live:req.live,radar:when-90,cloud:when-210,...extra}});
  }
  function visible(v) {doc.hidden=!v;listeners.visibilitychange();}
  return {ctrl,file,pick,button,status,show,answer,visible,tick,messages,requests,workers,
    redraws:()=>redraws,now:()=>now};
}

async function controls() {
  const x=setup(), {ctrl,button,tick,messages,requests,answer,show,status}=x;
  ctrl.command(T); tick(90000);
  assert.equal(x.workers.length+requests.length,0);
  ctrl.archive();
  let f=ctrl.command(T);
  assert.equal(f.grid,null);
  assert.equal(f.reports,'archive');
  tick(60000);
  assert.equal(x.workers.length+requests.length,0);
  assert.match(show(f,[2,...both.slice(1)]),/NOAA · Rain/);
  button.onclick();
  assert(status.hidden);
  ctrl.command(T);
  button.onclick();
  assert.match(button['aria-label'],/NOAA.*Iowa State/);
  f=ctrl.command(T);
  assert.equal(f.grid,'pending');
  assert.equal(f.reports,null);
  tick(449);
  assert.equal(x.workers.length+requests.length,0);
  tick(1);
  assert.equal(messages.length,1);
  assert.equal(requests.length,1);
  assert.equal(requests[0].url.origin,'https://mesonet.agron.iastate.edu');
  assert.equal(requests[0].opts.credentials,'omit');
  assert.equal(requests[0].opts.referrerPolicy,'no-referrer');
  assert.deepEqual(Object.keys(messages[0]).sort(),['id','kind','live','ms','worker']);
  assert.match(show(f,bare),/Loading NOAA \+ Iowa/);

  answer(messages[0]);
  requests[0].reply(503);
  await ready();
  const good=ctrl.command(T);
  assert.equal(good.grid.byteLength,bytes);
  assert.equal(good.reports,undefined);
  assert.match(show(good,[...bare.slice(0,10),...both.slice(10)]),/NOAA only/);
  assert.match(status.title,/Iowa unavailable/);
  assert.match(status.title,/Retrospective/);
  assert.equal(show(f,bare),status.textContent);
  assert.match(status.textContent,/NOAA only/);
  assert.match(show(good,[...bare.slice(0,10),10,-1,-1,0,-1]),/Radar only/);
  assert.match(show(good,[...bare.slice(0,10),-1,34,-1,-1,120]),/GOES only/);
  assert.match(show(good,both),/NOAA \+ LAX/);
  tick(90000);
  for(let i=0; i<35; i++) ctrl.command(T);
  assert.equal(ctrl.command(T).grid,undefined);
  assert.equal(messages.length,1);
  button.onclick();
  const off=ctrl.command(T);
  assert.equal(off.grid,null);
  assert.equal(off.reports,null);
  assert(status.hidden && x.workers[0].terminated);
  answer(messages[0]);
  assert.equal(ctrl.command(T).grid,undefined);
  tick(3600000);
  assert.equal(requests.length,1);
  assert.equal(messages.length,1);

  const y=setup();
  y.button.onclick();
  y.ctrl.command(T);
  y.tick(500);
  y.answer(y.messages[0],{kind:'unavailable'});
  y.requests[0].reply();
  await ready();
  const reports=y.ctrl.command(T);
  assert.deepEqual([...reports.reports],[8,4,5]);
  assert.match(y.show(reports,station),/Station only · LAX/);
  assert.match(y.status.title,/NOAA unavailable/);
  y.ctrl.dispose();
}

async function cancelAndSeek() {
  const {ctrl,button,messages,requests,tick,answer,visible,now}=setup();
  button.onclick();
  ctrl.command(T-100000);
  tick(100);
  ctrl.seek();
  ctrl.command(T);
  tick(500);
  assert.equal(messages.length,1);
  assert.equal(messages[0].ms,T);
  ctrl.seek();
  assert(requests[0].opts.signal.aborted);
  assert.equal(messages[1].kind,'cancel');
  assert.equal(messages[1].id,messages[0].id);
  answer(messages[0]);
  requests[0].reply();
  await ready();
  const changed=ctrl.command(T-3600000);
  assert.equal(changed.grid,'pending');
  assert.equal(changed.reports,null);
  tick(12500);
  assert.equal(messages.length,3);
  assert.equal(messages[2].ms,T-3600000);
  answer(messages[0]);
  assert.equal(ctrl.command(T-3600000).grid,undefined);
  visible(false);
  assert.equal(messages[3].kind,'cancel');
  assert(requests[1].opts.signal.aborted);
  tick(30000);
  ctrl.command(T);
  assert.equal(messages.length,4);
  visible(true);
  ctrl.command(now(),true);
  tick(500);
  assert(messages[4].live);
  ctrl.archive();
  answer(messages[4]);
  const replay=ctrl.command(T);
  assert.equal(replay.reports,'archive');
  assert.equal(replay.grid,null);
  assert.equal(messages[5].kind,'cancel');
  button.onclick();
  ctrl.command(T);
  button.onclick();
  ctrl.command(now(),true);
  tick(65000);
  assert.equal(messages.length,6); // live retries still throttled after opt-out
  ctrl.command(now(),true);
  tick(60000);
  assert.equal(messages.length,7);
  assert(messages[6].live);
  assert.equal(messages[6].ms,now());
  answer(messages[6]);
  assert(ctrl.command(now(),true).grid instanceof Uint8Array);
  tick(280000);
  ctrl.command(now(),true);
  assert.equal(messages.length,7);
  tick(30000);
  ctrl.command(now(),true);
  tick(500);
  assert.equal(messages.length,8);
  answer(messages[7],{kind:'unavailable'});
  tick(1210000);
  assert.equal(ctrl.command(now(),true).grid,'pending');
  button.onclick();
  tick(10000);
  assert.equal(messages.length,8);
}

async function local() {
  const {button,ctrl,tick,workers,requests,file}=setup(false);
  button.onclick();
  assert.equal(file.clicks,1);
  file.files=[{size:3,arrayBuffer:async()=>new Uint8Array([1,2,3]).buffer}];
  await file.onchange();
  assert.deepEqual([...ctrl.command(T).reports],[1,2,3]);
  tick(60000);
  assert.equal(workers.length+requests.length,0);
  const a=setup();
  a.button.onclick();
  a.ctrl.command(T+1000);
  a.tick(1200);
  assert.equal(a.messages.length+a.requests.length,0);
  a.ctrl.command(T);
  a.tick(500);
  a.file.files=file.files;
  await a.file.onchange();
  a.answer(a.messages[0]);
  const loaded=a.ctrl.command(T);
  assert.deepEqual([...loaded.reports],[1,2,3]);
  assert.equal(loaded.grid,null);
  assert(a.requests[0].opts.signal.aborted && a.workers[0].terminated);
}

async function stationReadings() {
  const {ctrl,button,status,file}=setup(false);
  ctrl.archive();
  const {version}=ctrl.command(T);
  const reading=(weather,t,ms=T)=> {
    ctrl.show({ms,weather,temperature:t,version});
    return status.textContent;
  };
  const archived=[2,...station.slice(1)];
  const sky=[2,32,-1,-1,0,0,0,0,0,0,-1,0,-1,-1,785];
  assert.match(reading(archived,[0,0,5400,600]),/LAX .*0.0 °F/);
  assert.match(status.title,/Station air at LAX, 5.4 km away, 0.0 °F .*2024-02-05T21:46Z/);
  assert.match(reading(archived,[0,-9,5400,600]),/-0.9 °F/);
  for (const t of [[1,700,5400,600],[0,700,5401,600],[0,700,5400,660],
      [0,-9999,5400,600],[0,700,5400,-1],[0,NaN,5400,600],[]]) {
    assert.doesNotMatch(reading(archived,t),/°F/);
  }
  assert.match(reading(sky),/GOES .*0% cloud .*Radar unavailable/);
  assert.doesNotMatch(status.textContent,/No rain/);
  assert.match(status.title,/No radar estimate/);
  sky[10]=0;sky[13]=600;
  assert.match(reading(sky),/No rain reported/);
  assert.match(status.title,/0.00 mm\/h, 600 s old/);
  sky[10]=1;
  assert.doesNotMatch(reading(sky),/No rain reported/);
  const shadow=[32,313,9752,1679];
  const none=[2,...bare.slice(1)];
  assert.match(reading(none,shadow,1707406079000),/Shadow Mtns 31.3 °F .*9.8 km/);
  assert.match(status.title,/USDA SCAN 2186.*2024-02-08T15:00Z.*16:00Z/);
  assert.doesNotMatch(reading(none,[32,313,9752,3600]),/°F/);
  assert.doesNotMatch(reading(station,shadow),/Shadow/);
  assert.match(reading(archived,[0,572,5400,600]),/57.2 °F/);
  let finish;
  file.files=[{size:3,arrayBuffer:()=>new Promise(resolve=>finish=resolve)}];
  const loading=file.onchange();
  const fresh=ctrl.command(T);
  assert.equal(fresh.reports,null);
  ctrl.show({version:fresh.version,ms:T,weather:bare});
  reading(archived,[0,572,5400,600]);
  assert.match(status.textContent,/Opening station file/);
  assert.equal(status.title,'');
  finish(new Uint8Array([1,2,3]).buffer);
  await loading;
  const csv=ctrl.command(T);
  ctrl.show({ms:T,weather:station,temperature:shadow,version:csv.version});
  assert.doesNotMatch(status.textContent,/Shadow/);
  ctrl.show({ms:T,weather:station,temperature:[0,502,5400,600],version:csv.version});
  assert.match(status.textContent,/50.2 °F/);
  assert.match(status.title,/local file/);
  button.onclick();
  reading(archived,[0,572,5400,600]);
  assert.equal(status.textContent,'');
  assert.equal(status.title,'');
}

async function workerTransport() {
  const sent=[],reads=[];
  const self={postMessage:(message,transfer)=>sent.push({message,transfer})};
  runInNewContext(source('weather/worker.js'),{self,AbortController,Uint8Array,ArrayBuffer,
    WeatherArchive:{read:(ms,opts)=>new Promise(resolve=>reads.push({ms,opts,resolve}))}});
  const post = (id,kind='read')=>self.onmessage({data:{id,kind,ms:T,live:false}});
  const raw=new Uint8Array(bytes+17).fill(101);
  const payload={data:raw.subarray(7,bytes+7),when:T/1000,mask:1,radar:{observed:T/1000}};
  const first=post(1);
  await post(1,'cancel');
  assert(reads[0].opts.signal.aborted);
  reads[0].resolve(payload);
  await first;
  assert.equal(sent.length,0);
  const prior=post(2), current=post(3);
  reads[1].resolve(payload);
  reads[2].resolve(payload);
  await Promise.all([prior,current]);
  assert(reads[1].opts.signal.aborted);
  assert.equal(sent.length,1);
  const {message,transfer}=sent[0];
  assert.equal(message.id,3);
  assert.equal(transfer.length,1);
  assert.equal(transfer[0],message.grid.buffer);
  assert.notEqual(transfer[0],raw.buffer);
  assert.equal(transfer[0].byteLength,bytes);
  assert.equal(message.grid.byteOffset,0);
}

(async()=>{
  await controls();
  await cancelAndSeek();
  await local();
  await stationReadings();
  await workerTransport();
  console.log('Regional control: explicit opt-in, cancellation, seeks, stale results, retries, partial sources and offline passed.');
})().catch(error=>{console.error(error);process.exitCode=1;});
