# Two-way motorway traffic on the wallpaper

The wallpaper uses the I15B and TRS1 data from the
[drive survey](DRIVE-SURVEY.md). The independent drive follows its own
return alignment. Neither view uses live vehicle locations.

## Geometry

OPP1 (98,712 bytes, CRC32C 00524ffc) registers 5,063 pieces from the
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
The short northbound gap from 22,125 to 22,995 m retains the base pavement
and has no attributed lanes or cars. The eastbound uncertainty at 34,410
to 36,120 m falls inside LA, outside this layer.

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
