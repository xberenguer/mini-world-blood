# The two towers in Buena Park

At Knott’s Berry Farm, follow the orange car on the left side of the
three-column tower. Start the replay at 1:56 PM Pacific on February 12,
2024. The car hangs near the top for four seconds, then plunges and
rebounds. The round observation cabin to the southwest keeps climbing
slowly. A week earlier the model parks all four cars for the storm.

| Monday | Both rides at 4.2× |
| --- | --- |
| February 5 | [Rain closure](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,22136000,-23274000,4200,wx) |
| February 12 | [Modeled rides during reported operating hours](https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,22136000,-23274000,4200,wx) |

```sh
./projector --la-weather 1707170160000 22136000 -23274000 4200
./projector --la-weather 1707774960000 22136000 -23274000 4200
```

| February 5 · Park closed | February 12 · Simulated ride |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,22136000,-23274000,4200,wx"><img src="../gallery/weather-la-buena-rain.webp" alt="Rain across the two motionless towers and the empty track" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,22136000,-23274000,4200,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-buena.webp"><img src="../gallery/weather-la-buena.gif" alt="A violet train climbs the arch, turns and returns to the launch area" width="100%"></picture></a> |

Follow the [Boardwalk train](BUENALOOP.md) to see the turns on the left.
The ride timing is simulated. The reason it stops on February 5 is documented.

## What the reports establish

The park [closed at 5 PM on Sunday, February 4](https://dapsmagic.com/2024/02/disneyland-and-knotts-berry-farm-close-early-due-to-rainy-weather/).
The operator announced weather closures on [Monday](https://dapsmagic.com/2024/02/knotts-berry-farm-remains-closed-as-rain-pummels-park/)
and [Tuesday](https://insidethemagic.net/2024/02/knotts-berry-farm-closed-multiple-days-ad1/).
Compare the [last few minutes of Sunday](https://xberenguer.github.io/mini-world-blood/la/#view=1707094560000,22136000,-23274000,4200,wx)
with [Sunday evening](https://xberenguer.github.io/mini-world-blood/la/#view=1707099660000,22136000,-23274000,4200,wx).
The dated decisions apply with weather on or off.

In the [station archive](WEATHERPLAYBACK.md), Fullerton Municipal Airport
is 3.27 km from this camera. At 1:53 PM on February 5 it reported
heavy rain and mist with two miles of visibility. At the same time
on February 12 it reported a clear sky and ten miles of visibility.

The scene uses the public Queue Times calendar for this short comparison.
Times are PST. The listed uptime is the daily percentage for Supreme
Scream and Sky Cabin, respectively.

| February 2024 | Park hours used | Reported uptime |
| --- | --- | --- |
| [3](https://queue-times.com/en-US/parks/61/calendar/2024/02/03) | 10 AM–10 PM | No ride data |
| [4](https://queue-times.com/en-US/parks/61/calendar/2024/02/04) | 10 AM–5 PM with the early close | No ride data |
| 5 and 6 | Closed | Both parked |
| [7](https://queue-times.com/en-US/parks/61/calendar/2024/02/07) | 11 AM–6 PM | 100%, 100% |
| [8](https://queue-times.com/en-US/parks/61/calendar/2024/02/08) | 11 AM–6 PM | 100%, 97% |
| [9](https://queue-times.com/en-US/parks/61/calendar/2024/02/09) | 10 AM–8 PM | 100%, 100% |
| [10](https://queue-times.com/en-US/parks/61/calendar/2024/02/10) | 10 AM–10 PM | 100%, 88% |
| [11](https://queue-times.com/en-US/parks/61/calendar/2024/02/11) | 10 AM–9 PM | 100%, 100% |
| [12](https://queue-times.com/en-US/parks/61/calendar/2024/02/12) | 10 AM–9 PM | 100%, 100% |
| [13](https://queue-times.com/en-US/parks/61/calendar/2024/02/13) | 11 AM–6 PM | 100%, 98% |

Those totals do not locate individual dispatches or downtime. The
simulation illustrates operation during each open interval, including
February 3–4 when individual ride status is unknown. Passengers, car
positions and exact timing are modeled. Outside February 3–13
the towers remain as landmarks without a claim about ride status.

## What moves

The [Los Angeles Times ride account](https://www.latimes.com/archives/la-xpm-1998-jul-06-ca-1126-story.html)
describes a 252 ft lift, five seconds at the top, a descent near
60 mph and a large rebound followed by two small ones. Two of the
cars here start a minute apart. The third stays down. Peak downward
speed is 26.7 m/s. The [rotating cabin](https://www.eatlife.net/knotts-berry-farm/sky-cabin.php)
rises to 180 ft. Its two turns in 128 seconds, the load intervals,
daytime paint and [evening lighting](https://thecoasterkings.com/knotts-berry-farm-update-may-10th-2017/)
are illustrative. Each cycle finishes before closing.

## Survey and checks

The [drop tower](https://www.openstreetmap.org/way/113098252) and
[observation tower](https://www.openstreetmap.org/way/883852943) locate
the rides. The [2011 USGS Orange County lidar](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_OrangeCo_2011/ept.json)
separates their shafts. Circles fitted to the middle elevations put
the three drop columns at (22155.67, −23280.73), (22146.22, −23280.85)
and (22150.93, −23288.88) metres from the common LA origin. The cabin
shaft centers on (22051.09, −23331.22). Upper returns above median local
ground reach 93.7 m and 71.3 m. Sparse points can miss thin tips.

The [regional building survey](ORANGEBUILDINGS.md) places a 4.4 m roof
behind the west column. Its projection crosses the column at 47–63 m.
Only the west column’s 40–70 m section clears that lower roof.
The return path follows ways 562674803 and 883852953. Low patches
fit inside garden ways 291710770, 291789607, 291789610, 291966643 and
291966644. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The Buena Park tests cover hours, motion, roof clearance, ordinary
occlusion, night shadows, clipped pans, printable frames and rewind.
The public 4.2× replay changed on all 84 steps of a 200 ms sequence.
Returning from the closed day and a pan restored the original crop.
For a quieter comparison on the same two Mondays, visit the
[El Segundo pool](WISEBURN.md).
