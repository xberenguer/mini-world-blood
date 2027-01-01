# South Strip building survey

<a href="gallery/readme-bay.webp"><img src="gallery/readme-bay.webp" alt="Excalibur and Luxor north of Mandalay Bay"></a>

Find the Luxor pyramid above and left of center. Look beside it for the two dark towers and the pale wings of Excalibur.

Reviewed 2027-01-01. One installation per fresh Las Vegas map, after the
illustration join, solar repairs, optional SDT1 projection and inner roofs.
The entry point is
`south_neighbors_install(mut day,mut night,mut map) -> i32`. It returns the
number of affected native samples. The parallel loader passes `loaded` in
place of `map`. The pass writes only in-memory materials and Excalibur solar
geometry. All views still go through the shared printable 5 by 7 ASCII
projection. There is no extra zoom threshold, draw call, timer or file.

## Registration

The south-facing view cuts across the illustration boundary. For these
sites, samples west of x 1380 and above y 832 come from the joined center.
The southeast side and the rows below it use the original survey. A native
sample spans two display pixels on each axis at the closest normal scale.
All bounds below are half-open, in native world samples. Color and height
tests inside each rectangle further limit the actual work.

| Site | X | Y | Local registration | Modeled affected samples |
| --- | --- | --- | --- | ---: |
| MGM Grand glass | 1199–1279 | 663–754 | daylight `8e96ffd757de3858` | 879 |
| New York-New York | 1107–1135 | 744–819 | daylight `3b4ed8992da3aecf` | 299 |
| T-Mobile Arena north | 995–1075 | 814–832 | daylight `8370d0b62c4ffec3` | 435 |
| T-Mobile Arena south | 995–1075 | 812–888 | RFS1 `478c0d80e3183319`, writes from y 832 | 1,703 |
| Excalibur | 1167–1271 | 838–916 | RFS1 `d8580c236a37b21e` | 3,105 |
| Luxor towers | 1233–1313 | 895–969 | RFS1 `25aeac7c75dc0e31` | 1,191 |
| Shrine of the Most Holy Redeemer | 1413–1441 | 831–853 | RFS1 `56b7d6510083733e` | 139 |
| Sands Aviation | 1671–1727 | 934–978 | RFS1 `ed19cd68ff3b0acf`, fallback | 368 |
| Paired hangars | 1753–1785 | 988–1028 | RFS1 `5feef8ede555a6ea`, fallback | 141 |

The global guards require the matched December 26 survey, yard anchors,
illustrated center and valid exposure sizes. The survey path also requires
the neutral SUN1 edition with southern checksum `2135795e` and complete
RFS1 row indices. Each local height fingerprint folds one full 32-bit
quarter-height word per sample in row-major order, with zero for a missing
record. It includes the mixed boundaries. A mismatch skips that site.
SDT1 explicitly skips both airport finishes even if its heights round to
the old values. No airport receiver, caster, wall or night sample changes.

## What is visible

