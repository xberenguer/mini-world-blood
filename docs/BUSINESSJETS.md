# Small business jets

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-business.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-business.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-business.gif?v=vegas1" alt="A tiny simulated Phenom 300E with a cyan tail moving down the runway at dusk" width="750"></picture></a>

[Open the simulated Phenom 300E](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-business.gif?v=vegas1) · The stubby wings cross only a few cells. The cyan tail marks a synthetic report in this offline example.

Seven exact designators now use [individual profiles](../src/businessjets.blood) in the shared Blood renderer. Length and span still come from the [reported shape catalog](AIRPORT.md#reported-shapes) and the [Citation Latitude record](AIRPORT.md#light-aircraft-and-business-jets). A type code rarely identifies the exact trim, production year or wingtip option. The named variants below supply the proportions.

<details>
<summary>Seven airframes, dimensions and drawing sources</summary>

| Code | Catalog length × span in metres | Reference and approximation |
| --- | --- | --- |
| E55P | 15.64 × 15.91 | [Embraer Phenom 300E dimensions](https://www.embraer.com/media/b4lchr5u/phenom-300e-electronic.pdf#page=22), 15.6 × 15.9 m. The outer panels sweep sharply aft. A 6 m tailplane sits above the engine pods. |
| C68A | 19.00 × 22.05 | [Cessna Latitude, figure I](https://tadistributors.com/wp-content/uploads/2016/03/SD-Latitude-Unit-0031-to-TBD-2015-Oct.pdf#page=8), 18.97 × 22.05 m in the 2015 drawing. The wide wing tapers to rounded tips. The current [Cessna specification](https://cessna.txtav.com/en/citation/latitude) sets the overall size. |
| CL35 | 20.91 × 21.00 | [Bombardier Challenger 350 factsheet](https://bbga.aero/wp-content/uploads/2021/02/DDBA0593_Factsheets2020_350_A4_V1-1.pdf#page=2), 20.9 × 21.0 m. This uses the Challenger 300 as a starting point with [modified winglets documented by Transport Canada](https://tc.canada.ca/sites/default/files/2026-02/OE_-_CL30_-_CHALLENGER_300_300AA_350_350_AT_eng.pdf#page=8). See the span adjustment below. |
| C56X | 15.79 × 17.16 | [Cessna XLS+, figure I](https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf#page=8), 16.00 × 17.17 m. The full-size drawing is slightly longer than the representative catalog entry. The nearly straight wing changes chord sharply near the cabin and the tailplane has little sweep. |
| CL60 | 20.85 × 19.60 | [UK AAIB, figure 3, Challenger 604 general arrangement](https://skybrary.aero/sites/default/files/bookshelf/2447.pdf#page=98), 68.4 × 64.3 ft. The broad cabin and large pods set farther forward are specific to the chosen 604 example. Other models sharing CL60 may differ. |
| C25B | 15.61 × 16.25 | [Cessna CJ3+, figure I](https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ3-Unit-0451-to-TBD-2015-Oct.pdf#page=8), 15.59 × 16.26 m. The narrow tips sit slightly ahead of the root midpoint. The trailing tips of the stabilizer reach the aft limit. |
| CL30 | 20.97 × 19.45 | [Bombardier CSP 100-6, volume 2, pages 01-02-02 and 01-02-03](https://www.smartcockpit.com/download/bombardier-challenger-00-aircraft-general/), 20.92 × 19.46 m. The central wing panels sweep back along a 27° quarter-chord line. |

</details>

## Measurements and limits

The [shared geometry](../src/rearjets.blood) follows the [regional jet method](REGIONALJETS.md#how-the-shapes-were-estimated). The plan view sets the wing root, bend, tip, engine length and high tail shape. For the Cessna drawings, the nose points up and right, so the forward coordinate follows the difference between horizontal and vertical page position. The lateral coordinate follows their sum. The front views locate engine centres and diameters. Side views suggest fuselage heights of roughly 1.65 to 2.40 m above the wheels for shadows. Cabin glazing, fairings, wingtip shapes and tapers remain approximations at this scale.

The Challenger 300 and 350 share an assumed 3.66 m engine separation, 2.34 m body width and 7.24 m stabilizer span. Rescaling those distances separately preserves them as the overall span grows from 19.46 m to 21.00 m in the source drawings. For the 350, continuing the 27° sweep through the extra 0.77 m per side puts the tip roughly 0.39 m farther aft. This estimates the projection of the new winglets. Neither their exact cant nor their three-dimensional curvature can be resolved from the report.

The existing dark edge is up to one fifth stronger where both daylight and the underlying pixel are bright. The adjustment fades continuously from half daylight and from a background luma of 128 to its maximum at 208 in full daylight. It affects only these seven profiles. The footprint, fully opaque paint, lighting schedule, metadata matching and night rendering rules stay the same.

## Local coverage and checks

The [same 712-hour replay](REGIONALJETS.md#local-sample-and-checks) contained 29,283 observations of these seven types within 25 nautical miles of KLAS at or below 12,000 feet, including 14,093 within 8 nautical miles. The outer sample had 5,815 E55P, 5,386 C68A, 5,033 CL35, 3,510 C56X, 3,414 CL60, 3,238 C25B and 2,887 CL30 observations. Repeated 30-second observations count separately. The [World Flights](https://huggingface.co/datasets/milleleaf/world-flights) sample comes from [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

<details>
<summary>Silhouette checks and measured drawing cost</summary>

[Geometry checks](../src/businessjettests.blood) cover the original dimensions, cabin, pod positions, tip shape, tail span and day and night edge limits. Use `blood test --release --guard -k "Business jets" -k "Regional jets"` to include both families. A focused Apple silicon release run passed all 80 selected aircraft checks.

Local synthetic comparisons against the old business-jet profile used eight headings, both parked and airborne, by day and at night. The final colours changed in all 224 crops. In 222 the character shapes also changed. The E145 and C25C controls remained byte-identical in all 64 comparisons. All 840 cached map views agreed with fresh redraws, including 210 motion blends and 51 views with the shadow centre inside while the aircraft centre was outside.

A separate test removed just the extra edge darkening. For each of 224 synthetic examples per surface, it summed absolute luma differences from the bare ground after ASCII conversion. The total rose 7.6% on one textured daylight apron sample, 16.5% on flat pale concrete and 6.1% on warm tan. On that textured apron 165 examples improved and 59 declined. This estimates contrast without measuring recognition. Both night samples and the dark daytime surface stayed byte-identical. A broader check could cover painted runway markings, more sun angles and weather.

The [shared drawing code](../src/rearjets.blood) now resolves each jet plan once per pass. Empty corners are skipped in both the fine pass and the shadow. For all 13 designators over 24 headings and six offsets, the 1,872 comparisons with the per-sample, unclipped reference produced identical raw and final ASCII pixels, cell marks and tile masks.

An Apple silicon release check in the same binary alternated the old generic shape and the seven new profiles. Each pass drew 1,680 synthetic aircraft across multiple headings and fractional offsets, half parked and half airborne, with shadows in the daylight half. After one warm-up pair, median thread CPU time over seven pairs was 91.82 µs per aircraft for the old profile and 44.66 µs for the new ones. This covers compact drawing, fine detail and shadows. Overall frame rates depend on the rest of the scene.

The combined branch with the [Cessna 152](LIGHTPROFILES.md#cessna-152) passed the release suite with guards on Apple silicon and Linux ARM64. All 1,152 applicable Mac tests and all 1,147 applicable Linux tests passed. Next, compare additional high-frequency designators against published drawings, keeping unknown variants on the existing generic shapes until there is enough evidence.

</details>
