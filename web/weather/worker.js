// Dedicated transport worker. It receives a UTC instant, never the camera,
// a station file, a path, or a URL supplied by the page.
(() => {
  'use strict';
  let job;
  self.onmessage = async ({data}) => {
    const {kind,id,ms,live} = data || {};
    if (!Number.isSafeInteger(id) || id < 1) return;
    if (kind === 'cancel') {
      if (job?.id === id) {
        job.controller.abort();
        job = null;
      }
      return;
    }
    if (kind !== 'read' || !Number.isSafeInteger(ms) || typeof live !== 'boolean') return;
    job?.controller.abort();
    const next = job = {id, controller:new AbortController()};
    try {
      const result = await WeatherArchive.read(ms,{signal:next.controller.signal,live});
      if (job !== next) return;
      const raw = result.data;
      if (!(raw instanceof Uint8Array) || raw.length !== 983172) throw new Error('Bad grid');
      const grid = raw.buffer.byteLength === raw.length && raw.buffer instanceof ArrayBuffer ?
        raw : new Uint8Array(raw);
      const {mask,when,radar,cloud} = result;
      self.postMessage({kind:'grid',id,grid,mask,when,live,
        radar:radar?.observed || 0, cloud:cloud?.observed || 0},[grid.buffer]);
    } catch (error) {
      if (job === next) self.postMessage({kind:'unavailable',id,timeout:error.name === 'TimeoutError'});
    } finally {
      if (job === next) job = null;
    }
  };
})();
