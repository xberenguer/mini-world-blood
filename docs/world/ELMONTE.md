# I-10 ExpressLanes over Rio Hondo

At 407.991 km on the Las Vegas drive, watch the two inside roads cross
[Rio Hondo](RIOHONDO.md) on one skewed deck. Westbound cars enter a
two-lane section at the east end. The eastbound managed roadway narrows
to one lane. A raised barrier separates the opposing streams.

| Local time, 1:56 p.m. PST | Follow the westbound car | Watch the crossing |
| --- | --- | --- |
| Monday, February 5, 2024 | [Drive](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707155352111,407991200,7000,wx) | [LA](https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,17858516,1758471,7000,wx) |
| Monday, February 12, 2024 | [Drive](https://xberenguer.github.io/mini-world-blood/drive/#drive=1707760152111,407991200,7000,wx) | [LA](https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,17858516,1758471,7000,wx) |

At these cameras the [weather replay](WEATHERARCHIVE.md) gives 1.8 mm/h
and full cloud cover on the 5th, then 0 mm/h and clear sky on the 12th.
Both dates use the same Monday traffic profile. No public measurement
located here establishes a closure or a speed change at those times.
The nearest listed I-10 [federal count site](https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/NTAD_Travel_Monitoring_Analysis_System_Stations/FeatureServer/0)
in the comparison, 077210, is 6.25 km west beyond several interchanges.

| February 5 · 1:56 p.m. | February 12 · 1:56 p.m. |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707155352111,407991200,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-rio.webp"><img src="../gallery/weather-drive-rio.gif" alt="The westbound car crossing Rio Hondo in rain on February 5" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707760152111,407991200,7000,wx"><img src="../gallery/weather-drive-rio-week.webp" alt="The same crossing from above a week later" width="100%"></a> |

The pictures follow the same route a week apart. The [river](RIOHONDO.md)
and weather change. Both use the regular Monday traffic estimate.

## Traffic and lane choices

The [Caltrans 2024 census](https://dot.ca.gov/programs/traffic-operations/census)
places postmile 28.18 between Temple City Boulevard/Baldwin Avenue
(27.963) and Santa Anita Avenue (28.673). Its reference section has
229,000 annual average daily vehicles and 13,900 in the peak hour across
both directions. The [2024 HOV report, page 30](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/hov/2024-ca-hov-facilities-degradation-report-v2-a11y.pdf#page=30)
includes this section in both managed directions.

For the added streams, the [regional model](../../tools/terrain/LA_REGIONAL_TRAFFIC.md)
splits demand evenly and uses a representative car for every eight
admissions. At 1 p.m. this gives 784 simulated crossings per direction
over the hour. This is a display density. The census gives no traffic
split by lane here. The model uses 25 m/s westbound and 24 m/s eastbound
with varied departure times. The 2024 District 7 ramp table has no count
for the Baldwin eastbound entrance, so the apron carries no added stream.

Both LA and Drive use the same westbound clock. In Drive the existing
[eastbound inside lane](OPPOSING.md) already occupies this space on the
combined Census road. Its cars follow the surveyed line without a second
set of vehicles or a clock change. The adjustment blends out over 194 m
at each end. The other added streams fade over 146 m before the limits of
the pavement survey. Weather affects surface color and spray independently.

## One deck

[FHWA and BTS bridge inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0)
structure 53 0657 records 13 lanes, a 143 m length, 55.8 m of roadway,
57.2 m deck width, 38 degrees of skew and flared sides. [Item 33, code 3](https://www.fhwa.dot.gov/BRIDGE/mtguide.pdf#page=29)
identifies a closed median with barriers. The busway has a separate
structure, 53 2637. The historical map counts four general lanes and
two managed lanes west, five general lanes and one managed lane east,
plus the entrance ramp. Lane stripes and transition lengths are illustrative.

Using the same 26 USGS 3DEP tiles as the channel, all 3,515 class-17
deck points within the local search box lie inside the flared outline.
A band of 103 unclassified returns suggests a barrier at a median offset
of −15.37 m along the bridge normal. Its median height above the estimated
road crown profile is 0.98 m. Rail widths, the exposed fascia, shadows
and shoulder colors are modeled. The water and its banks retain the
separate channel survey.

## Repeat the checks

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. Save this [Overpass](https://overpass-turbo.eu/) query's JSON
as `roads.json` outside the checkout. The check projects the 54 vertices
of the two managed roads to UTM 11N and compares the centimetre encoding.
It also checks the approach, deck and barrier using the existing
[Rio Hondo input directory](RIOHONDO.md#recheck).

```text
[out:json][timeout:20][date:"2024-02-05T21:56:00Z"];
way["highway"~"^motorway(_link)?$|^busway$"](34.0669,-118.0575,34.0750,-118.0435);
out geom;
```

```sh
python3 -B tools/terrain/check_elmonte.py "$cache" "$cache/roads.json"
blood test --engine native --release --guard -k 'El Monte'
./projector --drive-at 1707155352111 407991200 7000 --weather
./projector --la-weather 1707170160000 17858516 1758471 7000
./projector --drive-at 1707760152111 407991200 7000 --weather
./projector --la-weather 1707774960000 17858516 1758471 7000
```

Drive takes the departure clock and reaches the crossing 14,807,889 ms
later. LA takes the scene clock. The vehicle clocks and both views support
direct seeks. No extra runtime file is needed.
