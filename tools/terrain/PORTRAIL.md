# Pier 400 · rack to rail

[Follow an import](https://xberenguer.github.io/mini-world-blood/la/#view=1798403761241,-1248161,-36390958,6700) ·
[See the train at night](https://xberenguer.github.io/mini-world-blood/la/#view=1798691917241,-1215551,-36437616,6700) ·
[Reverse the journey for an export](https://xberenguer.github.io/mini-world-blood/la/#view=1798095494146,-1248161,-36390958,6700) ·
[See the larger terminal](PORTYARDS.md)

At the import camera, follow the box from a three-wide rack, through a
straddle lift and onto a waiting chassis. The driver swings through the
aisle, turns back beside the train and stops under a top handler. The
box rides on the upper tier when the train leaves.

| Elapsed import time | What to watch |
| --- | --- |
| 0–31 seconds | The trolley lifts clear of the adjacent stack and turns toward the tractor. |
| 31–94 seconds | The tractor carries the load. It stops before the top handler lifts. |
| 94–120 seconds | The top handler clears the first box and lowers the second onto it. |
| 120–285 seconds | The train holds while the handler withdraws. |
| 285–479 seconds | The five-platform set leaves through the mapped turnout. |

The shared job clock gives each selected crane an import and export.
Three pockets in each direction allow overlapping 48-hour stays. The
cargo identity and swatch travel with the same box through a rewind.
Only selected jobs move. Parked cuts on the other working tracks give
context. No live cargo manifests or observed rail movements are used.

## Evidence and limits

* [APM Terminals](https://www2.apmterminals.com/en/los-angeles/practical-information/news-and-alerts/2026/260402-Pier-400-rail-capacity-and-modern-trade)
  describes 12 working tracks and 11 storage tracks in April 2026.
  This layer covers the 12 working tracks, two connecting spurs and
  five adjacent service routes. The other storage tracks are outside it.
  [Port of Los Angeles rail specifications](https://portoflosangeles.org/business/supply-chain/rail)
  give about 747 m usable per working track and 93 m per double-stack car.
  Here a 93 m articulated set has five 18.6 m platforms. The modeled consist
  fades at the end of the surveyed lead.
* The track curves and road centerlines use
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  at 02:14:05 UTC on December 30, 2026, available under
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  The packed coordinates use 5 cm steps in the quay frame. Real location
  errors can be larger. Crossing radii, operating lanes, cargo times,
  train makeup, shadows and machine dimensions are illustrative.
* [APM's electric transfer demonstration](https://akamai.apmterminals.com/en/los-angeles/practical-information/news-and-alerts/2025/251120-pier400-is-leading-the-charge)
  describes the top handler, tractor and straddle exchange. The compact
  lifting portal represents both the rack and straddle stages.
  The [August 2026 port report, page 2](https://portoflosangeles.org/kmedia/getmedia/c9322f24-6f1c-46dc-b62a-2df8628bb5ab/I_P-S_Level-I-CDP-No-26-03_APMT-Gear-Shack-Demo_Board-Report#page=2)
  describes stacks up to three high under automated operations.
* Eleven probable mast bases were measured from repeating pads and
  shadows on the 2024 [USDA NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  sampled at 0.6 m. The [port's lighting study](https://portoflosangeles.org/kmedia/getmedia/4c8e7bac-5ad3-468b-a986-3e9376e8b755/3-1_Visual_Aesthetics#page=54)
  gives a mast height of 120 ft. [Musco's retrofit account](https://www.musco.com/me/project/pier-400/)
  confirms downward LED fixtures on existing poles. The simulated beams
  follow the ground plane. Their aim and intensity are estimates.

## Reproduce

Use the [LA terrain tool dependencies](PORTYARDS.md). Keep downloads and
source imagery in a scratch folder outside the checkout. Set `LAB` to
that folder and `MAPS` to the three published LA building packs.

```sh
curl -fsS --data-urlencode data@tools/terrain/port_rail.osmql \
  https://overpass-api.de/api/interpreter -o "$LAB/rail.json"
curl -fsS --data-urlencode data@tools/terrain/harbor.osmql \
  https://overpass-api.de/api/interpreter -o "$LAB/harbor.json"
python3 -B tools/terrain/port_rail.py "$LAB/rail.json" \
  --harbor "$LAB/harbor.json" --maps "$MAPS" --photo "$LAB/pier400.png"
blood test --release --guard -k "LA Harbor"
```

The optional `--photo` check fetches the locked USDA window if absent.
The optional shoreline and roof checks found a minimum 14.81 m water
margin and 6.26 m roof margin around the 2 m rail buffer. The full
exchange area clears water by 154 m and buildings by 169 m. The modeled
floodlight limits stay at least 12 m from the water. Use `--write` only
to regenerate `src/portrailmap.blood` from the verified inputs.

The release guards cover each pocket, both cargo directions, depth masks,
light limits, track tangents and the exact millisecond that changes ownership.
The camera tests check a held frame, motion and return to the same UTC.
