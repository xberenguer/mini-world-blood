# Barcelona from the water

<a href="BARCELONA-METRO.md#bcn-rambla"><img src="gallery/bcn-rambla.webp" alt="Two wooden bridge leaves open across the water at Port Vell"></a>

At Port Vell, follow a small launch through Rambla de Mar. Pedestrians wait
on both decks while two leaves turn, then walk across as the queue clears.
Farther south, a solar catamaran crosses from Drassanes to Llevant.

## Replay

Use the prepared BCN1 survey. The following native frame catches the
launch between the open leaves. The output is printable ASCII in
`barcelona.ppm`, 2560 by 1664. Hold the UTC time to repeat it.

```sh
./projector --barcelona-view 1783771275000 921000 -1327000 10000
```

| View | UTC ms | East mm | North mm | Zoom in thousandths |
|---|---:|---:|---:|---:|
| Rambla de Mar halfway open | 1783771217500 | 921000 | -1327000 | 10000 |
| Crossing resumes | 1783771390000 | 921000 | -1327000 | 10000 |
| Full span at night | 1798657275000 | 920000 | -1326000 | 4000 |
| Club berths | 1783771200000 | 968000 | -1176000 | 8000 |
| Port Vell terraces | 1798669200000 | 1386000 | -1021000 | 7000 |
| Fishing quay | 1798647600000 | 1241000 | -1538000 | 7000 |
| Marina Vela | 1783771200000 | 1470000 | -2310000 | 4000 |
| Water bus leaving Drassanes | 1783769730000 | 735000 | -1351000 | 8000 |
| Water bus in the channel | 1783769992000 | 1187000 | -1706000 | 12000 |

## Measured geometry

[Volta's geographic tables](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702/public/data/port)
credit [ICGC](https://www.icgc.cat/en) orthophotos from 2025 at 25 cm
and 2020 at 10 cm under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The export dated 2026-12-27 provides berth measurements and finger lines.
PMB1 converts them to local east and north in decimetres. Six hull centres
move by at most 1.62 m to fit the water and adjacent boats. The importer
stores no vessel or person names, images or live reports.

Of 572 slots, 476 contain a vessel observation. The static inventory has
234 motorboats, 223 sailing boats, 10 catamarans, six fishing boats and
three tenders. Lengths run from 3.7 to 86.1 m. Unobserved berths carry
no inferred resident boat. Ten of 88 short finger lines would intersect a
fitted waterline and are omitted from the drawing. Vessel classes, size
and bearing inform the shape. The shared Marina del Rey renderer fits
an inset waterline to each envelope. Decks, mast height, paint, low
mooring lights and crew work are modeled. Every occupied berth has its
own UTC heave, roll and trim, without moving the centre across a pier.

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), provide the
218 directed hard edges through the Volta cells. The direct OSM survey
at 2026-12-30 10:52:53 UTC adds 37 pontoon ways, clipped at conflicting
hulls, both [west](https://www.openstreetmap.org/way/231284639) and
[east](https://www.openstreetmap.org/way/231284638) decks, the
[movable section](https://www.openstreetmap.org/way/1552128920),
[walk](https://www.openstreetmap.org/way/367744581) and
[water bus](https://www.openstreetmap.org/way/1299470037). The launch
route uses measured docks and a simulated course with room for both
vessels. No AIS or passenger data drives either crossing.

## Schedules and limits

* [Port Vell](https://portvellbcn.cat/ca/rambla-de-mar/) describes the
  hourly passage. [Port history](https://envisitadecortesia.com/2026/03/26/memories-del-port-el-pont-de-la-rambla-de-mar/)
  describes a pair of platforms turning in 35 seconds. Only this central
  passage moves. The separate large sliding span stays in place.
  The [marina guide](https://guias.masmar.net/index.php/layout/set/print/Puertos/Catalunya/Marina-Port-Vell)
  informs the modeled overnight boat opening from 02:00 to 07:45.
  The exact angle, warning, hold and pedestrian arrival times are
  approximations. Special openings and on-request operations may differ.
  The five wave frames follow the architecture described in
  [Ponti e paesaggio](https://www.rastudioprogetti.it/wp-content/uploads/2017/12/Ponti-e-Paesaggio-La-qualit%C3%A0-architettonica-nella-trasformazione-dei-luoghi-Testo.pdf#page=92).
* [Alsa's timetable](https://www.busnautic.cat/en/schedules) gives a
  10-minute trip and 35-minute frequency. One representative electric
  catamaran follows the 1,225.6 m centre course. The
  [Port's announcement](https://www.portdebarcelona.cat/en/communication/news/nautical-bus-redesigns-mobility-port-barcelona)
  gives the 2024-07-04 launch, 14.7 m length of the larger vessel and
  five-knot cruising speed. Dispatch phase, turnarounds, beam and
  seasonal dates are modeled. Summer hours follow the local daylight
  saving offset. Historical views reuse the same geography.

## Validation

```sh
BCN_DATA=DIR/public/data python3 tools/test_bcn_harbor.py -v
blood test -k 'Barcelona harbor'
```

With NumPy and Shapely 2 the importer test checks the actual water
triangles, each fitted footprint and both courses at half-metre intervals.
The 2026-12-30 Mac check passed five importer tests and nine Blood guards.
All 21 fixed-time camera pairs repeated exactly, and the unchanged inland
and Bogatell controls matched the pre-harbor executable. At the sailing
clubs the animated pass alone averaged 0.46, 0.66, 1.08 and 1.71 ms at
1×, 2×, 4× and 8× over 120 calls per view in the final run. Timing varies
with machine load. These are layer costs, excluding ASCII conversion and
display presentation.
