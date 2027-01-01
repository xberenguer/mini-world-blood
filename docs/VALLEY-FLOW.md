# Traffic beyond the main roads

The optional desktop layer uses directed approaches in the [Nevada road census](../tools/neighborhood/README.md).
The road shapes and tagged controls come from the 26 December 2026 Nevada extract.
Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
Vehicle demand, lane placement, arrival times, queues and signal phases are estimates.
This is a busy traffic scenario. Never add its counts to a measured traffic feed.

## Coverage and checks

The private VLF1 edition reaches parts of 127,101 ways on 171,095 directional lane paths.
The original 127,035 ways retain the same path records, points and slots.
The additional 66 are partial service roads. Their 98 sections support 174
directions, joined into 120 lane paths. Keep the original whole-way exclusions.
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

## Public sections and camera ownership

Only add a section between distinct public contacts on the same side of a gate.
Require a directionally usable path in and out along already accepted roads.
Check both the original path and the offset lane against a 12 m exclusion around
each passage marker. Reject restricted turns, uncertain access and routes through
a gate. The eligibility check covers the surveyed geometry. Actual demand and
current signage need field checks. The private public-fragments.csv records
the original exclusion, node ranges, directions and access witnesses separately.

The home camera and its two horizontal margins bypass district assembly. Draw
the same roster and timetable there, including the outgoing clock during a
time change. Suppress that pass on background pages and the compact central
capture. The wide pass already projects those vehicles. Compare (0, 0),
(0, 1), (200, 0), (202, 0) at field 128, then (0, 0) at field 129.
Repeat with only the optional traffic packet removed. The effect should persist
at Home and its margins. A one-step zoom must never double it.

## Reproduction

Use a read-only, verified census and a fresh private output directory.

```sh
python3 -m tools.neighborhood.valley_flow --public-fragments "$CENSUS" "$OUT"
python3 -m tools.neighborhood.valley_flow --public-fragments "$CENSUS" "$OUT" --compare
python3 -m unittest tools.neighborhood.test_valley_flow tools.neighborhood.test_public_approach
```

The packet is 45,903,572 bytes with CRC32C 86af7c75 and SHA-256
`a581163294b4e537b24ff9033e04ce1fa2bdf624b17657b121a48afaec5901f8`.
Keep the packet, census, logs, way ledger, screenshots and any local map inputs outside Git.
Run the guarded Blood tests, then the ASCII, traffic and pan checks on the prepared desktop.
Confirm the loader accepts the packet. Verify the previous installation also works without it.

## Repeated view test on the initial 127,035-way edition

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
