# Two-way motorway traffic on the wallpaper

The wallpaper uses the I15B and TRS1 data from the
[drive survey](DRIVE-SURVEY.md). The independent drive follows its own
return alignment. Neither view uses live vehicle locations.

## Geometry

Both OPP1 (CRC32C `00524ffc`) and the [reproducible OPP2 edition](#rebuild-oppositebin)
(CRC32C `a240f008`) occupy 98,712 bytes. Each registers 5,063 pieces from the
[2026 Census TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
road survey to their original 4,027 vertices. The geometry uses UTM zone 11N.
Northbound I-15 and eastbound I-10 have increasing distances along their
own pavement. The index joins the pieces to the matching corridor tiles.
The wallpaper retains the city traffic at either end of the route.
Connectors and ramps are outside the through schedule.

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, supply lane tags using the
[Southern California](https://download.geofabrik.de/north-america/us/california/socal.html)
and [Nevada](https://download.geofabrik.de/north-america/us/nevada.html)
extracts from December 28 and 26, 2026. Tags can include auxiliary lanes.
The opposing survey uses 5 m sampling and nominal 3.66 m lane spacing.
At [Devore](DEVORE.md), the northbound interval from 22,125 to 22,995 m
uses separate surveyed passenger and truck routes with I15N installed.
Without that survey it retains only the base pavement. The eastbound
uncertainty at 34,410 to 36,120 m falls inside LA, outside this layer.

## Volumes

The model combines [NDOT TRINA](https://gis.dot.nv.gov/arcgis/rest/services/Applications/TRINA/FeatureServer/1),
[Caltrans 2024 traffic counts](https://dot.ca.gov/programs/traffic-operations/census)
and the [federal 2025 continuous count archive](https://www.arcgis.com/home/item.html?id=5a9462b519854ec6a2334b3c0bdfc3c1).
It uses 336 directional hourly medians per station, Monday through Sunday
in Pacific time. The daily count is for both directions combined. The
model distributes seven times that count over the whole week and rounds
cumulative boundaries to preserve the total. Actual lane throughput is
limited to 2,000 vehicles per lane per hour. The inspection complex
suppresses movements with no supported through lane.

* Station 035440 supplies the Jean to Primm pattern. Station 031110
  supplies the border and a proxy for the open desert through Baker.
* The 088090 Cajon profile is a proxy from I-40 toward the LA boundary.
  It does not establish individual rush hours in each town.
* Six sections disagree between Caltrans endpoints. The negative numbers
  in the source table flag conservative through estimates. They use the
  lower endpoint or lower neighboring count where the northbound limits
  are uncertain. Interchange flows cannot be deduced by subtraction.
* Vehicle mix uses Nevada combination shares or the nearest matched
  California five-axle share. Speeds, headways, taper lengths, truck
  placement and merging are estimates. The I-10 transition uses the
  corresponding Cajon direction as an hourly proxy.

## Lane checks

At Jean and the state line, only the matching section, direction and
lane count use station-specific splits. The model pools each lane's
2025 volume for the same weekday and hour across 44–52 paired dates.
It scales each split to the directional hourly target and assigns the
rounding balance to the middle lane on three-lane sections. Other
sections use estimated splits. Lane 1 is on the driver's right under
the [FHWA numbering convention](https://www.fhwa.dot.gov/policyinformation/tmguide/tmg_2022/traffic-data-formats.cfm).
These records describe the detector cross section. They don't track
individual cars or establish hourly truck counts.

For Jean, the [NDOT 2025 class report](https://gis.dot.nv.gov/TrafficInformation/Annual_Class/2025/Annual%20Class_00354402025.pdf)
covers 334 days. Its ST 5 row gives estimated daily five-axle counts
of 2,665, 732 and 38 northbound, and 2,730, 790 and 17 southbound,
from right to left. The southbound lanes add up to one less than
the rounded total in the report. We use each lane as printed, once.
The class already belongs to the larger combination-truck group.
We distribute each lane's weekly count over its modeled hourly
volumes. The additional middle and left lane trucks occur only in
the measured section. The [Primm station](https://gis.dot.nv.gov/TrafficInformation/Annual_Class/2025/Annual%20Class_00311102025.pdf)
had no matching 2025 lane report available. Its outer lane uses
a modeled 22.94% share of directional weekly traffic, apportioned
by outer lane volume within the 500 truck slots per hour. The hourly
mix in both places is an estimate.

The northbound Cherry Avenue crossing uses [seven mapped lanes](https://www.openstreetmap.org/way/35741120/history/18).
A four-lane mainline joins two ramp approaches with two lanes and one
lane. The next sections have six and five lanes. The [placement tag](https://wiki.openstreetmap.org/wiki/Key:placement)
keeps the survey line between lanes two and three from the left.
The model keeps four through streams fixed there. The extra pavement
continues to the [Summit Avenue exit](https://www.openstreetmap.org/way/336934192).
Ramp volumes and the order in which individual lanes merge remain
unverified. The Friday noon profile test conserves 4,419 admissions
through all three widths.

Each lane has an independent clock. A ticket keeps its paint, direction
and vehicle type across cells, tile boundaries and hour changes. Hourly
admission changes at the measuring point. Existing cars keep moving.
A new camera position enumerates only intersecting stretches and reuses
the depth buffer. There is no fixed limit on visible traffic.

The Blood tests check actual tickets in both directions at three counters,
including the Pacific hour boundary, lane occupancy, weekly conservation,
time reversal and depth ordering beyond the previous 320-vehicle buffer.
The full week enumerates 3,696,000 candidate tickets across 672
directional hours at Jean and Primm. It checks actual admissions by
class and excludes an all-truck hour in any active lane.

The [bridge probe](../../tools/check_atlas_crossings.sh) reads the same
route and opposing surveys as the wallpaper. It places a marker on each
of 137 lane axes at 48 crossings at six zoom levels. Both the deck pixel
and the restored traffic mask must agree, including inside the Vegas
transition mesh. The [rig probe](../../tools/check_atlas_rig.sh) tests
a northbound Barstow bend at 121 positions forward and in reverse.
It checks the trailer, cab, hitch, replay and clearance from the divider.

## Obtain the numerical release

Use the [optional public road pair](PUBLIC-ROADS.md) to stage and verify
OPP2 with VUC1. A working OPP1 file remains supported. Keep it intact when
trying the new edition in a separate directory.

## Rebuild opposite.bin

OPP2 comes from four US Census Bureau [2026 TIGER/Line All Roads](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/)
features. The join to the published [drive survey](DRIVE-SURVEY.md)
uses exact TRS1 tile and road records. No OPP1 file, vehicle observation,
map image or live service is needed. Keep the generated file outside Git.

| Stream | County | LINEARID | First → last source vertex, inclusive |
| --- | --- | ---: | ---: |
| I-15 north | San Bernardino | 1104747998929 | 49 → 2825 |
| I-15 north | Clark | 1104257608089 | 2078 → 1599 |
| I-10 east | Los Angeles | 11015922199899 | 45 → 629 |
| I-10 east | San Bernardino | 11015922199900 | 0 → 186 |

Start at the repository root with Python 3.11+, NumPy, SciPy, pyproj,
PyShp, curl and unzip. The [builder](../../tools/terrain/opposite.py)
checks the three Census ZIPs and both consumed drive files by SHA-256.
Use an empty directory outside the source tree.

```sh
set -eu
out=$(mktemp -d)
url=https://github.com/xberenguer/mini-world-blood/releases/download/mojave-drive-20261229
curl -fLsS "$url/drive-survey.zip" -o "$out/drive-survey.zip"
(cd "$out" && echo '37b92241e871fd46ef832b8112bc74f96609254967ff12473cf5be994d9ce2e0  drive-survey.zip' | shasum -a 256 -c -)
unzip -jq "$out/drive-survey.zip" '*i15-route.bin' '*i15-streets.bin' '*i15-return.bin' -d "$out"
for county in 32003 06071 06037; do
    zip="tl_2026_${county}_roads.zip"
    curl -fLsS "https://www2.census.gov/geo/tiger/TIGER2026/ROADS/$zip" -o "$out/$zip"
done
python3 -B tools/terrain/opposite.py "$out" "$out" "$out/opposite.bin"
echo "$out/opposite.bin"
```

The builder refuses to overwrite an existing file. The expected SHA-256 is
`51816881557f0e04d6271df279627398b8ee37e7cd1438959a87ff83e12472d9`.
For a numerical release, distribute that file beside the matching drive
layers with these source credits. Older viewers accept only OPP1. Keep
their working copy separate. The viewer checks both the full revision
header and the matching whole-file CRC before making either edition visible.

Run the [combined proof](../../tools/check_opposite.sh) with Blood and
the current outer-valley VFO1 traffic survey. VFO1 belongs to the valley
release, separate from the eight-layer drive.

```sh
tools/check_opposite.sh "$out" "$out/opposite.bin" "$valley/mountain-traffic.bin"
```

The proof checks every class-4 link along the two axes, corruption and
truncation, the release crossing at Jean, the Barstow rig and all 822
bridge checks. It supplements the full desktop `--road-check`.

### Survey precision and provenance

Each county pair meets at the identical geographic endpoint. Stationing
sums the original projected chords before rounding to millimetres. The
axes span 357,860.331 m north and 62,363.203 m east. The renderer keeps
its narrower traffic limits and both lane evidence gaps. The links span
1,042 tiles. Of 4,025 chords, 871 split across tiles and 388 stored pieces
run opposite travel order. The maximum endpoint discrepancy measured
against the source axes is 0.090 m rounded up. This measures TRS1 rounding.
TIGER represents the 2026 road edition. It does not verify lane-level
position, lane changes, construction or historical road closures on the
simulation date. The traffic model continues to use the dated count
sources above. A replay changes the modeled clock on this fixed survey.

OPP2 retains the existing renderer offsets for its two 64-byte axis
descriptors, 4,027 vertex records and 5,063 signed links. Its source
audit data are distinct. Bytes 96–127 hold four little-endian 64-bit
LINEARIDs in the order above. Vertex word four stores the source row
(zero-based) in its upper 16 bits and the original vertex index below.
Byte 84,940 begins one 16-bit TRS1 tile ID per link. At byte 95,068,
five SHA-256 digests identify I15B, TRS1 and the Census archives in
Clark, San Bernardino and Los Angeles order. The remaining bytes are
reserved zeros so both revisions fit the same bounded reader.
