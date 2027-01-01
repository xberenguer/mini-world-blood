# Vegas supplemental lane demand

This offline generator produces one retention probability for each existing
[VLF1](../../../docs/VALLEY-FLOW.md) lane path. The same draw follows the
whole path, including queues and section boundaries. This is a scenario for
supplemental traffic. It neither grants access nor schedules individual
journeys. Measured data from one station cannot establish how many drivers
reach every other part of a long path.

## Reproduce the registered selection

Use Python 3.11 or later with NumPy, Pacific time zone data and the reviewed
numeric inputs. Run from the project root. All paths in the example are
external. The command makes no downloads. [Input checksums](inputs.py) and
the existing [VLF1 reader](../roadgaps/queues.py) reject other editions.
Keep the input ledgers, diagnostics and generated binary outside Git.

```sh
python -B -m unittest tools.terrain.valley_demand.test_valley_demand
python -B -m tools.terrain.valley_demand \
  --packets "$PACKETS" --ways "$WAYS" --passages "$PASSAGES" \
  --fragments "$FRAGMENTS" --stations "$STATIONS" --anchors "$ANCHORS" \
  --ramps "$RAMPS" --regional "$REGIONAL" --city "$CITY" \
  --output "$OUT/lanes.npz" --raw-output "$OUT/valley-demand.bin"
```

Omit both outputs to check the calculation and print projections. Replace
`--output` with `--verify "$OUT/lanes.npz"` to compare all nine typed arrays.
Outputs require new filenames. No directory creation, installation, build
or application run is part of this command.

| Input | Required edition |
| --- | --- |
| Packets | The same directory must contain `valley-flow.bin`, `mountain-traffic.bin`, `city-traffic.bin`, `district-traffic.bin`, `freeway-interior.bin` and `neighborhood-trips.bin`. |
| Ways | Full Dec 26, 2026 valley road survey JSON lines. Each row has way ID, tile mask, road rank, tags and node triples in signed Q64 map coordinates. A city-only subset omits local streets. |
| Passages, fragments | The companion `way-review.csv` and `public-fragments.csv` from [valley_flow.py](../../neighborhood/valley_flow.py). Partial service geometry does not admit an entire way. |
| Stations | [NDOT TRINA](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) extract with station names and 2025 annual average daily traffic. |
| Anchors, ramps | The two oriented tables from [station_tables.py](../../station_tables.py). The city fit separately replays the shared road and station rules. |
| Regional, city | The registered route ledgers from [outer_pack.py](../../outer_pack.py) and [city_traffic.py](../city_traffic.py), including station ownership, signed city ways and weekly profile provenance. |

## Units and calibration

* A slot recurs every 120 seconds, giving 720 opportunities per day.
  Apply the original time-of-week attendance first. The new draw uses
  `auto_seed(token, lane + 480257) < keep_ppm` on the original unwrapped
  booking token. Never hash the camera, screen coordinates or the reused
  ticket. Keep the same predicate in all predecessor and audit checks.
* Count starts at the first section of a lane. Sum each traveled section
  once. Convert Q64 through the shared inverse projection. Convert nominal
  millimetres to miles with 1,609,344. Mean occupancy includes booked
  queue time. These are expectations before view sampling and masks.
* For each station, divide two-way daily volume by the modeled through
  positions. Take the median of those ratios within each class to set
  the daily prior for an unmeasured lane. Source classes on ranks 1 and 2 come
  from the matched origin. A long path can change class. Links with no
  direct sample borrow the ramp cohort. Service roads use 30% of the
  residential prior and alleys and parking aisles 10%. These are estimates.
* On residential paths, test the 20%, 50% and 80% points against home
  and regional paths in the same travel direction. Subtract the median
  modeled expenditure, retaining at least a tenth of the prior. Bound
  short terminal paths by an average housing density and the [1.53
  estimated daily round trips per occupied home](../../neighborhood/README.md).
  A degree-one endpoint is a proxy. It establishes neither private access
  nor the actual homes served. A one-start daily expectation on very quiet
  positive paths permits both empty days and empty weeks.
* Debit VFO1, VUC1, VUD1, the in-city continuation of VFC1 and an
  approximate VNH1 allowance before limiting unclaimed mileage. Use the
  [NDOT 2024 Clark County urban functional-class totals](https://www.dot.nv.gov/home/showpublisheddocument/23650/638883363592870000#page=6)
  divided by 366. Ranks 6–7 and freeway links approximate classes 1–2,
  ranks 4–5 and surface links approximate 3–4, rank 3 approximates 5–6
  and public rank 1 approximates 7. Reserve 20% of remaining mileage for
  other traffic. Service and parking estimates are outside these bands.
  The bands are ceilings, with no obligation to fill them. [NDOT labels
  local traffic as estimated](https://www.dot.nv.gov/home/showpublisheddocument/23650/638883363592870000#page=19).

## What a station protects

Compare the signed road, travel direction, modeled through offsets and
existing schedule at a transverse cut. Do not add two counters on the same
path. Take the tightest applicable bound once. The regional schedule includes
its Anthem replacement, percentage carry and access holds. The two city
Sunset positions use the [measured curves](../measured_sunset.py).

A complete regional allocation limits additional through demand to 0.5%
of the mean per-position budget, or 2% on paths over five miles. For
shorter paths, zero is permitted only with geometric support over the
whole path from a fixed, visible regional lane. Check every chord against
the union of compatible segments with a 1.15 m lateral and 0.65 m end
tolerance. Reject coverage across a city boundary, held chord or variable
offset. The separate six access exclusions require a matching pending
regional piece, direction, geometry and endpoints.

A matched city position keeps a 1% allowance. Other matched positions
share the remaining annual budget, capped at 120% of mean per-position
volume. At Sunset the additional position uses 65% of the smallest modeled
hourly ratio between its measured profile and normal attendance. This
protects quiet hours at a cost to peak volumes. Dedicated counters and
incomplete matches receive conservative ceilings. Positive rates cannot
guarantee an exact count in every hour. Never cut a trip at a counter.

## Output contract

The runtime file contains 171,095 consecutive little-endian unsigned 32-bit
probabilities in parts per million, with no header. Lane L starts at byte
`4 * (L - 1)`. Its size is 684,380 bytes and CRC32C is `0x3ff7e114`.
The generator checks the full SHA-256 as well. All 284 paths over five
miles retain positive demand. Of the 71 zeroes, 65 have full regional
coverage. Only lanes 150575, 150576 and 165359 through 165362 are pending
access exclusions.

The review archive reserves index zero on every array. Index by lane ID
in `keep_ppm`, `rank` (also `ranks`), `class`, `dead`, `protected`,
`station`, `positive_reason` and `zero_reason`. The station label records
the tightest counter rule. A protected path may still have a small positive
rate. One of the two reason columns is populated for each lane.

Road geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The traffic assumptions apply only to this verified Las Vegas
edition. Recheck local evidence, counts, clocks and path joins independently
in Los Angeles and other regions.
