# Regional GOES-18 cloud mask

[The worker decoder](../../web/weather/goes.js) reads a single selected
NOAA GOES-West ABI Level 2 Clear Sky Mask, CONUS mode 6. It uses the
[NOAA public archive on AWS](https://registry.opendata.aws/noaa-goes/).
This is a resampled NOAA product. NOAA has not endorsed it.

Load [the shared grid](../../web/weather/region-grid.js) first. Loading
both scripts and computing the site table are local operations.
Call `read` only after an explicit weather request. NOAA's S3 host sees
the network address and selected scan. The decoder sends no location,
cookies, credentials or referrer. It follows no redirects and stores no
persistent copy. A failed request does not fall back to a full download.

```js
// In a classic worker, keep this table across requests.
const sites = GoesMask.cells();
// Use one catalogue record with key, object size in bytes and arrival
// (S3 Last-Modified in integer UTC seconds). A signal can cancel the job.
const {cloud, center, bytes, requests} = await GoesMask.read(source, sites, {signal});
```

The caller selects and expires the record. Compare scan **end** including
tenths with the requested UTC instant. Reject future scans and ages over
1,200 seconds. Live or as-published views also require `arrival` by that
instant. Later publication is only suitable for a retrospective view.
The decoder checks the key against file timestamps and platform. It
accepts scans starting at or after the
[GOES-18 operational handover](https://www.ospo.noaa.gov/data/messages/2023/01/MSG_20230104_1805.html)
on 4 January 2023 at 18 UTC. Availability varies.

## Numeric result

The 384 by 320 kilometre region has 122,880 one-kilometre sites in
EPSG:32611, north first, starting at 320500 E and 4031500 N. The
[inverse transverse Mercator](https://proj.org/en/stable/operations/projections/tmerc.html)
and [geostationary sweep-x](https://proj.org/en/stable/operations/projections/geos.html)
mapping uses the exact float32 grid coefficients. A site index addresses
the 205 by 125 window starting at column 2005, row 491 of the two-kilometre
ABI grid. Its outer ring supplies neighbours.

Both output arrays are bytes in MWX1 site order. `cloud` is the rounded
percent of good 3 by 3 samples classified probably cloudy or cloudy.
`center` retains the central ACM code, from 0 clear through 3 cloudy.
If that central retrieval is missing or has nonzero DQF, the outputs are
255 and 0. Treat this as unknown. Do not infer optical depth, cloud height
or rain from this product.

## Limits and checks

Only the observed [HDF5](https://support.hdfgroup.org/documentation/hdf5/latest/_f_m_t4.html)
v2 superblock, dense names and attributes, and single-leaf v1 chunk
indexes are supported. Validate metadata checksums, object identity,
coordinate ramps, flag definitions and storage before using the four
250 by 250 byte chunks. Request at most 12 single ranges, 220,000 bytes
in total. Each expanded chunk must contain 62,500 bytes. Each response
must be HTTP 206 with matching length and Last-Modified. Validate
Content-Range when exposed by CORS. Unlike the offline fixtures, a
partial response cannot prove a whole-object SHA-256.

The [Earth viewer](EARTHVIEW.md) can pass `west:earthWestMask` to
resample the western swath from the same scan. This option validates
both complete chunk indexes and coalesces adjacent ACM and DQF ranges.
It allows at most 12 ranges of up to 128 KiB each, 950,000 bytes total
and two 2,500 × 1,500 byte planes after decompression. If the index
exceeds this budget the decoder reads only the regional chunks.
Across 64 archived scans and one publication-time check, the largest
transfer for the two masks together was 692,290 bytes.

Run the network-free worker test with Node 22 or newer. The optional
second form compares every fraction and central class to the 96 MWX1
records in `regional-skies.bin`, using locally retained source files from
[the inventory](../../tools/weather/mojave_events.txt). It also checks
the separate 2026 sample if available.

```sh
node tests/weather-goes.cjs
node tests/weather-goes.cjs /path/to/regional-skies.bin /path/to/noaa-cache
```

The 96 regional scans matched 11,796,480 cloud fractions and centre
classes. Each took 107,423 to 126,825 mask bytes, excluding the catalogue. Additional checks on 4 January 2023,
14 August 2025 and 29 December 2026 matched the
[Python mask computation](../../tools/weather/mojave_observation.py)
on all sites. The earliest scan took 10 ranges totaling 107,927 bytes.
