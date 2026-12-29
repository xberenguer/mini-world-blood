# Regional precipitation rate

[The worker decoder](../../web/weather/mrms.js) reads the
[NOAA MRMS public archive](https://registry.opendata.aws/noaa-mrms-pds/)
CONUS `PrecipRate_00.00` product. The result is a resampled radar estimate
of instantaneous precipitation rate. It supplies neither accumulation
nor reflectivity. NOAA has not endorsed this product.

Load [region-grid.js](../../web/weather/region-grid.js) before
[mrms.js](../../web/weather/mrms.js) in a classic worker.
[The cloud reader](GOESMASK.md) uses the same grid. Loading these scripts
makes no requests. Only run the following after explicit opt-in.

```js
const {rate, bytes, requests} = await MrmsRate.read(source, {signal});
```

Supply `source.key` as the catalogue key or MRMS filename,
`source.size` in bytes and `source.arrival` as the archive Last-Modified
time in UTC seconds. The reference and valid times must equal the file
timestamp. The caller must check age against the selected clock, reject
future observations and expire rates after 600 seconds. Live and
as-published views also require arrival by that clock. Backfilled
objects may be available only for retrospective views.

One direct S3 GET reveals the network address and selected observation.
It sends no location, credentials, cookies or referrer and rejects redirects.
Check the exact length and modification time. Reject unsupported objects
without treating failure as measured zero.

## Numeric result

The returned `Uint16Array` holds 384 by 320 one-kilometre sites in
north-first MWX1 order. Divide by 100 for mm/h. Zero is a measured dry
cell, 65535 means missing or outside coverage, and 65534 is the maximum
stored rate. The fixed GRIB scale gives tenths of a millimetre per hour
in this edition. The output units preserve MWX1 compatibility.

The reader accepts one gzip object up to 3 MiB, with one GRIB2 message
up to 4 MiB. Check the surface observation product, timestamp and grid
before decoding [template 5.41](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_temp5-41.shtml).
Check [PNG](https://www.w3.org/TR/png-3/) chunk CRCs and stream exactly
49,003,500 expanded bytes. Reconstruct only the required parts of two
successive scanlines, preserving all 16 bits. Keep a 428 by 290 sample
window. The first and last encoded cell centres define the angular
spacing. The nominal 0.01 degree step would misplace 17 regional sites.

## Verification

Run the synthetic worker tests with Node 22.2 or newer. To verify all 90
replays, also supply the pinned `regional-skies.bin` and directories
containing the [listed MRMS sources](../../tools/weather/mojave_events.txt).
The optional separate 2026 file is checked against the Python output digest.
Neither form uses the network.

```sh
node tests/weather-mrms.cjs
node tests/weather-mrms.cjs /path/to/regional-skies.bin /path/to/noaa-cache
```

All 11,059,200 values in the 90 regional scans matched the
[Python reader](../../tools/weather/mojave_observation.py).
The median compressed MRMS object was about 656,000 bytes. Separate checks at 00:00 UTC
on 14 October 2020 and 12:44 UTC on 29 December 2026 also matched.
