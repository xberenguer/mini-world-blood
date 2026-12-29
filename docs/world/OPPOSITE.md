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
  California five-axle share. Lane splits, speeds, headways, taper lengths
  and merge behavior are estimates. Survey counts do not identify cars.

Each lane has an independent clock. A ticket keeps its paint, direction
and vehicle type across cells, tile boundaries and hour changes. Hourly
admission changes at the measuring point. Existing cars keep moving.
A new camera position enumerates only intersecting stretches and reuses
the depth buffer. There is no fixed limit on visible traffic.

The Blood tests check actual tickets in both directions at three counters,
including the Pacific hour boundary, lane occupancy, weekly conservation,
time reversal and depth ordering beyond the previous 320-vehicle buffer.
