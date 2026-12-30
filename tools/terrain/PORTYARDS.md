# Container yards in San Pedro Bay

[Both ports](https://xberenguer.github.io/mini-world-blood/la/#view=1798478546000,0,-34000000,324) · [Pier 400](https://xberenguer.github.io/mini-world-blood/la/#view=1798478546000,-1230000,-36150000,2180) · [Berth 404, close](https://xberenguer.github.io/mini-world-blood/la/#view=1798478546000,-1599000,-35920000,6000) · [Long Beach Pier E at night](https://xberenguer.github.io/mini-world-blood/la/#view=1798514508000,2290000,-32900000,4500)

At Berth 404, watch the spreader lift a container clear of the ship,
travel inland and lower it onto a chassis. Look for the idle raised
booms, two directions of tractor traffic and shadows that follow the
same sun as the buildings. A carrier has to be alongside for a lift.
An observed vessel pack can change which berths are active.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798478546000,-1599000,-35920000,6000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../../docs/gallery/la-quay-lift.webp"><img src="../../docs/gallery/la-quay-lift.gif" alt="Crane trolleys lift containers clear of the ship, roll over the quay and lower them onto waiting chassis."></picture></a>

This replay covers a complete lift cycle at 20× speed. [See the whole berth and Pier E at night](../../docs/la/HARBOR.md).

## What the survey establishes

* The 21 quay faces follow the [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  coastline at 02:14:05 UTC on 30 December 2026. The derived geometry
  is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  The yard and vessel generators share the same local coordinates and
  water test. [NOAA harbor berth labels](https://gis.charttools.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/49)
  helped identify the individual wharves.
* The 63 container storage blocks follow axes and widths measured on four
  local 3 m samples of [USDA's 2024 NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer).
  They cover 2,817,083 m². The generator rejects blocks that cross water,
  other blocks, quay aprons or the 1 m clearance around surveyed buildings.
  This edition checks 24,277 nearby roof polygons. Each crane station also
  has four dry clearance checks from 5 to 44 m inland.
* Each of 3,838 smaller banks gets a four-bit estimate of the amount
  of colored, high-contrast material there. The score is the nearest
  integer to `20 f + 0.14 (s - 15)`, limited to 0–15. Here `f` is the
  fraction of samples with RGB channel range ≥33 and `s` the standard
  deviation of mean RGB. The 811 lowest-scoring banks stay empty.
  Higher scores generally give more occupied slots and taller stacks.
  Neutral containers, shadow and equipment can confuse that estimate.

The [Port of Los Angeles 2025 inventory](https://kentico.portoflosangeles.org/getmedia/b1277c2b-c88c-4c1e-aedb-113706d28543/2025-pola-container-terminals-map#page=1)
sets the LA counts. The [BNSF Long Beach terminal profiles](https://m.bnsf.com/ship-with-bnsf/rail-development/pdf/port-of-long-beach.pdf#page=2)
give the six Long Beach counts. The [Pier E layout](https://www.lbct.com/wp-content/uploads/2025/01/LBCT-Map-11.15.2023.pdf#page=1)
provides an additional check on Middle Harbor.

| Los Angeles | Crane positions | Long Beach | Crane positions |
| --- | ---: | --- | ---: |
| WBCT China Shipping | 10 | A | 10 |
| WBCT LA TiL | 5 shared | C | 3 |
| TraPac | 10 | E | 14 |
| Yusen | 11 | G | 15 |
| Everport | 8 | J | 14 |
| Fenix | 16 | T | 16 |
| APM Pier 400 | 19 | | |

## What Blood simulates

The 151 rail positions represent the published inventory. Operators can
move or replace the equipment. The individual stations, paint, boom
angles, work lights and one-to-five container layers are illustrative.
The largest cranes use a reach of about 68 m based on
[APM's November 2024 Pier 400 description](https://www2.apmterminals.com/en/news/news-releases/2024/241118-pier-400-new-cranes).
The [TraPac crane report](https://portoflosangeles.org/kmedia/getmedia/7702cf4a-e343-45d9-b45c-97087c8210f9/01_P-S_Level-II-CDP-No-25-02-TraPac-Crane-No-11-from-ITS_Board-Report#page=1)
gives a lift height near 38 m. Rail spacing and the smaller crane profiles
are approximations.

The vessel pass supplies moored cargo hulls for the same timestamp. An
operating crane must line up with the middle half of a nearby hull, with
at most 13 m of quay clearance. The 126 s cycle moves a 12.19 m box from
a modeled 22 m stack top to 38 m and then down to the 1.4 m chassis.
When secured and departure times are available, Blood reserves five
simulated minutes on either side of the call and starts only complete
cycles. A missing timestamp leaves that end of the window open.
Tractors circulate on terminal lanes. Even with observations, the boxes,
truck movements, work assignments and loading times are simulated. This
pass covers selected container yards. Rail transfers, gate queues, bulk
cargo and individual yard cranes remain future work.

## Reproduce and check

Use NumPy, Pillow, pyproj and Shapely 2 with the same Python environment
as the LA terrain tools. Set `LA_MAPS` to the public survey directory
containing the LA building, repair and ring packs. Keep the scratch
directory outside the checkout.

```sh
scratch=$(mktemp -d)
curl -fsS -A 'MiniWorldBlood/0.1 (https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode data@tools/terrain/harbor.osmql \
  https://overpass-api.de/api/interpreter -o "$scratch/harbor.json"
python3 -B tools/terrain/port_yard.py "$scratch/harbor.json" "$scratch" "$LA_MAPS" --download
blood test --release --guard -k 'LA Harbor'
```

The check compares against `src/portyardmap.blood` by default. Reuse
the observation directory without `--download` for an offline run. Use
`--write` only after reviewing a survey change. The query, mosaics and
building editions are pinned. Keep source rasters, raw queries, vessel
records and test output local.

Six guarded tests cover the inventory and measured gaps, hull alignment,
hoist continuity and handoff, frozen-time replay, building occlusion,
inland lights and matching shadows for raised and lowered booms.
The combined LA renderer was checked at six cameras at day, dusk and
night with the same vessels and weather before and after enabling yards.
The broad bay, Pier 400, Berth 404 at two scales and Long Beach E and T
all rendered printable ASCII. Recheck those cameras when updating the
coast, structures, ship dimensions or solar projection.
