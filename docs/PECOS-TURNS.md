# Pecos road ends

<a href="gallery/readme-russell.webp"><img src="gallery/readme-russell.webp" alt="The residential streets near Biela and Misty in the Pecos neighborhood"></a>

Find Biela and Misty near the center. Compare their round ends with the continuous bend at Fire Island to the left.

Run the offline survey once in the existing private Pecos input directory. Use one osmium worker and one numeric thread. The plan pass needs no PBF.

```python
from tools.terrain.pecos import turns

turns.circles(pbf, path)  # prepare or validate path / "pecos-turns.json"
changed = turns.finish(grid, data, path)
```

Run the second call on the complete plate after protected surfaces and before generic ground fill. The grid supplies half-sample eastings and northings in metres relative to UTM 11N (671000, 3995000). Only wholly empty four-byte cells can change. The return value counts changed samples. Kind 15 is ordinary ground pavement, rise 0. Skin is a single local median aerial brightness per end, clamped to 72–168. Use it for subtle material variation. Detail is edge coverage 1–255, with 255 fully covered. Blend toward street asphalt with this weight. Keep moving subjects and existing road paint independent.

The private index pins sorted node ID, longitude and latitude in ten-millionths of a degree, then incident way IDs, vertex indices, access and width tags. The Nevada PBF, index, ways and ordered RGB, near-infrared and laser inputs have SHA-256 checks. Keep all inputs and generated survey data outside Git. Source geometry © OpenStreetMap contributors, ODbL.

## Limits and checks

The crop contains 108 mapped turning circles. Thirty have multiple arms. Seven single-arm sites are withheld for access or ambiguous geometry. Two more have no supporting laser returns at the head, nodes 137447838 and 13008821237. The remaining 69 include four private and three destination-only approaches. The pass changes no access, routes, signals, lights or traffic.

The ways supply no explicit widths. Paired curb gradients give approach estimates at 59 of 71 candidates. An unresolved approach keeps a 5 m central strip. Full-width estimates are separate from the existing 8 m residential brush. Fit the return independently at 60 cm resolution, using reviewed offsets for four weak arcs and flat edges for eleven courts. Keep the planted centers of Olivebrook and Pepperbrook open. Laser rows run south to north, opposite the imagery. Require a local maximum within −0.6 to +0.9 m of grade over a 3 × 3 window and reject the near-infrared vegetation mask. These checks may leave gaps under trees or vehicles.

At camera (5407, −1145), scale 128, crop 2158 × 1109 at (+402, +351), inspect Biela (974,479), Misty (1066,500) and Casanova (638,705). The first two have estimated 12 m approaches and about 12 m return radii. Casanova has an 11.4 m approach and about 11.5 m radius. Fire Island (536,696) is a continuous bend. Leave it alone. Check the flat end at Marigold Point (1816,657).

On an empty 1536 × 2432 half-sample grid at world origin (2816, −512), the pinned pass wrote 10,239 taps. Repeating it wrote zero. A separate interleaved guard check preserved both occupied cells and detail-only cells. Expect fewer taps with other surfaces installed. Final ASCII appearance needs renderer review.
