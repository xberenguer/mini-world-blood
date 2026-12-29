# A game week at Allegiant Stadium

On the [south Strip](STADIUM.md), keep the camera at `1280 1344`.
Find the green rectangle below the stadium, then look for the parallel
rails it reveals as the field rolls into the building.

| February 9 · the 65-minute roll | February 11 · final approach |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707494400000,1280,1344,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-allegiant-field.webp"><img src="gallery/weather-vegas-allegiant-field.gif" alt="The turf tray glides indoors, exposing the tracks under the field"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707694196600,1280,1344,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-allegiant.webp"><img src="gallery/weather-vegas-allegiant.gif" alt="White trails from six jets pass over the silver stadium roof"></picture></a> |

Click to open the same street survey. The first clip compresses the move
into five seconds. The second plays at real speed. At the flyover the
[NOAA archive](world/OBSERVATION-SOURCES.md) shows a dry, clear cell over
the stadium. The 3:28 and 3:36 PM PST scans bracket the pass. The replay
uses observation time, so a report published later can appear here.

## The field comes inside

The [February 5 cover](FIELD.md#a-rain-cover-for-february-5-2024)
protected the outdoor turf during the rain. On Friday morning, February 9,
the [Las Vegas Review-Journal](https://www.reviewjournal.com/?p=2997553)
reports that crews brought the grass inside for the February 11 game.
The field director cited shelter from rain and cooler temperatures.

The [tray model](../src/fieldtray.blood) puts the start at 8 AM PST
on Friday and the return at 8 AM Monday, February 12. Both clock times
and the return date are estimates. Each trip takes the reported 65 minutes.
These are one-off movements. They leave the 2026 fixture calendar alone.

| Pacific time in 2024 | UTC milliseconds | South apron |
| --- | --- | --- |
| February 9, 8 AM | 1707494400000 | Grass outside |
| February 9, 8:32:30 AM | 1707496350000 | Midway into the stadium |
| February 11, 3:30 PM | 1707694200000 | Exposed track bed |
| February 12, 8:32:30 AM | 1707755550000 | Returning |
| February 12, 9:09 AM | 1707757740000 | Parked outside |

## Six jets before kickoff

Follow the narrow white trails diagonally down from the top left. A
six-plane formation crosses the silver roof as colored plumes rise from
the rim. Watch the last wisps drift as the planes leave. For a still
at the crossing, use the [public survey and weather archive](VEGASWEATHER.md).

```sh
./projector --weather-proof 1707694200000 1280 1344
```

[Air Force photos of the approach](https://www.dvidshub.net/image/8243904/thunderbirds-kickoff-sblviii),
[roof effects](https://www.dvidshub.net/image/8243905/thunderbirds-kickoff-sblviii)
and [overhead formation](https://www.dvidshub.net/image/8243907/thunderbirds-kickoff-sblviii)
confirm the February 11, 2024 pass. [KTNV](https://www.ktnv.com/sports/live-blog-super-bowl-sunday-in-las-vegas-is-officially-underway)
lists the anthem at 3:28 PM PST and [Sporting News](https://www.sportingnews.com/us/nfl/news/super-bowl-2024-live-score-49ers-chiefs-results-highlights/0c440aa7145b809ed174d8ff)
has it over at 6:30 PM Eastern. The [planned speed](https://www.airandspaceforces.com/air-force-thunderbirds-f-16s-ready-to-roar-over-the-super-bowl/)
was 400 mph at the end of the anthem.

The [replay](../src/stadiumflyover.blood) estimates the crossing at
3:30:00 PM PST. It follows the measured field axis toward the
south-southwest, consistent with an approach from the CityCenter side.
The 13-second pass, precise heading, spacing and 1,200 ft display height
are modeled. The [F-16 dimensions](https://www.138fw.ang.af.mil/Portals/34/documents/F-16%20Fact%20Sheet%20Small.pdf#page=2)
give a roughly 15 by 10 m outline. Five white streams follow the formation
with the center pair in line. The [roof banks and drift](../src/stadiumplumes.blood)
are estimates. The smoke fades by 3:30:11.3 PM and the show never repeats
on another date.

At 2:56 PM PST, [Harry Reid Airport](https://mesonet.agron.iastate.edu/request/download.phtml)
reported 7 knots from 030°, 10 miles of visibility and a few clouds
at 25,000 ft. The local weather layer uses nearby surface winds as a
proxy for smoke drift. With weather off, or no fresh report, the
one-time show still plays with no wind drift.

Run `blood test --release --guard -k "Stadium flyover"` for the
[date, formation, wind, clipped cameras and rewind checks](../src/stadiumflyovertests.blood).
For a quiet view use `1707694193500` or `1707694211300`. The next
nearby stop is the [field-tray bay](FIELD.md).
