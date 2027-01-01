# Traffic beyond the main roads

The optional desktop layer uses directed approaches in the [Nevada road census](../tools/neighborhood/README.md).
The road shapes and tagged controls come from the 26 December 2026 Nevada extract.
Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
Vehicle demand, lane placement, arrival times, queues and signal phases are estimates.
This is a busy traffic scenario. Never add its counts to a measured traffic feed.

## Coverage and checks

The private VLF1 edition addresses 127,035 ways on 170,975 directional lane paths.
A way can span several blocks. A route on a way does not imply that every lane is
visible or that a vehicle is present at a particular instant. The optional packet
needs the installed neighborhood roster. Without a valid packet that roster and
the existing city traffic still work.

- Check access and direction before allocating a route. Require both a way in
  and a way out through the public network for a service road. Do not use a
  parking aisle to bridge two streets. Keep the private exclusion ledger beside
  the census so that a future survey can revisit missing connections.
- Vary departures by lane, hour and weekday. Carry the slot and paint across
  sections, including a queue held over the two-minute cycle. Lane-local
  slots are simulation identifiers. They do not identify real drivers, known
  households or a continuous trip after the path ends.
- Suppress vehicles whose passage overlaps the dated New Year's restrictions.
  Check the dedicated Tropicana exit separately from the shared lane. Review
  the ramps, Casino Center and the through lanes independently after a map change.
- In the closest view evaluate every onscreen trip. In wider views keep a
  deterministic sample shared by all segments of each lane. Blend its contribution
  over a band and weight by the reciprocal of the sampling fraction. This preserves
  expected light across the network. It does not preserve each car at distant zooms.
  Apply ground, building and light checks before the shared ASCII pass.

## Reproduction

Use a read-only, verified census and a fresh private output directory.

```sh
python3 -m tools.neighborhood.valley_flow "$CENSUS" "$OUT"
python3 -m tools.neighborhood.valley_flow "$CENSUS" "$OUT" --compare
python3 -m unittest tools.neighborhood.test_valley_flow
```

The packet is 45,889,632 bytes with CRC32C a1d10ff3 and SHA-256
`5954eff6fe60615718dee87a6d72b3f200d812dfcd0452e182fb316e8fe07c05`.
Keep the packet, census, logs, way ledger, screenshots and any local map inputs outside Git.
Run the guarded Blood tests, then the ASCII, traffic and pan checks on the prepared desktop.
Confirm the loader accepts the packet. Verify the previous installation also works without it.

## Repeated view test

Compare twelve cuts starting at UTC millisecond 1798773900000, spaced ten seconds apart,
field 128. Count non-bike, non-parked vehicle bodies that change at least one native
sample in the crop. Count stopped cars too. This measure precedes final character selection.
Several cars may share a character or be covered by a later draw.

| Camera and top-left crop | Original mean | Updated mean | Ratio |
|---|---:|---:|---:|
| 1400, 160 · 1130 × 1084 | 88.2 | 1,902.9 | 21.6× |
| −712, 1040 · 1256 × 1052 | 61.5 | 1,777.8 | 28.9× |

A conservative repeat check that requires a painted sample to remain unchanged after later
passes gives ratios of 17.7× and 24.3×. Neither count measures individually visible
ASCII lights. These two December 31 samples are specific to the selected views and time.
Do not infer citywide counts or live congestion. Recheck ordinary weekdays and weekends,
all neighborhood approaches, posted restrictions, destination ownership, the road seams
and the cost of distant views. The surveyed packet is Las Vegas only.
