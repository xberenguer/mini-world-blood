# Follow a turn at Barcelona–El Prat

Look between the two parallel runways for Terminal 1's pale arched roof
and long central pier. Stand 256 faces that pier. Follow the yellow
engines of the same modeled Airbus from the inland runway to its stand
and out along the runway beside the sea.

## Replay

Use the [Barcelona regional map](BARCELONA-REGION.md) and Earth data.
Pass the four numbers in any row to `--earth-view`, in order. Each
frame uses UTC milliseconds, latitude and longitude in millionths of
a degree and altitude in metres. At 94 m the camera is about 32×.
The service clock uses Barcelona local time.

| What to watch on 31 December 2026 | UTC ms | Latitude | Longitude | Altitude |
|---|---:|---:|---:|---:|
| Both terminals and all three strips | 1798721300000 | 41296329 | 2082722 | 4774 |
| Over the 24R numbers | 1798716313440 | 41305423 | 2102841 | 376 |
| Slowing through exit R6 | 1798716373417 | 41297339 | 2080155 | 442 |
| Rolling onto stand 256 | 1798716744277 | 41290440 | 2081171 | 94 |
| Cart arriving on the right | 1798716813797 | 41290440 | 2081171 | 94 |
| First metres of pushback | 1798721505863 | 41290440 | 2081171 | 94 |
| Departure roll on 24L | 1798721950650 | 41291884 | 2102293 | 376 |
| T1 after sunset | 1798740000000 | 41288937 | 2075585 | 1319 |
| A different jet approaching the illuminated 24R | 1798740013836 | 41305423 | 2102841 | 376 |

At Terminal 2 compare stands 103 and 108 at 1798721300000.
Use `41303044 2082385 94` for the navy tail and `41302371 2080368 94`
for the orange tail. On 1 January at `1798761672445 41305811 2092545 470`
the overnight arrival turns through UB in the opposite direction.
Use `1795262471616 41285492 2082619 442` for a November arrival on 24L
turning through G8 during the single-runway works.

## Real geometry and working limits

The Plaça de Catalunya grid continues southwest outside the detailed
city cells. The flat airport pass uses the 4 m apron datum from
[ENAIRE AD 2 LEBL](https://aip.enaire.es/AIP/contenido_AIP/AD/AD2/LEBL/LE_AD_2_LEBL_en.html),
effective 26 November 2026. Small changes in runway elevation are omitted.
Both ends fix each axis. The inland 06L/24R strip measures 3,352 × 60 m,
with the 06L landing threshold 430 m from the pavement end. The seaside
06R/24L strip measures 2,660 × 60 m. The crossing 02/20 strip measures
2,528 × 45 m. End 20 has no landing approach. The
[airport chart](https://aip.enaire.es/AIP/contenido_AIP/AD/AD2/LEBL/LE_AD_2_LEBL_ADC_1_1_en.pdf)
and [EASA aerodrome specifications](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-aerodromes-regulation-eu?erules-id=ERULES-1963177438-2468)
inform the markings. The stripes, fixtures, pools of light and wear
are simplified for the printable grid. This scene is unsuitable for navigation.

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, provided the numeric layout on 30 December 2026 at 11:24:28 UTC.
The survey covers 41.275–41.320° N, 2.047–2.122° E. It includes the
[airport perimeter](https://www.openstreetmap.org/way/314726876),
31 apron polygons, 469 taxiway and 15 taxilane features,
[Terminal 1](https://www.openstreetmap.org/relation/2828130),
T2 ways 215199162, 195174463 and 215199163,
the [control tower](https://www.openstreetmap.org/relation/2832260)
and selected service roads. Centre lines were merged within material
and width groups, simplified to 1.3 m and rounded to quarter metres.
The paved shoulders around stands and halls interpolate the gaps
between surveyed polygons. Roof and ground polygons have their own
simplification tolerances of roughly 1.5–6 m.

The [terminal plan](https://www.arquitecturacatalana.cat/en/works/terminal-1-de-laeroport-del-prat)
and [22 m hall](https://tdmartavilallonga.com/language/es/aeropuerto-de-barcelona-terminal-1/)
guide the stepped central volume. [Aena's tower description](https://www.aena.es/doc/detalleprensa/torre.control.barcelona.pdf)
gives its 62 m height and shaft form. Other roof levels, roof glazing,
wall finishes, obstruction flash and apron light footprints are visual
estimates. The jet bridges remain retracted.

## Traffic assumptions

* The [published stand chart](https://aip.enaire.es/AIP/contenido_AIP/AD/AD2/LEBL/LE_AD_2_LEBL_PDC_1_en.pdf)
  supplied position checks, terminal assignments and aircraft restrictions.
  Seventy-seven selected OSM leads end within 12 m of the corresponding chart
  reference. Their last 10 m determine heading. Ramp 15 adds five published
  wide stand positions with modeled straight approaches normal to the
  concourse, rounded to 5 m. The spacing check includes 6 m behind
  each airframe and leaves at least 1 m to other tested envelopes and halls.
  The 47.57 m span restriction excludes the shared winglet-equipped 767
  from those positions.
* [Vueling](https://www.aena.es/es/josep-tarradellas-barcelona-el-prat/aerolineas/vueling.html)
  uses T1. [Ryanair](https://www.aena.es/es/josep-tarradellas-barcelona-el-prat/aerolineas/ryanair.html)
  and [easyJet](https://www.aena.es/es/josep-tarradellas-barcelona-el-prat/aerolineas/easyjet.html)
  use T2. The game uses broad colour fields from a
  [Vueling A320 exterior](https://planespot.app/spotting/ae20369d-ab3a-4f45-92d9-3bf5a84c845c),
  [Ryanair's 737](https://investor.ryanair.com/wp-content/uploads/2023/07/Ryanair-2023-Annual-Report.pdf#page=9)
  and the [easyJet scheme](https://worldairlinenews.com/2015/02/03/easyjet-today-unveils-its-new-livery/).
  Colours, aircraft mix and individual assignments are illustrative.
  Unassigned aircraft retain neutral paint. The shared historical aircraft
  matcher is unchanged.
* [Aena recorded 25,204 movements in November 2026](https://www.aena.es/doc/detalleprensa/261214-bcn-estadisticas-noviembre.pdf).
  [Single-runway works](https://www.aena.es/doc/detalleprensa/260313-bcn-actuaciones-campo-vuelo.pdf#page=2)
  on 16–26 November reduce daytime service to 22 pairs per hour.
  The other 19 days share the remainder of the monthly count. Outside
  November the model uses the rounded mean of 420 pairs per day.
  Service days start at 07:00 and contain 36 overnight pairs, including
  the two nights when the clocks change. Spacing, dwell, service and
  individual turns are simulated. The airport has no live traffic feed.
* ENAIRE's preferred daytime flow uses 24R for arrivals and 24L for
  departures. R6 branches south toward T1, P6 north toward T2. From 23:00
  to 07:00 arrivals normally use 02 and UB, departures 06R. The November
  works replay uses 24L and G8. The four measured exit curves come from
  OSM ways 199201663, 189212423, 205056742 and 211257199. Each is
  sampled at 17 equal distance stations. The model omits intervening taxi
  legs between the exit, stand and departure queue. It keeps the same
  aircraft through those gaps. Wind shifts, tactical clearances and
  unscheduled closures are outside this replay.

Run the release guards with the filters `Barcelona airport` and
`Air paint`. They check the runway ends, threshold and closure behavior,
stand clearances by class, time changes, monthly count, exit headings,
paint, gate continuity, depth, printable frames and deterministic seeking.
