// Wasm import shared by the city and drive workers. The station and grid
// commands are independent. A subarray may own only part of its buffer.
(() => {
  'use strict';
  function write(memory, frame, reportsAt, reportsLimit, gridAt, gridLimit) {
    const heap = memory.buffer;
    if (reportsLimit !== 524288 || gridLimit !== 983172 ||
        !Number.isSafeInteger(reportsAt) || !Number.isSafeInteger(gridAt) ||
        reportsAt < 0 || gridAt < 0 || reportsAt+reportsLimit > heap.byteLength ||
        gridAt+gridLimit > heap.byteLength ||
        (reportsAt < gridAt+gridLimit && gridAt < reportsAt+reportsLimit))
      throw new Error('Invalid weather buffers.');
    const {reports,grid} = frame;
    const count = reports === undefined ? -1 : reports === null ? 0 : reports === 'archive' ? -3 :
      reports instanceof Uint8Array && reports.length > 0 && reports.length <= reportsLimit ?
        reports.length : -2;
    const size = grid === undefined ? -1 : grid === null ? 0 :
      grid instanceof Uint8Array && grid.length === gridLimit ? grid.length : -2;
    // Snapshot any input alias before either destination can be written.
    const stations = count > 0 && reports.buffer === heap ? reports.slice() : reports;
    const scan = size > 0 && grid.buffer === heap ? grid.slice() : grid;
    if (count > 0) new Uint8Array(heap,reportsAt,count).set(stations);
    if (size > 0) new Uint8Array(heap,gridAt,size).set(scan);
    return [count,size];
  }
  globalThis.RegionWire = Object.freeze({write});
})();
