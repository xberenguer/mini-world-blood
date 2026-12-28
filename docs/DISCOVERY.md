# DISCOVERY Children’s Museum

A yellow coach pulls up and a class files into the museum.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1799174148000,-1650,-2874"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/discovery-coach.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/discovery-coach.gif?v=vegas1" alt="A short yellow mark stops on the dark street beside the museum’s brick entrance as small groups cross the pavement." width="700"></picture></a>

[Meet the school coach](https://xberenguer.github.io/mini-world-blood/#view=1799174148000,-1650,-2874) · The simulated visit starts on Promenade Place just before 10:36 a.m.

On the [north map](NORTH.md), choose Downtown and Fremont Street. Look
below Boman Pavilion in [Symphony Park](SYMPHONY.md), between Promenade
Place and Reynolds Hall. The museum has a warm brick border around a
stepped roof. At this scale the school coach is a short yellow mark
against the darker road to its left.

For a closer inspection use `north_pan(-1650,-2874)` and the following
times in Las Vegas. With matching maps, `./projector --valley-events`
writes the five local crops below as `activity-discovery-*.ppm`.

| Crop | Local time | Unix milliseconds | Scene |
| --- | --- | ---: | --- |
| matinee | Dec 26, 2026 at 13:43:33 | 1798321413000 | Visitors walking through the courtyard toward Reynolds Hall |
| early | Dec 31 at 09:18:18 | 1798737498000 | Early admission for Noon Year’s Eve |
| school | Jan 5, 2027 at 10:36:28 | 1799174188000 | A coach at the curb and groups walking into the museum |
| return | Jan 5 at 12:51:18 | 1799182278000 | The same school group begins boarding for the return |
| closed | Jan 11 at 10:36:32 | 1799692592000 | A Monday outside a school break |

## What determines attendance

The [operator’s hours](https://discoverykidslv.org/hours-directions/) run
10:00–17:00 Tuesday through Saturday and 12:00–17:00 Sunday. The museum
closes for New Year’s Day, Easter, Thanksgiving, Christmas Eve and
Christmas Day. Visitors first appear at this address on or after the
[March 9, 2013 opening](https://discoverykidslv.org/about/). The map
itself stays on the current survey.

The [school calendar for 2026–27](https://resources.finalsite.net/images/v1767641305/ccsdnet/ano6uzxheee9tby6g8ta/2026-27-school-calendar-students-updated-final.pdf)
and [2027–28 calendar](https://resources.finalsite.net/images/v1779468392/ccsdnet/o8yt7nlcpoayvjoeuv83/Student-2027-2028-Calendar.pdf)
supply term dates, breaks and school closures. Between August 2026
and July 2028 the model opens on Mondays during winter, spring and
summer breaks. The [museum FAQ](https://discoverykidslv.org/about/faq/)
gives August 3 as the last summer Monday in 2026. The museum also
advertises selected additional Mondays. These remain closed in the
model without a confirmed opening. Beyond these two school years,
only the ordinary weekly hours and holiday closures apply.

The [FY 2025 annual report, page 4](https://discoverykidslv.org/wp-content/uploads/2026/01/UPDATED-1.22-FY-2025-Annual-Report-1.pdf#page=4)
records 235,419 visits. The [visitor guide](https://discoverykidslv.org/blog/discovery-childrens-museum-guide/)
describes quieter weekday afternoons, higher weekend demand and typical
stays of two to four hours.

The [calendar](../src/discoveryclock.blood) distributes that annual
volume over a model year starting August 1. An ordinary weekday has
weight 7, a school break weekday 12, Saturday 14 and Sunday 10. The
December 31 event gets 16. Dividing by the total weight and rounding
each day gives 235,372 modeled visits in 2026–27 and 235,409 in 2027–28.
The estimates use the same FY 2025 reference in both years. For example,
the first model year gives about 532 guests on a regular Tuesday and
1,064 on a Saturday.

The [visitor model](../src/discoveryvisits.blood) groups people into
parties of three, rounded once per day. Icons represent parties. Each
family gets an entry and exit on the local clock. Stays range from two
to four hours in half-hour increments. More arrivals occur late in
the morning. The renderer finds only the current walkers in each time
interval. Returning to the same instant restores the same parties.
No bookings, names, school identities or live visitor data are used.

## Getting there

* The [attached garage](https://discoverykidslv.org/visit/parking/) has
  validated parking and a vehicle entrance off Robin Leach Lane. Most
  families walk from there to the entrance on Promenade Place.
* The [Downtown Loop](SYMPHONY.md#visitors-and-vehicles) shares the
  sidewalk. A visitor can take an ordinary shuttle to the museum and
  return seven calls later. The model allows at least two hours inside
  plus four minutes to walk and wait. The later Friday and Saturday
  services cannot fit such a visit. Calls and passenger counts are
  estimates. The shuttle still operates when the museum is closed.
* The museum hosts [school visits](https://discoverykidslv.org/educators/field-trips/).
  One [illustrative school coach](../src/discoverycoach.blood) brings
  nine parties on selected Tuesday–Friday school days. It arrives at
  10:10 or 10:36, returns 135 minutes later and waits 58 seconds at each
  stop. The class walks through the stationary coach’s open door. The
  coach leaves before a Loop vehicle needs that part of the road.
  These times, the group size and the curb position are simulated.
* A [museum and ballet partnership](https://gycvegas.com/client-news/discovery-childrens-museum-announces-holiday-season-lineup-black-friday-cyber-monday-membership-discounts-gift-shop-deals-special-events-and-share-the-magic-of-discovery/)
  offered discounted seats for the December 12–27, 2026 run.
  The model sends twelve parties from the museum to Reynolds Hall on
  matinee days with enough time for a two-hour visit.
* On [December 31, 2026](https://discoverykidslv.org/event-calendar/noon-years-eve-26/),
  ticket holders can enter at 09:15 before activities from 10:00 to noon.
  Eighty simulated parties arrive early and start leaving after the
  indoor balloon drop. The other visitors follow ordinary hours.
  School, theater, shuttle and event parties all count toward the same
  daily estimate.

## Survey and visibility

The [architect](https://www.dmsas.com/project/donald-w-reynolds-discovery-childrens-museum/)
describes brickwork, cast stone and the glass above the entrance. The
[roof model](../src/discoveryroof.blood) uses 24,795 returns within the
footprint from the [Clark County 3DEP survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json).
The main roof is about 19 m above local grade. The courtyard side drops
to about 17 m. Raised equipment and the central feature reach about
22–23 m. Taller returns along the shared wall belong to the theater
side of the model. Colors, windows, short sidewalk connections and exact
door positions are estimates.

Footprint 182464620, adjacent garage 182464624, sidewalk 1410327587
and Promenade Place ways 1426509227 and 1426509228 come from the
[December 26, 2026 Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The museum uses the existing registration check for Symphony
Park. No new data files or downloads are needed.

The raised building covers all 623 original museum pixels. It hides
82 pixels of Boman Pavilion and 56 of Reynolds Hall behind the roof.
The three garages retain all 7,623 original occluding pixels. The same
depth test applies to the school coach and pedestrians. As elsewhere,
a finished ASCII cell can span more than one surface.

Watch the [last pair pause beside the school coach](MOMENTS.md#discovery) on the simulated January 5, 2027 return.

## Verification and next steps

Run `blood test --release --guard -k Discovery` for six checks and
`blood test --release --guard -k Symphony` for the adjoining venues.
The dates, visit lengths, ticket lookup, shuttle connections and curb
transfers are tested independently. A separate calendar calculation
gave 78,406 parties in the first model year and 78,420 in the second.
The class model sent one coach on 84 and 88 school days respectively.

The Apple silicon release passed 903 tests with two Linux-only skips.
The portable run passed 871 tests, both 56-frame sequences and all four
reference hashes. All 474 activity redraws matched, including 98 held
frames and 49 release blends. Of the previous 39 captures at `a2671f4`,
only the five Symphony Park views changed. The five new crops matched
independent captures through the normal window renderer.

Across 18 dates and times, every difference from the previous release
stayed inside this block. All 1,536 ordinary frames across 24 cameras
and 1,008 frames during accelerated time and release matched forced
redraws and passed the ASCII check. A separate 10 ms route check found
663 distinct visible samples, with no overlap against unrelated buildings.
The two exposures each rejected a one-bit change to the registration area.

Seven batches of 450 calls on a shared Apple silicon Mac measured median
times of 37 microseconds with the museum closed, 43 during a school visit
and 47 during the matinee handoff. These figures include all Symphony
Park buildings and visitors. A school visit with a local ASCII pass took
118 microseconds. Other districts and presentation are excluded.

Look for updated Monday openings and a published group arrival plan.
A confirmed coach bay and pickup procedure would improve the curb
positions. Revisit the demand scale after the next annual report.

## Cross-platform replay

The isolated museum build passed 933 tests on macOS, 928 on Linux ARM64 and 898 in the portable renderer. With the theater, stadium, aircraft and camera work together at `dd4a17d`, both native hosts agreed on all 68 activity scenes. These included five local museum views, 708 full redraws, 140 held frames and 70 blends back to live time. A headless Sway session also passed input and restart checks.
