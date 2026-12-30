# Synthetic households for Las Vegas trips

| [Morning arrival](https://xberenguer.github.io/mini-world-blood/#view=1798478419558,0,0) | [The same car leaves](https://xberenguer.github.io/mini-world-blood/#view=1798487249067,0,0) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798478419558,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/stall-in.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/stall-in.gif?v=vegas1" alt="A simulated visitor turns into the parking row below the Sphere." width="332"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798487249067,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/stall-out.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/stall-out.gif?v=vegas1" alt="Later that morning the same car reverses into the aisle." width="332"></picture></a> |

[The roster](../src/households.blood) and [trip planner](../src/householdtrips.blood) use shared Blood code. A lookup needs an index and no files, clock, network connection or saved history. The Sphere parking and plaza simulation uses the roster for a sample of returning local visitors. It keeps the existing number of cars and walkers.

## Start with a household

`household(index)` accepts zero-based indices from 0 through 134,152,191. Increasing the sample size or changing the date leaves earlier homes, people and vehicles unchanged. One full county cohort is 893,378 households. Larger synthetic samples repeat the aggregate mix with new identities.

* `h.id` identifies the household and `h.home` identifies its home. `household_site(h,count)` selects a zero-based anchor from a fixed list of buildings or neighborhoods. Pass the number of anchors, independent of the number of households. Multiple homes can share an anchor.
* `household_person(h,slot)` and `household_car(h,slot)` take zero-based slots below `h.members` or `h.cars`. `household_owner(id)` resolves a household, home, person or vehicle ID. Invalid IDs and missing slots return zero or an empty household. An unavailable site returns −1.
* `household_can_drive(h,slot)` is true for the first `h.drivers` members. The rest are dependents who can accompany a lead member. This models a need for an escort. It makes no claims about licenses or actual ages.

The household ID is 1,048,576 + 16 × index. The offsets are 1–7 for people, 8–11 for cars and 12 for the home. The allocation shuffles each group of 113 indices and distributes the results around the county totals with a coprime stride. It needs constant work and storage per lookup.

## Plan once and query in either direction

This example uses two adults in a one-car household. The first trip crosses midnight and the repeated Pacific hour on November 1, 2026. The second traveler needs another way to get there.

```blood
let h=household(1)
let plan=household_plan(h)
let request=HouseholdRequest{member:0,place:5,leave:1793513700000,arrive:1793516700000,
    exit:1793521800000,back:1793525400000}
let first=household_book(mut plan,request)
request.member=1
let second=household_book(mut plan,request)
let trips=[first,second]
assert first.car==household_car(h,0) && second.mode==.CarBusy
assert household_car_home(h,trips,0,request.back)
assert !household_car_home(h,trips,0,request.exit)
```

Supply absolute milliseconds in departure order, with a stable input order for ties. Keep requests together across midnight. Rebuild from a point where everyone is home if the itinerary changes. For playback, reuse the accepted intervals and query any instant without mutating the plan. The caller assigns `place` and supplies travel and stay durations.

| Result | Effect |
| --- | --- |
| `.Drive` | Reserves the lead's usual car or the next available slot through the return leg. The vehicle ID is `trip.car`. |
| `.Other` | The caller requested travel by other means with `drive:false`. |
| `.NoCar`, `.CarBusy` | Travel proceeds by other means. The household has no car or all slots are already in use. The caller chooses the alternative. |
| `.NeedsEscort`, `.Busy` | Rejects an unaccompanied dependent or a party containing someone already away. |
| `.Invalid`, `.OutOfOrder` | Rejects an invalid member, companion mask, interval or departure order. |

`companions` is a bit mask of additional members. For example, 12 includes slots 2 and 3. All members of an accepted party are away from `leave` up to but excluding `back`. A car can leave again at the exact return instant. `household_phase(trip,now)` reports `.Home`, `.Outbound`, `.AtDestination` or `.Returning`. Use `household_accepted(trip)` to distinguish rejections. `household_at(h,trips,now)` gives bit masks of the people and cars at home. It scans only the supplied intervals, so keep the list local to the household.

## County estimates and modeling choices

The four-slot sample remains the input to local bookings. Use the
[vehicle register](VEHICLES.md) to include the additional fifth and sixth
slots, and to distinguish household access from commercial assignments.


The [2025 ACS one-year summary files](https://www.census.gov/programs-surveys/acs/data/summary-file.2025.html) contain a row for [Clark County, Nevada](https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/documentation/Geos20251YR.txt) with `GEO_ID` equal to `0500000US32003`. The following are estimates from [B08201](https://api.census.gov/data/2025/acs/acs1/groups/B08201.html), columns E008–E012, E014–E018, E020–E024 and E026–E030 in the [data file](https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/data/1YRData/acsdt1y2025-b08201.dat). Availability can include vehicles the household uses without owning. The simulation uses the point estimates, without drawing from their margins of error.

| Members | No vehicle | One | Two | Three | Four or more |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 39,510 | 175,694 | 31,427 | 5,925 | 1,806 |
| 2 | 15,884 | 99,158 | 151,998 | 27,935 | 7,458 |
| 3 | 6,833 | 28,783 | 57,935 | 30,331 | 8,544 |
| 4 or more | 6,998 | 29,584 | 72,907 | 52,615 | 42,053 |
| All | 69,225 | 333,219 | 314,267 | 116,806 | 59,861 |

[B11016](https://api.census.gov/data/2025/acs/acs1/groups/B11016.html) divides the last row into 105,836 households of four, 57,491 of five, 23,188 of six and 17,642 of seven or more. Allocation across the vehicle classes within this row is simulated. Capping those open categories at seven people and four cars gives 2,229,927 synthetic people for the county cohort.

[B11005](https://api.census.gov/data/2025/acs/acs1/groups/B11005.html) estimates 253,100 households with someone under 18. [B09001](https://api.census.gov/data/2025/acs/acs1/groups/B09001.html) estimates 506,814 people under 18 in households, out of [2,389,299 people in households](https://api.census.gov/data/2025/acs/acs1/groups/B09019.html). Applying that share to the capped roster gives 473,008 dependents.

The allocation by size is an assumption. For each size, weight its household count by the number of slots after the first adult, up to four. Normalize the weights to 253,100 and round each count. In those homes, assign one dependent and model the remaining slots after the first adult and dependent with a binomial distribution. The probability 0.4799703 preserves the overall dependent share. The code stores rounded cumulative counts for each size. It never associates a real person with a vehicle, address or journey.

## Checks and cost

Run `blood test --release --guard -k Household` for [the tests](../src/householdtests.blood). They count every county cell, exercise lookup boundaries, overlapping parties, scarce cars, the repeated Pacific hour and reverse playback, and check 4,608 mixed requests for conflicts.

The table gives median elapsed milliseconds for single-process native arm64 macOS Blood 0.0.22 release queries at low priority. Each column used one warmup and seven timed runs with stable output checksums. Each row counts households, so the million-household run represents 2,496,044 people.

| Households | Generate roster | Look up owner, site and first car | Generate, book and query |
| ---: | ---: | ---: | ---: |
| 10,000 | 0.27 | 0.51 | 0.86 |
| 100,000 | 6.53 | 7.31 | 10.78 |
| 1,000,000 | 61.35 | 77.69 | 102.52 |

The first pass visits consecutive indices. The second resolves the first person of each household in a permutation with stride 7,919, then selects one of 135 anchors and checks the first vehicle slot. The last pass plans overlapping requests for up to two eligible members per home and queries occupancy during the visit. At one million households it handles 1,596,721 requests. These measurements exclude city rendering, route planning, browser overhead and disk I/O.

The next integration step is to select relevant households at event scheduling time and reuse their plans. Rebuilding the full population on every frame would exceed a 60 Hz frame budget on the measured machine.

## Household visits at Sphere

The first [venue connection](../src/spherefamily.blood) nominates one space on each of the two existing illustrated parking approaches for a recurring local household. Empty spaces stay empty and all other parties keep their ordinary visitor IDs. This is a small simulation sample. It has no bearing on the percentage of Sphere visitors who live in Las Vegas.

* An existing visit determines the party size, parking times and walking slot. Search at most 32 synthetic homes in the assigned group for a vehicle and enough members. A driver takes the first car and escorts the other members. The rest of the household stays home.
* Different approaches and different start hours have separate groups. The same home can return to another show and park in a different space. Its car color and the walkers’ IDs follow the vehicle and people. A 12–30 minute drive each way is an estimate tied to that home. The home drive is timed off screen. The parking and plaza portions are drawn.
* For a booked show, query `sphere_bay(show, index).family` using the original start time. Its absolute intervals survive midnight and clock changes. No file or personal data is needed. An empty trip leaves the usual visitor behavior in place.

Across the 37 calendar days beginning December 26, 2026, the test replay covered 99 scheduled starts. Of 1,317 occupied sample spaces, 157 carried a household booking and 294 people walked both ways. Nineteen bookings reused a household, and three trips returned home after midnight. These are simulation counts. The 380-day regression checks repeated vehicle colors, non-overlapping reservations, out-of-order queries and both clock changes. On unlisted dates it first confirms that the live lookup is empty, then uses test-only appointments. Only dated starts create venue visits.

### South lot

Of those 157 household bookings, 74 use the [south aisle](../src/sphereaisle.blood). The same car stops, signals toward its assigned space, pulls in, switches off, then backs out with reversing lights, pauses to change gear and leaves. Its moving and parked drawings are mutually exclusive. The longest entry takes 27.9 seconds and the longest departure takes 29.49 seconds. The walks leave at least 29 seconds at entry and 31 seconds at exit.

[Westchester Drive](https://www.openstreetmap.org/way/14323635) connects to [the service road](https://www.openstreetmap.org/way/1349988689) and [the spur](https://www.openstreetmap.org/way/573713748) near [the lot junction](https://www.openstreetmap.org/way/573713749). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). A building hides most of this approach. The car emerges on the visible part of the spur. The final turn, aisle, stalls, speeds and stop are simulated to fit the two illustrated rows.

Run `blood test --release --guard -k Sphere` for calendar, parking, plaza and household checks. [The south lot tests](../src/sphereaisletests.blood) sample all eight maneuvers every 25 ms, check clearance and a 5.5 m/s speed limit, exercise daylight and night lamps, and replay the New Year departure after midnight.

## January 2027 parking access

For eight 8:30 PM concerts, the illustrated pass holders can enter the lot at 7:30 PM, Las Vegas time. Doors and parking have different opening times. The same simulated groups and cars arrive over the available window. The individual arrival and return times are estimates.

- Eagles parking passes cover [January 8](https://www.ticketmaster.com/sphere-parking-eagles-las-vegas-nevada-01-08-2027/event/1700655BF315244E), [January 9](https://www.ticketmaster.com/sphere-parking-eagles-las-vegas-nevada-01-09-2027/event/1700655BF353248A), [January 15](https://www.ticketmaster.com/sphere-parking-eagles-las-vegas-nevada-01-15-2027/event/17006481D712F2A6), [January 16](https://www.ticketmaster.com/sphere-parking-eagles-las-vegas-nevada-01-16-2027/event/17006481D717F2B2), [January 22](https://www.ticketmaster.com/sphere-parking-eagles-las-vegas-nevada-01-22-2027/event/17006481D71CF2C7) and [January 23](https://www.ticketmaster.com/sphere-parking-eagles-las-vegas-nevada-01-23-2027/event/17006481D721F2D2).
- Metallica parking passes cover [January 28](https://www.ticketmaster.com/sphere-parking-metallica-las-vegas-nevada-01-28-2027/event/17006461BFB0430C) and [January 30](https://www.ticketmaster.com/sphere-parking-metallica-las-vegas-nevada-01-30-2027/event/17006461BFB54330).
