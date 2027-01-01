# Bass Pro entrance at Silverton

<a href="gallery/readme-silverton.webp"><img src="gallery/readme-silverton.webp" alt="Bass Pro Shops and the paved forecourt at Silverton"></a>

Look just below the peaked canopy for the short footbridge between the two basins.

Reviewed 2027-01-01. All E,N coordinates are metres from 664000, 3990000
in UTM 11N. This is a small local correction to
[the mapped store](https://www.openstreetmap.org/way/196508094),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
Import [storefront](../tools/terrain/south_district/storefront.py) and call
`storefront.finish(grid, base, field, grounds.controls(grid)[0])` once in
the silver branch after `recent.veil` and `rvpark.apply`.

## Blood controls

Use existing kind 24. In **both** `district_casters` and the column
projection in [districtproject](../src/districtproject.blood) use the
stored rise for skins 20–29. Otherwise the old `district_bass_rise`
minimum pulls the canopy back up to the sign gables.

For 20–24 dispatch the roof ahead of `district_bass_entry` and the wall
ahead of `district_timbers`. Keep existing gables, signs and their lighting.
Use quiet timber under the canopy, masonry immediately below the caps and
the existing east wall finish on the return. For 25–29 use `district_ground`
with its original night value. No new lamps or fixed shadow. These day
colours are suggested starting points in the local palette.

| Skin | Surface | Rise | Half-samples | Day control |
| --- | --- | ---: | ---: | --- |
| 20 | Low metal awning | 2 | 86 | muted green `527e79` |
| 21 | Central projecting pitch | 2–3 | 36 | fold about E−254.7, `416665` / `71958a` |
| 22 | Two chimney caps | 9 | 4 | weathered stone `ad9984` with darker timber-grey rim |
| 23 | East transverse gable | 4–5 | 38 | fold about N+26, use the store metal pair |
| 24 | Thin raised strip | 6 | 12 | dark muted green-grey `425855` |
| 25 | Two short basins | 0 | 42 | subdued blue-grey `627f82` |
| 26 | Stone | 0 | 158 | detail 0 rim `a38c73`, detail 1 dry crescent `cbbba2` |
| 27 | Bridge | 0 | 20 | worn brown `ad896a` |
| 28 | Rail edge | 0 | 7 | dark wood `785b46` |
| 29 | South landing | 0 | 5 | pink-tan transition `c89f81` |

## Measurements and limits

* [USGS B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  profiles and [USDA NAIP, 2024-05-16](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126221?f=pjson)
  place the awning step near N−59.2. The lower wings have a 4.0 m median,
  the centre peaks near 5.8 m and the caps reach 16.2–16.4 m near
  (−266.6,−52.2) and (−242.6,−52.2). The [contractor's 2026 project](https://commroof.com/portfolio/bass-pro-shops-at-silverton-casino/)
  confirms [the front](https://commroof.com/wp-content/uploads/2026/07/Post-1-Signature-Projects-Carousel-2-2.png)
  and [the east roof](https://commroof.com/wp-content/uploads/2026/07/Post-1-6.8-Silverton-Bass-Pro-Shops2-scaled.jpeg).
  The transverse peak reaches 9.6 m in the sampled fit. Keep the dark
  strip between the vents plain. No tenant, lettering or flag motion inferred.
* The [2025-09-12 aerial](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=663670,3989899,663850,3990046&bboxSR=32611&imageSR=32611&size=818,668&format=jpg&f=image) and
  [bridge photograph](https://commroof.com/wp-content/uploads/2026/07/Post-1-Signature-Projects-Carousel-1.png)
  support the crossing and rocks. Use depressed, low near-infrared returns
  on either side of the deck. The pools are approximate, including 27 west
  and 15 east samples. Preserve palms. The measured deck is near 0.3 m.
  Represent the low entry steps by the change of surface at the landing.
  Individual tread counts and rail heights are unresolved at this scale.

## Verification

The in-memory comparison against SDT1 `97c61b87` changed 408 samples.
No blocked road, lot or parking aisle changed. The closest service centre
was 3.57 m away. Changes start at half-column 5551, beyond the lodge's
5521 limit. A second pass was inert. The [existing shopper](BASSWALK.md)
finishes near E−256.34, N−66.89, 2.12 m from the nearest new roof sample.
Keep its route and schedule. A column-depth check retained all four cap
samples. Check the cream band above the lower awning in final ASCII as
the visible wall moves back to the gables.

After integration compare pan `4195 3805` and the centred entrance
`4303 3725` at fields 64, 128 and 129. Check the east return at `4276 3677`.
Use a dry approach at 1798401807000 ms, the return at 1798402352000,
a quiet hold at 1798402080000 and evening at 1798423368368. Check that
the walker stays distinct, the front signs appear only once and both
caps cast from their actual bases. The registered day, evening and quiet comparisons retain the lower roof and separate gables.
