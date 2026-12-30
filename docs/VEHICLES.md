# Vehicles in Clark County

[Household sample](HOUSEHOLDS.md) · [Road coverage](ROADCHECKS.md) · [I-15](I15FLOW.md)

Count one synthetic record for every registration in the chosen county
report. Keep it while the vehicle is parked. At any instant ask the
register for the holder, usual driver, category and strongest supported
activity. A calendar entry alone cannot put a car on a road.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/marquees-i15.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/marquees-i15.gif?v=vegas1" alt="I-15 traffic passes between the stadium sign and Mandalay Bay." width="285"></picture></a>

Follow the headlights on I-15 between Mandalay Bay and the stadium.
An outbound trip and the return can produce two counts on this road
while the car occupies one place in the county register.

## Inventory

The [Nevada DMV, August 2026](https://epubs.nsla.nv.gov/statepubs/epubs/524983-2026-08.pdf)
gives these controls for Clark County. Each row occupies a disjoint range
in the [register](../src/countyfleet.blood).

| Class | Registrations |
|---|---:|
| Cars and RVs | 1,307,826 |
| Trucks, vans and buses | 303,651 |
| Motorcycles | 37,773 |
| Mopeds | 6,826 |
| Trailers | 62,934 |
| Off-road | 14,021 |
| Travel trailers and fifth wheels | 15,310 |
| All seven classes | **1,748,341** |

The first two rows total 1,611,477. Including motorcycles and mopeds
gives 1,656,076 motor vehicles in the road categories. Towable stock
never drives itself. These totals include places outside the valley.
Visiting vehicles and residents away from the county change the number
present at any moment. A registration gives no location, occupancy or
observed journey. IDs are synthetic and stable within this edition.
They contain no license plates, names or individual travel histories.

## Avoiding duplicate owners

Use the [2025 Census ACS one-year tables](https://www.census.gov/programs-surveys/acs/data/summary-file.2025.html)
for county 32003. B08201 supplies 893,378 households. Counting four for
each household in its open top bin gives 1,551,615 vehicles. B25044 gives
19,377 households with five or more. Assign those fifth slots, then 6,308
sixth slots to meet the [B25046 estimate](https://data.census.gov/table/ACSDT1Y2025.B25046?g=050XX00US32003)
of 1,577,300 vehicles available to households (margin of error 21,474).
The split above five is a modeling choice. Extra keys never replace the
first four vehicles, a member or a home.

Availability and registration have different definitions and dates.
For a first scenario, treat household access as overlapping the first
two DMV categories. Allocate the remaining 34,177 records across taxis
and other fleets. Use the [HA 212 projections, page 13](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A28bee276-b1c5-4e14-9b6d-620528679e3c/original/as/attf-2017-and-2026-rop-emissions-inventory.pdf#page=13)
only to estimate the mix of buses, tractors, refuse and commercial
vehicles. A van used at home and at work keeps its key. Company,
gig platform, exact industry and address remain unknown.

* The [neighborhood route pack](../tools/neighborhood/README.md)
  retains its original bookings and 866,563 vehicle keys. Only count the
  local part of those trips as road movements. Keep the rest of a trip
  away until the return. [Additional home areas](../tools/neighborhood/COUNTY_HOME.md)
  give coarse placement only. Preserve unresolved records explicitly.
* I-15 draws from the same register. The [roster](../src/countyroads.blood)
  reserves disjoint IDs by body class, outside local, Meadows and Sphere
  claims. A driver can skip a day. A return uses the same vehicle. When
  only one leg of the middle stream is admitted, keep a bounded estimated
  time away without inserting an extra crossing.
* The [remaining household calendar](../src/countyday.blood) keeps
  reservations distinct from drawn routes. Treat school, work, shopping
  and outings as estimates. Cars without a trip remain in stock.
* The [taxi clock](../src/taxiclock.blood) uses 3,089 in-service cabs and
  4,651 active drivers from the [Q3 authority report](https://www.taxi.nv.gov/siteassets/taxi.nv.gov/content/09_2026-monthly-industry-stats.web.pdf#page=7).
  The 3,530 permits measure authorization. Count pickups against the
  [monthly reports](https://www.taxi.nv.gov/admin/statistics/2026-monthly-statistics/),
  including [958,186 in November](https://www.taxi.nv.gov/siteassets/taxi.nv.gov/content/11_2026-monthly-industry-stats.web.pdf#page=5).
  December uses 2025. The other months use 2026. Reuse these monthly
  budgets in other years. Shifts, waits, pickups, fares, drop-offs and
  empty moves are modeled. A scheduled fare has no implied road or stand.

Some other roads still use independent counts. A vehicle can pass several
stations. Never add all those crossings to the fleet. Extending the
register to a new road requires a continuous route, an unclaimed key or
an explicit handoff, and a check of its departures and returns.

## Work, errands and driving for hire

A booking belongs to the vehicle and its usual synthetic driver.
Neighborhood work uses the 2025 Clark solo-driver time bins. Within the
03:00 to 05:00 interval the [dawn clock](../src/homedawn.blood) uses
the 2024 ACS PUMS departure weights. The [spacing check](../src/homespacing.blood)
can delay a close departure by at most two seconds. Reserve the same
change on its return, preserve dwell time and hour, and skip the delay
if it would crowd the next booking. This covers releases on the same
route. Cars arriving along different streets still need junction checks.

A vehicle can serve different roles without creating a second record.
The offline [service check](../src/countyservice.blood) accepts explicit
synthetic ride-hail, household delivery or work-van duty windows after
the query times. It checks the assigned driver and every overlapping
commitment. Rejected windows invalidate the request. These scenarios
exercise the ledger. No local for-hire roster has been loaded and no
geographic pickup or company is inferred from a body style. Count cab
duty separately. Do not infer passenger occupancy from ordinary traffic.

The following example changes the activity of one synthetic vehicle
for two hours on Dec 29, 2026, with local seconds from midnight. Day
20816 counts calendar days from Jan 1, 1970 in Las Vegas. The first
shift ends just as the second begins. The vehicle is back home by the
fourth query. Removing the supplied offers must recover the ordinary day.

```sh
./projector --vehicle-at 9032744 1798559999999 1798560000000 1798563600000 1798567200000 \
  --service hail 9032744 9032737 20816 28800 3600 \
  --service delivery 9032744 9032737 20816 32400 3600
```

## Repeat the checks

Run from the prepared desktop data directory. Times are UTC milliseconds.
The full census runs on demand, outside the animation loop.

```sh
./projector --fleet-check 1798592400000 1798538400000 1798614000000
./projector --vehicle-at 1052616 1798592400000 1798593000000
./projector --i15-driver 131040 1798592748683 1798593500000 1798596348683 1798600000000
./projector --registration-at 1599409 1798592748683
./projector --i15-week 1797148800000
./projector --i15-flow 1798592400000 1798538400000
```

`--fleet-check` accounts for each registered key once. Check that an
absent or incompatible pack fails closed for the census and leaves the
base map usable. At each end of every I-15 traversal, `--i15-week`
looks up the driver independently. It tests overlap beyond both ends
of the 168-hour window. For Dec 13–19, 2026 Pacific, expect 655,693
scheduled passes from 68,031 of 73,200 recurring IDs. No ID passes more
than 14 times. Also replay from 1772956800000, 1793516400000 and
1798358400000 for the two clock changes and the holiday.

Separate these checks from an on-screen count. Only a final printable
frame can show whether a light survived cover, distance and ASCII
conversion. Parked in an unresolved location is a bookkeeping state.
It confers no parking space on the map.
