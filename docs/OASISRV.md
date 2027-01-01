# Oasis Las Vegas RV Resort

<a href="gallery/readme-silverton.webp"><img src="gallery/readme-silverton.webp" alt="Oasis Las Vegas RV Resort across I-15 from Silverton"></a>

Follow the loops east of the freeway to the storage court north of Windmill.

The Silver supplement covers [way 196512273](https://www.openstreetmap.org/way/196512273)
east of I-15 and the adjoining buff storage court north of Windmill.
The grey western yard lies inside the resort way. Coordinates in
[rvpark.py](../tools/terrain/south_district/rvpark.py) are metres east
and north of (664000, 3990000) in UTM zone 11N.

## Evidence and limits

The January 1, 2027 review used the local May 16, 2024
[NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126221?f=pjson),
[Clark B22 heights](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json),
OpenStreetMap ways and the [operator map](https://www.oasislasvegasrvresort.com/resort-map).
North is to the right on the operator schematic. The operator's November
20, 2026 notice and the [November visit](https://livinginbeauty.net/2026/11/08/oasis-las-vegas/)
support keeping both pools. Water outlines describe permanent basins.
Opening hours, heating and temporary closures are outside this pass.

* The concrete strips follow measured spacing and slope by bank, with
  diagonal breaks along Haboob and Jerboa. These approximate permanent
  pads. No spaces are assigned occupants, vehicles or traffic.
* Near-infrared vegetation separates the putting strip and pool garden
  from gravel. Casablanca Commons retains two green courts and six narrow
  lanes. The sources disagree on the sport. The entrance arch and its
  lettering lack a measured clearance and are omitted.
* The shared solver owns clubhouse 370207420 and its 4.4–9 m height
  filter. Only its roof material byte changes. The five approximate
  5 × 17 m bath and laundry footprints require local height support.
  Their observed medians are 3.3–3.6 m. No photographic lighting, fixed
  cast shadows, signs or new lamps are encoded.

## Integration

Silver calls `rvpark.apply(grid, base, field)` after `recent.veil` and
before copying into `grid.data`. It fills unassigned taps and retains
preassigned water, other buildings, road and path clearances,
including the five check-in cuts 1546449153–57 and Windmill turnaround.
The shared renderer still determines which grade receivers are open.

| Kind | Plan or surface | Blood entry |
| --- | --- | --- |
| 5 | Measured planting height | Existing vegetation |
| 50 | 1–2 pad banks, 3–4 storage, 5 deck | `district_rv_ground` |
| 50 | 6 family 428984768, 7 adult 428984770, 8 spa 1451840359 | `district_rv_ground` |
| 50 | 9 greens, 10 sand, 11 courts, 12 lanes, 13 paving | `district_rv_ground` |
| 51 | 0 warm roof, 1 membrane, 2 equipment, 3 north cap | `district_rv_roof` and `district_rv_wall` |
| 52–53 | North–south and east–west bath roofs, 0 field, 1 ridge, 2 edge | Same roof and wall entries |

Ground detail is an 8-bit material fraction. All ground plans preserve
the registered night colour. Walls carry the normal in the high day byte.
The projector assigns receiver heights. No extra per-frame pass is needed.

## Checks

The in-memory `survey2` Silver check added 51,371 half samples comprising
41,918 custom ground, 9,274 planting and 179 bath roofs. All 871 clubhouse
samples kept their rise and normals. Of those, 378 changed material code.
The three water masks matched the ways exactly at 65, 59 and 2 samples.
No change crossed the parcel masks, mapped travel clearances or another
building or water mask. A repeat pass was identical. A separate run
preserved all 1,385 prefilled test samples.

Run `blood test --release --guard -k "Oasis RV"` to verify dispatch and colour.
Regenerate the matching SDT1 and update its registered CRC before checking
the final ASCII. Centre the camera at `4504 3596`. Compare daylight, dusk
and darkness at lenses 64, 128, 129, 170 and 220, moving and held. Check
the garden, the two yards, pad fade and court separation, then confirm
unchanged lamps and moving traffic along I-15 and the entry drives.
Blood tests and final render checks remain pending.
