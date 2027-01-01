# Exposed resort parking in Las Vegas

<a href="gallery/life-strip-lots.webp"><img src="gallery/life-strip-lots.webp" alt="Outdoor parking rows at Excalibur during a simulated night shift"></a>

These Excalibur rows show one moment of modeled use. The counts below describe available spaces.

The [Strip survey](../src/resortrows.blood) covers **1,748 possible positions** in 23 groups and 103 runs. Of these, 1,426 are on the ground and 322 on exposed decks. Numbers count places the simulation can use. Several cars can share one 5 × 7 ASCII cell at normal zoom. Actual occupancy, individual markings and current access remain unknown.

## Where to look

Each link opens the mapped feature. Counts follow link order. The two Rio surface groups share a lot and the two roof groups share a deck.

| Area | Surface positions | Exposed roof positions |
| --- | --- | --- |
| [Gold Coast](https://www.openstreetmap.org/way/27523549) | [North](https://www.openstreetmap.org/way/573747534) 82, south 36 | [East garage](https://www.openstreetmap.org/way/27523550) 191 |
| Rio | [Pavilion](https://www.openstreetmap.org/way/156624466) 90 and 170 | [Masquerade](https://www.openstreetmap.org/way/111394031) 9 and 44 |
| Palms vicinity | [West](https://www.openstreetmap.org/way/135297028) 23, [east](https://www.openstreetmap.org/way/532688525) 70 | None |
| Orleans | [South](https://www.openstreetmap.org/way/27504111) 129, [arena](https://www.openstreetmap.org/way/27504105) 344 | None |
| Excalibur | [Center](https://www.openstreetmap.org/way/115647490) 28, [east](https://www.openstreetmap.org/way/114977818) 34, [front](https://www.openstreetmap.org/way/114977809) 35, [north](https://www.openstreetmap.org/way/114977804) 18, [west](https://www.openstreetmap.org/way/29709995) 80 | None |
| Horseshoe | [East, mapped as Bally’s](https://www.openstreetmap.org/way/285167593) 138 | None |
| Luxor | [East](https://www.openstreetmap.org/way/29710034) 55, [front](https://www.openstreetmap.org/way/399368716) 9 | [West garage](https://www.openstreetmap.org/way/29710490) 46 |
| Mandalay Bay | [East](https://www.openstreetmap.org/way/399554408) 41 | [West main garage](https://www.openstreetmap.org/way/111394032) 32 |
| MGM Grand | [East](https://www.openstreetmap.org/way/435339577) 44 | None |

## Survey limits

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, [Geofabrik Nevada](https://download.geofabrik.de/north-america/us/nevada.html) extract dated 26 December 2026. The survey checked aisle directions against [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) visible and near-infrared imagery from 16 May 2024. Most runs assume 3.15 m spacing and 6.35 m from the aisle center. The [renderer](../src/resortparking.blood) checks a local 4 × 4 patch before drawing a group. [Tests](../src/resortparkingtests.blood) check distinct center dots and camera bounds.

Gold Coast follows bands visible in the imagery. [USGS Clark County lidar](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) from July 2022 puts the east deck about 6.6 m above local grade. The [west garage](https://www.openstreetmap.org/way/27523551) lies near a map join and stays out. Roof positions use the projected deck height in the game.

At Rio the additional 170 positions clear the existing driving and walking paths. [Rio](https://www.riolasvegas.com/frequently-asked-questions) also uses a lot for outdoor events. [Masquerade](https://www.openstreetmap.org/way/788693715) and Mandalay Bay have plausible rooftop rows but unverified internal routes. The [Luxor map](https://static.mgmresorts.com/content/dam/MGM/luxor/entertainment/venues/bodies-showroom/luxor-map-bodies-from-parking-garage.pdf#page=1) identifies the west garage. Its mapped ramp stays clear.

## Capacity and South Point

The [2018 Orleans Arena guide, page 13](https://venuecoalition.com/wp-content/uploads/2018/01/Orleans-Arena-Production-Guide-Jan2018-1.pdf#page=13) reports over 5,500 public spaces including 2,500 covered. [McCarthy](https://www.mccarthy.com/projects/palms-casino-resort) added 568 spaces to the Palms west garage. Ownership of the two nearby surface lots remains unconfirmed.

[South Point](SOUTHPOINT.md#getting-to-the-doors) has a [separate layout](../src/pointlots.blood) with 946 surface positions and 447 on the [exposed deck](https://www.openstreetmap.org/way/747285323) after ramp and turning exclusions. These fall outside the Strip total. [J.A. Tiberti](https://jatiberticonstruction.com/viewprojects.php?name=southpoint) reports 2,856 stalls in the seven-story garage. [Owner Michael Gaughan described about 5,000 spaces in 2011](https://www.casinocitytimes.com/howard-stutz/article/experts-weigh-in-on-nevada-gaming-market-recovery-59716) across the property. The [resort](https://southpointcasino.com/hotel/casino-parking) lists outdoor parking, the garage and valet. The historical totals overlap and should never be added.

## Who is on shift

The [December 2025 South Point interview](https://www.reviewjournal.com/business/casinos-gaming/south-point-casino-stands-apart-by-embracing-classic-las-vegas-hospitality-3590054/) describes 3,160 employees. The [Rio establishment summary](https://palanor.com/private-companies/rio-las-vegas-hotel-and-casino-las-vegas) transcribes 1,451. These are different measures at different dates. They set the size of two fictional populations. They do not identify any person, today's headcount or actual staffing by shift.

[Clark County ACS 2025 B08126](https://api.census.gov/data/2025/acs/acs1/groups/B08126.html) covers arts, entertainment, recreation, accommodation and food services. In the [one-year table](https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/data/1YRData/acsdt1y2025-b08126.dat), subtracting 11,408 work-at-home responses from 274,700 gives 263,292 commuters. The estimates are 198,332 driving alone, 39,797 carpool occupants, 9,946 using transit, 5,347 walking and 9,870 using other transport. The model assigns roughly half the last group to hired rides and occasionally substitutes a hired ride on a workday. Those choices and the three staggered shifts are inferred. A carpool passenger or hired ride does not occupy a private stall. Matching a passenger to a specific driver is pending.

Run `./city --life-day 1798894560187` for a Saturday. Every employee has a stable household and worksite, two regular days off and occasional absences. The roster counts visits on their start date. Current activity includes overnight shifts. The renderer queries nearby pairs of spaces for 540 workers at South Point and 108 at Rio. It never scans all 4,611 people per frame. The rest of the roster is scheduled only. Several schedules share a pair over the day. A worker sometimes parks one space over. Paint follows the vehicle through the shared road palette, with separate nighttime illumination. Previously painted map cars remain part of their source layer.

The South Point early shift is a separate visible example. A simulated employee drives from a curb by [Antimony Avenue](https://www.openstreetmap.org/way/1083812171) to [aisle 775419073](https://www.openstreetmap.org/way/775419073) and back. On January 2, 2027 the departure is 04:48:26 Pacific, parking at 04:52:33, reversing at 12:51:50 and arriving home at 12:55:52. Use camera `6900 4400` at home and `6428 4736` at the hotel. The home curb is a public road sample. The static lot count excludes this separate moving actor. Optional replacement streets can suppress this route.

[Coronado Café](https://southpointcasino.com/dining/coronado-cafe/) lists overnight specials daily. Its [historical menu](https://southpointcasino.com/wp-content/uploads/sites/1/2015/01/CoronadoCafeMenu4.18.pdf#page=10) gives a midnight to 06:00 window. Replaying `1799317310000` near the east apron shows one estimated overnight visit. The schedule covers the approach, parking and departure on the property. No transaction or order is known.

[Watch the earlier parking and daily routine captures](DAYLIFE.md). The later employee and overnight appointments have separate replay times above.
