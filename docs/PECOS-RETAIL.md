# Pecos retail

<a href="gallery/readme-russell.webp"><img src="gallery/readme-russell.webp" alt="The large retail roofs and parking fields along Pecos Road"></a>

Compare the angled parking bays at Sam’s Club with the straight aisles at Home Depot.

Run `retail.finish(grid, data, roads)` once after generic roofs and before filling empty ground. It updates the supplied array and returns the number of changed half-samples. Route **11, 12 and 90 through 93** on the Pecos plate to `pecos_retail(kind,h,s,detail,u,v,z,old)`. Use signed world half-sample coordinates, the existing night exposure at grade, and `z == h` on top. Other districts have their own material numbers.

| Kind | Geometry | Visible check |
| --- | --- | --- |
| 11, 12 | Parking, service apron | Skin 0 plaza, 1 depot, 2 club. Lot detail holds a 0–16 paint contribution. Roads retain priority. |
| 90 | [Pecos Plaza](https://www.cbre.com/properties/properties-for-lease/retail/details/US-SMPL-206620/pecos-plaza-3375-east-russell-road-las-vegas-nv-89120) | [EōS](https://www.eosfitness.com/gym/pecos) at (−200,45) rises 7.8 m with a narrow 10.7 m crest. Lower stepped shops, open rear recess, rust eaves and north–south aisles. |
| 91 | [Home Depot 3316](https://www.homedepot.com/l/Pecos/NV/Las-Vegas/89120/3316) | (−151,−411), 8.1 m. Thin east fascia peaks at 11.2 m above the lower orange covers. East–west aisles interrupted by the central drive. |
| 92 | [Sam’s Club 8177](https://www.samsclub.com/club/8177-las-vegas-nv) | (−205,1300), 8.9 m. East edge moved about 3 m east. Keep the west recess and the north lot’s alternating angled bays. |
| 93 | Lower covers | Separate the striped orange bands, white garden return and 4 m teal shade. The southern garden yard stays open. The club’s northwest canopy rises 4.8 m. |

## Evidence and limits

Positions are east and north metres from UTM 11N (671000, 3995000). Fits use the 0.6 m [USDA NAIP 126216](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126216?f=pjson) and [USGS Clark County B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) inputs pinned in `tools/terrain/pecos/sources.txt`. Nearby pavement medians were 0.0 m above grade. Roof edges allow roughly 1–2 m uncertainty. Lot margins allow about 3 m. Stripe pitch and muted finishes are approximations. Equipment uses local height returns. Roof detail packs edge distance above the four direction bits for the shared sun pass.

Outlines and access geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Replace the surveyed portions of existing ways, including 1417441552, 1253791504 and 273397864. [Goodwill opened August 27, 2026](https://www.goodwillvegas.org/pr-2026-08-27-pecos-store-grand-opening) within the plaza. No additional roof, campaign, parked vehicles, traffic permissions or fixed lights follow from that opening.

## Checks

On the pinned p11, p10 and p12 inputs, local native-grid tests with mapped building masks seeded as generic roofs and buffered road exclusions changed 11,993 / 9,282 / 12,898 half-samples. These fixture counts depend on the road mask. A second pass changed zero. Check the rear plaza gap (−145,30), open garden yard (−143,−509) and club recess (−249,1285) at grade. Inspect the two Blood material tests and the integrated ASCII view at camera (5407, −1145), scale 128, then wider, moving and still, by day, dusk and night. Check that the narrow covers stay subdued and the cast moves with the sun. Carry the projection and lighting checks into other cities using local evidence for each footprint.
