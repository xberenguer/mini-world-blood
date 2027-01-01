# Traffic beyond the main roads

<a href="gallery/readme-plaza.webp"><img src="gallery/readme-plaza.webp" alt="The Plaza and Fremont Street after midnight on New Year’s Day"></a>

Main Street crosses the Plaza end of the illuminated canopy. Use the desktop replay to check the lane restrictions.

The optional desktop layer uses directed approaches in the [Nevada road census](../tools/neighborhood/README.md).
The road shapes and tagged controls come from the 26 December 2026 Nevada extract.
Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
Vehicle demand, lane placement, arrival times, queues and signal phases are estimates.
This is a busy traffic scenario. Never add its counts to a measured traffic feed.

## Coverage and checks

The private VLF1 edition reaches parts of 127,101 ways on 171,095 directional lane paths.
The service additions preserve the original 127,035 ways. The subsequent
Main Street correction changes two lane schedules and their closure flags.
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

## Main Street on New Year’s Eve

Match the [downtown routing](NORTHROADS.md) and the
[city notice](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/43379b1).
On December 31, 2026 the east lane at Fremont is restricted from 5 PM until
4 AM Pacific. The simulation diverts that northbound lane from Carson to Ogden.
Keep the other northbound lane available outside the brief Plaza hold.
The hold from 11:57 PM to 12:01:04 AM is a simulation estimate.
The dedicated downtown layer handles visible waiting. This supplemental
layer excludes passages that would overlap a closure.

Compare pan (−1720, −3200) at fields 128 and 224 at UTC ms 1798776039000,
then check 1798790400000, 1798790550000 and 1798804990000. The local
through lane should be eligible, held, eligible and eligible respectively.
The east lane should be eligible only in the last view.

## Weekly schedule check

Run `./projector --valley-flow-check` alongside the private traffic packet.
The check uses the release sampler and its attendance, ticket and fade rules.
For each of the 214,044 passages it seeks one positive-weight first-slot pose
in each of four three-hour windows per day starting at 2 AM, 8 AM, 2 PM and
8 PM Pacific on January 4–10, 2027. It compares every slot's exit with
the next entry on its lane. The schedule includes one excursion beyond
the northern survey edge. An interior gap or missing appointment fails.

A successful run verifies 5,993,232 passage windows. It does not test
an unmodeled street, observe real drivers or establish that every pose
survives occlusion and the glyph filter. Repeat the controlled camera
comparisons separately, including ordinary weekdays and weekends.

## Reproduction

Use a read-only, verified census and a fresh private output directory.

```sh
python3 -m tools.neighborhood.valley_flow --public-fragments "$CENSUS" "$OUT"
python3 -m tools.neighborhood.valley_flow --public-fragments "$CENSUS" "$OUT" --compare
python3 -m unittest tools.neighborhood.test_valley_flow tools.neighborhood.test_public_approach
```

The packet is 45,908,608 bytes with CRC32C 9c5231ab and SHA-256
`ffe62eccc8fc619d46d635f2805c8d318a47ce81301da8e1f1bcb35f6151cacf`.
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

## Local block coverage

Reproduce the VLF1 edition against the exact private local block table.
Use the build9 `blocks.tsv` with SHA-256
`a5d8683b340bc48845850d0e7a1825a0793c04922d622ff578d0c629402ebc3c`.
Keep the optional tab-separated prior ledger and resulting audit outside
the checkout. The prior table has one `block` column, with one previously
verified block ID per row. Omit it to compare against household uses alone.

```sh
python3 -m tools.neighborhood.valley_blocks "$CENSUS" "$BLOCKS" \
  "$RELEASE/valley-flow.bin" "$REVIEW/coverage.tsv" --prior "$PRIOR"
```

The audit follows source vertices through each stored section. A skipped
part of a long way cannot borrow coverage from its other end. A direction
is complete only when that direction covers every nonzero chord of the
block. Separate lane paths can contribute. Multiple appearances in one
direction still count once. The output records a first witness, not every
vehicle. The replay must exactly reproduce the supplied packet.

The original 51,234 used household blocks and the separately checked
274 prior blocks are disjoint. The latter comprise 101 regional, 59
continuation, 26 district, 4 county and 84 resident-only blocks. Against
the 127,101-way packet the 60,376 candidate blocks break down as follows.

| Coverage | Distinct local blocks |
|---|---:|
| Earlier layers | 51,508 |
| Added with all source directions covered | 3,712 |
| Added with one complete direction out of two | 27 |
| Added with partial coverage only | 47 |
| No match in these layers | 5,082 |

The combined set touches 55,294 blocks. This is geometry before demand,
queues, occlusion and ASCII sampling. The earlier layers only require
some overlap. This does not measure simultaneous traffic or complete
trips. Of the unmatched blocks, 4,872 are private. The other 210 include
127 on roads with a gate or barrier somewhere along them, 74 held by the
through-lane filter and nine destination or vehicle restrictions. These
are primary reasons and can overlap in the underlying tags. A turn-only
approach needs a verified entry, legal exit and connected movement.
Do not replace a turn-only lane with a through lane to raise the total.

## Lamp exposure and service vehicles

VLF1 now dims its headlamp input to 156/256 and its tail lamp input to
138/256 after dark. The initial profile boosted both to keep isolated cars
visible. The extra traffic made adjacent red lights run together. These
are visual estimates for this ASCII scale. The amount eases to zero by
daylight level 160. The body, queue, heading and brake response remain
independent. Other rosters keep their lamp settings.

The simulated population includes occasional red and blue patrol bars,
and red and warm-white fire or ambulance bars. The [duty model](SERVICE-COUNTS.md)
selects an urgent journey separately from the vehicle's identity.
Moving assistance trucks stay dark. Shoulder activity owns its own amber
warning lights. These assignments are simulated.
They do not alter a route or add a vehicle. A single pulse rises and falls,
then goes dark before the other color. Native and wide views use the same
time and role. The wider view integrates the light into the vehicle.
Check the two busy cameras above by day, dusk and night, plus the city edge.
Keep the beacons subtle and avoid a repeated flash along the whole queue.

## Supplemental trip admission

The [demand check](VALLEY-DEMAND.md) counts the smaller population that
travels after subtracting existing trips. The weekly geometry test above
still exercises all reservations. Use `--demand-week` to check the actual
admission decisions and retained section poses.
