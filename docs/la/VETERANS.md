# Sandbag pickup at Veterans Memorial Stadium

| Feb 4 · 4:25 p.m. | Feb 4 · 7:56 p.m. |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707092700000,9425000,-25150000,24000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-sandbags.webp"><img src="../gallery/weather-la-sandbags.gif" alt="A truck pulls forward for bags of sand in Long Beach" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707105390000,9425000,-25150000,24000,wx"><img src="../gallery/weather-la-sandbags-night.webp" alt="Work lights pick out the pickup point after sunset" width="100%"></a> |

[Still · Feb 4 · 4:25 p.m.](../gallery/weather-la-sandbags.webp) · [Still · Feb 4 · 7:56 p.m.](../gallery/weather-la-sandbags-night.webp)

[Watch the afternoon pickup](https://xberenguer.github.io/mini-world-blood/la/#view=1707092700000,9425000,-25150000,24000,wx)
or [return after dark](https://xberenguer.github.io/mini-world-blood/la/#view=1707105390000,9425000,-25150000,24000,wx).
Follow the bags into the truck bed. As the first truck pulls away, the
next driver waits behind the cones before advancing to the table.

## Sunday, February 4, 2024

The [Long Beach Post](https://lbpost.com/news/storm-prep-long-beach-when-second-continuous-rain/)
reported that the city activated Veterans Stadium to coordinate its storm
response. [CBS Los Angeles](https://www.cbsnews.com/losangeles/news/sandbags-available-around-long-beach-to-protect-properties-from-storm/)
and [City News Service](https://mynewsla.com/business/2024/02/04/sandbags-available-around-long-beach-to-protect-properties-from-storm-2/)
reported assisted sandbag filling at 5000 E. Lew Davis Street from 8 AM
to 9 PM, with a ten-bag limit for residents. The replay uses those hours
on that Sunday alone, in Pacific Standard Time.

The [college’s 2024 filing, page 2](https://ceqanet.lci.ca.gov/2024081424/Attachment/pw6aEH#page=2)
identifies Lot M west of Veterans Memorial Stadium. The [USGS B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
shows open pavement at UTM 11N (394713, 3743664) between two bright lines
about 15.4 m apart. This leaves the existing west stand and the through
road clear. The [scene](../../src/laveterans.blood) models an assisted
pickup here. The specific aisle, driving pattern, work lights, shelters,
people, four bags per truck and 90-second cycle are illustrative. The
reports give neither exact positions nor a vehicle count.

## Replay

With the [regional weather archive](WEATHERPLAYBACK.md), compare the
afternoon and evening from the same spot. The nearest [Long Beach Airport
reports](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LGB&data=wxcodes&data=sknt&data=drct&data=gust&data=vsby&year1=2024&month1=02&day1=04&hour1=16&minute1=00&year2=2024&month2=02&day2=05&hour2=05&minute2=00&tz=UTC&format=onlycomma&report_type=3&report_type=4)
recorded rain at 4:12 PM and rain with mist at 7:56 PM. The weather layer
controls reflections. The dated activity still runs with weather disabled.

```sh
./projector --la-weather 1707092700000 9425000 -25150000 7000
./projector --la-weather 1707092700000 9425000 -25150000 24000
./projector --la-weather 1707105390000 9425000 -25150000 24000
./projector --la-weather 1707109200000 9425000 -25150000 24000
```

The last view is exactly closing time. Run
`blood test --release --guard -k "LA Veterans"` for the [schedule, spacing,
depth, pan, rewind and ASCII checks](../../src/laveteranstests.blood).
