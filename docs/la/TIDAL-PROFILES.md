# Where the tide reaches the sand

**Hermosa Beach, November 8, 2026** · Same view at 8 AM and 2:24 PM Pacific.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1794153600000,-15054800,-21241700,7000"><img src="../gallery/la-hermosa-high.webp" alt="Hermosa Beach near high tide at 8 in the morning on November 8."></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1794176640000,-15054800,-21241700,7000"><img src="../gallery/la-hermosa-low.webp" alt="Wider exposed sand at the same camera at 2:24 in the afternoon."></a>

[Santa Monica south of the pier](https://xberenguer.github.io/mini-world-blood/la/#view=1794153600000,-23489800,-4816800,7000) · [Venice](https://xberenguer.github.io/mini-world-blood/la/#view=1794176640000,-22099300,-6573900,7000) · [Manhattan Beach](https://xberenguer.github.io/mini-world-blood/la/#view=1794153600000,-15934500,-18698400,7000) · [Hermosa](https://xberenguer.github.io/mini-world-blood/la/#view=1794176640000,-15054800,-21241700,7000) · [Rosie's](https://xberenguer.github.io/mini-world-blood/la/#view=1794176640000,9020000,-33229400,7000)

These camera links use the LA viewer after its next coastal build. The
clock alone selects the offline tide. A matching [marine observation](../PORTMET.md)
can replace the predicted level on an equipped host.

At Hermosa, the December 2023 lidar puts mean high water roughly 20–25 m
farther out than the simplified map. At the same tide, the flatter shore
near Santa Monica Pier exposes substantially more sand than Manhattan
Beach. The shared Blood renderer now follows 118 local cross sections
over 2.24 km in six reaches. It keeps the existing water clock,
offshore swell, dry paths, piers and [Playa profiles](BALLONA.md).

## What the survey supports

[USGS 3DEP](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CA_LosAngeles_B23/CA_LosAngeles_1_B23/reports/USGS_CA_LosAngeles_1_B23_Summary_Report.pdf)
provides the [Los Angeles B23 point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json).
GPS times on the selected returns span October 3 at Rosie's and December
4–8 on Santa Monica Bay, in 2023 UTC. Heights use metres above NAVD88.
The source geography and [OpenStreetMap attribution](../../tools/terrain/LA-COAST.md)
remain unchanged.

| Reach | Sections | Run per metre of rise | Fitted points | Held out | 95th percentile error |
|---|---:|---:|---:|---:|---:|
| Santa Monica north | 15 | 15.4–20.6 m | 15,873 | 3,924 | 1.12 m |
| Santa Monica south | 15 | 14.9–20.9 m | 17,565 | 4,313 | 1.04 m |
| Venice at Thornton | 27 | 6.2–9.4 m | 14,879 | 3,895 | 0.29 m |
| Manhattan Beach | 27 | 6.2–7.5 m | 21,488 | 5,579 | 0.28 m |
| Hermosa Beach | 21 | 6.5–13.8 m | 20,404 | 5,071 | 1.35 m |
| Rosie's Dog Beach | 13 | 9.0–12.5 m northward | 14,869 | 3,613 | 0.65 m |

NOAA's metric station sheets place mean high water at
[1.371 m NAVD88 in Santa Monica](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410840/datums.json?units=metric)
and [1.338 m in Long Beach](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410678/datums.json?units=metric).
The corresponding offsets from mean sea level are 0.579 m and 0.590 m.
Each cross section uses non-withheld class 2 ground within 0.375 m of
that contour. A least-squares plane accounts for both the tide slope and
the alongshore tilt within a 15 m strip. Section centres are 20 m apart.
The four-metre test strips halfway between centres were omitted from all
fits. Errors above measure absolute horizontal offsets from those 26,395
points after rounding the fitted coefficients to decimetres and
interpolating between them. Rosie's uses northing at fixed easting to
match the Belmont shore. Other reaches use a local cross-shore axis.

The numbers describe the measured band around mean high water. Higher
and lower levels extend the fitted slope, including over unsampled wet
sand. Lidar does not resolve submerged bars, and low returns at Santa
Monica show multiple crossings. The model cannot infer bathymetry, a
storm breach, erosion, beach grooming or nourishment after the survey.
Gauge readings apply at the station. Individual wave run-up, the
drying gradient and the local waterline are estimates.

## Rendering and checks

[The profile sampler](../../src/latidal.blood) tapers into the existing
coast over the last 60 m of each reach. A 120 m gap at Santa Monica
Pier stays on the mapped shore. The west coast stores signed distances,
slope and influence on the camera's existing four-sample lattice. It
adds at most 670,890 bytes of grid storage for a visible patch. The
surface and the breakers use the same sign convention through the old
polygon boundary. Each surf packet still occupies eight bytes. The run
rounds to half-metre steps in the breaker pass. The [Belmont strip](BELMONT.md)
applies its own measured northing directly, with no second surf pass.

A native public-map replay used the verified November 8, 2026 observations
at 16:00 and 22:24 UTC from [Santa Monica](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&application=MiniWorld&begin_date=20261108&end_date=20261108&datum=MLLW&station=9410840&time_zone=gmt&units=metric&format=json)
and [Long Beach](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&application=MiniWorld&begin_date=20261108&end_date=20261108&datum=MLLW&station=9410678&time_zone=gmt&units=metric&format=json).
Dusk and night used the offline tide at 00:47 and 04:12 UTC November 9.
Six views and a Playa control ran at 0.12, 0.5, 2, 7, 15 and 32×,
including a pan and reversal. All 280 frames and the corresponding
100 ms advances passed the printable ASCII check. All 28 pan returns
matched. The 40 Playa controls were unchanged.

The largest full-frame changes in mean brightness and contrast were
22.57 and 7.26 on a 0–255 scale at Hermosa, where previously submerged
sand becomes visible. The largest rise in saturated pixels was under
0.61 percentage points. Night differences stayed within 1.39 mean and
0.22 contrast with no change in saturation counts. In a separate paired
Mac trial at 7 and 32×, median ratios across 60 alternating camera
comparisons were 1.07 for building the coast mask, 1.11 for shading
the static surface and 0.93 for moving water. These are isolated
renderer timings under load. They do not measure display cadence.

[Guards](../../src/latidaltests.blood) exercise the pier gap, joins,
packet alignment and high-water clearance. At 1.8 m above local mean
sea level, the seaward limit of the dog activity zone remains over
5.9 m north of the modeled edge. The Venice patrol and nearby lookout
sites stay inland. The calculation addresses game placement only.

## Reproduce the data

Use Python 3 with NumPy, laspy, lazrs, pyproj and Shapely 2. Keep the
cache outside the checkout. Only the first survey check needs network
access, downloading about 41 MB of 3DEP nodes. It pins the metadata,
248 node hashes and 8,017,105 source returns. Re-run without
`--fetch` for offline verification. Add `--write` to regenerate the
[compiled constants](../../src/latidaldata.blood) after review.

```sh
work=$(mktemp -d)
python3 -B tools/terrain/test_la_tidal_profiles.py
python3 -B tools/terrain/la_tidal_profiles.py "$work/b23" --fetch
python3 -B tools/terrain/la_tidal_profiles.py "$work/b23"
blood test --release --guard -k 'LA tidal' -k 'LA coast' -k 'LA Belmont' -k 'LA Rosie' -k 'LA Beach' -k 'LA swell' -k 'Port met'
```
