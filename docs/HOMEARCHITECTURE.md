# West buildings on the illustrated Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798410000000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-blocks-view.webp?v=city1" alt="The western hotels and towers of the illustrated Strip in daylight"></a>

Find Treasure Island above and left of center, then look for The Martin near the bottom edge.

The Command–F3 view uses the original 1280 × 832 illustration. This pass adds restrained daylight detail to 20 independently registered surfaces in columns 0–900. It keeps the existing silhouettes, glazing colours, night art, lettering, signs, lit windows and planted areas. Balcony bands represent groups of floors at this scale. No new floor counts, tenants, lights, equipment or cast shadows are inferred.

## Integration and rollback

Call `home_architecture(mut day,mut night)` once inside the valid-extension branch at the end of `join_exposures`, immediately after `wynn_turf(mut day,mut map)`. The original full-plate registrations for dusk and planting must run before this pass. Eastern corrections can follow independently. The site loop reads 19,754 source samples for registration, then checks only authenticated rectangles at load time. There is no per-frame pass. Removing the call restores the previous output on reload.

Each half-open rectangle in `home_arch_sites` authenticates the RGB of the whole patch with `lot_stamp`. A different exposure, changed seam or altered illustration skips that site independently. Within each match, oblique edges and local colour ranges restrict the actual writes. The day high byte survives. The night slice is checked for size and never written. The brightest adjustment to an individual source channel is +14, the darkest is −12. The unchanged solar clock blends these day materials into the original night exposure.

## What changes

The coordinates in the table are upper-left corners of registration rectangles, in illustration samples. The final column counts affected day samples on the reviewed plate. Public references were reviewed 1 January 2027 UTC. Publication dates do not establish capture dates.

| Surface | Origin | Visible treatment and evidence | Samples |
| --- | --- | --- | ---: |
| The Martin | 754,757 | Pale horizontal edges turn over the dark glass. Preserve the two vertical reflections, freeway tip and foreground overlap. [Property gallery](https://www.themartin.com/) and [Q2 2025 high-rise report, p. 7](https://elliman.com/media/2025_Q2_NV_Market_Report_High_Rise_FIN_f89240092c.pdf#page=7) | 379 |
| Panorama Tower I | 775,789 | Wrap a separate rhythm around the small visible upper face. Stop above the southern seam and leave Tower II alone. [August 2024 pair photograph, p. 2](https://www.aqua-rex.com/wp-content/uploads/2024/09/Las-Vegas-Case-Studies-August-2024-Edit_compressed.pdf#page=2) | 72 |
| Wyndham Desert Blue | 302,506 | Separate the short end from the curved glass and pale piers. Retain the top, core and canopy. [Builder](https://www.martinharris.com/portfolio/wyndham-desert-blue/) and [operator view, p. 98](https://clubwyndham.wyndhamdestinations.com/content/dam/wyndham/wyndham-vacation-clubs/cw-website/footers/publications-dream-book.pdf#page=98) | 54 |
| Jade, West Twain | 348,525 | Distinguish the red returns from the recessed openings on the upper face. [Developer](https://foreproperty.com/listings/twain) and [property profile, p. 37](https://images1.showcase.com/d2/Kqw9THapKqoj_zp1xgVNZbv2SCwyMMrs55jGGuWdtFE/document.pdf#page=37) | 54 |
| Treasure Island self parking | 458,286 | Open bays between pale precast piers, two short deck runs clear of the lift. [Precast supplier, p. 1](https://www.coreslab.com/wp-content/uploads/2022/12/Case-Studies_Parking-Structures_Coreslab_Arizona_Treasure-Island-Hotel-Casino.pdf#page=1) and [property map](https://treasureisland.com/hotel/property-map/) | 101 |
| Fashion Show self parking | 378,255 | Retain and distinguish the long lines on the exposed southern deck, away from the Cloud and mall roof. [Mall parking guide](https://www.fslv.com/en/parking/) | 206 |
| Resorts World south garage | 310,40 | Separate the two deck directions, open return and screened front. Preserve the illustrated height. [Garage engineer](https://www.abkj.com/project/resorts-world-parking-garage/) and [operator plan](https://www.rwlasvegas.com/wp-content/uploads/2025/11/CCW-00064-Conference-Event-Planning-Guide-Update_V5.pdf) | 266 |
| AREA15 | 47,258 | Small dark panel returns only. Leave the roof symbol, light corner and signs alone. [Venue](https://www.area15.com/about) and [exterior photo, p. 18](https://images1.showcase.com/d2/F_FEmEEpRDPpNmCdqvgQfJCGc2U9UID-JXTUb2pSH7E/document.pdf#page=18) | 10 |
| Twelve industrial roofs | 53–294,37–276 | Differentiate existing pale roof runs, setbacks and seams along the rail corridor, Western Avenue and the bend in Highland Drive. [Industrial Park II aerial and elevations, p. 6](https://s3.amazonaws.com/realnex.production/ListingAttachment/4010652/14840283.pdf#page=6) and [3400 Western Avenue](https://www.cityfeet.com/cont/listing/3400-western-ave-las-vegas-nv-89109/cs34162852) establish local context. The individual masks follow the illustration. | 1,648 |

Footprint cross-checks used © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The public references identify materials and layout. The artwork governs visible edges. The roof samples were checked inside the corresponding footprint at the estimated projected rise. For vertical faces, the sightline through the elevation must intersect the footprint. No local maps, imagery or private survey files are required by the code or tests.

## Verification and limits

The independent numerical check of the Blood expressions found 20 matching RGB stamps and 2,790 unique changes at x 53–794, y 39–801. All channel shifts were neutral and unclipped. No changed sample was open ground. The 22 registered cast areas including reference offsets and 135 residential window runs stayed clear. The solar material test and the three material classifications in `castbalance` stayed identical. A local check of potential roof correction sources along the eight reference directions found no changed corrections.

At home scale, an independent reproduction of the 5 × 7 cell fit matched the supplied control exactly in all 674 affected cells before editing. None included open ground. The predicted result changes 575 cells, including 71 different glyphs. These figures are a numerical comparison on the reviewed illustration. They exclude live animation and any subsequent changes to the input.

The registration rectangles also cleared the I-15 and boulevard road relief and the three freeway deck faces. A simulated sky blend against a fixed test night colour gave no night difference. Source luminance changes stayed within −3 to +4 at the blue sky setting and −8 to +10 at the amber setting. Simple 2×, 4× and 8× box reductions bounded the largest absolute channel difference at 8, 6 and 4 respectively. These are filter checks on the source plate.

Run the four tests in `src/homearchitecturetests.blood` with the project suite. They cover separate sites, synthetic positive and negative samples, boundary and seam exclusions, sky blending, stale or partial input, high bytes and repeated application. After integration, compare the home frame and a wider zoom at daylight, dusk and night with identical times. Check the southern seam, moving traffic and screen playback. Native compilation and live playback remain integration checks.

The separate northern survey, the Wynn grounds, detailed resort faces and all columns beyond 900 are outside this pass. No reliable illustrated cap was found at [COYA](https://www.coyaliving.com/) on West Desert Inn. It remains unchanged.
