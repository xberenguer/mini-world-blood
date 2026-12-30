# Car lights while zooming out south of Las Vegas

| Before | After |
|---|---|
| <a href="gallery/primary-before.gif"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/primary-before.webp"><img src="gallery/primary-before.gif" alt="The red tail lamps just below center disappear as the brighter lights above them gain weight."></picture></a> | <a href="gallery/primary-after.gif"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/primary-after.webp"><img src="gallery/primary-after.gif" alt="The lower pair of lamps has already faded by the same point in the zoom."></picture></a> |

Watch the red marks just below the middle of the road. Both clocks are held
at **8:00:23 pm PST on December 28, 2026**. The loops step from a camera
height of 5,968 m to 5,991 m, then 6,015 m and back. Only the zoom changes.
At normal speed cars keep moving. Compare the first step
[before](gallery/primary-before.webp) and [after](gallery/primary-after.webp).

These are native regional traffic replays on one public survey pane.
The camera looks at 35.93586° N, 115.14010° W. The road shape comes from
[the December 26 Nevada extract](MOUNTAINROADS.md#coverage), 21:21:21 UTC,
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The vehicles,
timing and lights use [modeled traffic](REGIONALTRAFFIC.md). No live counts
or observations were recorded at this location.

## Where the jump came from

In the [regional renderer](WIDECARS.md), one visible car can represent
several cars in the same lane. On busy primary roads two reductions both
finished at field 256. Light shifted to two cars over 42 zoom steps, then
to one car in a single step. In route 38914 of the public VFO1 data the
two surviving cars were about 470 m apart, or 67.35 projected samples
at field 254. The jump still happened when the clock stood still.

[The change](../src/widecars.blood) shares the entire transition across
those 42 steps. Each car begins with 256 units. The final representative
receives the other cars’ shares gradually. The sum stays 1,024 in this
example. The final short group of an hour can have just one to three cars.

| Field | Camera height | Previous four weights | New four weights |
|---:|---:|---|---|
| 214 | 5,028 m | 256, 256, 256, 256 | 256, 256, 256, 256 |
| 235 | 5,522 m | 384, 128, 384, 128 | 640, 128, 128, 128 |
| 254 | 5,968 m | 510, 2, 510, 2 | 1,018, 2, 2, 2 |
| 255 and 256 | 5,991 to 6,015 m | 1,024, 0, 0, 0 | 1,024, 0, 0, 0 |

No car gains or loses more than 27 units per step. Previously one gained
514 in a single step. Vehicle color, braking, sun, pixel coverage, occlusion
and clipping still affect visible brightness. In this hour 234 of 241
primary lane schedules qualify for the four-car transition, across 118
of 121 primary directions. These schedules account for 41,945 modeled
admissions over the hour. The route above has one lane and 341 admissions.
Freeways, quiet streets, turning feeders and the close view keep their own rules.

## Reproduce the comparison

Use a directory containing the eleven [pinned public files](../tools/terrain/export.py).
Both modes verify the lengths and SHA-256 digests before rendering.
The archive uses the current streets, lots, infill, roofs and regional
supplements along with the season, ridge, road and basin layers.
Supply a fresh output directory outside the checkout.

```sh
blood test --release --guard -k WideCars -k "LA traffic"
tools/gallery.sh render --vegas-primary ../maps ../current
tools/gallery.sh render --vegas-primary-compare ../maps ../comparison
tools/gallery.sh check
```

The comparison command builds the current renderer twice. In the temporary
control build, each group hands off to its parent pair as in `a8e2b190`.
Only the fanout changes. Both builds use the same route clocks, camera
and boundary handling. This also works in a shallow checkout.
See [the exact sequence](../tools/primary-shots.txt)
and [the gallery entry point](../tools/galleryprimary.blood.in).

The native pan is (12614, 6832), with the regional center at (6947, 3832)
in ground samples. Replay UTC milliseconds `1798516823000`. Read columns
222–279 and rows 98–143 of the final 5×7 grid. Only these complete cells
are published. At fields 254–256 the terrain uses the fine overview alone
on this outer pane. The gallery builds the pane from the numerical survey,
draws the moving road layer and checks the final ASCII. No illustrated
city plates, saved world, forecast or captured background enter the build.

## Verification on December 30, 2026

A local macOS replay compared both models at noon, 4:45 pm and 8:00:23 pm
Pacific. The first two times use `1798488000000` and `1798505100000`.
Each run covered fields 213–256 and back, a hold at 254 and a short pan.
All 576 frames passed the printable-grid check. The return trip repeated
the exact road samples and the same crop at every scale. All 14 controls
outside the affected interval retained identical road samples, down to
the full-map view. The day and dusk checks isolated the same traffic pass
over public terrain. They omit native detail panels closer than field 254.

At 254→255, count pixels changing by more than 24 luma levels on the
290×322 lossless crop. Luma here uses 0.2126 R + 0.7152 G + 0.0722 B
on 8-bit display values. The moving timing check used four interleaved
runs per model, with a 16 ms clock step and a moving center. Each row
summarizes 3,012 timed traffic draws per model.

| Sky | Changed pixels before → after | Crop mean at 254 | Traffic median / p95 before | Traffic median / p95 after |
|---|---:|---:|---:|---:|
| Noon | 2,895 → 2,797 | 142.46 → 142.47 | 1.64 / 2.49 ms | 1.53 / 2.21 ms |
| Dusk | 797 → 463 | 34.16 → 34.01 | 1.55 / 2.21 ms | 1.46 / 2.04 ms |
| Night | 220 → 137 | 11.85 → 11.84 | 0.70 / 0.95 ms | 0.67 / 0.85 ms |

In the 25×28 patch starting at crop pixel (125, 189), peak night change
fell from 36.7 to 1.5 levels. The receiving light at (185, 56) can still
change glyph as it moves across a cell. Its patch peaked at 58.6 levels,
up from 30.1. The road’s central 140-pixel band averaged 11.59 at night
beside 8.91 and 15.23 in the two adjacent bands. Across the sweep the
largest absolute change in crop standard deviation was 0.19 levels or
less. No night or dusk pixels gained a saturated color channel. At noon
the saturated count differed by at most eight pixels in 93,380.

These timings isolate the traffic layer on one machine. They exclude
display pacing, the rest of the city and the final character conversion.
The [Earth camera](world/EARTHMOJAVE.md) handles the wider transition
from orbital light to the regional survey. Check the combined exposure
at the desktop crossover. [LA traffic](../src/laregionaltraffic.blood)
already selects nested pairs at distinct scales. Keep its separate schedule
and recheck [the existing LA zoom tests](../src/laregionalflowtests.blood)
when adding another road survey.
