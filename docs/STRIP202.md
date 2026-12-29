# Two Route 202 buses at Las Vegas Boulevard

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798560596500,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip.webp?v=29s2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip.gif?v=29s2" alt="Two blue and white coaches pull away in opposite directions on the far sides of the pedestrian bridges." width="640"></picture></a>

[Tuesday, December 29, 2026 at 8:09:56.5 am](https://xberenguer.github.io/mini-world-blood/#view=1798560596500,0,0) in Las Vegas. Look on both sides of the pedestrian bridges over Flamingo. The bus at lower left is heading west. The one at upper right is heading east. Both have an **8:10 am** departure on the RTC timetable. They leave together on seven mornings in this twelve-day replay.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798871216250,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip-queue.webp?v=29s2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip-queue.gif?v=29s2" alt="The westbound coach boards a passenger and pulls away alongside four cars stopped on Flamingo." width="640"></picture></a>

[Friday, January 1, 2027 at 10:26:56.25 pm](https://xberenguer.github.io/mini-world-blood/#view=1798871216250,0,0). Four cars have stopped beside the westbound bus. Watch the door close and the coach pull ahead. Each car [chooses its passing lane](../src/rtc202strip.blood) from its existing queue reservations. Westbound drivers allow up to nine seconds for a queue extending back from I-15. A stopped driver keeps the same line as the bus arrives. Both clips run faster than real time.

## What the sources fix

The [August 2026 Route 202 schedule](https://rtcws.rtcsnv.com/routePDF/202.pdf) marks Las Vegas Boulevard as a timepoint in each direction. At both stops the [RTC timetable](../DATA.md#transit) gives the same instant for arrival and departure. The [same clock as the Rio](RIO202.md) gives 942 eastbound and 927 westbound departures from December 27 through January 7, including service past midnight. The model skips 62 trips that overlap the [announced New Year's diversion](https://www.rtcsnv.com/special-event/latest-special-events-alerts-detours/) from 5 pm on December 31 to 2 am on January 1.

- At **957**, the eastbound RTC point is 22.04 m from the [mapped shelter](https://www.openstreetmap.org/node/3331474790). The [on-road stop](https://www.openstreetmap.org/node/14275902148) lines up with the shelter, so it sets the boarding position.
- At **958**, the RTC point is 6.71 m from the [westbound shelter](https://www.openstreetmap.org/node/4420815062). Project it onto the [westbound carriageway](https://www.openstreetmap.org/way/1021864476) to locate the coach beyond the bridge.

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), December 26, 2026, ODbL 1.0. The [short curb scenes](../src/rtc202curb.blood) use estimated offsets of 3.40 and 3.65 m to the right of each reference line. The six-second pause, passenger, passing movements and queues are simulated. A bus appears only near its stop.

## Repeat the checks

Use the [pinned Nevada extract](MOUNTAINROADS.md) and the RTC archive used by [the Deuce](../tools/make_deuce.py). The source check covers the four stops across 480 trip templates. The [release checks](../src/rtc202striptests.blood) cover the calendar, pedestrian bridges, passing clearance and lane choice. Both [camera crops](../tools/site-shots.txt) use the starting view.

A release replay sampled each departure at 250-millisecond intervals from 15 seconds before to 10 seconds after. In 85,103 car positions during the visible bus calls, the closest separation of the two vehicle axes was 1.97 source samples. The modeled half-widths require 1.81. Twenty single-frame renders matched the moving clips exactly.

```sh
python3 tools/check_rio202.py /path/to/nevada-latest.osm.pbf /path/to/google_transit.zip
blood test --release --guard -k "RTC 202"
```
