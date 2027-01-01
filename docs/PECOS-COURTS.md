# Doris French Elementary and the courts west of Pecos

<a href="gallery/readme-russell.webp"><img src="gallery/readme-russell.webp" alt="Doris French Elementary and the courts west of Pecos Road"></a>

Find the school left of center. Compare the pairs of dark basketball courts with the smaller courts below them.

Call `french.finish(grid, data, roads)` after turns, campus and general
roofs, before generic grade. It returns the number of half-samples written.
Only valid, empty four-byte records outside the road mask are eligible.
Keep [the main school](https://www.openstreetmap.org/way/495186888) and
[south hall](https://www.openstreetmap.org/way/495186887) in the usual
building pass. Neither needs an exclusion.

Route **94–99** on the Pecos plate to
`pecos_french(kind,h,s,detail,u,v,z,old)` using signed absolute plan
coordinates. Dispatch by rise even for these high kind numbers.

| Kind | Rise | Skin and detail |
| --- | --- | --- |
| 94 | 0 | Yard, 0 green, 1 worn, 2 thin grass and exposed soil |
| 95 | 0 | School asphalt, 0 apron, 1 basketball |
| 96 | 2–3 | Blue fabric, 0 slopes, 1 ridge. Open below the hem |
| 97 | 2–3 | Pale narrow roofs, 0 deck |
| 98 | 0 | Court surround, 0 brick red, 1 green |
| 99 | 0 | Playing surface, 0 green, 1 faded blue, 2 weathered green, 3 blue inset, 4 red inset |

Ground detail adds 0–20 levels of subdued paint by day. Pass through the
existing night exposure. At positive rise, `z == h` selects the roof.
The high detail nibble holds edge distance and the low nibble holds wall
direction. The shared projector owns receiver height and moving sunlight.
No fixed shade, lamps, parked objects or additional activity are supplied.

## Geometry and evidence

Coordinates are metres east and north of **671000, 3995000 in UTM 11N**.
The [school boundary](https://www.openstreetmap.org/way/27854283) and
the five individual court axes come from the December 26, 2026 Nevada
extract © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
The 0.6 m [USDA NAIP 126216](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126216?f=pjson)
survey of May 16, 2024 supplies material evidence. Heights use
[USGS Clark B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json).
The [later overhead view](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=670548,3995766,670783,3995985&bboxSR=32611&imageSR=32611&size=440,410&format=jpg&f=image)
corroborates the broad school layout.

* The yard bends east around the school. Red and near-infrared response
  separate worn patches from grass. Ground paint stops at 1.5 m relief
  to retain tree rows. The two pairs of dark basketball courts lie near
  (−418,804) and (−294,926). Fine markings and paving margins are approximate.
* Fabric centres lie near (−382,810), (−263,921) and (−320,941).
  Each needs both a blue majority and elevated returns. Slopes use the
  local height distribution, with roughly 5–6 m near the ridges.
  Three separate light strips near (−359,840), (−356,805) and (−377,794)
  have median heights around 4.3–4.7 m. Allow about 1–2 m at the edges.
* [1087966191](https://www.openstreetmap.org/way/1087966191) runs almost
  east–west. [1443262612](https://www.openstreetmap.org/way/1443262612)
  has a smaller blue and red court inside the green surface.
  [1443262614](https://www.openstreetmap.org/way/1443262614) has a brick
  surround and pale blue patches near the north end.
  [1442425538](https://www.openstreetmap.org/way/1442425538) is shorter
  and weathered. Only the clearly painted northern portion of
  [1443262613](https://www.openstreetmap.org/way/1443262613) is included.
  The dark southern portion and tree overlap stay with the prior layers.

## Integration checks

The combined local crop with both mapped school roofs seeded and buffered
roads changed **5,297 school and 789 western court samples**. A repeat
changed zero. Three covers and three narrow roofs remained disconnected.
The plan and simulated raised projection missed protected roads, frozen
roof receivers and housing spans. A merged plan with other prior roofs
can have smaller counts.

| Absolute plan u,v | Expected kind / rise / skin |
| --- | --- |
| 6403,−337 and 6420,−326 | 94/0/0 grass and 94/0/2 wear |
| 6359,−362 and 6353,−268 | 95/0/1 northeast and southwest basketball |
| 6374,−287 · 6383,−376 · 6341,−362 | 96/3/1 canopy ridges |
| 6372,−308 · 6392,−295 · 6386,−283 | 97/2/0 and two 97/3/0 strips |
| 6300,−34 and 6293,−29 | 99/0/1 tilted court and 98/0/1 green edge |
| 5960,−81 and 5962,−80 | 99/0/4 red and 99/0/3 blue inset |
| 6041,181 and 5857,24 | 99/0/0 green and 99/0/2 weathered |
| 5881,80 and 5889,86 | 99/0/1 north and unchanged south |

Check the shared ASCII at pan **(5407,−1145)**, scale 128, then 129 and
160. Return at low sun and night. Watch for painted tree crowns, overly
bright lines, closed fabric sides or shadows that fail to move. Apply the
same checks in other cities only with locally verified school and court geometry.
