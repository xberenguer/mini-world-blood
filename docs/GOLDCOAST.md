# Gold Coast on Flamingo

Choose **Gold Coast - Flamingo** in Places to centre this hotel.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798435481000,0,96"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/gold-coast-202.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gold-coast-202.gif?v=vegas1" alt="A small blue coach moves up and right beside the lit Gold Coast frontage on Flamingo" width="720"></picture></a>

[Follow the eastbound 202](https://xberenguer.github.io/mini-world-blood/#view=1798435481000,0,96) · Watch just left of center. The coach moves a few cells toward the stop before the foreground hides it.

The hotel is just west of Rio. In the original view the tower is near the lower left. Pan toward the bottom of the map for the front entrance. The camera, overhead wires and street layout stay in place.

## What changes

A stepped trace follows the visible terracotta edge through both wings. The wall below it is only six or seven source pixels high. Alternating light stucco and darker vertical glazing come from the existing column brightness. The two wings meet at a recessed mechanical deck. The night pass keeps this deck separate and adds pale indirect light to the piers, warm entrances and a dimmer parking approach. At noon the glazing has more contrast against the piers.

The trace and the entrance samples only run when the original local colours match. A changed layout keeps the previous general lighting treatment. The two passes prepare the day and night plates as the city loads. Shading and day length still use the city clock.

## Evidence and limits

- The [hotel gallery](https://goldcoast.boydgaming.com/explore/photos-and-virtual-tours) and an [elevated view published in July 2025](https://travelzork.com/vegas-strip-adjacent-where-to-find-cheap-eats-drinks-and-gambling-a-few-steps-away-from-the-tourist-trap/) provide context for the pale tower, lower arcade and setback. The gallery reuses older photographs. Neither publication establishes current lamp brightness.
- The [entrance on March 19, 2025](https://www.shutterstock.com/image-photo/las-vegas-nevada-usa-march-19-2601157905) shows stucco arches, recessed doors, darker bases, gold letters and tiled edges. The [garage entrance on January 1, 2026](https://www.shutterstock.com/image-photo/las-vegas-nevada-usa-january-1-2728113283) shows warm bulbs and orange outlines. Dates follow the photographer's captions.
- Precise lamp counts, roof signs and current pylon programming remain unverified. The lighting is an estimate at map resolution. No flashing pattern or video screen is inferred from a still.

Check the front in daylight, dusk and night, including a pan across the southern join. Compare the nearby Rio and the road west of the pylon. The tests check that other sites and unrecognized plates stay untouched.

## Route 202

Move south of Home to see the divided roadway. The [RTC timetable](https://developer.rtcsnv.com/transitData/google_transit.zip) edition August 2026_20261103 and the [route guide](https://rtcws.rtcsnv.com/routePDF/202.pdf) place buses along Flamingo. The local clock covers December 27, 2026 through January 7, 2027, including overnight starts on the previous service day. The model uses 944 candidate eastbound and 929 westbound windows.

The [RTC detour](https://www.rtcsnv.com/transit/alerts/) runs from Dec 31, 2026 at 17:00 to Jan 1, 2027 at 02:00 Pacific. The [Saturday schedule](https://www.rtcsnv.com/new-year-free-ride-say-hello-to-2027-in-rtc-style/) supplies three eastbound and two westbound trips that clear this block before 17:00 but finish elsewhere later. At pan (0, 96), compare the eastbound stop at 16:14:41 (`1798762481000`) with the withheld 16:58:30 leg (`1798765110000`) that crosses the cutoff. Trips dispatched during the detour stay hidden even after 02:00. Actual reopening can vary.

These are estimates from the schedule. On the [eastbound carriageway](https://www.openstreetmap.org/way/778899766) the bus brakes, waits six seconds and pulls out at stop 1000. The dwell, opening doors and speed curve are illustrative. On the [westbound carriageway](https://www.openstreetmap.org/way/1003867179) the bus follows a short clear section between stops 997 and 1001. A platform offset makes the westbound timing less certain. The view stops before the next intersection. No continuation is inferred through the drawn traffic or through the hotel. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

The same trips also call at [Valley View and Hotel Rio Drive](RIO202.md). The two short views leave the intervening intersections out of the replay.

### Same bus in the browser and on the desktop

At camera `0 96`, try the [eastbound approach](https://xberenguer.github.io/mini-world-blood/#view=1798435486000,0,96),
[open doors](https://xberenguer.github.io/mini-world-blood/#view=1798435495000,0,96)
and [westbound coach](https://xberenguer.github.io/mini-world-blood/#view=1798436002500,0,96).
The visible slice is small. Look for moving blue and white cells below
the hotel near the lower left.

Both hosts check the source and checksum when loading the solar grid.
The browser retains the restoration records for maps that may load later.
Both paths check the header, survey date and record layout, then use the
same ground mask to hide parts of the coach behind foreground objects.
A short or malformed mask cannot draw a bus.

## Window alignment during camera movement

The December 30 revision measures the original column and each local
sample together. The weight changes continuously across the stucco and
glazing. Two samples follow the lip at each column, so a one-pixel pan
keeps the pier attached to its section of wall. The roof, recessed
plant room and walks retain their own materials. The filter takes
colour from the currently lit frame. A sample covered by moving traffic
or an aircraft keeps the foreground. Cloud cover follows the same
screen cell as the rest of the block.

For a repeatable camera check, start at `-488 1252`, field 128,
`1798586740000` UTC milliseconds. Pan ten pixels right, then from the
origin pan seven pixels down. Register each physical pixel back to the
world before comparing adjacent frames. In the 882-pixel strip at
offsets 4 through 12 below `coast_lip`, mean absolute luma change fell
from 33.81 to 10.85 on a 0–255 scale in the initial replay. The share
of steps above 40 fell from 38.73% to 4.42%. These are measurements
of the printable replay against the prior renderer at `4e77f96e`.
They measure camera stability, not the light output of the building.
Compare `1798632771630` for the night exposure and check at fields
129, 170, 232, 256, 360 and 512 as well.
