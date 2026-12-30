# Navy Way and Terminal Island

[At the stop line](https://xberenguer.github.io/mini-world-blood/la/#view=1798476663200,-1114000,-33525000,6700) ·
[Over the water](https://xberenguer.github.io/mini-world-blood/la/#view=1798476797900,-530000,-34550000,6700) ·
[Truck and visitor split](https://xberenguer.github.io/mini-world-blood/la/#view=1798476843000,-287000,-35290000,6700) ·
[Terminal Way at Ferry Street](https://xberenguer.github.io/mini-world-blood/la/#view=1798476705000,-2015000,-34348000,6700)

At 08:51 Pacific on December 28, 2026, an empty chassis leaves the
Navy Way signal. It crosses the tidal opening beside the storage tracks
and keeps right at the fork. At 08:54:30 the same truck enters the
[terminal approach](PORTGATE.md). At 09:20 the driver receives an
import. At 09:42:05 the loaded truck reaches the northbound stretch.
Try the export at 12:20 to see the opposite transfer. The same job,
tractor, box paint and clock follow each selected visit. Neither trip
identifies a real driver.

## Which roads carry vehicles

The survey covers 752 tagged highway ways, including unconnected and
restricted service roads. The five modeled paths use 59 distinct
one-way records, including 21 of 26 named Navy Way pieces and 29 of 31
Terminal Way pieces. Adding the five route lengths counts shared
sections more than once. The clock uses a nominal 90-second cycle.
These numbers describe the **simulation**, with no observed count or
signal-controller feed at any of the five approaches.

| Direction | Metres | First shift slots per cycle | 2026 scheduled starts | Of those, Sundays |
|---|---:|---:|---:|---:|
| Navy Way south to the truck approach | 2,444.10 | 5 | 899,080 | 3,220 |
| North from the truck exit | 3,651.42 | 5 | 899,080 | 3,220 |
| Visitor ramp and office approach | 4,593.78 | 3 | 750,680 | 51,360 |
| Southbound Navy Way to westbound Terminal Way | 2,998.95 | 4 | 864,560 | 51,700 |
| Eastbound Terminal Way to northbound Navy Way | 3,008.92 | 4 | 864,560 | 51,700 |

* The annual test uses the Pacific civil year, including both clock
  changes, with a regular service assumption outside the two published
  weeks in the [gate calendar](PORTGATE.md). The truck stream falls
  to four slots in the second shift and two in the third. A selected
  visit takes the first slot. Generic trucks fade before the booth
  route and do not become extra gate appointments. Through traffic and
  local cars can remain on Terminal Way when admission closes. The
  host excludes this public activity during private vessel replay.
* The [terminal directions](https://www2.apmterminals.com/en/los-angeles/contact/contacts-and-directions)
  separate cars to the left. The visitor stream exits at the mapped
  service junction before the outbound truck drive crosses its path.
  One surveyed way, 1311137332, designates truck traffic. There are no
  U-turns at the entrance, consistent with the
  [operator notice](https://www2.apmterminals.com/en/los-angeles/practical-information/terminal-safety-and-rules).
  The model has no turn on red. It includes six signal approaches
  at five nodes, a protected left, modeled acceleration, brake lights
  and waits before release. The two tight turns follow the incoming
  and outgoing tangents through the intersection.
* The [Port of Los Angeles vehicle inventory, section 6](https://kentico.portoflosangeles.org/getmedia/b7960cbc-5cb6-4cc2-848a-d71ce850962f/2025-air-emissions-inventory#page=57)
  informs the mix of tractors with and without trailers, container
  trucks and empty chassis. The proportions and local traffic are
  illustrative. The route has lane tags on 35 of 59 ways and turn
  tags on 13. The other 24 assume two lanes. Lane widths, lamp power,
  bridge elevations and traffic speeds are approximations. None of
  these ways supplies a posted speed. Verify signs, bus and pedestrian
  conflicts, actual directional counts and phases before calibration.
* These paths stay on Terminal Island. They do not route traffic over
  the Vincent Thomas Bridge. [Caltrans announced the SR 47 closure](https://dot.ca.gov/caltrans-near-me/district-7/district-7-projects/d7-daytime-lane-closure-vtb-pothole-repairs-2--12/vtb-full-closure-release-11-4-26)
  from November 7, 2026, with reopening expected March 1, 2028. Check
  the [current truck access notices](https://dot.ca.gov/programs/traffic-operations/legal-truck-access)
  before extending the route. The model gives no detour guidance.

## Track and light evidence

The [Harbor Department study](https://portoflosangeles.org/kmedia/getmedia/7a06ce44-f99d-4383-ade4-1d023fb5171a/Draft-IS-MND-TI-Railyard#page=52)
shows the tidal opening. The [2024 completion notice](https://portoflosangeles.org/references/2024-news-releases/news_071024_pier_400_expansion)
reports five additional storage tracks and a lit rail bridge.
Eleven surveyed track axes on two groups of decks span the channel.
Further west, the eight road crossings belong to the East San Pedro
Lead and three disused spurs. The latter retain faint rails and no
train service. This pass paints track geometry only. Yard switching
and the [working rail transfer](PORTRAIL.md) remain separate.

The [Bureau of Street Lighting query](LA_ROADS.md) on December 30
returned 96 points in UTM 11N bounds `382000,3731700,385500,3735700`.
All ten within 14 m of these paths had status `Not BSL Maintained`.
No point there met the project's usual Energized or AsBuilt filter.
Keep the static pavement free of inferred poles or pools. The bridge
still needs registered lamp positions. Signals and moving lamps are
separate. The fixed-light check disables the vehicle pass and verifies
the dry material under the same sun, then adds traffic at that time.

The [USDA NAIP reference](PORTYARDS.md) uses the same 2024 raster
selection and 0.6 m pixels. These UTM 11N windows help check the two
approaches, bridge, fork and the old roadway drawn across storage tracks.

| View | Bounds | Pixel size |
|---|---|---|
| Signal and ramp | `384024,3735121,384324,3735457` | 500 × 560 |
| Crossing | `384629,3734078,384887,3734450` | 430 × 620 |
| Fork | `384869,3733335,385133,3733713` | 440 × 630 |
| Storage lead | `384417,3734366,384825,3735362` | 680 × 1660 |

## Reproduce

The dated Overpass extracts use 02:14:05 UTC on December 30, 2026.
Road, control and rail references are ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Use the [terrain dependencies](PORTYARDS.md), a private scratch folder
`LAB` and the published LA building, LRS1 road and LRT1 traffic files in
`MAPS`. The generator verifies 96 selected ways and the 380-element
control query before producing any output. Use `--write` only when
rebuilding `src/portdraymap.blood`.

```sh
for query in port_gate port_dray harbor
do
  curl -fsS -A 'MiniWorldBlood/0.1 (https://github.com/xberenguer/mini-world-blood)' \
    -H 'Accept: application/json' --data-urlencode "data@tools/terrain/$query.osmql" \
    https://overpass-api.de/api/interpreter -o "$LAB/$query.json"
done
python3 -B tools/terrain/port_dray.py "$LAB/port_gate.json" "$LAB/port_dray.json" \
  --harbor "$LAB/harbor.json" --maps "$MAPS"
blood test --release --guard -k "LA Harbor drayage" -k "LA Harbor gate" -k "LA Sepulveda only"
```

Each centerline with a 3.5 m buffer clears the surveyed coast outside
bridges by at least 13.31 m and county roofs by 5.08 m. The corresponding
2 m track buffers have 15.38 m and 3.55 m margins. Both truck routes
join the [4,784 m gate journey](PORTGATE.md) within 11 cm before pose
alignment. For the 2026 TIGER edition, ten of 167 tier-five records
in tile 176 are superseded by the two carriageways and storage tracks.
None of those records occurs in the 4,954 LRT1 traffic links. A
different index, endpoint, tier or tile preserves the original stroke.

The guarded tests check 450 snapshots of peak movement over a full
signal cycle with a 2.8 m vehicle envelope, deck separation, all four
booked road and gate handoffs, annual volumes and time reversal.

On December 30 we compared 24 public native ASCII frame pairs against
`5191b1ea` at the four linked views. Use the linked day times, dusk
`1798506960000` and night `1798514508000` at zoom 6.7 and 1.48.
The largest changes in mean 8-bit luminance and standard deviation
were +3.26 and +3.21 at the daylight channel, where concrete and
rails cover water. Luminance ≥220 rose by at most 0.409 percentage
points. The largest increase in RGB spread ≥100 was 0.012 percentage
points at the northern junction. Each camera matched after a three
second seek and return. Day, dusk and night sweeps from 6.7 to 0.235
and back matched on reversal. Seven earlier harbor reference views
retained identical hashes.

A private native probe averaged 120 daytime renders after 15 warmups,
advancing 0.35 m east and 16 ms per frame. At 6.7 the channel took
2.09 ms for a ground rebuild and 0.081 ms for traffic. The junction
took 0.60 and 0.124 ms. At 1.48 the channel took 1.04 and 0.110 ms.
A stationary view reuses the ground. These timings exclude glyph
fitting, application presentation and the rest of LA. Verify the
packaged road and ASCII checks, Linux, web and actual presentation
separately before promotion.
