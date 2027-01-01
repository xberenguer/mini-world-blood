# Water in the Las Vegas valley

[Rain history](RAINBOOK.md) · [Stage and display](../src/drainage.blood) · [Flow model](../src/drainageroute.blood) · [Survey builder](../tools/terrain/drainage/scene.py)

At Hacienda, watch the normally dry wedge beside the railroad as the clock passes midnight on December 1–2, 2026. Farther north, a short opening beside the LINQ garage admits water. Follow it east of Koval to see it emerge beyond the covered section of Flamingo Wash. The camera uses the same ground coordinates at each zoom. The game keeps the water under the road deck.

## What the numbers mean

| Input | In the game | Limit |
|---|---|---|
| [District water levels](https://gustfront.ccrfcd.org/gaugeinfo/Help) | The most recent valid observation at the matched basin, including a dry report, wins over rainfall. | Gauge height has a local reference. The visible shoreline is an estimate. |
| [USGS stream gauges](https://waterdata.usgs.gov/monitoring-location/USGS-094196781/) | On eight matched channel sections, usable discharge drives the flow calculation. On five other sites it switches on downstream motion within the surveyed water. | The nearest section must pass a specific name, ID and distance check. The waterline and speed are modeled. |
| [Rain gauges](https://gustfront.ccrfcd.org/gaugeinfo/station/4386) | Five-minute rainfall at a local site and, where available, an upstream site with a travel delay. | Only complete intervals enter the file. An entirely zero window alone cannot establish an operating gauge. |
| [Regional weather](VEGASWEATHER.md) | Where those observations run out, the game uses its regional rainfall history, weather reports and radar. | Inputs may describe the same rain. The game avoids adding them together. |
| [Lake Las Vegas](https://www.openstreetmap.org/way/109629546) | Updated shoreline, golf features and low moving reflections. | The shore stays fixed. A reading on the wash does not establish the lake elevation. |

The native weather option can request one visible, verified basin instrument during a scheduled weather update. Requests contain a public gauge ID and time. The game checks the station name, report time, clock and request generation. Reports expire after one hour at most. Changing the time or disconnecting clears live readings. The offline desktop can play installed history without a network request. The game makes no new request during a proof, a replay or a camera drag. Panning can discard an outstanding result.

## Coverage and uncertainty

The January 1 test edition contains 1,894,813 distinct map samples. The paint pass covers 976 open channel sections, seven patches of permanent water in the eastern valley, 67 detention basins, 14 sediment or debris basins and Lake Las Vegas. The county inventory covers more territory. Its [channel](https://maps.clarkcountynv.gov/arcgis/rest/services/OpenData/facilitiesOpenData/MapServer/2), [basin](https://maps.clarkcountynv.gov/arcgis/rest/services/OpenData/facilitiesOpenData/MapServer/4) and [storm drain](https://maps.clarkcountynv.gov/arcgis/rest/services/PW/stormdrains/MapServer/0) records retain separate physical networks. Endpoint matches inside a network supply possible connections. Lines crossing in plan do not create junctions. Only registered, visible surfaces receive water.

The [county graph](../tools/terrain/drainage/network.py) retains covered paths, including 31,523 underground pipe records in the source edition. The solver uses the primary connected channel and its buried distance to estimate timing. It does not simulate pressurized pipes, a specific gate position, total sewer capacity, road overtopping or the full hydraulics of every branch. Coverage stops near Lake Las Vegas. Treat these scenes as game replays. They cannot provide flood warnings or travel advice.

* For the two detailed floors, the survey builder samples bare earth from the [USGS Clark County lidar](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) at 1.2 m spacing. Other floors use the coarser terrain grid. Water follows connected low cells. It must clear an intervening bank before occupying ground beyond it.
* In this edition 48 visible basins have district history. The Hacienda floor assumes a zero reference. Elsewhere the earliest available reading approximates a baseline. Negative readings are retained in the archive. Different sensors at the Tropicana bays stay separate until their boundaries can be verified.
* The rain archive includes 18,395 hourly records, 199 radar frames and a separate 52,224 five-minute samples from 59 district rain gauges. They cover selected intervals. The surface file adds 12,644 stage and 43,354 discharge samples. Held observations and unknown years never become synthetic observations.
* The [normal-depth calculation](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/modeling-culverts/culvert-hydraulics/normal-depth-of-flow-in-the-culvert) uses the section width, side ratio, fall and estimated roughness. Available travel distance, drainage area, recent wetness and assumed runoff fractions influence the rainfall response. Flow is capped at the mapped section. Unresolved direction disables travelling highlights. Width conventions and unknown channel inverts limit precision.
* At the LINQ the [Winnick instrument](https://gustfront.ccrfcd.org/gaugeinfo/station/6738) was out of service at review. The opening uses the exposed survey footprint and adjacent grade as an approximation. The [Spencer reading](https://gustfront.ccrfcd.org/gaugeinfo/station/4573) remains downstream. It never substitutes for the garage.

## What you can follow on screen

* [Flamingo Wash](../tools/terrain/drainage/flamingo.py) uses separate cuts at the LINQ, Koval and the open sections farther east. Retain the dry bed at low levels. Stop the moving surface under crossings, including the last covered approach to the Koval box. The [June 2026 Cambridge work](https://www.fox5vegas.com/2026/06/15/flamingo-wash-project-phase-completed-14m-upgrade-boosts-flood-capacity/) supplies the muted red concrete lining on sections 1364 and 4710. The model uses estimated velocity there.
* [Lower Duck Creek and the Las Vegas Wash](../tools/terrain/drainage/wetlands.py) add 38,755 exposed map cells from reviewed agricultural imagery. The water stays within these surveyed patches. For five sites from the Wetlands to the east, a positive flow moves highlights at the pace of [December field measurements](https://api.waterdata.usgs.gov/ogcapi/v1/collections/channel-measurements?f=html). The [five speeds](../src/wetlandwash.blood) range from 94 to 396 mm/s. They illustrate typical measured motion. They cannot tell us the exact speed or depth during a storm. A missing or expired report leaves the surface without that motion.
* The [USGS archive](../tools/terrain/drainage/streamwindows.py) includes selected observations from September 1–2, 2023, October 11 and November 30–December 6, 2026, and December 26 through 05:40 PST on January 1, 2027. The final interval is open at the end. Additional windows contributed 24,501 readings from the [continuous series](https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous?f=html). They are retrospective. A timestamp on a measurement does not establish when it first became available. Keep gaps, estimated and flagged values out of the discharge series. Each report expires at its local cadence of five or fifteen minutes, even within a clock minute. A high reading alone cannot confirm a flooded roadway.
* The optional live district check works only at eligible gauges. It uses a fresh report and the same reference as the game. A positive gauge value can correspond to a dry floor. A running desktop with a time shift uses historical observations and estimates. The USGS archive is never polled as a live feed.

## Rebuild and verify

Use the dated Nevada extract and the same registered desktop assets. Run builders outside the game with private inputs and output directories. Keep those files out of Git. The optional geographic data is derived in part from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The lake and cover tools use the locked edition. Changed county metadata, page totals, checksums or geometry require review.

The examples use a private `WATER` directory, the existing desktop directory `BASE`, the Nevada file `PBF` and a separate output directory `BUILD`. Use the collection commands only to acquire missing inputs. The full station and rain collectors use public district data. Survey tools require the Python GIS packages used by the existing terrain builder.

```sh
python -m tools.terrain.drainage.inventory "$WATER"
python -m tools.terrain.drainage.network "$WATER"
python -m tools.terrain.drainage.network "$WATER" --check
python -m tools.terrain.drainage.test_network "$WATER"
python -m tools.terrain.drainage.test_surface
python tools/terrain/waterlevels.py "$WATER/Basins-0.json" "$WATER/observed"
python -m tools.terrain.drainage.usgs "$WATER/usgs" --fetch --start 2026-11-30 --end 2026-12-07
python -m tools.terrain.drainage.recorders "$WATER/tips" dec morning sept1 sept2 oct feb
python -m tools.terrain.drainage.surfaces "$PBF" "$WATER/cover.wkb.gz"
python -m tools.terrain.drainage.grade "$WATER" "$WATER/lidar" --pbf "$PBF" --fetch --terrain-only
python -m tools.terrain.lakelasvegas.prepare "$PBF" "$BASE" "$WATER/lake"
python -m tools.terrain.drainage.scene "$BASE" "$WATER" "$BUILD/drainage.bin" "$BUILD/basins.csv" \
  --usgs "$WATER/usgs" --cover "$WATER/cover.wkb.gz" --observed "$WATER/tips" --lake "$WATER/lake/lake.tsv"
```

For the full edition, add `--relief "$WATER/relief"` for the two surveyed floors and `--wetlands "$WATER/wetland-open.json.gz"` for reviewed polygons. Add `--stream-windows "$WATER/usgs-windows" --published-through 2027-01-01T13:47:00Z` to include the supplementary windows. The import checks the base and district identities, coordinates, publication cutoff, metric, interval and digests. Keep all raw archives private. Run the additional tests with `python -m unittest tools.terrain.drainage.test_flamingo tools.terrain.drainage.test_wetlands tools.terrain.drainage.test_streamwindows` and the input paths listed in those tests.

Pass `--shore "$WATER/lake/terrain.tsv"` to [the premises builder](../tools/terrain/premises/stores.py). Install the rim data with the matching drainage file and optional [rainbook.bin](RAINBOOK.md). The runtime validates the WDR1 directory, records, geometry and checksum before painting. Missing optional files leave the base scene available.

Use a separate desktop test copy. Each four-value group following `--water-views` specifies UTC milliseconds, horizontal camera position, vertical camera position and field width. The examples stay at playable zoom. The sequence takes a crop of the same native frame. Camera logs list the facility ID, UTC time, source, height in millimetres and estimated velocity in millimetres per second. Source 0 means unavailable, 1 means matched stage, 2 means regional rain, 3 means local rain, and 4 means local discharge.

```sh
./projector --water-views 1796169900000 650 -212 128 1796203800000 650 -212 128 1796227200000 650 -212 128
./projector --water-sequence 1796204400000 3898 -4568 180 50 1030 742 456 280 128
```

The January 1 desktop test compared all 43,354 accepted stream readings and all 12,644 basin readings against the source series. It exercised 59,118 lookups across 13 stream sites and 48 basin sites, including 2,357 missing or expired readings and repeated seeks. The comparisons cover the source clock and conversion into game units. Water outlines, closures and response times need their own evidence.

Inspect a point with `--water-at` followed by its type, survey ID and one or more UTC times in milliseconds. The output distinguishes observation time, source, modelled display height, measured litres per second and visual speed. `NA` means unavailable. The calls below inspect Hacienda, the Cambridge channel and the Wetlands Wash downstream. Run the last command only for an online, one-time district check at Pioneer. Exit 4 means no fresh verified report was available.

```sh
./projector --water-at basin 126 1796155200000 1796203440000 1796207160000
./projector --water-at channel 1364 1791723000000 1791747300000
./projector --water-at wash 1459617794 1796236200000
./projector --stage-check 4768
```
