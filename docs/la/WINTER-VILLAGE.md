# One winter on Santa Monica Pier

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1795059840000,-23496000,-4632000,13700"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-winter-village.webp"><img src="../gallery/la-winter-village.gif" alt="Skaters circle in front of the tree and market stalls at Santa Monica Pier."></picture></a>

[Opening night](https://xberenguer.github.io/mini-world-blood/la/#view=1795059840000,-23496000,-4632000,13700) ·
[Skate after dark](https://xberenguer.github.io/mini-world-blood/la/#view=1797738240000,-23504000,-4639000,22400) ·
[The shared tables](https://xberenguer.github.io/mini-world-blood/la/#view=1797738240000,-23452000,-4598000,22300) ·
[After closing](https://xberenguer.github.io/mini-world-blood/la/#view=1797747360000,-23504000,-4639000,22400)

Two [stilt walkers](https://xberenguer.github.io/mini-world-blood/la/#view=1795059840000,-23489000,-4626000,23200)
in white and gold turn beside the tree on November 18,
2026. Follow the short row of bulbs towards the skating surface. Try the
same stretch of deck on Saturday, December 19 in
[daylight](https://xberenguer.github.io/mini-world-blood/la/#view=1797715800000,-23493000,-4629000,10400),
[twilight](https://xberenguer.github.io/mini-world-blood/la/#view=1797728100000,-23493000,-4629000,10400)
and [evening](https://xberenguer.github.io/mini-world-blood/la/#view=1797738240000,-23493000,-4629000,10400).
The [whole market](https://xberenguer.github.io/mini-world-blood/la/#view=1797738240000,-23470000,-4608000,4150)
fits beside the pier buildings. At 32×, look for chimney steam, guests
stopping at the counters and skaters pushing off with alternating legs.

## The calendar

The first Swiss Winter Village fills the deck from November 18, 2026
through January 3, 2027. It leaves on January 4. There is no annual repeat.
The model uses local time and the [organizer's public hours](https://swisswintervillage.com/santa-monica/)
for regular and holiday dates. The [city listing](https://www.santamonica.gov/events/4wx2fvcbp85r6xfewhcdhex9ca/202611181100)
provides the opening-night exception. The two listings differ on weekday
and New Year's Eve hours. The simulation uses the organizer's earlier
New Year's Eve close.

| Date | Pacific hours |
| --- | --- |
| Opening night | 5 to 11 p.m. |
| Weekdays | 3 to 9 p.m. |
| Saturday and Sunday | 11 a.m. to 10 p.m. |
| December 24 | 11 a.m. to 6 p.m. |
| December 31 and January 1 | 3 to 10 p.m. |

The market has 47 public days and 355 scheduled hours in this model.
The [city license](https://www.smdp.com/santa-monica-approves-swiss-holiday-market-on-pier-extends-pier-corporation-deal/)
also allowed setup and removal. Those work days are omitted. Lights warm
up and dim within twelve minutes of service. Rain reduces attendance and
clears the rink. High winds and storms thin or clear the walkways. These
responses are estimates. The event schedule contains no weather log or
attendance feed.

## How it fits

* [The parking deck](https://www.santamonicapier.org/venue-rentals)
  is a real event site. Its [mapped wood surface](https://www.openstreetmap.org/way/263739737)
  covers 6,122 m² entirely within [the pier](https://www.openstreetmap.org/way/22728853).
  The [city plan, p. 29](https://www.santamonica.gov/media/Document%20Library/Business%20License%20Forms/APKT-Performance.pdf#page=29)
  gives a larger total parking area of 84,283 square feet.
  A 3.56 m inset of the mapped polygon yields 4,645 m², matching the
  [reported event area](https://smmirror.com/authentic-swiss-winter-village-brings-50000-square-foot-holiday-market-to-santa-monica-pier/)
  of about 50,000 square feet. The inset and layout are estimates.
* In the [USGS B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json),
  105,643 returns fall inside the deck between 6 and 24 m NAVD88.
  The median is 7.43 m. The 5th and 95th percentiles are 7.36 and
  7.50 m. These December 2023 returns support the shared level deck
  used by [Pacific Park](PACIFICPARK.md). They predate this event.
* The [opening-night account](https://www.greenseashells.com/post/swiss-winter-village-santa-monica-pier)
  describes the garlands, sign, lit trees, overhead bulbs and stilt
  walkers. A [December visit](https://jimbyerstravel.com/2026/12/15/beautiful-santa-monica-a-serene-hotel-splendid-food-a-winter-village-and-so-much-more/)
  confirms the wooden stalls and synthetic rink. The operator lists
  [food and craft vendors](https://swisswintervillage.com/santa-monica/vendor/)
  and a [raclette chalet](https://swisswintervillage.com/santa-monica/chalet/)
  for about 100 guests. The scene places 62 booths and one larger
  chalet, with 30 food locations in all. The skating surface measures
  about 27 by 16 m in the scene. Individual footprints, finishes,
  performers' movements and visitors are illustrative.
* The simulated structures leave the existing businesses and crossing
  paths clear. The nearest county building outline lies about 4.6 m
  away. The mapped trail beneath the pier remains on its lower level.
  The scene does not reconstruct the exact event floor plan or vehicle
  operations before and after the market.

## Reproduce the survey

Use [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
geometry under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
from December 30, 2026, 01:50:36 UTC. Project into UTM zone 11N and
subtract (361818, 3764206) metres. The inland axis is (0.73374046,
0.67942986) and the second axis is (0.67942986, −0.73374046).
The first two ways establish the deck. The remaining ways locate
crossings, the stair approach and nearby buildings.

```overpass
[out:json][date:"2026-12-30T01:50:36Z"][timeout:35];
way(id:263739737,22728853,354637673,742357367,966522486,966522476,196182509,336889636,351951683,742332162);
out body geom;
```

Run `blood test --release --guard -k 'LA Winter'` for the inset,
clearances, dates, weather, depth masking, repeated seeks and printable
projection. Structures and steady illumination use the shared ten-second
LA backdrop clock. A weather update or camera change refreshes it.
Visitors, skating and steam follow the exact chosen instant.

A local release run at the rink passed a 48-frame zoom sweep and exact
return seeks through opening night, the Christmas Eve close and market
removal. At 11.2× and 32×, the moving pass took 0.076 and 0.110 ms and
the retained pass took 0.599 and 1.727 ms. These medians use 20 warm
samples per scale and exclude the rest of LA. The complete frames matched
the earlier build outside the event dates and at 0.09×. At 32× the
120 by 60 cell rink crop had movement during service and stayed still
at 10:16 p.m. on December 19.
