# Spring break at Rainbow Family Park

Look between the five baseball fields near 7151 W. Oakey Boulevard.
Just south of the swings a small round spot turns turquoise. Follow
one pair down from the benches and back along the western walkway.
Another pair approaches from the picnic tables to the south.

| March 12 · dry | March 16 · special opening |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1773352800000,-5498,1168,wx"><img src="gallery/weather-vegas-rainbow-closed.webp" alt="The dry pad between the Rainbow Family Park fields" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1773698400000,-5498,1168,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-rainbow.webp"><img src="gallery/weather-vegas-rainbow.gif" alt="Spray from the dolphin fixtures as a pair walks down from the benches" width="100%"></picture></a> |

## Three afternoons at the same spot

Use the public West survey at `(-5498, 1168)`. Each link starts at
3 PM Pacific in March 2026.

| Day | What to look for | North Las Vegas Airport at 2:53 PM |
| --- | --- | --- |
| [Thursday, March 12](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1773352800000,-5498,1168,wx) | Dry pad before the special opening | 81°F, clear |
| [Monday, March 16](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1773698400000,-5498,1168,wx) | Visitors meet at the spray | 79°F, clear |
| [Friday, March 20](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1774044000000,-5498,1168,wx) | The early opening continues | 94°F, clear |

The [airport reports](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=VGT&data=tmpf&data=skyc1&data=sknt&data=drct&data=p01i&year1=2026&month1=03&day1=12&hour1=21&minute1=45&year2=2026&month2=03&day2=20&hour2=22&minute2=01&tz=UTC&format=onlycomma&report_type=3&report_type=4)
are from VGT, roughly 8.4 km away. The cooler Monday is the interesting
comparison. The city had opened the pad for spring break in anticipation
of early heat. A threshold on the day's temperature would miss that.

## Dates and simulation

The [city bulletin](https://content.govdelivery.com/accounts/NVLASVEGAS/bulletins/40e024e)
names Rainbow Family Park among six parks. [FOX5](https://www.fox5vegas.com/2026/03/12/city-las-vegas-opens-splash-pads-offers-spring-break-camps-amid-warm-weather/)
reports the March 13–23 opening. The [Review-Journal](https://www.reviewjournal.com/?p=3726148)
documents use here on March 16. This exception applies only in 2026
and stays on the calendar with local observations disabled.

The [usual city season](https://www.lasvegasnevada.gov/News/Blog/Detail/splash-pads)
runs from May 1 through September 30, 10 AM to 8 PM. The illustration
uses those same hours within the temporary March dates, during daylight,
with a short fade at each end. The [90-second circuit](../src/rainbowpark.blood)
models attendance, travel, jet timing and quieter activity during high
wind or rain. No record of individual visitors or pump cycles is used.

## Registration

The [park profile](https://www.outandaboutlasvegas.com/post/rainbow-family-park)
describes four dolphin sprayers. The four points in [Las Vegas Water
Play](https://services1.arcgis.com/F1v0ufATbBQScMtY/arcgis/rest/services/Water_Play_Pts_View/FeatureServer/72)
are objects 25–28, centered near 36.14993968, −115.24802892.
The [concrete survey](https://services1.arcgis.com/F1v0ufATbBQScMtY/arcgis/rest/services/Park_Hardscape_poly/FeatureServer/25)
places a roughly 66 m² round inset in object 1702 and the connecting
path in 2348. [Park Features](https://services1.arcgis.com/F1v0ufATbBQScMtY/arcgis/rest/services/Park_Features_PRD/FeatureServer/4)
locates the controls, swings, benches and picnic tables. Credit goes to
the City of Las Vegas, Parks and Open Spaces and Department of
Information Technologies GIS.

The [USGS Clark County B22 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
and [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tile `m_3611555_sw_11_060_20240516` support nearby tree positions.
The [drawing](../src/rainbowground.blood) simplifies the pavement and
crowns. At the normal scale the pad spans about seven by five display
pixels. The color change carries the water cue. Individual sprayers are
too small to resolve as figures. Eight local patches of `west.bin` and
the matching solar mask protect the site against shifted or covered ground.
