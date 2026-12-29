'use strict';
// The measurement clock follows the simulation. Rate limits use elapsed
// real time even when the drive runs at accelerated speed.
function weatherGrid({change,createGridWorker}) {
  const interval = 300000, retry = 120000;
  let worker, active, timer, selected, observation, latest, output;
  let sequence = 0, next = 0, nextLive = 0, message = '';

  function create() {
    if (createGridWorker) return createGridWorker();
    const src = document.getElementById('regional-worker').textContent;
    const url = URL.createObjectURL(new Blob([src],{type:'text/javascript'}));
    try { return new Worker(url); } finally { URL.revokeObjectURL(url); }
  }

  function cancel() {
    clearTimeout(timer);
    timer = undefined;
    if (active) {
      worker?.postMessage({kind:'cancel',id:active.id});
      latest = null;
    }
    active = null;
  }

  function clear(value) {
    cancel();
    selected = observation = latest = null;
    output = value;
    message = '';
    if (value === null) {
      worker?.terminate();
      worker = null;
    }
  }

  function fresh(t,seconds,ttl) {
    return seconds > 0 && seconds*1000 <= t && t-seconds*1000 <= ttl;
  }

  function receive(data) {
    if (!active || data?.id !== active.id) return;
    const {ms,live} = active;
    active = null;
    const {grid,mask,when,radar,cloud} = data;
    const t = live ? Math.max(Date.now(),selected.ms) : selected.ms;
    const usable = data.kind === 'grid' && grid instanceof Uint8Array && grid.length === 983172 &&
      mask > 0 && mask === ((radar>0 ? 1 : 0) | (cloud>0 ? 4 : 0)) &&
      live === data.live && when === Math.floor(ms/1000) &&
      when*1000 <= t && (fresh(t,radar,600000) || fresh(t,cloud,1200000));
    if (usable) {
      output = grid;
      observation = {when,radar,cloud,live};
      message = '';
    } else {
      message = data.timeout ? 'NOAA timed out' : 'NOAA unavailable';
    }
    change();
  }

  function read() {
    timer = undefined;
    if (document.hidden || !selected || active) return;
    const live = selected.live;
    const ms = live ? Date.now() : selected.ms;
    const now = performance.now();
    const job = active = {kind:'read',id:++sequence,ms,live};
    latest = {ms,time:now};
    next = now+12000;
    if (live) nextLive = now+retry;
    message = 'Loading NOAA';
    try {
      if (!worker) {
        const w = worker = create();
        w.onmessage = ({data}) => { if (w === worker) receive(data); };
        w.onerror = () => {
          if (w !== worker) return;
          w.terminate();
          worker = null;
          if (active) receive({kind:'unavailable',id:active.id});
        };
      }
      worker.postMessage(job);
    } catch {
      receive({kind:'unavailable',id:job.id});
    }
  }

  function follow(ms,live) {
    if (!Number.isSafeInteger(ms) || document.hidden) return;
    if (selected && (ms < selected.ms || selected.live !== live)) {
      clear('pending');
      change();
    }
    selected = {ms,live};
    if (ms > Date.now() || ms < Date.UTC(2020,9,14)) {
      cancel();
      if (observation) { observation=null; output='pending'; change(); }
      message = 'Outside NOAA dates';
      return;
    }
    if (observation && !fresh(ms,observation.radar,600000) &&
        !fresh(ms,observation.cloud,1200000)) {
      observation = null;
      output = 'pending';
      change();
    }
    if (active || timer !== undefined) return;
    const now = performance.now();
    // A paused selection never polls. Refresh moving clocks only after
    // five scene minutes and at least two real minutes between attempts.
    if (latest && ms-latest.ms < interval) return;
    const wait = Math.max(450,next-now,live ? nextLive-now : 0,latest ? latest.time+retry-now : 0);
    message = wait > 450 ? 'NOAA queued' : 'Loading NOAA';
    timer = setTimeout(read,wait);
  }

  return {follow,cancel,seek:()=>clear('pending'),stop:()=>clear(null),
    take() {const data=output; output=undefined; return data;},
    state:()=>({message,observation})};
}
