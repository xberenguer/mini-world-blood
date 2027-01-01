# I-15 inner lanes south of Russell

The southbound and northbound inner streams (4 and 5) continue from the illustrated city at y=832. On the joined 2,368-row route each covers about 12.11 km to the southern edge. This change slows the portion beyond the last count station. It keeps the individual departure, identity, north contact, lane and return booking.

## Evidence and limits

The local Nevada OpenStreetMap snapshot dated 2026-12-26 21:21:21 UTC is pinned by [the survey reader](../tools/terrain/brands/source.py). Comparing both registered carriageway axes with projected I-15 motorway segments gave 30 southbound and 29 northbound ways across 4,736 row samples. All 59 carried 65 mph. No directional or conditional override appeared on those ways. The southern reach includes [619101590](https://www.openstreetmap.org/way/619101590) and [610426295](https://www.openstreetmap.org/way/610426295). © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).

65 mph is the surveyed reference. Actual operating speeds, the blend and individual preferences are estimates. [NDOT station 0031021 and the three inner-city stations](I15FLOW.md) constrain when simulated vehicles cross. Their counts provide no individual speeds. The change adds no traffic, lamps, lane assignments, ramps or service calls. Existing dispatch duty, slowdowns, passing, covering decks and traffic lights keep their own rules.

An offline reconstruction integrated the registered world poses at 1 ms intervals using [the ground metric](../src/valleyroadink.blood) and 0.44704 metres per second per mph. The table reports nominal motion without personal variation, queues or events. The peak is the greatest distance covered in a rolling second.

| Inner direction | Full mean before → after, mph | Full peak before → after, mph | Mean / peak after the blend, mph |
| --- | ---: | ---: | ---: |
| Southbound | 73.67 → 66.74 | 77.03 → 75.46 | 63.44 / 64.11 |
| Northbound | 70.02 → 66.19 | 71.19 → 71.19 | 63.44 / 64.04 |

The unchanged end nearest the city still runs fast. Personal pace and event recovery can also exceed 65. Correcting the illustrated section requires a separate review of its booked detector times, work gates and northern handoffs.

## Position and time

[InnerPace](../src/innerpace.blood) uses the existing positive age measured away from the y=832 contact. Northbound travel reads this coordinate backwards. Only the joined survey with the registered lane rates receives a change. The 704-row fallback, outer pair, middle pair, northern extension and regional schedules retain their clocks. The Los Angeles network uses its own geometry and schedules.

| Quantity | Lane 4 southbound | Lane 5 northbound |
| --- | ---: | ---: |
| Original projected samples/s | 10.91 | 10.37 |
| Start of blend from contact, ms | 120000 | 160000 |
| Distance affected, km | 8.155 | 7.098 |
| Last row age before → after, ms | 367733 → 405922 | 386833 → 409209 |
| New county limit relative to booking, ms | End +520260 | Begin −408164 |

The speed changes linearly over 20 seconds to 9.40 projected samples/s. Integrating that slope keeps position and speed continuous. [Native](../src/i15.blood) and [wide](../src/widei15.blood) apply the same integral after following and any incident delay. [The inverse](../src/i15route.blood) recovers elapsed time for camera bounds, call centres and the county geometry check. It truncates only after inversion. Only rows inside the blend need a square root for the inverse. The renderer prepares two scalar parameters per lane and keeps its bounded ticket lookup.

The original personal curves, predecessor lookback and priority windows keep their timing. A final signed preference curve covers the extra 33,787 or 17,696 ms beyond the old personal horizon. It has zero displacement at both ends and passes through the same following guard. It grants no new priority. Russell recovery finishes before the northbound blend. Inner-lane incidents remain anchored to their surveyed row. Only the middle pair uses the [Sloan transfer](../src/sloanmatch.blood).

[County journey accounting](../src/countyjourney.blood) spends 38,189 ms later on the outbound south end and begins the northbound return 22,376 ms earlier. A southbound outing therefore uses 60,565 ms of its previous time away. The inverse still checks both legs and the weekly ledger checks for overlaps.

## Repeatable checks

Run `blood test --release --guard -k 'Inner pace'` and the existing `Valley I-15`, `Wide I-15`, `Freeway call`, `Russell`, `Patrol stop` and `County` cases. The [focused tests](../src/innerpacetests.blood) use synthetic road geometry, including a short line that must keep its original timing. In the prepared desktop edition, use `--valley-check` to compare the actual terminal rows, [screen lines](I15FLOW.md) to compare hourly counts, and [the county checks](VEHICLES.md) to verify returns and week boundaries.

For a visual replay use driver 160784 on December 29, 2026 Pacific. At UTC-ms 1798593304115 the southbound car is near world (4044,3137). At 1798597729425 the same car returns near (4030,3118). Both samples are beyond the old time window. Inspect the southern edge in motion, pause, seek back, and compare the closest view with wider views. Check presence, continuity, heading, lamps, following space and the final ASCII frame. These are simulated bookings.
