# San Pedro Bay traffic

Los Angeles and Long Beach share one shoreline, UTC clock, ship renderer and set of berth positions. The Blood scene uses **modeled movements by default** on every platform. A local operator can supply a dated archive or a fresh receiver snapshot. No account, network connection, feed, radio or personal file is required to run the scene.

## What is measured

- The [OpenStreetMap survey](harbor.osmql) dated 2026-12-30 02:14:05 UTC contains coastlines, 12 islands, pier footprints, breakwaters and navigation marks. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [shared reader](harbor_osm.py) verifies the pinned extract. The generator checks the projection, scanline capacity and all 29 model hulls against water, shoreline distance and one another. Preserve these attributions and the ODbL terms with the generated geography.
- [NOAA ENC Direct to GIS](https://nauticalcharts.noaa.gov/learn/encdirect/) supplied [berth labels](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/49), [anchor positions](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/65) and [fairways](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/208) consulted on 2026-12-30 UTC. The two curved approaches pass through Angels Gate and Queens Gate to LA 406 and LB 26. The final turns and short lateral moves follow the available water to each quay. The 11 anchor positions are selected from B, D and F areas.
- The 94 single-color light points use mapped colors, characteristic, available periods and sequence intervals. Actual synchronized phases are unknown. The scene models missing heights, narrow rock crests on centerline-only breakwaters and ship lights informed by [USCG rules 23 and 30](https://www.navcen.uscg.gov/navigation-rules-amalgamated). It is an illustration. Never use it for navigation.

Ship dimensions, occupancy, loading, tide swing, launch routes, turns and schedules in the fallback are illustrative. Container, tanker, passenger, tug and pilot silhouettes have different equipment. The same sample selects the hulls alongside the quay for cranes. A missing observation switches to the model only when the whole instant lacks usable reports. Partial observations leave gaps instead of drawing duplicate ships.

## Reproduce the coast

Use Python 3.12 with Shapely and pyproj in a local environment. Run from the repository root. A normal check compares the generated source to Git. Add `--write` only to refresh a reviewed survey.

```sh
work=$(mktemp -d)
curl -fsS --data-urlencode data@tools/terrain/harbor.osmql \
  https://overpass-api.de/api/interpreter -o "$work/harbor.json"
python3 tools/terrain/port_traffic.py "$work/harbor.json"
```

## Optional private historical replay

The [NOAA AIS FAQ](https://coast.noaa.gov/data/marinecadastre/ais/faq.pdf) explains the archive lag, coverage and use conditions. The [daily catalog](https://noaaocm.blob.core.windows.net/ais/csv2/csv2026/index.html) provides historical data. Keep downloads, generated observations, receiver details and identifiers outside Git, public releases and the browser bundle. Use only data you are allowed to receive and process. No commercial tracking site is scraped.

Set `RUNTIME` to the private data directory from which the native renderer starts. Keep that directory outside any checkout. The packer needs the Python `zstandard` module for NOAA files. It reads one UTC day, refuses to replace an existing file and creates a mode 0600 timeline. The native host reads `port-traffic.bin` at startup. Only the matching UTC instants use it. The operator retains or removes this file.

```sh
curl -fsS https://noaaocm.blob.core.windows.net/ais/csv2/csv2026/ais-2026-09-30.csv.zst \
  -o "$work/day.csv.zst"
python3 tools/terrain/port_observations.py archive "$work/harbor.json" \
  "${RUNTIME:?}/port-traffic.bin" --input "$work/day.csv.zst" --utc 2026-09-30T00:00:00Z
```

A local 2026-09-30 check produced 111,229 segments from 119 supported tracks. Seeking all 86,400 seconds found at least one supported vessel in 86,398 seconds and a peak of 74 at once. These counts describe coverage of the filtered file. They do not measure total vessel activity. AIS can locate the antenna away from the center. Stable moored reports use a median with a bounded cross-deck adjustment. Unsupported hull positions and large report gaps are discarded. The maximum gaps are 120 seconds under way and 390 seconds stopped. Hull identity, paint, decks, crew activity and cargo type remain illustrative.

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
python3 -m unittest discover -s tools/terrain -p 'test_port_observations.py'
```

Fixed native views use `--la-view UTC_ms east_mm north_mm zoom_milli`. Exercise the daytime quays with `1798478546000 -1435000 -35780000 1950`, a night entrance with `1798514508000 -949000 -38165000 2700`, and LB 24 with `1798514508000 2230000 -32902000 3200`. Advance the night entrance by 30,000 ms, then return to the first instant for an identical frame.

The native receiver has been exercised with constructed offline data. Actual reception, transmitter accuracy and availability depend on the operator. Future work should compare observed berth handling with licensed terminal records and improve vessel equipment from aggregate class information without publishing raw tracks.