* **MGM Grand** uses the emerald glass on the two angled wings, including
  the fold near the eastern edge. The mapped glass section is
  [way 115093734](https://www.openstreetmap.org/way/115093734).
  The daytime mask requires green at least 14 and blue at least 17 above
  red, with luma at most 114. The underlying `112c41` and `143348` glazing
  keeps its environmental color. The low-roof cast and reference area
  `[1216,1241) × [699,715)` stays untouched. The launch point, both
  resorts' sign boxes and the packed margin stay clear. The grandstand
  and the flat roofs at the Garden Arena remain separate.
* **New York-New York** follows the stepped crown on the painting above
  [way 115661793](https://www.openstreetmap.org/way/115661793). Only 44
  day samples above y 759 change. Below that line, the brown tower ribs
  modify only the existing dim night exposure. The Big Apple registration
  retains every daytime sample in `[1102,1191) × [759,832)` and every
  southern night sample through y 850. Both illustrated sites use the
  bounded finish from [East Architecture](EASTARCHITECTURE.md).
* **T-Mobile Arena** has a raised oval within the much larger, formerly
  uninterrupted tan `ded0c2` roof. The [dome](https://www.openstreetmap.org/way/364489402)
  has returns near 44–45 m at the middle and 34–35 m around its rim.
  The two exposure regions share the same oval, rim and faint roof name.
  The name averages 36 samples of the ordinary font per source sample.
  It occupies about 16 samples in length and reads as paint at normal zoom.
  A stepped panel field occupies the [south skirt](https://www.openstreetmap.org/way/364489401).
  The survey roof mask is `13131313`. The copper bands follow only closed,
  brown wall samples. This is material relief on the registered roof.
  The physical dome curvature still needs a joined height pass across the
  two projection regions. See [Populous](https://populous.com/projects/t-mobile-arena)
  and [MGM's rooftop solar inventory](https://www.mgmresorts.com/en/company/focused/investing-in-environmental-stewardship/energy.html).
* **Excalibur** had open grade between the hotel wings inside
  [relation 8086330](https://www.openstreetmap.org/relation/8086330).
  Three unobstructed strips of elevation returns give medians of
  16.4–16.5 m. An inset of the relation restores the missing deck at
  code 9 only where both projected grade rows lie inside and SUN1 still
  shows exposed ground. The membrane includes measured box positions and
  parapet lines. The model finds 436 visible deck samples. The two white
  wings use `27272727` roofs and six wall colors within 20 rows of a matched
  eave. The wall palette is `b5b4b9 8b8c96 626674 d2cccd b7aeb0 74737f`.
  The original windows, pool, entry water and tram remain in place.
* **Luxor** has two dark glazed bars with pale roofs. The full
  [west](https://www.openstreetmap.org/way/136520124) and
  [east](https://www.openstreetmap.org/way/136516669) tops have code 44
  (`2c2c2c2c`) and a former near-black `060d24` membrane. The lower returns
  use codes 17, 22, 28, 33 and 39. The joints and small service pads lie
  across the surveyed axes. Glazing color changes are confined to the
  closed `19223e 131c37 202a45 1a2039 232843 2a304a 23243d` wall palette.
  The low podium, pyramid, protected west wrap area and beacon are excluded.
  [Luxor's property map](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt5733301aa5cc771e/luxor-hotel-property-map.pdf)
  distinguishes the tower banks. The 2024 aerial establishes the roof layout.
* **The Shrine** extends the early [Reno Avenue work](BALLPARK.md) on
  [way 135297591](https://www.openstreetmap.org/way/135297591). Only
  `02020202` roof samples with luma 210–241 qualify. The clay skillion
  uses the existing `d69f90` finish up to its pale diagonal edge. The
  original 58 samples and the rear plane remain distinct.
  See the [Shrine's location](https://theshrinelv.org/contact-us/).

## Excalibur height detail

The nine northern caps use round sections or a square pyramid over the
mapped footprints. Height units equal 0.55 times meters, with each unit
raising the visible roof by one half sample. Bases follow the registered
extrusions. Peaks are rounded from the local upper returns. The profiles
between the two are estimates. Each visible quarter keeps the nearest
eligible surface. Two small rear caps project behind the taller blue pair.
All nine participate in casting from their ground footprints.

| OSM ways | Base → peak codes | Surface |
| --- | --- | --- |
| 114857401, 114857398 | 10 → 17 | Red pair |
| 114857379, 114857388 | 10 → 16 | Red pair behind blue |
| 114857399, 114857392 | 25 → 32, 25 → 33 | Blue pair |
| 114857408 | 23 → 28 | Red square |
| 114857381 | 27 → 35 | Red round |
| 114857376 | 31 → 45 | High red center |

The southern group lies beyond the measured elevation cut. Its identified
lids keep their original heights. The aerial locates the red and blue
surfaces. Compare the [coating record](https://tnemec.com/documents/1394/PP_Excalibur_Casino_Profile.pdf),
[September 26, 2026 exterior](https://commons.wikimedia.org/wiki/File:Exterior_of_the_Excalibur_Hotel_%26_Casino_2026-09-26_1.jpg)
and [resort plan](https://static.mgmresorts.com/content/dam/MGM/excalibur/hotel/excalibur-property-map.pdf).
No warning lights or temporary campaigns have been inferred.

The single Excalibur edit clears covered SUN1 open bits, takes the
maximum caster at grade and merges receiver quarters through
`replace_roof_window`. Adjacent rows and untouched quarter heights survive.
One existing merge temporarily allocates a second receiver vector, about
42 MiB on this survey. There is no persistent duplicate. The modeled
difference is 577 changed receiver words and 314 raised caster tiles.
The existing light sweep owns direction, season, intensity and night cutoff.
Only the central interval `1190 < x < 1234` can vary southern night tint.
Black and lamp peaks of 116 or higher retain their original values.

## Airport cross-check

The fallback uses the same 2024 flight, with the local axes expressed as
percentages from the first corner at grade. Roof mask counts include the
entire full-height plane before applying any details.

* [Sands Aviation, way 531156752](https://www.openstreetmap.org/way/531156752)
  has 790 full `09090909` samples. The long axis runs from
  (1671.7, 952.2) to (1705.9, 977.3). The inset starts near 19% across
  and returns to the outside near 67% along. Opposite steps at 49% and
  56% narrow that edge from 97% to 83% and 68%. The small roof units
  appear in staggered groups. See [Clark County's airport agreement](https://clark.granicus.com/DocumentViewer.php?file=clark_95b66ad299b2112b2e9f56065d191162.pdf&view=1#page=9).
* [Way 172577654](https://www.openstreetmap.org/way/172577654) and
  [way 172577644](https://www.openstreetmap.org/way/172577644) have 497
  full `08080808` samples combined. From (1753.8, 997.8) toward
  (1767.9, 1027.2), the seam is 53% along. The two pale transverse ridges
  lie between rows of six roof lights at about 18%, 31%, 68% and 81%.
  NetJets is the survey name on the northern half. The
  [newer campus](https://www.pgal.com/portfolio/signature-aviation-netjets-terminal-hangar-facilities-at-harry-reid-international-airport-las/)
  makes present tenancy a separate question. No new operator sign or
  current-use claim is attached to either shed.

## Evidence and verification

Footprints and part attribution are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL, Nevada extract 2026-12-26. Roof breaks and cap colors use
[USDA NAIP 126219](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson),
2024-05-16. Heights use the July–August 2022
[USGS 3DEP](https://registry.opendata.aws/usgs-lidar/) Clark County
NV_ClarkCo_2_B22 returns, where available. The painting controls positions
in the illustrated center. Preserve the survey's different registration
at grade. The installer introduces no general pavement, neighborhood,
parking or garage finish. Recheck each face and roof after a new survey
or a documented remodel. Other cities require local evidence.

The counts above come from an independent calculation on the frozen maps.
It predicts 8,260 affected samples without SDT1, or 7,751 when both hangars
are bypassed and all other masks still match. A changed local profile can
lower that count. The check preserved the MGM reference stamp, both sign
boxes, the Apple coaster and tram rectangles, seven nearby parking anchors
and all 58 previously treated Shrine samples. The illustrated sunlight
material classes stayed unchanged.

A separate static glyph calculation compared daylight, a half blend and
darkness at native spacing and approximate 128/220 scale. Across the seven
study windows the largest mean daytime luma lift was about 5 levels on
Luxor, where the original roof shared the black glass color. Mean nighttime
changes stayed within 0.1 levels. These estimates omit live activity,
atmosphere, cast fields, SDT1 and the production zoom filter.

For integration, run the Blood checks in `southneighborstests.blood` and
the shared ASCII checks. Compare the same cameras with and without SDT1,
at normal and wider zooms, by day, dusk and night. Pan across y 832 in
both directions. Watch the coaster, tram, signs, parking and existing
lights. Compare morning and evening shadows over the casino deck and the
caps, including a winter low sun and a summer high sun. Verify the roofs
receive only one moving shadow and no cast after dark. Check the load
peak and gesture timing separately. Production renders and motion checks
belong to the integrated build.
