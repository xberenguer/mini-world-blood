# Al Larson Boat Shop

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1701806415000,-2788000,-35443000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-larson-wash.webp"><img src="../gallery/la-larson-wash.gif" alt="Service activity at the Al Larson yard in Fish Harbor."></picture></a>

[Fish Harbor](https://xberenguer.github.io/mini-world-blood/la/#view=1701806400000,-2773000,-35455000,9850) · [January shaft work](https://xberenguer.github.io/mini-world-blood/la/#view=1672862400000,-2788000,-35443000,32000) · [December hull wash](https://xberenguer.github.io/mini-world-blood/la/#view=1701806415000,-2788000,-35443000,32000) · [Floating drydock](https://xberenguer.github.io/mini-world-blood/la/#view=1790708778000,-2728000,-35521000,32000)

At the mouth of Fish Harbor, five timber piers flank four marine
railways. Look south for the floating drydock. The pale blocks down
its center support a hull when the dock rises. Turn back to December 5,
2023 at noon Pacific. A wash jet moves along the blue bow of *Searcher*
on a cradle near the workshops.

## Two visits

* [January 4, 2023](https://searchersportfishing.com/capt-mike-blog/dry-dock-2023-has-begun/)
  records the propellers off and shafts coming out. Look for a technician
  near the stern.
* [December 5, 2023](https://searchersportfishing.com/capt-mike-blog/searcher-enters-dry-dock/)
  records *Searcher* back at Al Larson for hull washing and painting.

Only those Pacific dates trigger the historical visits. The exact
railway, worker movements and 8 a.m. to 4 p.m. shift are modeled.
The third cradle fits the hull with at least 2.7 m to the nearest mapped
building. The public scene suppresses the reenactment when a live or
archived vessel feed covers the time. Ordinary days show the facilities
without asserting that a particular ship is there.

The [operator](https://searchersportfishing.com/about-the-boat/) and
[Fisherman's Landing](https://www.fishermanslanding.com/boats/searcher.php)
identify the 1970 San Diego sportfisher and agree on a 95 ft length.
They give beams of 25 and 24 ft respectively. Use the wider 7.62 m
for clearance. The [February 2022 San Diego Anglers cover](https://www.sandiegoanglers.com/wp-content/uploads/bsk-pdf-manager/2022/01/SDA-February-2022-Newsletter-Final.pdf#page=1)
shows the dark blue lower hull, white decks and tall mast. The
[operator's 2010 profile](https://www.bajawhale.com/wp-content/uploads/2010/09/fall-2010-newsletter.pdf#page=6)
and [deck guide](https://www.bajawhale.com/about-searcher-f-a-q/explore-the-boat/)
support the raised bridge, railings and observation decks. The Blood
model approximates hull sections, paint and fittings. No hull number,
identifying electronics or live track is needed.

## Survey and tide

[Al Larson Boat Shop](https://www.larsonboat.com/) and the
[California water board record](https://www.waterboards.ca.gov/rwqcb4/board_decisions/tentative_orders/individual/non-npdes/Larson_Boat_Yard/al_larson_boatyard_Application_Background_Information.pdf#page=10)
agree on four railways and one 200 by 44 ft drydock. Treat 44 ft as the
clear opening. The mapped outer envelope is about 61.44 by 20.51 m.

* Use the [harbor survey](../../tools/terrain/harbor.osmql) from December
  30, 2026 at 02:14:05 UTC. The [yard](https://www.openstreetmap.org/way/666210829),
  [dock](https://www.openstreetmap.org/way/690079092) and piers 572903068,
  572903063, 572903070, 572903072 and 572903071 are © OpenStreetMap
  contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).
  From (−2791.13, −35404.19) m in the LA grid, the pier axes run about
  29.75° north of east. The separate drydock runs at 37.49°.
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  image `m_3311822_ne_11_060_20240506` from May 6, 2024 shows the
  ramps, empty drydock and approach walk. Use local offsets (−2900, −35570)
  to (−2660, −35280) m from (385288, 3768814) in EPSG:32611.
* [USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  supplied 396,349 returns across 22 nodes on October 3, 2023 UTC.
  Transform offsets (−2890, −35560) to (−2675, −35295) m into EPSG:3857
  and take elevations −12 to 57 m. Median quay elevation was 3.00 m
  NAVD88. The five walkway decks were near 3.57, 3.56, 3.52, 2.88 and
  3.10 m. Inside the dock, 230 floor and 1,764 wall samples had medians
  of 2.34 and 8.21 m.
* [NOAA 9410660](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410660/datums.json?units=metric)
  puts mean water 0.799 m above NAVD88. The [verified 04:48 UTC level](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&application=MiniWorldBlood&begin_date=20231003%2004:36&end_date=20231003%2005:06&datum=NAVD&station=9410660&time_zone=gmt&units=metric&format=json)
  was 0.726 m near the median scan time. The depicted platform keeps
  1.614 m of modeled freeboard as the shared tide changes. Actual ballast
  and loading vary. Rail grades, block spacing and wear are estimates.

## Checks and next work

Run `blood test --release --guard -k 'LA Larson'` in the integrated tree.
Check both visit dates, nearby quiet dates, the moving nozzle, worker
visibility, berth clearance, depth and the two tide extremes. Recheck
the matching website and other platforms after deployment.

On December 30, 2026, 192 native frames with zooms, reversals and holds
passed the printable ASCII check. At 9.85×, changed pixels moved from
90/30 to 91/43 daylight brightness/contrast, against 102/44 nearby.
Their share with channel spread above 85 rose from zero to 0.24%. At
dusk mean brightness moved from 46 to 56, against 52 nearby. At night
it moved from 13 to 21, against 17 nearby. The empty steel platform is
brighter than water at 32×, averaging 23 against 12 at night with no
saturated lights. At 1× less than 0.1% of pixels changed.

On this Apple silicon run the 32× yard rebuild took about 1.4 ms and
the dated vessel and crew took 0.34 ms. Full camera redraws still took
tens of milliseconds. These are renderer timings. Check presentation
separately and add visitors only when a dated report identifies them.
