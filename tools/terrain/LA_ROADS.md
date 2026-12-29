# Downtown Los Angeles roads

The four-kilometre square centers on [City Hall](https://ohp.parks.ca.gov/pages/1067/files/CA_Los%20Angeles%20County_Los%20Angeles%20City%20Hall_DRAFT.pdf#page=73). The state historic nomination gives 34.053762, −118.242921. In WGS84 / UTM zone 11N (EPSG:32611), the rounded anchor is 385288 E, 3768814 N. The local grid runs 2,000 m each way from there. This district shares the Mojave survey's UTM axes. The intercity route remains a separate overview.

## Rebuild and inspect

Keep the four pinned JSON inputs and numerical output outside Git. Use Python 3.11 or newer with pyproj (checked with 3.8.0) and Blood 0.0.22. The tools read local files only. The packer checks the input digests in [pack_la_roads.py](../pack_la_roads.py) and requires a new output path.

```sh
python3 tools/test_pack_la_roads.py
python3 tools/pack_la_roads.py INPUT_DIRECTORY /tmp/la-roads.bin
blood test --release --guard -k 'LA road' -k 'LA City Hall' -k 'LA local'
tools/check_la_roads.sh /tmp/la-roads.bin /tmp/la-road-frames
```

The last command requires a new output directory. It renders six standalone road checks on neutral ground with the same printable 5×7 ASCII pass as the city. Index 0 shows the entire district. Index 1 centers City Hall. Indices 2 and 3 show the Four Level interchange by day and night. Index 4 follows the Sixth Street Viaduct and 5 returns to City Hall at night.

| Index | Local east, north in m | Zoom | Visible segments including edge padding |
| --- | --- | ---: | ---: |
| 0 | 0, 0 | 0.5 | 9,846 |
| 1 | 0, 0 | 1 | 6,841 |
| 2 and 3 | −532, 992 | 4 | 787 |
| 4 | 1,480, −1,730 | 3 | 358 |
| 5 | 0, 0 | 5 | 399 |

Five local macOS release runs gave identical frame bytes. Median draw times by index were 8.5, 12.9, 9.1, 9.4, 2.6 and 7.7 ms. Each trial averaged four draws after one warmup. Timings exclude clearing, glyph projection and file output.

## Source snapshots

Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit the source when displaying the layer and make the derived road data available under the same license. The [Overpass](https://overpass-api.de/api/interpreter) response in `roads.json` has base time 2026-12-28T20:36:08Z. The query used a margin around the projected square before clipping.

```text
[out:json][timeout:60];way["highway"](34.0341401,-118.2664991,34.0733830,-118.2193517);out body geom;
```

Of 13,788 ways in the response, 2,666 contribute 257.727 km of carriageways. This includes freeways, ramps, arterial and local streets, busways, public alleys and selected named service roads. Footpaths, parking aisles, private roads and construction lines stay out. Lane counts, grade, bridge, tunnel and surface tags are used where present. Widths and street finishes are illustrative. The freeway model starts with [Caltrans' 12-foot lane](https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-032020.pdf#page=1) and an estimated shoulder allowance. The 414 bridge segments get raised edges. The 35 enclosed tunnel segments are omitted from the visible surface. A single structure may cover multiple segments.

The [City of Los Angeles Bureau of Street Lighting](https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0) supplied 10,199 mapped points on December 29, 2026. The three `light-OFFSET.json` pages came from that layer's `query` endpoint with the following parameters. Live source responses can change. A later result needs a separate review and pin.

```text
geometry=383288,3766814,387288,3770814
geometryType=esriGeometryEnvelope
inSR=32611
outSR=32611
spatialRel=esriSpatialRelIntersects
returnGeometry=true
geometryPrecision=3
outFields=OBJECTID,STATUS,POSTDESC,LAMPA,LAMPB
orderByFields=OBJECTID ASC
resultRecordCount=4000
resultOffset=0, then 4000, then 8000
f=json
```

Of these, 6,957 distinct locations with supported pole or bridge descriptions and an `AsBuilt` or `Energized` status fell on or within six metres of an estimated exposed road edge. The lamp type and nominal wattage guide the hue and pool size. Power, color temperature and operation at a given hour are simulated. No traffic, closures or current lamp state are inferred.

## LAR1 wire layout

`la-roads.bin` is 199,934 bytes. CRC32C is `b0f5b527` and SHA-256 is `fb4eebbd3cf34488b7f269287561e7a05a5ccd303bd4b9e22a129fa7fbdea58d`. All fields are little endian.

* Twenty-four u32 header words hold magic, EPSG, origin E/N, half-span, coordinate and width scales, OSM Unix seconds, lamp survey day, way/segment/lamp counts, bridge and tunnel segment counts, both strides and eight cumulative indices for grades −3 through +3.
* Each 16-byte road record holds four signed i16 endpoint coordinates, u8 width, u8 class, i8 layer, u8 flags, u8 lanes, u8 stripe phase in quarter metres and u16 local way index. Flags, low bit first, are bridge, tunnel, one-way, lit, concrete, explicit lane count, covered and explicitly unlit. Class order and default widths are in the packer.
* Each six-byte lamp record holds two signed i16 coordinates, u8 lamp family and u8 watts capped at 255. Coordinates use 1/16 m and widths 1/8 m. Source clipping uses 1/256 m.

Validate immutable bytes once with `la_roads_valid`. The caller supplies the ground and calls `la_roads(mut view,roads,LaView{},day)` before buildings and the final ASCII projection. Day is 0–256. The 1280×832 working field holds RGB24 in u32. The returned count includes the padded camera margin. `la_xy` projects local metres and height above ground. `la_ground` inverts the ground plane, returning east as x and north as y.

## Echo Park extension

The second LAR1 district centers on 383788 E, 3771064 N. In City Hall metres the bounds are −3,500 to 500 east and 250 to 4,250 north. Downtown retains all roads and lamps inside its square. The packer subtracts that square from each new line before rounding the endpoints. This adds 11.625 km² and keeps the downtown file unchanged. The result spans 27.625 km².

Use a separate input directory with three files. The second OpenStreetMap response, also named `roads.json`, has the same 2026-12-28T20:36:08Z base time and [ODbL attribution](https://www.openstreetmap.org/copyright) as downtown. The query returned 10,891 ways.

```text
[out:json][timeout:60];way["highway"](34.0542590,-118.2830579,34.0935081,-118.2358918);out body geom;
```

Use the same December 29 [Bureau of Street Lighting](https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0) query above with `geometry=381788,3769064,385788,3773064` and offsets 0 and 4000. The two pages contain 5,424 mapped fixtures before filtering.

```sh
python3 tools/pack_la_roads.py --echo ECHO_INPUT /tmp/la-echo-roads.bin
tools/check_la_roads.sh /tmp/la-roads.bin /tmp/la-echo-frames /tmp/la-echo-roads.bin
```

The extension adds 1,185 ways split into 6,166 segments over 170.724 km, including 22 bridge and one enclosed tunnel segment. It adds 2,731 selected lamp positions. None duplicates a downtown position. The nearest modeled road edge is about 12.4 m from [Echo Park Lake](https://www.openstreetmap.org/relation/3250889). All 96 lamps within 150 m of the mapped shore are on land.

`la-echo-roads.bin` is 115,138 bytes. CRC32C is `3853b163` and SHA-256 is `0f22d077bd859db7851e4a2296e60b828810df35e3008c970b7184bea6f43ced`. Validate with `la_echo_roads_valid` on load. Call `la_echo_roads(mut view,echo,v,day)` after `la_roads` and before buildings. Both take the same City Hall camera.

The probe checks the 36 road ends on the shared boundary in both directions. Each has exactly one match in position, width, class, layer, flags and lane count. It repeats the first six downtown views alone and adds five views of both districts. The day and night lake views use a neutral background to isolate the road system.

| Index | Check | Local east, north in m | Zoom | Visible segments including edge padding |
| --- | --- | --- | ---: | ---: |
| 6 and 7 | Echo Park Lake by day and night | −1,600, 2,200 | 3 | 937 |
| 8 | Northwest corner of the downtown square | −2,000, 2,000 | 5 | 420 |
| 9 | Western join | −2,000, 1,300 | 4 | 474 |
| 10 | Both districts | −750, 1,125 | 0.34 | 16,011 |

## Optional South Park roads

This third 4 km window has UTM center (382538, 3766064), or (−2750, −2750) metres from City Hall. The original district owns the 1,250 × 1,250 m overlap, leaving 14.4375 km² of new coverage. All 34 shared road ends match the downtown edition on position, width, lane count, class, flags and grade. The largest difference in dash phase at those joins is 0.246 m.

**Loading.** Preserve the existing Civic and Echo files. The additional numerical file is `la-south-roads.bin` at 176,410 bytes. Its SHA-256 is `76db0dc4e44c8bf37dc5f13c8cfa1793f072ee14ab13a136695293fa73afc6a9` and CRC32C is `9c0e208e`. Bound input by `LA_SOUTH_ROAD_BYTES`, check `la_south_roads_valid(data)` once and retain the validated bytes. Skip this layer for a missing or invalid add-on. Call `la_south_roads(mut view,data,v,day)` after the other roads and before buildings when refreshing the static cache. Use the same City Hall camera and light level. Invalidate that cache if the enabled district set changes.

The © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) snapshot uses the same timestamp and ODbL terms as downtown. Of 12,423 ways returned, 2,099 contribute 8,767 segments over 270.466 km. These include 714 elevated bridge and three hidden tunnel segments. Construction on West Pico Boulevard between Figueroa Street and L.A. Live Way is omitted from the open network, consistent with the [Convention Center's December 2025 through March 2028 closure notice](https://www.laconventioncenter.com/visit/visit/getting-here). The December 29 [Bureau of Street Lighting](https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0) responses at offsets 0, 4000 and 8000 contain 8,364 records. The selection keeps 6,007 distinct positions.

```sh
python3 tools/pack_la_roads.py --plan -2750 -2750
python3 tools/pack_la_roads.py --south SOUTH_INPUT /tmp/la-south-roads.bin
tools/check_la_roads.sh /tmp/la-roads.bin /tmp/la-three-frames /tmp/la-echo-roads.bin /tmp/la-south-roads.bin
```

The first command prints the exact Overpass query and lighting envelope. All other light query parameters match downtown. Planning is offline. For another window, pass its City Hall offsets in whole metres, review both responses and pin their hashes, date and final pack digest in `DISTRICTS`. Append the window after its predecessors. The packer subtracts the union of earlier intersecting squares in Q8 before rounding road endpoints to Q4. A fixture exactly on a shared boundary belongs to the earliest window. Each new edition also needs a validated loader and a seam check against every adjacent edition.

The probe with both optional packs renders the eleven original views unchanged, verifies joins in both directions and checks six more printable 5×7 frames. Three clean macOS release builds reproduced all seventeen byte for byte.

| Index | Check | Local east, north in m | Zoom | Visible segments including edge padding |
| --- | --- | --- | ---: | ---: |
| 11 | Figueroa at 11th Street | −2,074, −1,091 | 4 | 431 |
| 12 and 13 | Santa Monica and Harbor freeways by day and night | −2,892, −1,700 | 3 | 1,307 |
| 14 | Figueroa at Exposition Boulevard | −3,686, −3,890 | 3 | 762 |
| 15 | Southwest corner of the downtown square | −2,000, −2,000 | 4 | 724 |
| 16 | All three districts | −1,375, −250 | 0.28 | 24,775 |

## US 101 through traffic

Call `la_traffic(mut view,depth,roads,v,ms,day)` on a fresh copy of the cached 1280×832 ground, streets and buildings. The u16 building depth uses zero for open ground. The pilot reads the same validated downtown road edition. It returns the number of vehicles that changed a working pixel. Finish the scene before the 5×7 pass.

At `LaView{east: -532.0,north:992.0,zoom:12.0}`, compare UTC milliseconds `1798473600000` and `1798473600500` for the Four Level interchange during the simulated Monday morning peak. Try `1798513200000` for evening lighting. `LaView{east:150.0,north:278.0,zoom:22.0}` shows traffic passing under North Spring Street. Run `blood test --release --guard -k 'LA traffic'` for admission, clock change, clearance and depth checks.

The mapped paths from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) use 67 northbound and 59 southbound segments from the downtown file. The three through lanes on each carriageway run under [North Alameda Street](https://www.openstreetmap.org/way/186220856) and [North Bonnie Brae Street](https://www.openstreetmap.org/way/173268113), about 3.13 and 3.14 km. Lane counts and the [northbound](https://www.openstreetmap.org/way/607788623) and [southbound](https://www.openstreetmap.org/way/1343743555) splits are mapped. Lane center offsets, 3.54 m spacing, vehicle dimensions, speed profiles and taper distances are illustrative. The lateral offsets narrow near Broadway and the Four Level where adjacent axes converge. Eighteen mapped spans on nine crossing streets mask the vehicle bodies and lights. The pilot omits ramp and exit-only movements.

The [Caltrans Traffic Census Program](https://dot.ca.gov/programs/traffic-operations/census) reports 221,000 average daily vehicles and a 13,500 peak hour between Spring Street and Route 110. See rows 4156–4157 of [2024 AADT](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-traffic-volumes-ca-a11y.xlsx) for the adjacent ahead and back values. Row 2031 of [2024 Truck AADT](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-truck-aadt-a11y.xlsx) gives 7,713 trucks, an estimated 3.49% share.

The pilot applies a modeled three-quarter through share to that reference section and carries those streams along the whole path. A regular 24-hour day produces 165,750 simulated admissions, with a weekday peak of 10,125 across six lanes. Weekday and weekend curves, even directional split and truck placement on the outer through lane are assumptions. The hourly figures are simulated. Pacific clock changes skip or repeat an hour while ticket identity follows elapsed UTC time. The same instant is reproducible after a jump or camera change.

On these segments the static median and broken lane paint use the same lateral offsets as the drivers. Adjacent projected lines meet on their angle bisector so an endpoint cannot paint across the next marking. At `LaView{east:0.0,north:400.0,zoom:42.0}` the Hill Street overpass crosses a particularly tight pair of carriageways. This is an illustration of through movement on tagged roads. The individual lane markings and widths are estimates.

## Broadway through traffic

The same call now covers one lane each way between 7th and Temple on 65 connected downtown road segments. At First Street use `LaView{east: -242.0,north: -11.0,zoom:11.0}` and compare UTC milliseconds `1798513200000` and `1798513207500` for the evening release. At Third use `LaView{east: -475.0,north: -304.0,zoom:9.0}`. The cars fade in and out within the measured path, before the next control at Aliso. The lamp pairs face the camera according to travel direction. Building depth hides the signal heads, cars and their lights.

### Historical counts

[Los Angeles Department of Transportation traffic data](https://maps.lacity.org/lahub/rest/services/LADOT/MapServer/21) provides the underlying counts. The weekday references are the 96 quarter-hour northbound values [south of First](https://navigatela.lacity.org/dot/traffic_data/automatic_counts/BROADWAY.1st.150416.S-AUTO.pdf) and southbound values [north of First](https://navigatela.lacity.org/dot/traffic_data/automatic_counts/BROADWAY.1st.14150416.N-AUTO.pdf) on Thursday, April 16, 2015. The weekend reference uses both directions [between Third and Fourth](https://navigatela.lacity.org/dot/traffic_data/automatic_counts/BROADWAY.3RD.4TH.140201-AUTO.pdf) on Saturday, February 1, 2014.

The [March 23, 2017 manual count at First](https://navigatela.lacity.org/dot/traffic_data/manual_counts/8526_1STBRO170323.pdf) records 2,683 through movements out of 3,994 northbound approaches and 1,830 out of 3,057 southbound during 7–10 a.m. and 3–6 p.m. Apply these fractions to each interval and round to nearest. Pacific time selects the interval and UTC time identifies each admission.

| Reference day | Counted north / south | Simulated through trips north / south |
| --- | ---: | ---: |
| Thursday | 8,815 / 8,009 | 5,922 / 4,795 |
| Saturday | 8,863 / 6,186 | 5,954 / 3,702 |

These are illustrative flows. Applying the same fractions across blocks, hours and years is an assumption. Current traffic, turning movements, service schedules and protected arrows are outside this model.

### Signal locations and timing

[City signal locations](https://maps.lacity.org/lahub/rest/services/LADOT/MapServer/30) 4463, 3823, 3597, 4437, 4633, 4169, 2428 and 147 correspond to 7th through 1st and Temple. Compare against the road snapshot and these © OpenStreetMap contributors signal nodes. Project each to distance along the connected route from local (−1081.875, −1068.625) metres. The Overpass snapshot has the same base time as the downtown roads.

```text
[out:json][timeout:30];node["highway"="traffic_signals"](34.0341,-118.2831,34.0936,-118.2193);out body;
```

The two midblock controls south of 5th use OSM nodes 9615046582 and 9615046585. City sites 4171 and 1680 each have two directional nodes (9684313828 and 9684313829, 8873643376 and 473884418). Each pair shares one clock. Overlapping city records at 4th, 5th and 6th add no extra stop.

The 90-second cycle, offsets, stop distances, lamp placement and speeds are simulated. Through traffic gets 47 seconds of green at streets or 69 seconds at midblock crossings, followed by three seconds of amber. The first release reserves 2.1 seconds after green and the last reserves one second before amber. Cars approach at up to 10 m/s, wait 6.9 m apart and discharge at least two seconds apart. The release guard tests both directions over a Thursday and a Saturday and checks that every modeled queue fits beyond the previous crossing.

### Replay checks

```sh
tools/check_la_roads.sh /tmp/la-roads.bin /tmp/la-traffic-frames --traffic
```

This standalone check uses a neutral background and no buildings. It requires a new output directory. It tests the opposing inner lanes at 0.25 m increments for at least 3.60 m between sampled centers. It checks all six paths at each of the nine overpasses, then verifies a shift of 80 by 48 working samples across 940,800 overlapping samples. At Broadway it checks the two streams against the road edge every 0.25 m, repeats the camera shift and covers the full frame with a depth mask. The probe also jumps five hours away and compares the restored traffic field to its original value. Each pair of saved frames advances 500 ms.

| Frames | Camera | Start UTC milliseconds | Vehicles changing the field, first frame | Working samples changed after 500 ms |
| --- | --- | ---: | ---: | ---: |
| 0 and 1 | Four Level morning | 1798473600000 | 48 | 26,285 |
| 2 and 3 | Four Level evening | 1798513200000 | 37 | 29,576 |
| 4 and 5 | Spring Street | 1798473600000 | 23 | 33,932 |
| 6 and 7 | Hill Street | 1798473600000 | 12 | 52,462 |
| 8 and 9 | First and Broadway | 1798513200000 | 9 | 3,126 |
| 10 and 11 | Third and Broadway | 1798499700000 | 5 | 963 |

Each frame passed the printable 5×7 cell check. All twelve frames repeated byte for byte in three local macOS release builds. The first eight match the original freeway replay.

## Street lighting after dusk

The original downtown and Echo Park districts share 9,688 selected fixtures. The Bureau of Street Lighting inventory classifies 8,972 as LED and 634 as high-pressure sodium. The remaining 82 use the other lamp families accepted by the packer. Each fixture uses its surveyed position. The [Bureau's notes on streetlights](https://www.lalights.lacity.org/residents/stlighting_and_benefits_of_stlights.html) describe a range of LED colors, generally on the warmer side. In this illustration sodium is amber and LED colors run from warm to cooler white according to the nominal power group. The color assignment, reach and brightness are simulated. The inventory does not specify the color temperature of each selected fixture.

The city's [street lighting design guidelines, page 7](https://ladot.lacity.org/sites/default/files/2022-08/bsl-street-lighhting-design-standards-and-guidelines.pdf#page=7) distinguish local, collector and major streets and give higher illumination targets to intersections. The renderer applies that ordering where major roads and collectors cross at grade. It excludes bridge crossings from the extra boost and keeps broad reflections off covered or explicitly unlit stretches. Only the short glow at the fixture can extend onto a sidewalk. No lamp outages or measured lux levels are inferred.

While caching a night view each district temporarily uses one byte per working sample for road class, axis, bridge and intersection coverage. The surface mask is discarded before traffic animation. Both existing LAR1 files stay unchanged. The eleven-view road probe above checks downtown, Echo Park and joins. Eight daylight images remained byte-identical when this lighting was added. The three night checks changed at indices 3, 5 and 7.
