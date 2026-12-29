# Eight fountains and a citywide evening

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1790394000000,-302000,242000,2350"><img src="../gallery/la-ferraro.webp" alt="A civic evening at the lighted Ferraro water court" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

At 8:40 PM Pacific on Friday, September 25, 2026, follow the lights from the John Ferraro Building across [Jerry Moss Plaza](MUSICCENTER.md) and [Grand Park](GRANDPARK.md) to the crown of City Hall. Compare the next evening, then move in on the water and revisit it after midnight. The final two views show the different summer and winter shadows at 1 PM.

```sh
./projector --la-view 1790394000000 -302000 242000 2350
./projector --la-view 1790480400000 -302000 242000 2350
./projector --la-view 1790394000000 -653000 424000 7000
./projector --la-view 1790412600000 -606000 484000 5000
./projector --la-view 1781640000000 -606000 484000 5000
./projector --la-view 1797454800000 -606000 484000 5000
```

The overview camera is `(-302, 242, 2.35)` and the pool camera is `(-606, 484, 5)`. The first two values are metres east and north of City Hall. Commands use UTC milliseconds, millimetres and zoom in thousandths.

## The date and the colors

The [city’s September announcement](https://civilandhumanrights.lacity.gov/press-releases/la-civil-rights-department-celebrates-5th-anniversary-award-winning-la-all-hate-5) named City Hall and the Ferraro fountains among thirteen landmarks for the fifth anniversary of LA For All. These two landmarks share the [local clock](../../src/laferraro.blood). The simulation interprets [dusk through late evening](https://dtlaweekly.com/city-hall-lights-up-once-again-for-annual-la-for-all-celebration/) as sunset until 11 PM with 75-second fades. This sequence plays on September 25, 2026 only.

The [city's earlier photo record](https://civilandhumanrights.lacity.gov/sites/g/files/wph2271/files/2023-04/CCR%20Overview%20April%202023.pdf#page=12) suggests a warm top and bands of other colors below. Exact assignments for the 2026 lights are estimates. The [crown illumination](../../src/laferrarocivic.blood) follows the front edges of the four upper terraces in the public LAB1 grid, group 3163. The [utility’s December 2026 report](https://www.ladwp.com/sites/default/files/2026-12/573150_LADWP_Long%20term%20utility%20report%2026_v11_DIGITAL.pdf#page=52) shows blue-lit jets and their reflections.

## Reading the water court

A [2015 utility release](https://ladwpnews.com/ladwps-john-ferraro-building-marks-50-year-anniversary-with-distinctive-leed-certification/) gives six fountains. The [city’s historic survey](https://planning.lacity.gov/odocument/6d913985-0adf-412d-8dc0-7570c39a3c52/MunicipalWaterandPower_1902-1980.pdf#page=57), [landscape record](https://www.tclf.org/landscapes/los-angeles-department-water-and-power) and [original building pamphlet](https://waterandpower.org/5%20Historic%20Photos%205/The_Water_and_Power_Building_Pamphlet.pdf#page=5) all describe eight. [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) returns on November 22 and December 4, 2023 UTC locate two rows of four around a 122.6 m water level. The tower hides the middle pair of the far row.

The [court](../../src/laferraropool.blood) follows the [pool](https://www.openstreetmap.org/way/173101329) and the [Hope Street bridge](https://www.openstreetmap.org/way/958969534) in the December 29, 2026 UTC extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Smoke-colored glass sits between ledges spaced about 3.96 m apart in the survey. A [double-height parapet and central helipad](https://docs.lms.lacity.gov/OnlineDocs/2012/12-1306_RPT_CHC_08-13-12.pdf#page=12) give the roof its outline. The scene retains the surveyed exterior during the [renovation procurement](https://cityclerk.lacity.org/onlinedocs/2026/26-0868_misc_3_6-11-26.pdf#page=1).

The utility describes the [pool’s cooling function](https://ladwpnews.com/ladwp-headquarters-building-wins-sustainability-award/). The simulation raises the [jets](../../src/laferrarojet.blood) with greater direct sunlight. Their height, cadence, reflection, window groups and normal 7 AM to 10 PM operating window are modeled. No live pump status or reliable outage calendar was available.

Run `blood test --release --guard -k "LA Ferraro"` for [registration, timing, shadows, depth, pans and replay](../../src/laferrarotests.blood). The public grids passed 675 ASCII draws across 225 views and times. All 165,751 affected City Hall wall samples matched the existing projection mask. The evening overview changed 1,595 ASCII cells at 2.35×. Continue south toward [Walt Disney Concert Hall](CONCERTHALL.md).
