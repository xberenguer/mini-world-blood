# Regional NOAA observations in a web worker

Load `web/weather/region-grid.js`, [goes.js](../../web/weather/goes.js),
[mrms.js](../../web/weather/mrms.js) and [archive.js](../../web/weather/archive.js)
in that order in a classic worker. Loading the scripts makes no requests.
Only after an explicit request from the viewer, call

```js
const {data, when, live, mask, radar, cloud, partial, bytes, requests} =
  await WeatherArchive.read(ms, {signal, live: followCurrentTime});
```

Supply integer UTC milliseconds. A historical query (the default) takes
the newest eligible acquisition, even if archived later. For current
conditions pass `Date.now()` and `live:true`. This additionally requires
publication by the requested second and checks age again at receipt,
using elapsed time even if the system clock moves back. Future dates,
invalid dates and dates before 14 October 2020 UTC fail before a request.

The reader returns one 983,172-byte [MWX1](MOJAVEWEATHER.md) Uint8Array
for the fixed 384 × 320 km region. `when` is the requested second, rounded
down. A scan must have ended by that second. Age runs from the whole
observation second and expires independently for each field in Blood.

| Source | Earliest supported UTC | Maximum age | Mask value |
| --- | --- | --- | --- |
| [MRMS precipitation rate](MRMSRATE.md) | 2020-10-14 00:00 | 600 s | 1 |
| [GOES-18 cloud mask](GOESMASK.md) | 2023-01-04 18:00 | 1,200 s | 4 |

Each of `radar` and `cloud` is null or includes `key`, `size` (bytes),
`observed` and `arrival` (whole UTC seconds), `observationMs` (exact radar
time or GOES scan end), and `valid` (site count). Arrival means S3
Last-Modified. `partial` is true if only one product survived. Individual
sites can lack either measurement even in a combined packet. Preserve
missing values, including reflectivity, optical depth and cloud height.
No usable coverage or external cancellation rejects the call. A 30-second
deadline allows a completed product to survive a timeout on the other.

The [Earth worker](../../web/earth/west.js) calls the same reader with
`west:earthWestMask`. This requests only the cloud product. It skips
MRMS entirely, including the catalogue. A successful result has
`mask === 4` and `partial === false`. The optional `west` member
contains the quarter-degree samples and scan start. Both grids come
from the same object. The cloud-only reader needs at most 14 GETs and
1,015,536 accepted body bytes, separate from the global GFS download.

## Access and verification

Each call contacts only [NOAA MRMS](https://registry.opendata.aws/noaa-mrms-pds/)
and [NOAA GOES](https://registry.opendata.aws/noaa-goes/) on AWS. The two
hosts see the network address and selected hours. No coordinates, cookies,
credentials or referrer are sent. Redirects are refused. There is no
polling, persistent cache or fallback to another date. NOAA has not
endorsed this resampling. Use it for illustration only.

ListObjectsV2 requests go to `https://noaa-mrms-pds.s3.amazonaws.com/`
and `https://noaa-goes18.s3.amazonaws.com/` with hourly prefixes
`CONUS/PrecipRate_00.00/YYYYMMDD/MRMS_PrecipRate_00.00_YYYYMMDD-HH`
and `ABI-L2-ACMC/YYYY/DDD/HH/`. Each product needs at most two UTC
hours. GOES directories use scan start, so include up to five additional
minutes. Reject truncated listings, more than 32 keys or over 32 KiB per
page. One rate object and up to 12 mask ranges bring the limit to 17 GETs
and 3,496,800 accepted body bytes. Counters include completed listings
and decoded products. Failed transfers can consume additional bandwidth.

Run offline with Node 22.2 or newer. The optional replay uses local
[NOAA objects](../../tools/weather/mojave_events.txt) and the original
18-scene archive. Supply additional cache directories as needed.

```sh
node tests/weather-archive.cjs
node tests/weather-archive.cjs /path/to/regional-skies.bin /path/to/noaa-cache
```

All 18 two-field packets matched the corresponding Python measurements,
header and CRC32C. A separate published-mode test also matched. Replaying
recorded S3 responses in a Chrome worker took 682,195 body bytes for
2024-02-05 21:56 UTC and 769,627 for 2026-12-29 12:47 UTC in live mode.
