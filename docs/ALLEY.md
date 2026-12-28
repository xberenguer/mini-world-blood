# Market in the Alley

<a href="https://xberenguer.github.io/mini-world-blood/#view=1808067600000,-1128,-2188"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/alley.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/alley.gif?v=vegas1" alt="Market stalls rise on two lots as a flower appears on the pavement." width="495"></picture></a>

[Open the market](https://xberenguer.github.io/mini-world-blood/#view=1808067600000,-1128,-2188) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/alley-view.webp?v=vegas1) · Four minutes pass between frames. Watch the chalk flower after closing.

Set camera **-1128 -2188** with the [north survey](NORTH.md) ready.
Try Sunday, April 18, 2027 at 3 p.m. Las Vegas time. Look just above
centre for two slanting rows of bright canopies. A second, much
smaller group sits below them across Imperial Avenue. Watch shoppers
pause at a stall, pick up a parcel and continue down the aisle.

On this date a chalk artist draws an original six-petal flower in
the larger lot. Compare 1 p.m., when three petals are finished, with
5 p.m., when the tents are gone and colour remains on the pavement.

## Public calendar

Checked December 27, 2026, Las Vegas time. These are scheduled dates.
The model uses the organizer's individual listings in preference to
generic monthly descriptions. It covers fall 2026 through December
2027. No date repeats automatically.

| Las Vegas dates | Local hours | Evidence |
| --- | --- | --- |
| Sep 20, 2026 | 10 a.m.–5 p.m. | [Revised Sunday vendor notice](https://www.eventeny.com/events/vendor/?id=39226) |
| Oct 18, Nov 28 and Dec 20, 2026 | 11 a.m.–4 p.m. | [Fall series](https://www.eventeny.com/events/2026-arts-district-x-market-in-the-alley-24986/) and [updated December form](https://www.eventeny.com/events/vendor/?id=39229) |
| Jan 30, Feb 27, Mar 27 and Apr 18, 2027 | 11 a.m.–4 p.m. | [Organizer's Arts District dates](https://www.marketinthealley.com/pages/arts-districts) and [Chalk It Down application](https://www.eventeny.com/events/vendor/?id=61527) |
| Oct 30, Nov 27 and Dec 18, 2027 | 11 a.m.–4 p.m. | [Organizer's dates](https://www.marketinthealley.com/pages/arts-districts) and [individual 2027 applications](https://www.eventeny.com/events/2027-arts-district-x-market-in-the-alley-37175/) |

The 2027 application page's overall date range runs to December 19.
Its final individual application agrees with the organizer on
Saturday, December 18. December 19 stays quiet. Recheck the forms
before each season for changes and any 2028 schedule.

## Two lots

The organizer lists 1326 S Main Street and 1401 S Commerce Street.
A [local account](https://www.lasvegaslocalsreviews.com/market-in-the-alley-interesting-devoted-local-vendors/)
places the Main lot at Imperial. A [separate listing for the Commerce lot](https://www.eventeny.com/events/desertnightmarket-23729/)
places that address behind the [antique mall](https://www.openstreetmap.org/way/916556551).
Only its location is used here.

The model checks day and night samples from the December 26 north
survey. It keeps stalls and walkers inside two patches of exposed
ground, clear of [Imperial Avenue](https://www.openstreetmap.org/way/14303243)
and the [Commerce Street alley](https://www.openstreetmap.org/way/798288866).
Each tap tests the same building mask used for north-side traffic.
Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
The separate [sidewalk walks](NORTHWALK.md) continue on their own routes.

## What is simulated

The [vendor form](https://www.eventeny.com/events/vendor/?id=61521)
offers ten-foot-square booths and smaller table spaces. The replay
places 16 canopies on Main and two behind the mall. The count,
positions, colours and shopper paths are illustrative. Stalls unfold
during the 45 minutes before opening. They pack away in reverse
order during the 45 minutes after closing. October 30, 2027 has a row
of gold canopies for the listed tenth anniversary.

On April 18 the artist starts at 11:30 a.m., adding one petal every
half hour. The chalk fades after 4:45 p.m. and disappears by 6 p.m.
Rain and storms suppress the drawing and shoppers while retaining
the tents. [Typical heat from Las Vegas monthly normals](BREEZE.md#what-changes-with-the-season)
thins the crowds above an estimated 85 F. These effects model
weather and attendance without declaring a cancellation.

## Replays and checks

Use clear conditions and a 33 by 21 whole-cell crop at column 240,
row 109. All dates in this table are in 2027.

| Las Vegas | UTC | Unix milliseconds | Look for |
| --- | --- | --- | --- |
| Jan 30 noon | Jan 30 20:00 | 1801339200000 | Regular market |
| Apr 18 10 a.m. | Apr 18 17:00 | 1808067600000 | Empty lots |
| Apr 18 10:40 a.m. | Apr 18 17:40 | 1808070000000 | Main stalls going up |
| Apr 18 1 p.m. | Apr 18 20:00 | 1808078400000 | Half the flower |
| Apr 18 3 p.m. | Apr 18 22:00 | 1808085600000 | Finished drawing and both lots open |
| Apr 18 5 p.m. | Apr 19 00:00 | 1808092800000 | Chalk remains |
| Apr 18 6 p.m. | Apr 19 01:00 | 1808096400000 | Pavement clear |
| July 18 1 p.m. | July 18 20:00 | 1815940800000 | Summer break |

Use `blood test --release --guard -k 'Arts District market'` for
dates, exceptions, weather, paths, motion and clips.
`./projector --ascii-check` visits both lots during the April event
with moving and held cameras. Recheck registration after survey
changes. The next candidate is a seasonal activity in the west valley.
