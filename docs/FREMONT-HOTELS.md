# West Fremont hotel architecture

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437611652,-1540,-3212"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/fremont.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/fremont.gif?v=vegas1" alt="The colored canopy threads between the West Fremont hotels." width="690"></picture></a>

[Open West Fremont](https://xberenguer.github.io/mini-world-blood/#view=1798437611652,-1540,-3212) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/fremont-view.webp?v=vegas1) · Use the moving strip of light to find the hotel fronts on either side.

The [northern map](NORTH.md) shows three more recognizable hotels around the western end of the canopy. Look near the middle of `north_pan(-1540,-3212)`. The existing city alphabet spells the names on the buildings. No photographs, traced logos, show material or extra map files are needed.

## What was measured

The surveyed footprints are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The reference Nevada extract was stamped 2026-12-26 21:21:21 UTC. Roof heights come from the public [USGS 3DEP point cloud](https://registry.opendata.aws/usgs-lidar/), work unit `NV_ClarkCo_2_B22`. The [Clark County collection report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf) gives July 8 through August 1, 2022 as the acquisition dates.

For each property, group returns inside the footprint by height above the local median of classified ground returns within 150 m. Inspect sustained roof bands in a grid rotated 27.85° clockwise from east, aligned with Fremont. Ignore isolated high returns, antennas and thin equipment. Project the approximate stepped volumes through `strip_xy` using the map's 0.275 samples per vertical metre. The dimensions below are approximate roof levels in metres above ground.

| Property and survey | Median ground | Visible architecture |
| --- | ---: | --- |
| [Circa](https://www.openstreetmap.org/way/316174410) | 616.5 m | A narrow tower at 124–134 m behind decks at 21–26 m. The simple OSM block has a single 152.4 m height. The model keeps that outer silhouette and recesses the backdrop around the smaller glass tower. |
| [Plaza](https://www.openstreetmap.org/way/33967431) | 617.1 m | The [north wing](https://www.openstreetmap.org/way/34000107) at 56–57 m and [south slab](https://www.openstreetmap.org/way/206291998) at 71–75 m flank an 18 m roof deck. The small Main Street dome projects near (−227, −1177). |
| [Golden Nugget](https://www.openstreetmap.org/way/206151446) | 615.5 m | The Rush wing at 76–78 m and the [Carson return](https://www.openstreetmap.org/way/206151448) near 62 m. The Tank courtyard, garage and other wings retain their survey shading. |

The tower boxes, materials, window patterns, lettering placement and bulb counts are scale interpretations. The inset treatment leaves the existing survey outline, cast shadows and neighbouring occlusions in place. This limits the visible height of some wings. No current hotel occupancy or display feeds are inferred.

## Lighting and local time

* [Circa's December 2020 opening announcement](https://www.prnewswire.com/news-releases/now-open-vegas-circa-resort--casino-debuts-hotel-tower--legacy-club-rooftop-lounge-301198567.html) describes a tapered tower and 458 ft overall height. [The lighting supplier](https://www.illuminationphysics.com/projects/hotels-and-casinos/circa-las-vegas/) describes 28 south-facing LED bands with a gradient towards the west. The model pairs bands at this scale and uses an original six-minute blue wash at night.
* [Stadium Swim](https://www.circalasvegas.com/stadium-swim/) lists six pools on three levels and ordinary hours of 09:00–19:00 Monday through Friday and 08:00–21:00 Saturday and Sunday, checked December 27, 2026. The small water highlights fade over ten minutes inside each window. The screen faces the pools, so only its rear frame is visible. Sports extensions and private closures are unknown.
* The Plaza described its [rooftop deck in July 2016](https://www.plazahotelcasino.com/blog/everything-you-need-know-new-rooftop-pool/) and the [June 2023 reopening of the Main Street entrance](https://www.plazahotelcasino.com/press-room/plaza-hotel-casino-debuts-reimagined-main-street-facade-as-new-downtown-destination-for-cocktails-gaming-and-dining/). Warm perimeter bulbs suggest the retained lighting above Carousel Bar.
* [Kirksey's December 2009 release](https://www.kirksey.com/about-us/news-media/for-immediate-release/rush-tower-opens-at-the-golden-nugget) dates the Rush addition. The [hotel's 2025 property map](https://www.goldennugget.com/globalassets/las-vegas/_pdf/3212917-gnlv-property-maps-april-2025-10_ae20251215.pdf) and [architectural history](https://sah-archipedia.org/buildings/NV-01-SO06) inform the layout and white and gold palette.

All lighting uses the selected Las Vegas time and the normal day/night blend. A rewind restores the same treatment.

## Cache and visibility

After the standard header, CRC and colour checks, `fremont_hotels` identifies each property separately from the two decoded exposures. A mismatch leaves that site unchanged and suppresses its lights and letters. The model modifies only the in-memory exposures during load. Neither the on-disk cache nor the map preparation path changes.

`hotel_inside` encloses 5,635 registered source positions, each with all four subpixels on the same topmost hotel. `hotel_surface` reserves a further three columns and four rows against adjacent owners. This covers the full reach of one five-by-seven glyph and a half-sample camera step. Fine detail uses physical pixels in the larger verified area and records foreground damage before the existing aircraft pass.

To refresh the registration after a survey change, use a private bake recording the winning OSM way at each half-sample, including foreground roofs, walls and canopy supports. Check every position in `hotel_inside` against the intended owner. For each position in `hotel_surface`, require the same owner throughout x ± 3 and y ± 4. Only then recalculate the fingerprints with `hotel_stamp` on the unmodified exposures. Keep ownership arrays, imagery, local extracts and proofs outside Git.

## Verification

On Blood 0.0.22, run `blood test --release`, `python3 tools/vegas_check.py` and the [registered map checks](NORTH.md). The registration and clipping tests need no personal data. The native-size comparison below used the source at `0ce7e9b` with and without the hotel hooks, the same local north cache (SHA-256 `2f2239d7a447dc0f76783ee477fede3abe6f3690b69d0e8ed501e5bb4728204f`) and no live observations.

* Run `--north-check` on both builds. At `north_pan(-1540,-3212)` the finished frames differed by 17,286 physical pixels at noon and 17,267 each at sunset, night, during the show and after it. The STRAT and seam outputs matched exactly. Scalar terrain comparisons passed for all 36 views. Adding the two mixed camera parities to the existing full redraw loop passed all 54 comparisons.
* For each of noon, sunset and 12.181 seconds into the 22:00 show, compare full frames at offsets `(-1540-i,-3212-j)` with i from 0 through 9 and j from 0 through 13. This covers every glyph alignment and camera parity. Also clip the view at `(-437,-2470)`, `(-408,-2384)`, `(-358,-2323)`, `(-384,-2382)` and `(-328,-2326)`. For each changed physical pixel (x, y), examine the winning way at half-sample (x + pan.x + 1734, y + pan.y + 3328). All 435 comparisons stayed on the three hotel owners. None reached the canopy, a road or a pedestrian path.
* To exercise fallback, toggle the low bit of a decoded colour before registration at (−210, −1234), (−229, −1150) and (−175, −1161), alternating day and night. In all eight combinations each changed site retained its input pixels. Sites with both exposures intact still activated.

A release macOS comparison used two ordinary offscreen `WindowCity` instances, one with the hotel hooks active and one with the undecorated exposures. Neither allocated the offline terrain capture. Alternating the order over 1,536 pairs at each time, the median paired cost at `(-1541,-3213)` was +16.5 µs around noon and +23.4 µs during the show. Preparing all three sites took a median 0.72 ms over 24 warm repetitions. These are local measurements of the shared renderer, excluding display upload. Different machine load and camera positions change them.

The next useful check is a new elevation survey or a changed OSM building part. At that point inspect the roof levels, occlusion and pool layout again before updating the site registration.

## Public survey at noon and at night

Look for the California Hotel on the left, the Golden Gate below it and
Gold Spike in the upper right. The California west wall changes in
daylight. The other two keep their roof shapes after sunset. These
112 × 56 cell crops use the same normal downtown camera.

[Noon on December 28](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-1540,-3212)

![Daylight on the three West Fremont hotel blocks](gallery/fremont-public-day.webp)

[9 pm on December 28](https://xberenguer.github.io/mini-world-blood/#view=1798520412000,-1540,-3212)

![West Fremont after sunset, with the canopy below the hotels](gallery/fremont-public-night.webp)

Run `tools/gallery.sh render --fremont "$SITE" "$NEW_OUTPUT"` with the
[public district survey](../DEVELOPMENT.md#ascii-gallery). The native
loader and web bridge share the [site checks](../src/fqsouth.blood).
The public and neutral editions agree on roof coverage and the local sun
grid. Their colors differ, so each needs its own day and night checks.
Only the three sites above are admitted by the public path. A missing
or mixed survey leaves the original map visible.

For a desktop comparison, run `--zoom-views` at the two timestamps
above, pan `-1540 -3212`, and fields 128, 129, 232, 255, 256, 320 and
360. At fields 128 and 129 the control at `1009 795` should be unchanged.
Keep testing the streetlight registration before binding the Golden
Gate finish. The optional overlap layer is a separate check.

## Wider views on December 30, 2026

Choose **Circa - West Fremont** or use pan `-1690 -3272`. The hotel,
Plaza and Golden Nugget were present in the close survey. Their special
materials were missing from the wide composite. In a wide view the
[registered trim pass](../src/registeredtrim.blood) resolves the uppermost
sample from each of the three verified facades, then applies the very same
[sign, dome and pool strokes](../src/fremonthotellights.blood) as the close
pass. Filter the three together by area. Resolve each outline before
the panorama blends in and leave all other roofs, streets, canopy supports
and the back of the pool screen to their existing owners. Small strokes
can blend into a glyph's background. Do not force a distant sign to retain
a whole bright character.

Compare the block at `-1664 -3232` at fields 128, 232, 256 and 448 on
both sides of the detail transition. At `1798632771630` (04:12 Pacific)
the 400 by 240 centre crop at field 256 changed from 39.93 to 40.08 mean
luma on the 8-bit scale. The field 128 crop matched exactly. At
`1798677660000` (16:41 Pacific) the same wide crop changed from 67.22
to 67.35. Check the six highlights just inside opening and closing
time as well. These times and estimates carry no live pool or sign data.

The California Hotel has an [outline](https://www.openstreetmap.org/way/544016661)
and separate [west](https://www.openstreetmap.org/way/1459535526) and
[east](https://www.openstreetmap.org/way/1459535525) building parts.
Circa masks much of the east wing in this projection. Verify actual
visible surfaces before treating an obscured part as missing. For the
separate west valley stop see [Red Rock Resort](REDROCK.md).

## Four Queens South Tower

Use **Four Queens - Fremont Street** or pan `-1470 -3214`. At the
[original Fremont camera](https://xberenguer.github.io/mini-world-blood/#view=1798437611652,-1540,-3212)
look just to the right of centre. The [south part](https://www.openstreetmap.org/way/206291999)
of the [hotel](https://www.openstreetmap.org/way/206291994) shared the low
base height in this edition. The central 20 unambiguous ground samples
put the broad roof about 59.4 metres above grade in the Clark County
returns described above. That projects to 33 half-samples. The lower
survey surface had 10. Use the absolute roof height once.

The [inset](../src/fqsouth.blood) includes 91 positions with all four
taps inside both outlines. It keeps the two internal gaps and leaves
the [north part](https://www.openstreetmap.org/way/206291997), garage
and upper equipment alone. Both source exposures and the sun grid must
match before enabling it. The [projected mask](../src/fqsouthface.blood)
checks nearer roofs and the curved canopy. It shares the same
[material](../src/fqsouthpaint.blood) across zooms. The sun grid uses
31 cells close up and seven cells at regional scale. No permanent shadow
is added to either image.

The [hotel](https://www.fourqueens.com/hotel/) distinguishes the two
towers. The [2025 window work](https://ceibuilders.com/four-queens-north-tower-renovation/)
describes the north tower. Use the [south views](https://commons.wikimedia.org/wiki/Category:Four_Queens_South_Tower)
for general bay rhythm only. Window light and materials are estimates.
There is no supported roof sign or live room occupancy here.

Check `-1470 -3214` at fields 32, 128, 232, 254, 256 and 448. At
`-1540 -3212`, native field 128, one registered roof sample lands at
x 1358–1359 and y 811–812. Check both sides of the half-pixel offset,
the moving canopy and the return trip from the regional view. In a
replay, seek across a pool or show closing time and compare the result
with a fresh view at the same instant once the visible pages refresh.

## El Cortez on Fremont East

Choose **El Cortez** in Places or use `-1205 -3328` at field 128. The
view stops at the northern pan limit. Look just above the centre of
the screen. The rear tower is distinct from the low casino, Cabana
Suites and parking garage. The [hotel history](https://elcortezhotelcasino.com/about-us/timeline/)
identifies the 15-storey addition.

In the Clark County survey, the continuous roof band over the
[mapped building](https://www.openstreetmap.org/way/204346639) stands
52.23–54.14 metres above grade. The [registered inset](../src/cortez.blood)
uses all 59 positions with four interior samples on this band. Replace
the low rise of 10 half-samples with the absolute rise of 29 there.
Retain the original high end and isolated returns pending more evidence.
Check 27 complete roof cells and 36 front cells in projection. The
[same sweep](../src/fqsouth.blood) updates 18 near sun cells and two
regional ones. Casts depend on sun direction and disappear at night.

The pale surface, banding and sparse room lighting are estimates. Only
the two well-supported front sections receive window contrast. The
[historic sign](https://npgallery.nps.gov/pdfhost/docs/NRHP/Text/13000010.pdf#page=6)
belongs on the lower wing. The [new north entrance sign](https://www.yesco.com/yesco-fabricates-installs-new-signage-for-historic-el-cortez-hotel-casino-in-las-vegas/)
is also separate. Leave both off the tower.

## Golden Nugget and Carson Tower

In Places choose **Golden Nugget** or pan to `-1578 -3120`. The
[resort map](https://www.goldennugget.com/globalassets/las-vegas/_pdf/3212917-gnlv-property-maps-april-2025-10_ae20251215.pdf#page=1)
distinguishes Carson from Rush. Look just right of centre for the
short return of the [Carson wing](https://www.openstreetmap.org/way/206151448).
The original 62 metre model was cut off at the interior coverage limit.

The [surface check](../src/carsonfinish.blood) matches both exposures,
the original 1,310-cell site and the cover mask. It admits 33 more
wall samples after checking the surrounding footprint out to three
columns and four rows. Use the same Carson material on these samples
and preserve the other fronts, signs, courtyard and garage. The 39
further roof samples remain unchanged because their surrounding pixels
can include another structure.

The [ground samples](../src/carsonsun.blood) are separate from the
projected wall. The Clark County returns on this strip of the wing
range from 61.79 to 62.16 metres above grade. Only 51 supported
positions enter the sun calculation. They occupy 17 local tiles
and six regional cells. Protect the 33 wall samples from the shadow
that originally fell on the low surface behind them. Check field 128,
an odd pan, 256 and 360. The moving shadow must leave at night.

## Golden Gate south addition

The [owner described the planned south expansion](https://vegasinc.lasvegassun.com/business/2011/sep/21/downtown-resurgence-inspires-golden-gate-expand/)
and the [hotel dates its new tower to 2012](https://www.goldengatecasino.com/our-story/).
The association of this particular rear wall with that project is an
inference. The [2022 county survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
measures a continuous upper surface about 19.6 to 19.9 m above grade.
It continues behind the older [building outline](https://www.openstreetmap.org/way/257865725).

In the Circa and Fremont Street views the [registered finish](../src/gatefinish.blood)
uses the existing wall colours for the six fully covered roof and 13
wall samples. Leave the eleven ambiguous positions and the
[covered drive](https://www.openstreetmap.org/way/1249454934) alone.
The [two complete sun tiles](../src/gatesun.blood) at rise 11 come
from eight of the fourteen measured ground positions. Restrict the
cast to clear ground and preserve the same six roof receivers at wider
zoom. There is no separate low-resolution caster. Do not assign the
2017 frontage, signs, windows or extra lighting to this wall.

Compare pan `-1540 -3212` at fields 128, 129, 232, 255, 256 and 360.
Repeat during the Plaza countdown, after sunset and after a return from
a different destination.

## California Hotel west wall

Both towers were present. The [operator exterior](https://thecal.boydgaming.com/explore/directions)
shows a pale upper wall on the North Main side. The
[west footprint](https://www.openstreetmap.org/way/1459535526) and
2022 Clark County [USGS returns](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
agree at all four corners of the 29 selected wall samples. The
[daylight finish](../src/calwest.blood) uses one eighth of the difference
to the pale tower material. This is a color estimate. Keep the two existing
wall tones distinct, preserve the night exposure and leave the Sky Walk
and roofs untouched. Compare the upper left of the Circa view at noon
and again after dark.

## Gold Spike and Oasis

The [operator](https://oasisatgoldspike.com/contact/) identifies the tower
over the bar. [Travel Nevada](https://travelnevada.com/hotels/unique-stays/oasis-at-gold-spike/)
distinguishes the tower from the Oasis rooms beside the pool. In the
[Gold Spike footprint](https://www.openstreetmap.org/way/204714499),
the old height was about 5.5 m. Two survey strips support 19.62 to
19.90 m at 51 ground cells. Raise the 29 fully supported projected
[roof samples](../src/spikeface.blood) by four rows. Reuse their existing
materials with ambient light at night. The [shadow](../src/spikesun.blood)
uses six complete ground tiles and the same receiver heights across zooms.
The cover check screens 86 additional quarter samples from view while
the trip continues on the street. Keep the portico, alley, Oasis and
lower frontage intact. The survey does not resolve facade decoration.

Check the upper right of the Downtown camera at `-1540 -3212` with
fields 128, 129, 232, 255, 256 and 320. Rewind to 1798488000000 and
1798520412000. Check the neighboring blocks and streetlight survey
at the same times.

## Places shortcuts

Choose **Downtown & Fremont Street** to return from the full valley
to the normal street view. On Linux, type `downtown` or `fremont`.
The complete `Downtown Los Angeles` name still brings up LA. The
`plaza` and `golden gate` searches use the Circa view across West
Fremont. Search `California Hotel` for this view or `Gold Spike` for the
Downtown view. Use `red rock` for the resort or select a named canyon stop
from the same list. The full desert and town names still work.

## Other downtown checks

* [Main Street Station](https://www.openstreetmap.org/way/1459535527)
  and both California towers are present. Circa hides some of the east
  wing in this view. Recheck the lower connection to the Sky Walk with
  a source showing its height and clearance.
* The Downtown Grand towers and the tall part of The D already appear.
  Resolve the canopy in front of The D before changing the lower wing.
* Keep the [Fremont](https://www.openstreetmap.org/way/699874292)
  podium under review. The older ground survey predates the
  [food hall expansion](https://investors.boydgaming.com/2022-11-17-Fremont-Hotel-and-Casino-to-Debut-All-New-Food-Hall-this-December).
  Rebuilding the lower parts needs a reliable view of the areas that
  the current model hides. Keep the mixed Golden Gate edges and the
  north Plaza roof boundary under review before extending either outline.

### Preserve the streetlight survey

The Golden Gate addition overlaps samples that the city night file uses
to validate its source. Identify the building during northern survey
registration. Write its 19 finished samples only in the shared final
Fremont pass after streetlight registration. Keep the entire source
check intact. On a desktop replay with the matching five survey sheets,
require both the urban joins and the City of Las Vegas streetlight credit.
Compare the surrounding blocks at night at fields 128 and 129 as well
as the roof itself. A whole-sheet fallback can look like a local change
in a tightly cropped hotel comparison.
