# A book in the El Camino courtyard

A violet coat disappears behind the west wing and comes back with a red book.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798399891000,-1052,3036"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bookshop.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bookshop.gif?v=75324cd" alt="A reader in violet carries a red book along the church courtyard path." width="640"></picture></a>

[Find the reader](https://xberenguer.github.io/mini-world-blood/#view=1798399891000,-1052,3036) · Look for the pause beside the trees after Sunday liturgy.

Choose **St John the Baptist** or use pan `-1052 3036` on the
[El Camino Road survey](ELCAMINO.md). Find the church dome near the
centre. Watch the narrow walk just below and to its right. A violet
coat moves toward the west wing and disappears. On the return trip
a small red patch appears beside it. The reader stops to open the
book, then heads back toward the trees.

## Replay

Use whole cells `235 111 33 17` for a close view. At this scale the
coat and book each occupy roughly one character. The times below
use Las Vegas local time in 2026 and a clear sky.

| Local time | UTC milliseconds | Look for |
| --- | --- | --- |
| Sunday, December 27 at 11:30:30 AM | 1798399830000 | Violet coat on the way in |
| Sunday, December 27 at 11:30:51 AM | 1798399851000 | The wing hides the reader |
| Sunday, December 27 at 11:31:31 AM | 1798399891000 | Red book raised beside the violet coat |
| Monday, December 28 at 9:01:32 AM | 1798477292000 | First weekday errand |
| Saturday, December 26 at noon | 1798315200000 | Ordinary Saturday without a shop visit |
| Saturday, January 10 at 11:01:31 AM | 1768071691000 | The announced Winterfest exception |

## Opening hours

The [parish bookstore](https://www.vegasgreekorthodox.com/bookstore/)
at [5300 South El Camino Road](https://www.vegasgreekorthodox.com/contact/)
publishes weekday hours of 9 AM to 5 PM and Sunday opening after
Divine Liturgy. Its posted selection includes books. Checked in Las
Vegas time on December 28, 2026.

The model shares the [2026 and 2027 parish calendar](GREEKCALENDAR.md).
It uses the existing 90-minute estimate for Sunday liturgy. After
the usual 10 AM start this gives an 11:30 AM opening. The following
hour of shopping is an estimate. Neither Pascha Sunday has a verified
local service time in this calendar. During the September festival,
ordinary shop visits yield to the published gate hours.

The [January 10, 2026 Winterfest announcement](https://lasvegasgreekfestival.com/winterfest/)
specifically includes the on-site bookstore. The model uses those
festival hours on that Saturday. The separate January 9, 2027 event
remains on the parish calendar without assuming the same retail
arrangement. Regular weekday hours have no live holiday or closure
feed. Recheck parish notices before extending the snapshot.

## What is modeled

This is an anonymous visit. The visitor, purchase, precise timing and
path are simulated. The published hours do not give an exterior door
or an interior plan. The path uses the existing court between the
[church](https://www.openstreetmap.org/way/1263981711) and
[west wing](https://www.openstreetmap.org/way/1236461294), north of
the small fountain. Ground geometry comes from
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
and the measured [parish model](ELCAMINO.md). Each tap checks the
projected Walk surface. The visitor cannot paint over a tree,
window, parked car, lawn or roof.

One errand begins 15 seconds after opening. The visitor approaches
for 30 seconds, spends 20 seconds out of sight, then pauses to read
on the 52-second return. Later visits use reproducible five-minute
slots. Sunday and Winterfest are busier than regular weekdays. The
[local temperature estimate](BREEZE.md) reduces the number of later
visits in afternoon heat. Rain and storms suppress the illustrated
walk. No identities or live observations are needed.

## Checks

Run `blood test --release --guard -k "El Camino bookstore"` and
`./projector --ascii-check` with the registered illustrated plates.
Check the Sunday opening, weekday close, clock changes, both Pascha
dates, Winterfest, rain, the full curved walk and the projected
occlusions after a survey refresh. In the public viewer, compare
held frames with fresh draws at both camera parities and reverse
across the hidden interval.

On the December survey, 100 public cached and fresh frame pairs
matched. The illustrated check covered 276 frames. A local release
probe measured about 4 microseconds for the reading pose alone and
less than a microsecond between visits. The next candidate is the
different swimming seasons at the two Spanish Trail gates, subject
to verification of the shared pools.
