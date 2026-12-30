# San Pedro Bay traffic

Los Angeles and Long Beach share one shoreline, UTC clock, ship renderer and set of berth positions. The Blood scene uses **modeled movements by default** on every platform. A local operator can supply a dated archive or a fresh receiver snapshot. No account, network connection, feed, radio or personal file is required to run the scene.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798569694500,-47000,-40520000,1720"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../../docs/gallery/la-pilot.webp"><img src="../../docs/gallery/la-pilot.gif" alt="A pilot boat runs beside the starboard side of a loaded container ship leaving Los Angeles."></picture></a>

The pilot boat is the small craft below the carrier. [Replay both ports](../../docs/la/HARBOR.md).

## What is measured

- The [OpenStreetMap survey](harbor.osmql) dated 2026-12-30 02:14:05 UTC contains coastlines, 12 islands, pier footprints, breakwaters and navigation marks. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [shared reader](harbor_osm.py) verifies the pinned extract. The generator checks the projection, scanline capacity and all 29 model hulls against water, shoreline distance and one another. Preserve these attributions and the ODbL terms with the generated geography.
- [NOAA ENC Direct to GIS](https://nauticalcharts.noaa.gov/learn/encdirect/) supplied [berth labels](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/49), [anchor positions](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/65) and [fairways](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/208) consulted on 2026-12-30 UTC. The two curved approaches pass through Angels Gate and Queens Gate to LA 406 and LB 26. The final turns and short lateral moves follow the available water to each quay. The 11 anchor positions are selected from B, D and F areas.
- The 94 single-color light points use mapped colors, characteristic, available periods and sequence intervals. Actual synchronized phases are unknown. The scene models missing heights, narrow rock crests on centerline-only breakwaters and ship lights informed by [USCG rules 23 and 30](https://www.navcen.uscg.gov/navigation-rules-amalgamated). It is an illustration. Never use it for navigation.

[NOAA Coast Pilot 7 chapter 4](https://nauticalcharts.noaa.gov/publications/coast-pilot/files/cp7/CPB7_C04_WEB.pdf) paragraphs 318–323 describe black and white LA and yellow and white LB pilot boats, normal boarding to starboard and tug assistance. The [Los Angeles Pilot Service](https://portoflosangeles.org/business/pilot-service) identifies buoy 3 for an ordinary arrival. The model meets the carrier nearby, and approximately one nautical mile south of buoy LB at Long Beach. The launch matches the carrier’s speed in both directions. A separate tractor tug works on the open side during the approach and departure. The arrival and departure windows allow crane handling to pause while lines are being secured or released. The [Long Beach dispatch board](https://dlex.jacobsenpilot.com/dailydispatch/dailyloglist.aspx) provides public context for the range of move types. It is neither queried by the software nor republished.

Aerial lights fade through the visible sectors of [Rule 21](https://www.law.cornell.edu/cfr/text/33/83.21). A pilot on duty shows white over red under [Rule 29](https://www.law.cornell.edu/cfr/text/33/83.29). [Rule 30](https://www.law.cornell.edu/cfr/text/33/83.30) informs the white anchor pair and working illumination of large anchored vessels. The wake follows a simplified [Kelvin envelope](https://science.nasa.gov/earth/earth-observatory/waves-in-the-sky-behind-the-auckland-islands-91435/) with a narrower animated propeller wash. Real wakes depend on speed, depth, weather and hull design.

Ship dimensions, occupancy, loading, tide swing, launch routes, turns and schedules in the fallback are illustrative. Container, tanker, passenger, tug and pilot silhouettes have different equipment. The same sample selects the hulls alongside the quay for cranes. When a dated archive has no usable reports at an instant, the offline model eases in after a short gap. Partial observations leave gaps to avoid duplicate ships.

See [the shared water palette](PORTSEA.md) for depth-band attribution, dates, overlap and rendering checks.

## Passenger routes and channel calibration

[San Pedro Berth 95](https://portoflosangeles.org/business/terminals/passenger/catalina)
and [Long Beach Catalina Landing](https://catalinaexpress.com/long-beach-port/)
are the starting points. The approach curves follow OpenStreetMap ways
[160300230](https://www.openstreetmap.org/way/160300230),
[160300231](https://www.openstreetmap.org/way/160300231) and
[46737576](https://www.openstreetmap.org/way/46737576), consulted at the
same UTC survey time. The model adjusts the tip of each route to leave
room to turn clear of the pier. Only the part inside the harbor survey
is rendered. Offshore traffic fades at the mapped water edge.

The pinned geometry also supplies seven water polygons adjoining the mouths
of the LA River, Dominguez Channel and local marinas. The coastline alone
closed off 1.56 km of the Long Beach route. The generator now joins
those polygons before subtracting the surveyed islands and pier footprints.
The 2026-12-30 check found 64 connected-water rings. A separate enclosed
lagoon brings the visual survey to 65 rings and at most 34 scanline cuts.
The fixed array allows 40. The local AIS packer and the shared ferry
model stay in the connected water.

The [operator timetable](https://catalinaexpress.com/schedule-fares/)
published for October 20, 2026 through March 31, 2027 supplies the
Pacific departure windows. It includes a Friday evening change, a
Thanksgiving exception, and separate San Pedro legs via Two Harbors.
Return times use approximate published passage lengths. Outside those
dates the pattern is illustrative. There is no live reservation, delay
or cancellation feed. The larger crossing uses a twin hull and separated
jet wash informed by the [operator fleet](https://catalinaexpress.com/about-us/fleet/).
Hulls, deck layouts, paint, lighting, pier turn times and offshore
approaches are representative. An observed passenger vessel with an
unknown hull form keeps the generic passenger silhouette.

The table below counts center crossings in the **filtered 2026-09-30 UTC
archive**. Each west-to-east line joins opposing mapped breakwater tips.
Moving a center onto the line and continuing across counts once. Speed is
the median speed over ground at the start of the crossing segment. An
individual vessel can contribute repeatedly. The count represents transits. The passenger class includes more
services than the two model ferries. The table describes a single day,
subject to reception gaps and geometry rejection.

| Gate | Class | In | Out | Median length × beam, m | Median m/s |
| --- | --- | ---: | ---: | ---: | ---: |
| Angels | Cargo | 5 | 3 | 317.5 × 44.5 | 4.45 |
| Angels | Tanker | 1 | 2 | 186 × 23 | 4.10 |
| Angels | Passenger | 13 | 10 | 32 × 7 | 7.90 |
| Angels | Tow and tug | 9 | 7 | 30 × 11 | 3.40 |
| Angels | Pilot | 10 | 9 | 17 × 5 | 11.20 |
| Queens | Cargo | 2 | 5 | 272 × 35 | 4.00 |
| Queens | Tanker | 2 | 1 | 244 × 42 | 2.90 |
| Queens | Passenger | 7 | 7 | 44 × 12 | 9.20 |
| Queens | Tow and tug | 2 | 3 | 32 × 12 | 2.60 |
| Queens | Pilot | 2 | 1 | 21 × 6 | 9.10 |

Each pilot launch, assist tug and passenger hull uses its gate's median
dimensions. The pilot speed follows its carrier during a transfer.
The negative-time cargo legs continue through the offshore activity
bands to the southern edge. These are modeled connectors beyond the
charted fairways. The reported speeds only describe this sample and
are distinct from [published port speed rules](https://portoflosangeles.org/kmedia/getmedia/032862cd-8f0b-4167-8c50-9aa149c34e1f/2026-pola-mariners-guide#page=45).

## Queen Mary at Long Beach

At `--la-view 1798478546000 4518000 -33420000 6700`, the ship fills the
center of the frame. Try `1798514508000 4518000 -33420000 4200` for the
hotel at night, or change the zoom to `1450` to see the district.

The [extra OSM survey](port_liner.osmql) uses the same date, attribution
and license as the coastline. Way [438331516](https://www.openstreetmap.org/way/438331516)
sets the orientation and 17 hull sections. The mapped rectangle measures
310.22 × 36.74 m. Ways 439768915–917 locate the three funnels. The
9,137.91 m² footprint clears the shore of way 44687400 by at least
7.47 m. This enclosed basin is visible even when the liner fades away
at regional scale. Moving ships cannot enter it.

The [National Register description](https://npgallery.nps.gov/GetAsset/NRHP/92001714_text#page=2)
documents the teak, white upper decks, black sides, two masts and
red funnels with black bands. The [ship's guide](https://www.queenmary.com/files/6994/QM24_Guide_Map_July_ADA.pdf)
gives a 220.68 m promenade and elliptical 10.97 × 7.1 m stacks.
The forward stack reaches about 43.17 m above the water when using
the original 12 m draft. Current draft, other heights, railings, deck
machinery and window placement are estimates. The davits reflect the
[2022 lifeboat removal project](https://slcprdwordpressstorage.blob.core.windows.net/wordpressdata/2022/06/06-23-22_44.pdf#page=2).

The hotel has no running lights, smoke or wake. The sun casts a
continuous deck shadow. Room lights vary with the selected clock and
return to the same pattern on rewind. The [local holiday guide](https://www.visitlongbeach.com/blog/the-most-instagrammable-holiday-spots-in-long-beach/)
describes the illuminated stacks. December timing and colors are
illustrative. No guest counts or live lighting data are used.

The county boarding structure remains visible in front. With the
registered LAH1 ring, the only intersecting roof starts at byte
4051256. Its 1,324.625 m² outline overlaps the ship by just 0.2674 m².
Keep the original building, its shade and its low-zoom fallback.
The optional `--ring` check below verifies this against the local pack.

## Reproduce the coast

Use Python 3.12 with Shapely and pyproj in a local environment. Run from the repository root. A normal check compares the generated source to Git. Add `--write` only to refresh a reviewed survey.

```sh
work=$(mktemp -d)
curl -fsS --data-urlencode data@tools/terrain/harbor.osmql \
  https://overpass-api.de/api/interpreter -o "$work/harbor.json"
python3 tools/terrain/port_traffic.py "$work/harbor.json"
curl -fsS --data-urlencode data@tools/terrain/port_liner.osmql \
  https://overpass-api.de/api/interpreter -o "$work/liner.json"
python3 tools/terrain/port_liner.py "$work/liner.json"
# Optional, with the registered county ring locally available
python3 tools/terrain/port_liner.py "$work/liner.json" --ring /path/to/la-basin-ring.bin
```

## Busy samples and coverage

The PAI1 reader, replay, current receiver and drawing pass share a limit
of 768 time segments in each minute. Segments from one moving ship can
occupy different portions of the same minute. The viewer selects active
intervals before culling offscreen hulls and sorting by waterline. A
129th active report no longer sends the harbor back to modeled traffic.
The berth service gets up to 48 eligible moored container hulls. It does
not cap the vessels drawn. Fishing craft, sailboats, pleasure boats,
service vessels, tankers, bulk carriers, unspecified cargo and unknown
types have separate handling. A cargo code alone cannot identify a
containership or a company.

The public web scenes remain repeatable simulations. For the native
viewer, coverage depends on the supplied feed, receiver range, dates,
position quality and the checks below. No receiver can supply unreported
craft. No vessel identity, callsign, history or receiver address is
required by the renderer. The capacity guards use synthetic traffic.

## Optional private historical replay

The [NOAA AIS FAQ](https://coast.noaa.gov/data/marinecadastre/ais/faq.pdf) explains the archive lag, coverage and use conditions. The [daily catalog](https://noaaocm.blob.core.windows.net/ais/csv2/csv2026/index.html) provides historical data. Keep downloads, generated observations, receiver details and identifiers outside Git, public releases and the browser bundle. Use only data you are allowed to receive and process. No commercial tracking site is scraped.

Set `RUNTIME` to the private data directory from which the native renderer starts. Keep that directory outside any checkout. The packer needs the Python `zstandard` module for NOAA files. It reads one UTC day, refuses to replace an existing file and creates a mode 0600 timeline. The native host reads `port-traffic.bin` at startup. Only the matching UTC instants use it. The operator retains or removes this file.

```sh
curl -fsS https://noaaocm.blob.core.windows.net/ais/csv2/csv2026/ais-2026-09-30.csv.zst \
  -o "$work/day.csv.zst"
python3 tools/terrain/port_observations.py archive "$work/harbor.json" \
  "${RUNTIME:?}/port-traffic.bin" --input "$work/day.csv.zst" --utc 2026-09-30T00:00:00Z
```

Generate a count-only aggregate comparison from the private daily pack.

```sh
python3 tools/terrain/port_profile.py "${RUNTIME:?}/port-traffic.bin"
```

A local 2026-09-30 check produced 111,511 segments from 119 supported tracks. Seeking all 86,400 seconds found at least one supported vessel in 86,398 seconds and a peak of 74 at once. These counts describe coverage of the filtered file. They do not measure total vessel activity. AIS can locate the antenna away from the center. Stable moored reports use a median with a bounded cross-deck adjustment. Unsupported hull positions and large report gaps are discarded. The maximum gaps are 120 seconds under way and 390 seconds stopped. Hull identity, paint, decks, crew activity and cargo type remain illustrative.

A dated replay interpolates only within verified intervals. No position
is extended beyond either endpoint. When no ships are supported, the
model stays hidden for two seconds from the nearest report boundary,
then eases to full strength over the next 18 seconds. Quay cranes cannot
claim those ships until the fade completes. This also works in reverse
and across either UTC midnight. At most two minute buckets are examined.
Receiver expiry still follows its own freshness limit.

The last interval in that sample ended at 23:59:58 UTC. Those two
seconds stay clear of synthetic traffic before a gradual return to the
model. Synthetic tests exercise both midnight edges, a gap across a
minute boundary, a longer outage, reverse playback and loading eligibility.

## Optional private current reports

The renderer accepts a short-lived local `port-current.bin` only under the native live clock. It never contacts a service. The foreground converter reads a trusted operator's pipe on standard input. No service key is needed. Install `pyais` only for a directly connected local [Class A receiver](https://navcen.uscg.gov/ais-class-a-reports). Offline checks used pyais 3.3.1. [PyAIS](https://pyais.readthedocs.io/en/latest/api.html) validates sentence checksums and joins the two static report fragments.

Feed decoded lines in this exact order, with or without the header. Use a short opaque per-session key, UTC in ISO 8601, decimal degrees, knots, true bearings, numeric AIS vessel type and navigation status, and dimensions in metres. Omit names, registration, contact information and any credentials.

```text
key,base_date_time,longitude,latitude,sog,cog,heading,vessel_type,status,length,width
```

For decoded CSV, connect the foreground command to a trusted live pipe. The second command accepts a local live NMEA pipe instead. Use only one at a time.

```sh
python3 tools/terrain/port_receiver.py "$work/harbor.json" "${RUNTIME:?}" < "${DECODED_PIPE:?}"
python3 tools/terrain/port_receiver.py "$work/harbor.json" "${RUNTIME:?}" --live-nmea < "${RADIO_PIPE:?}"
```

- AIVDM types 1, 2 and 3 need a recent type 5 with dimensions. Bare radio sentences contain only the UTC second and cannot distinguish a recording delayed by a whole minute. Use them only on a genuine real-time local connection. A gateway can prefix each sentence with a full UTC timestamp and a tab. Prefer timestamped CSV wherever available.
- The converter ignores future, reversed, implausible and older-than-20-second reports. It checks the projected hull sweep against mapped water. It carries motion forward along the reported course for at most 30 seconds from the original report. Course can substitute for unavailable heading only when moving. A one-shot `snapshot` mode in `port_observations.py` accepts the same CSV with a header and an explicit `--utc` for isolated diagnostics.
- Keys and equipment stay in memory. Files contain approximate locations, so treat them as private. The foreground process atomically replaces only its own 0600 snapshot and removes it on normal disconnect or interrupt. A crash can leave a stale file, which Blood ignores. Inspect and remove that file before restarting the converter. The native host polls at most every four seconds, checks the mode, CRC, size and time, and uses a dated archive or the offline model after expiry. Never commit or publish either observation file.

## Verification and next steps

```sh
blood test --release --guard -k "Port traffic" -k "Cabrillo"
python3 -m unittest discover -s tools/terrain -p 'test_port_*.py'
```

Fixed native views use `--la-view UTC_ms east_mm north_mm zoom_milli`. Exercise the daytime quays with `1798478546000 -1435000 -35780000 1950`, a night entrance with `1798514508000 -949000 -38165000 2700`, and LB 24 with `1798514508000 2230000 -32902000 3200`. Advance the night entrance by 30,000 ms, then return to the first instant for an identical frame. For an outbound launch alongside a cargo vessel, try LA at `1798569698000 -47000 -40520000 6600` and LB at `1798563838000 5457000 -42235000 6600`. For the pipework of the moored tanker at LA 159 try `1798478546000 -2657000 -32380000 6600`.

For the first turn at Catalina Landing use
`1798668069000 3611000 -32477000 6700` or
`1798681869000 3611000 -32477000 6700` at night. For the twin bows
at Queens Gate use `1798668896000 5040000 -36721000 6700`. The
San Pedro vessel is visible at `1798649200000 -3140000 -33762000 6700`.
The route checks sample all four hull corners and the center in the
quantized water rings every seven seconds, both ways. They also cover the
ninety-second landing swing, clock changes, carrier phases at Queens Gate,
terminal holds, two seasonal exceptions, wakes and printable ASCII.

The 2026-12-30 native check against the integrated yard renderer preserved
both Berth 404 frames and Pier E. The pilot reference frames changed with
the measured boat size. Review those at the original and +20 s times.
At Catalina Landing the new water replaces a previously closed basin.
At zoom 6.7, daylight mean luma rose from 91 to 106, dusk from 36 to 50,
and night from 15 to 19. The fraction at luma 220 or higher changed by
less than 0.06 percentage points. At zoom 0.95 the mean change was at
most 3.0 luma units. These are whole-frame comparisons from the local
before and integrated after builds. Other yard layers also differ.

The native receiver has been exercised with constructed offline data. Actual reception, transmitter accuracy and availability depend on the operator. Future work should compare observed berth handling with licensed terminal records and improve vessel equipment from aggregate class information without publishing raw tracks.
