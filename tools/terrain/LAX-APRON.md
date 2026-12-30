# LAX apron surfaces and gate lighting

Watch the shadow of a concourse cross the ramps during the day. At dusk
look for pools of warm work light on the aircraft side of the halls.
Unoccupied stands keep their light. The buildings hide low lights behind
their roofs. Zoom in to see the concrete joints. The dark asphalt on the
west side of the airport has a different finish.

Run these views beside the prepared [public LA map](LAX.md). Neither
the renderer nor the gate lighting needs a private wallpaper or a live
connection. The last frame uses the optional [weather archive](../../docs/la/WEATHERPLAYBACK.md).

```sh
blood test --release --guard -k 'LA LAX' -k 'Gate floodlights'
./la --la-view 1798478546000 -15300000 -12000000 1600
./la --la-view 1798505400000 -15300000 -12000000 1600
./la --la-view 1798514508000 -15300000 -12000000 1600
./la --la-view 1798514508000 -14780000 -11650000 6900
./la --la-weather 1707099657000 -14780000 -11650000 6900
```

## What the survey establishes

| Input | Coverage | Limits |
| --- | --- | --- |
| [OpenStreetMap](https://www.openstreetmap.org/copyright), 2026-12-30 at 01:50:36 UTC | 24 apron features, 26 outer rings and 897 vertices covering 1,781,242 m² | One ring is tagged asphalt. The other rings use representative concrete. |
| Same [gate and parking line query](lax.osmql) | 148 gate nodes and 123 matched stand axes | Work areas are centered 18 m aft of the surveyed parking line tip, independent of occupancy. |
| [USGS 3DEP CA Los Angeles 1 B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json), winter 2023–24 | 12,180,639 returns within the gate search, including 7,140,204 ground returns | Lidar measures shape and height. Fixture identity, aim, operation and brightness remain unknown. |

The OSM-derived geometry is © OpenStreetMap contributors, available
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [USGS summary report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CA_LosAngeles_B23/CA_LosAngeles_1_B23/reports/USGS_CA_LosAngeles_1_B23_Summary_Report.pdf)
describes the elevation survey. The two editions can disagree at recently
rebuilt gates. Both remain static in historical replays.

The builder uses a 67 m search around gate nodes. It subtracts a local
ground estimate on a 3 m grid, then separates compact elevated groups
at five heights from 14 to 22 m. Of 129 possible supports, 85 groups
lie on the terminal side of at least one matched stand with a compatible
orientation. Those groups span 16.5 to 25.1 m above local ground. Their
long axes provide the positions and orientation of the simulated light
bars. A bar can serve multiple stands. Of the 123 work areas, 105 use
a nearby group and 18 use an estimated ground wash without a visible
fixture. The fallback projects along the stand axis from 44 m away
with the median candidate height. A tagged road lamp never supplies
evidence for a gate light.

## What Blood models

The [LAWA electrical standards, p. 6](https://www.lawa.org/sites/lawa/files/documents/Airport%20Electrical%20Design%20Standards%20August%202018.pdf#page=6)
describe apron illumination at 200 and 300 ft. The model carries useful
light through 60 m and fades to zero at a ground radius of 91 m. These
are visual estimates. There are no measured lux values or live switching
records. A directional wash uses the Las Vegas gate focus, a height-based
spread and bounded overlap. The [South Airfield study, p. 349](https://www.lawa.org/sites/lawa/files/documents/SAIP_DraftIER_Volume%202.pdf#page=349)
informs the representative 20 ft concrete bays. The joints align to
the runway family and fade out when too small to resolve. The survey
does not locate individual seams.

Blood clips the wash to mapped apron spans, then applies taxi and runway
markings, local shadows and the terminal. Elevated highlights check the
depth plane. Surface moisture reduces reflected brightness. A single
cached ground pass serves movement and holds before the common printable
ASCII conversion. Sampling integrates across distant cells and interpolates
the broad pools at closer scales. Lamp edges and panel joints remain at
the working resolution.

## Rebuild and verify

Use Python 3.12 with NumPy 2.3.5, SciPy 1.18.1, Shapely 2.2, pyproj 3.8,
laspy 2.7, lazrs 0.9 and Pillow. Reuse the dated Overpass response if
available. Keep the response and the USGS cache outside the checkout.
The first run verifies 684 local or downloaded USGS point-cloud files
against the pinned digest. The second repeats the comparison offline.

```sh
cache=$(mktemp -d)
curl --fail --data-urlencode data@tools/terrain/lax.osmql \
    https://overpass-api.de/api/interpreter -o "$cache/lax.json"
python3 tools/terrain/lax_apron.py "$cache/lax.json" "$cache" --download
python3 tools/terrain/lax_apron.py "$cache/lax.json" "$cache"
```

The builder compares with [the packed tables](../../src/laxapronsurvey.blood)
by default. Use `--output` with a new path to inspect a candidate change.
The points encode quarter metres from (−18000, −13600) m relative to
LA City Hall. Preserve the distinction between measured candidates and
fallbacks on each refresh. Confirm any repositioned stands against
current gate records before assigning more emitters.
