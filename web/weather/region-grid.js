// The fixed MWX1 sites and bounded binary reads used by both NOAA decoders.
(() => {
  'use strict';
  const A = 6378137;

  // Invert EPSG:32611 with the Krueger series. Easting and northing refer
  // to the centres of the one-kilometre cells. Pass WGS84 angles in radians.
  function each(visit) {
    const f = 1 / 298.257223563, n = f / (2 - f), e = Math.sqrt(f * (2 - f));
    const n2 = n*n, n3 = n2*n, n4 = n2*n2;
    const factor = 0.9996 * A / (1 + n) * (1 + n2/4 + n4/64);
    const beta = [0, n/2 - 2*n2/3 + 37*n3/96 - n4/360,
      n2/48 + n3/15 - 437*n4/1440, 17*n3/480 - 37*n4/840, 4397*n4/161280];
    const east = new Float64Array(384 * 9);
    for (let col = 0; col < 384; col++) {
      const eta = (320500 + 1000*col - 500000) / factor, i = col * 9;
      east[i] = eta;
      for (let j = 1; j <= 4; j++) {
        east[i+j] = Math.cosh(2*j*eta);
        east[i+4+j] = Math.sinh(2*j*eta);
      }
    }
    const s = new Float64Array(5), c = new Float64Array(5);
    for (let row = 0; row < 320; row++) {
      const xi = (4031500 - 1000*row) / factor;
      for (let j = 1; j <= 4; j++) {
        s[j] = beta[j] * Math.sin(2*j*xi);
        c[j] = beta[j] * Math.cos(2*j*xi);
      }
      for (let col = 0; col < 384; col++) {
        const i = col * 9;
        let x = xi, y = east[i];
        for (let j = 1; j <= 4; j++) {
          x -= s[j] * east[i+j];
          y -= c[j] * east[i+4+j];
        }
        const chi = Math.sin(x) / Math.cosh(y);
        const psi = Math.atanh(chi);
        let sinLat = chi;
        for (let j = 0; j < 5; j++) sinLat = Math.tanh(psi + e*Math.atanh(e*sinLat));
        const lon = Math.atan2(Math.sinh(y), Math.cos(x)) - 117*Math.PI/180;
        visit(row*384+col, lon, Math.asin(sinLat));
      }
    }
  }

  // Cap the body even if the server or deflate stream supplies more than promised.
  async function exactly(stream, length, signal) {
    const out = new Uint8Array(length);
    const reader = stream.getReader();
    let used = 0;
    try {
      for (;;) {
        signal?.throwIfAborted();
        const {done, value} = await reader.read();
        if (done) break;
        if (!value.length || value.length > length-used) throw new Error('Oversized regional grid.');
        out.set(value, used);
        used += value.length;
      }
      if (used !== length) throw new Error('Short regional grid.');
      return out;
    } finally {
      await reader.cancel().catch(() => {});
    }
  }

  // Supply small compressed runs with backpressure. The consumer must
  // enforce its own output limit before copying each decoded run.
  function inflate(raw, format) {
    let pos = 0;
    return new ReadableStream({
      pull(controller) {
        if (pos >= raw.length) return controller.close();
        controller.enqueue(raw.subarray(pos, pos+1024));
        pos += 1024;
      }
    }, {highWaterMark:0}).pipeThrough(new DecompressionStream(format));
  }

  globalThis.RegionGrid = Object.freeze({each, exactly, inflate});
})();
