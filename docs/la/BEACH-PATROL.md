# Two beach patrols

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784404461300,-19564835,-10188692,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-lifeguard-pickup.webp"><img src="../gallery/la-lifeguard-pickup.gif" alt="Red lifeguard pickup braking on dry sand beside Tower 41"></picture></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784402056800,-21938126,-6610694,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-venice-atv.webp"><img src="../gallery/la-venice-atv.gif" alt="An ATV crossing the sand at Thornton Avenue in Venice"></picture></a>

[Follow a lifeguard pickup braking behind Tower 41](https://xberenguer.github.io/mini-world-blood/la/#view=1784404463000,-19564835,-10188692,32000).
Let the clock run for four seconds. The red Tacoma stops, holds for
34 seconds and then pulls away. The tires leave two shallow impressions
on the dry side of the [Playa del Rey visitors](BEACH-VISITORS.md).
A [larger Tundra passes the other way](https://xberenguer.github.io/mini-world-blood/la/#view=1784402330000,-19564835,-10188692,32000).

At Venice, compare the [open quad with its seated rider](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21938126,-6610694,32000)
and the [roofed side-by-side](https://xberenguer.github.io/mini-world-blood/la/#view=1784407970000,-21938126,-6610694,32000).
All four links use July 18, 2026. These are simulated passes. Strong wind
or rain in a weather replay can suppress them.

## Who drives what?

* The [County rescue vehicle agreement, section 4.1.7](https://file.lacounty.gov/SDSInter/bos/supdocs/193619.pdf#page=13)
  lists bed equipment for 51 Tacomas and 15 Tundras, plus warning and
  lighting packages. A [County motion](https://file.lacounty.gov/SDSInter/bos/supdocs/667d8a5c-f287-4869-81a3-a304ce383f90.pdf)
  describes the red pickups. The [Fire Department](https://fire.lacounty.gov/lacofd-lifeguards-recognized-for-summer-service/)
  describes year-round service and high summer demand.
* [LAPD Pacific Division](https://www.lapdonline.org/newsroom/lapds-pacific-division-unveilsnew-beach-patrol-vehicles-nr19143dm/)
  reported that the Venice Beach Task Force took delivery of four Honda
  Foreman ATVs and one Honda Pioneer UTV on May 23, 2019. The
  [Foreman racks](https://powersports.honda.com/-/media/products/family/fourtrax-foreman-4x4/brochures/2021/2021-fourtrax-foreman-brochure.pdf)
  and [Pioneer 700 dimensions](https://cdn.powersports.honda.com/documentum/MWOM/ml.remawmom.2019_31hl3650_pioneer_700.pdf#page=237)
  guide the silhouettes. Vehicle years, trim, paint details and crew
  are illustrative.

Counts guide relative frequency within each service. No shift rosters,
live locations or incident reports are used. The same fleet represents
the simulation period, including dates outside the equipment agreements.
The emergency bars stay off. The rear lamps respond to deceleration.

## How the routes were checked

The [OpenStreetMap survey](https://www.openstreetmap.org/copyright)
at 2026-12-30 02:14:05 UTC covers the two strips in way
[14412358](https://www.openstreetmap.org/way/14412358) and relation
[6114948](https://www.openstreetmap.org/relation/6114948).
[County tower points](https://public.gis.lacounty.gov/public/rest/services/LACounty_Dynamic/LMS_Data_Public/MapServer/140)
are dated markers. Seasonal towers can move. The
[USGS B23 lidar survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
includes December 4–8, 2023 passes over both sites. Coordinates below
are in metres from the LA origin, UTM zone 11N. Heights use NAVD88.

| Dry corridor | Ground returns | Ground elevation | Simulated sweep |
| --- | ---: | ---: | --- |
| Dockweiler North | 12,621 | 3.15–4.31 m | 239–461 m south in the Ballona frame |
| Venice | 85,746 | 3.75–4.65 m | 155 m either side of the local origin |

At Dockweiler the checked strip spans 235–465 m along the coast and
46–50 m inland from the local 1.5 m contour. The centre follows that
contour at 48 m with a 0.28 m variation. Visitors arrive from 43.5 m
and the tower and ramp lie seaward of the route.

At Venice use (−21965, −6600), alongshore axis (0.564642, −0.825336)
and inland normal (0.825336, 0.564642). The checked strip spans ±160 m
alongshore and 5–24 m inland. The slight bend stays over 20 m from
the County's Thornton Avenue marker and clear of the outfall seen in
[USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/)
tile `m_3311805_nw_11_060_20240506` from May 6, 2024.
Neither route is a traced vehicle log. Each pass fades at the surveyed
ends. There is no inferred connection through unsurveyed sand.

## Timing and cost

The model allows one pass in a 12-minute slot at Playa and a 14-minute
slot at Venice. The local date, season and weekend affect which slots
are occupied. Dated full beach closures, daylight and weather apply.
A missing pass says nothing about actual safety coverage. Alongshore
cruise is 2.35–3.18 m/s, with five seconds to brake and accelerate on
passes that stop. The [County Beaches and Harbors guidance, section 3.1.10](https://beaches.lacounty.gov/wp-content/uploads/2016/10/SCHC_Mar2009_sm.pdf#page=190)
provides a 10 mph reference for typical sand travel. Each agency's
operating limits may differ.

On December 30, 2026 UTC, guard tests covered all four silhouettes,
clearance every half metre, braking, closures, wind, depth, printable
output and reverse seeks. At each site a native Mac comparison against
the parent scene used 32× and 2.6× by day, dusk and night. At 32× the
whole-frame mean luma changed by −0.223 at Playa and −0.061 at Venice.
Playa's red pickup raised the share of high-chroma pixels by 0.040
percentage points. Dusk luma changed by at most 0.012. All four night
comparisons were pixel-identical. Six pan and zoom reversals matched
on the return path. The isolated patrol call averaged 40 and 27 µs
respectively over 240 moving daylight samples at 32× and under 7 µs
at 2.6×. These timings exclude final conversion and presentation.

Use the same prepared public LA survey with the native viewer.

```sh
blood test --release --guard -k "LA Beach"
./projector --la-view 1784404463000 -19564835 -10188692 32000
./projector --la-view 1784402059000 -21938126 -6610694 32000
```

A useful next check would compare changing tower footprints across
survey seasons before extending either path past its measured ends.
