# Symphony Park

The Downtown Loop pauses on Promenade Place as the matinee crowd arrives.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798407128800,-1650,-2874"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/symphony.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/symphony.gif?v=vegas1" alt="A shuttle stops west of Reynolds Hall while visitors approach the theater through Symphony Park." width="730"></picture></a>

[Meet the matinee shuttle](https://xberenguer.github.io/mini-world-blood/#view=1798407128800,-1650,-2874) · December 27, 2026 shortly after 1:32 p.m.

With the north survey, move to `north_pan(-1650,-2874)`. The tall silver
crown just left of center belongs to Reynolds Hall. Boman Pavilion sits
immediately to the left. Watch Promenade Place west of the pavilion for
the Downtown Loop, or follow visitors from the City Parkway Garage on
the right through the park. The Fremont camera also includes this block.

The [calendar](../src/symphonycalendar.blood) contains 134 selected starts
on 93 dates in Las Vegas. It covers three stages in two buildings. On
March 6, 2027 each stage has two performances. Their separate clocks
let an audience leave one room as another audience arrives. The program
ends June 23, 2027. Dates do not recur next season. The Loop and the
adjacent [children’s museum](DISCOVERY.md) follow separate schedules
between performances.

## Replay

| Las Vegas time | Unix milliseconds | Look for |
| --- | ---: | --- |
| Dec 27, 2026 at 12:00 | 1798401600000 | Tower, stepped roofs and a quiet block as event parking opens |
| Dec 27 at 13:32:09 | 1798407129000 | Shuttle doors open and the matinee crowd on approach |
| Dec 27 at 15:19 | 1798413540000 | Audience inside, no show traffic on the paths |
| Dec 27 at 16:07 | 1798416420000 | Return flows to the garages after the 14:00 matinee |
| Dec 28 at 11:04:11 | 1798484651000 | Ordinary shuttle stop without a show |
| Jan 23, 2027 at 16:31:21 | 1800750681000 | Reynolds Hall clears as Myron’s fills |
| Mar 6 at 14:07 | 1804370820000 | Troesh family audience leaving and late arrivals for the hall |
| Mar 6 at 16:37 | 1804379820000 | Matinee release and the first club audience |
| May 8 at 19:27 | 1809829620000 | Both pavilion rooms active while the main hall is dark |
| Jun 13 at 21:18 | 1812946680000 | Summer evening departures |

These are offline examples. The venue advertises performance times and
some approximate lengths. Actual ticket scans, passenger counts, vehicle
positions, route choices and lighting are unavailable. Parking demand,
walkers, shuttle movements and the glow of the buildings are simulations.

## The site

* The [builder](https://www.whiting-turner.com/projects/performing-arts/the-smith-center-for-the-performing-arts/)
  gives 170 feet for the carillon tower. The [operator](https://thesmithcenter.com/about/)
  describes a stainless steel crown and a limestone exterior.
* [USGS 3DEP, Clark County B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  provided a local sample of 1,659,632 returns from July 27, 2022.
  A ground slope fit retained 646,750 class 2 returns. Within the hall
  footprint 1,009 returns over 45 m locate the tower center. The stage
  block reaches about 35 m above local grade, the upper hall about 31 m
  and the pavilion about 21 m, rising to 24 m at the front. The
  [roof model](../src/symphonyroof.blood) simplifies these levels to the
  nearest half-sample. Window spacing, vents and colors are estimates.
* Building, parking and route geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
  dated December 26, 2026. The [local plan](../src/symphonyplan.blood)
  turns the axes 27.8° clockwise about 36.1686° N, 115.152° W. The
  horizontal axis follows Symphony Park Avenue toward City Parkway.
  Ways 135294818 and 182464619 set the two footprints. The museum
  and three garages occlude both buildings and road users.
* A matching day and night signature at the site enables the scene.
  The 4,948 building samples include the theater roofs, carillon and
  [museum](DISCOVERY.md#survey-and-visibility). Before the final ASCII fit,
  all four taps of each visitor or light check the building mask.
  The final 5 × 7 cell can span two surfaces at an edge.

## Visitors and vehicles

The [arrival guide](https://thesmithcenter.com/visit/parking-and-arrival/)
opens event parking two hours before curtain and keeps the special rate
for arrivals up to fifteen minutes after curtain. It identifies the
garage shuttles, the crossing near Vic’s, the northeast valet drop and
the ride-share area on the north side of the park.

The [three gates](../src/symphonyclock.blood) warm the building lights,
peak at 28½ minutes before curtain and release visitors most quickly
seven minutes after the modeled finish. Outside traffic fades over
43 minutes after the finish. Rain reduces outside walking by up to a
quarter and shifts demand toward carts. The two rooms in Boman Pavilion
share the brighter of their current lighting levels.

Four [walking routes](../src/symphonypaths.blood) from the garages to
Reynolds Hall run 178, 264, 177 and 229 m. Club and studio visitors have
separate 130 and 132 m routes. At about 1.22 m/s each party rounds the
corners, enters behind the roofline and walks back after the show.
The maximum samples of 24, three and three parties reflect the relative
capacities of [Reynolds Hall](https://thesmithcenter.com/tickets/reynolds-hall/)
(2,050), [Myron’s](https://thesmithcenter.com/tickets/myrons/) (240) and
[Troesh Studio Theater](https://thesmithcenter.com/tickets/troesh-studio-theater/)
(250). The icons are illustrative groups. Counts vary with demand.

The [vehicle paths](../src/symphonyvehicles.blood) sample one cart and one
ride-share connection for the main hall. A cart leaves the garage, slows
at the east entrance and waits twelve seconds. Its return trip uses the
eastbound frontage. Six walking groups cross the garage approach between
cart passages. A second vehicle stops for 17½ seconds on the westbound
one-way street along the north edge of the park. Passengers leave the car
after it stops and reach it before pickup ends. Short connections within
the plaza and the exact drop points are estimates. The motion clock
carries these trips through a time change and the shared release blend.

The [City of Las Vegas](https://www.lasvegasnevada.gov/Residents/Parking-Transportation/Downtown-Loop)
places the free shuttle on Promenade Place, south of Symphony Park Avenue.
Sunday through Thursday service runs 11:00–18:00. Friday and Saturday
run 15:00–22:00. The [Downtown Loop feed](https://www.transit.land/data/feeds/f-lasvegasloop~nv~us)
used here ended June 30, 2025. Its stop 2745326 supplies 24 **historical**
offsets applied within those current hours. The mapped platform,
node 13113989175, lies about 24 m south of that older feed point.

The [shuttle](../src/symphonyloop.blood) pauses for 20 seconds. Regular
riders and theater patrons walk separately. Visitors use the right
building on arrival and follow the route back to board after a show.
The selected clock keeps the bus, door and queue together, including
after a jump in time. These calls omit detours, cancellations and
special First Friday services. No live feed, network request, new map
file or saved state is required.

## Performance sources

The following is a snapshot checked December 27, 2026. It covers selected
shows only. Of the 134 starts, 110 had a published length or range. The
other 24 use the estimates below. Lengths include listed intermissions.

### Reynolds Hall

| Performance dates | Local starts | Minutes |
| --- | --- | ---: |
| [Dec 12–27 ballet](https://thesmithcenter.com/tickets/2627/the-nutcracker/) | 16 matinees and evenings, [listed by day](https://familyfun.vegas/event/george-balanchines-the-nutcracker/2026-12-17/) and [cross-checked](https://vegaseventstoday.com/george-balanchines-the-nutcracker-las-vegas-december-12-2026-tickets-from-42-95/) | 120 |
| [Jan 16](https://thesmithcenter.com/tickets/2627/brahms/) | 19:30 | 100 |
| [Jan 19–24](https://thesmithcenter.com/tickets/2627/the-outsiders/) | 19:30 daily, weekend matinees at 14:00 | 145 |
| [Feb 5](https://thesmithcenter.com/tickets/2627/the-temptations/) | 19:30 | 100 estimated |
| [Feb 13](https://thesmithcenter.com/tickets/2627/rachmaninoff/), [Mar 13](https://thesmithcenter.com/tickets/2627/the-planets/) and [May 22](https://thesmithcenter.com/tickets/2627/bolero/) | 19:30 | 110 estimated |
| [Feb 20–21](https://thesmithcenter.com/tickets/2627/balanchine-and-kylian/) | Sat 19:30, Sun 14:00 | 120 estimated |
| [Mar 2–7](https://thesmithcenter.com/tickets/2627/buena-vista-social-club/) and [May 11–16](https://thesmithcenter.com/tickets/2627/boop-the-musical/) | 19:30 daily, weekend matinees at 14:00 | 150 |
| [Apr 2 and 3](https://thesmithcenter.com/tickets/2627/pops-classic-film/) | 19:30 | 145 estimated |
| [Apr 9–18](https://thesmithcenter.com/tickets/2627/alice-in-wonderland/) | 19:30 on 9, 10 and 17, 14:00 on 11, 17 and 18 | 120 estimated |
| [Jun 8–13](https://thesmithcenter.com/tickets/2627/maybe-happy-ending/) | 19:30 daily, weekend matinees at 14:00 | 100 |

### Troesh Studio Theater

* [February 6 at 10:00](https://thesmithcenter.com/tickets/2627/tales-of-the-sun-and-moon/)
  and [13:00](https://thesmithcenter.com/tickets/2627/tales-of-the-sun-and-moon-sensory-inclusive/),
  [March 6 at 10:00](https://thesmithcenter.com/tickets/2627/joseph-kekuku-and-the-voice-of-the-steel-guitar/)
  and [13:00](https://thesmithcenter.com/tickets/2627/joseph-kekuku-and-the-voice-of-the-steel-guitar-sensory-inclusive/).
  The family shows use an estimated hour.
* [Dance Lab](https://thesmithcenter.com/tickets/2627/dance-lab/) starts
  at 19:30 on May 5–8 and at 14:00 on May 8. Each uses 90 minutes
  as an estimate.

### Myron’s

The linked dates start at 19:00 unless a time appears alongside the day.
The club uses 83 minutes, the rounded midpoint of 75–90 minutes. February
3 uses the listed 120 minutes. February 10 uses 83 minutes as an estimate.

* [Jan 8](https://thesmithcenter.com/tickets/2627/lon-bronson/),
  [Jan 9 at 17:00 and 20:00](https://thesmithcenter.com/tickets/2627/an-evening-with-sierra-boggess/),
  [Jan 13](https://thesmithcenter.com/tickets/2627/soul-fusion-january/),
  [Jan 15](https://thesmithcenter.com/tickets/2627/clint-holmes-january/),
  [Jan 16 at 17:00 and 20:00](https://thesmithcenter.com/tickets/2627/kozmic-blues-janis-and-jimi/),
  [Jan 17 at 18:00](https://thesmithcenter.com/tickets/2627/this-is-a-mans-world-buttt/),
  [Jan 23 at 17:00 and 20:00](https://thesmithcenter.com/tickets/2627/rick-braun/),
  [Jan 25](https://thesmithcenter.com/tickets/2627/jesse-cook/),
  [Jan 26](https://thesmithcenter.com/tickets/2627/jesse-cook/),
  [Jan 29](https://thesmithcenter.com/tickets/2627/buddy-rich-big-band/),
  [Jan 30](https://thesmithcenter.com/tickets/2627/the-windjammers/).
* [Feb 2](https://thesmithcenter.com/tickets/2627/seth-rudetsky/),
  [Feb 3](https://thesmithcenter.com/tickets/2627/the-composers-showcase/),
  [Feb 5](https://thesmithcenter.com/tickets/2627/lon-bronson/),
  [Feb 6](https://thesmithcenter.com/tickets/2627/jimmy-webb-live/),
  [Feb 10](https://thesmithcenter.com/tickets/2627/michael-grimm-mardi-gras/),
  [Feb 11](https://thesmithcenter.com/tickets/2627/jumaane-smith/),
  [Feb 12](https://thesmithcenter.com/tickets/2627/spectrum-valentines-day/),
  [Feb 13 at 20:00](https://thesmithcenter.com/tickets/2627/melody-sweets-in-queen-of-hearts/),
  [Feb 16](https://thesmithcenter.com/tickets/2627/brandon-estrada-and-ryan-beyer/),
  [Feb 19](https://thesmithcenter.com/tickets/2627/david-perrico-pop-strings-orchestra/),
  [Feb 20](https://thesmithcenter.com/tickets/2627/hamilton-de-holanda/),
  [Feb 23](https://thesmithcenter.com/tickets/2627/frankie-moreno/),
  [Feb 26](https://thesmithcenter.com/tickets/2627/landau-eugene-murphy-jr/),
  [Feb 27](https://thesmithcenter.com/tickets/2627/jazzmeia-horn/),
  [Feb 28 at 15:00](https://thesmithcenter.com/tickets/2627/positively-arts-presents-the-get-launched-vegas-showcase/).
* [Mar 2](https://thesmithcenter.com/tickets/2627/serpentine-fire/),
  [Mar 6 at 17:00 and 20:00](https://thesmithcenter.com/tickets/2627/the-brubeck-brothers-quartet/),
  [Mar 11](https://thesmithcenter.com/tickets/2627/runa/),
  [Mar 12](https://thesmithcenter.com/tickets/2627/janis-siegel/),
  [Mar 16](https://thesmithcenter.com/tickets/2627/chadwick-johnson-give-me-the-night/),
  [Mar 17](https://thesmithcenter.com/tickets/2627/paul-byrom/),
  [Mar 19](https://thesmithcenter.com/tickets/2627/lizzy-and-the-triggermen/),
  [Mar 20 at 17:00 and 20:00](https://thesmithcenter.com/tickets/2627/40-fingers/),
  [Mar 23](https://thesmithcenter.com/tickets/2627/frankie-moreno/),
  [Mar 25](https://thesmithcenter.com/tickets/2627/clint-holmes-march/),
  [Mar 26](https://thesmithcenter.com/tickets/2627/the-everly-brothers-experience-feat-the-zmed-brothers/),
  [Mar 27 at 18:00 and 20:30](https://thesmithcenter.com/tickets/2627/storm-large/),
  [Mar 31](https://thesmithcenter.com/tickets/2627/jazz-vegas-orchestra-march/).
* [Apr 9](https://thesmithcenter.com/tickets/2627/california-guitar-trio/),
  [Apr 14](https://thesmithcenter.com/tickets/2627/michael-grimm-a-night-of-southern-rock-n-roll/),
  [Apr 16](https://thesmithcenter.com/tickets/2627/adam-hawley/),
  [Apr 17 at 15:00 and 19:00](https://thesmithcenter.com/tickets/2627/the-count-basie-orchestra/),
  [Apr 20](https://thesmithcenter.com/tickets/2627/frankie-moreno/),
  [Apr 24 at 17:00 and 20:00](https://thesmithcenter.com/tickets/2627/matthew-morrison/),
  [Apr 29](https://thesmithcenter.com/tickets/2627/justin-young/).
* [May 7](https://thesmithcenter.com/tickets/2627/danielle-nicole/),
  [May 8 at 18:00 and 20:30](https://thesmithcenter.com/tickets/2627/spyro-gyra/),
  [May 11](https://thesmithcenter.com/tickets/2627/frankie-moreno/),
  [May 15](https://thesmithcenter.com/tickets/2627/karen-mason-broadway-baby/),
  [May 22](https://thesmithcenter.com/tickets/2627/ted-sablay/).
* [Jun 15](https://thesmithcenter.com/tickets/2627/frankie-moreno/),
  [Jun 23](https://thesmithcenter.com/tickets/2627/michael-grimm-a-night-of-soulful-blues/).

## Checks and next steps

Run `blood test --release --guard -k Symphony` for nine checks of the
calendar, service windows, cart clearance, clipped cameras and redraw
coverage. With matching [registered maps](VALLEY.md), run
`./projector --valley-events`. Compare the five `activity-symphony-*.ppm`
crops for the Loop stop, matinee release, family audience, the two
pavilion stages together and a quiet morning. The Loop replay also
holds the time control, releases it and resets to the current time.

After merging `aa61fca`, 897 native tests passed on Apple silicon and two
Linux-only tests were skipped. The portable runner passed 865 tests,
four fixed images and two 56-frame motion runs. The 39 activity crops
included 414 matched redraws, 84 held frames and 42 release blends.

Against the registered north survey, a 10 ms sweep through both cart
directions put the nearest of six parties about 6.35 m from the cart
center at the garage crossing. An independent map check found no unrelated building
under 2,492 distinct visible route samples. Across 20 dates and times,
the extra activity affected 0–203 pixels per view before the ASCII fit.

A local comparison including the shared ASCII renderer and instantaneous
sun from `aa61fca` matched 1,995 ordinary frames across 35 cameras and
1,008 frames during time changes to forced redraws. Every output passed
the printable glyph check. Of 53 fixed comparison frames, 44 were
unchanged. Only five Downtown views and four New Year crops changed,
within world x −615 through −501 and y −2093 through −2003.

In seven batches of 450 calls on a shared Apple silicon Mac, median
times for this layer ranged from 35 microseconds on a quiet morning to
53 during a release blend. The shuttle scene measured 46 microseconds,
or 137 including a local ASCII pass. These figures exclude the rest of
the city and display.

Recheck the program for rescheduling and new performances after June.
Replace the historical Loop offsets once the City publishes a new
timetable. Recheck the shared garage and pedestrian routes when either
venue updates its arrival plan.

### South Strip integration

The shared tree at `851ed41` passed 927 macOS tests, 922 Linux ARM64
tests and 892 portable tests. Four reference images and the two
56-frame portable motion checks passed. A separate combined release at
`a63092c` included the new gate and aircraft data. Its Mac and Linux
renderings agreed on all 63 dated views, including five in Symphony Park.
The replay exercised 648 redraws, 126 held frames and 63 blends back to
live time. An ordinary AppKit window and a headless Sway session both
passed restart and input checks.
