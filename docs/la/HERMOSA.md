# Walk from Pier Avenue to the water

Select a picture, then press **Play** in the LA viewer. These are
crops of the original printable characters. The people and animals are
simulated.

## A dog stops on The Strand

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784406310670,-14961001,-21027692,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-strand-dog.webp"><img src="../gallery/la-strand-dog.gif" alt="A leashed dog pauses, lowers its nose and resumes walking on the paved Strand."></picture></a>

Watch the hand and the lead while the dog investigates the pavement.
Its paws stop, its head dips and the tail still moves. The owner waits
and the pair starts walking again. The path turns with the coast.

[Hermosa’s leash rule](https://www.hermosabeach.gov/Home/Components/News/News/3136/28)
keeps dogs on leads of at most six feet on the pedestrian path. The
[beach and pier rules](https://www.hermosabeach.gov/enjoying-hermosa/beach-strand-and-pier-regulations)
keep them off the sand and pier. For a different walk, try
[Rosie’s Dog Beach](ROSIE.md) in Long Beach.

Two opposing streams keep right along 2.88 km of paved walkway.
Of 288 possible departure slots, a repeatable draw gives roughly
three in ten an animal. That ratio, the walks, pauses and dog sizes
are estimates. A station report never identifies an individual.
Summer weekends draw more visitors. Errand peaks add morning and
early evening walks. Rain, wind and local closures quiet the path.

South of the pier, [the lifeguard crew checks a rescue board](HERMOSA-HQ.md)
beside a red pickup. To walk a dog through the foam on a lead, visit
[Huntington Dog Beach](HUNTINGTON.md).

## From the palms to the rail

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784406300000,-14862868,-21068128,15000"><img src="../gallery/la-hermosa-plaza.webp" alt="People pass the two palm rows between Pier Avenue and the Strand."></a>

Walk between two rows of palms. Follow the path to [Hennessey’s
terraces](HENNESSEY.md), head one block north for [bikes at 13th
Street](CYCLERY.md), or head south to [the 10th Street rescue
tower](TENTH.md). [Lot A and 11th Street](SOUTHBAY.md) show how the
vehicle approaches and crossings fit at the inland end of the block.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784382120400,-15307178,-21161432,30000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-hermosa-dawn.webp"><img src="../gallery/la-hermosa-dawn.gif" alt="People pass anglers and their tackle on the wider seaward platform at Hermosa."></picture></a>

[Pier hours](https://www.hermosabeach.gov/Home/Components/FacilityDirectory/FacilityDirectory/129/)
are 6 am to 10 pm Pacific. A group can walk out from Pier Avenue, pause
on the wider platform and return. Another route stays in the plaza.
Watch for the pale tips of the rods rising and dipping beside the
rail. A line drops toward the current water level. The moving tide
changes the exposed length of the piles. The concrete stays still.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784433500000,-15304264,-21160710,29000"><img src="../gallery/la-hermosa-lamps.webp" alt="Warm pools of light fall on the deck between the two rows of rails."></a>

Compare [after closing](https://xberenguer.github.io/mini-world-blood/la/#view=1784438100000,-15304264,-21160710,29000).
The path lights stay on. A late visit to a bar can continue without
leaving anglers on the pier. The promenade, angling and plaza use
separate visitor schedules. The model reduces pier activity in high
seas. It has no feed of current closures or individual fishing parties.

## What fixes the positions

* The [street query](../../tools/terrain/la_hermosa.osmql) uses
  © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, on December 30, 2026 UTC. The through line follows ways
  807959264, 854384284, 854384278 and 34547387. The 46 knots in
  [the path table](../../src/lahermosadata.blood) exclude the short
  inland turn. One cross section every 20 m from station 10 through
  2890 steers the feet and the low wall. The matching public road
  edition gives way to the path on 20 records. The first blocks of
  25 side streets join it, with 15 connections continuing inland.
  Pier Avenue stops at the pedestrian plaza.
* [USGS 3DEP Los Angeles B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  supplied December 8, 2023 ground, wall and canopy returns.
  Reproject to UTM 11N and subtract 385288 E, 3768814 N. For the path
  fit, bin heights in 5 m sections at 20 cm lateral spacing. Estimate
  the raised seaward edge relative to the central pavement. Combine
  nearby sections with changes in surface colour to estimate the
  opposite edge. The fit respects the [city width
  limit](https://www.hermosabeach.gov/home/showpublisheddocument/11187/637001018228830000#page=9).
  Where the edge is ambiguous, interpolate from nearby sections.
  Opening widths and the pattern of paving joints are approximate.
* The pier footway crosses the path at station 1116.99 m.
  [Way 553179456](https://www.openstreetmap.org/way/553179456) points
  out to sea. The public point cloud supports a rail centre fit only
  to about 200 m along that line. Extend its bearing using the
  [engineering drawings](https://documents.coastal.ca.gov/reports/2022/8/Th6e/Th6e-8-2022-exhibits.pdf#page=7).
  The 1,140 ft pier starts 28 m beyond the crossing. The shaft is
  20 ft across and the 68 ft head is 50 ft across. A local height fit
  rises from 4.58 to 8.35 m NAVD88. Over water, subtract 0.75 m as a
  local approximation to mean sea level.
* The [permit report](https://documents.coastal.ca.gov/reports/2022/8/Th6e/Th6e-8-2022-report.pdf#page=9)
  gives 54 smaller and 81 larger supports. Its last row range ends
  at 37 in the prose. The drawings and the total of 135 both imply
  36 rows. Use 18 triples, 15 groups of four and three groups of seven.
  The light layout follows drawing ER-7. Positions of the two
  lower-power fixtures, pool widths, colour and January 2024 switch
  to the new fixtures are estimates. The ornamental lights in Pier
  Plaza are illustrations, separate from the road lighting inventory.
* Thirteen low clusters in the survey are interpreted as benches and
  two taller ones as cleaning stations. A [local fishing
  guide](https://kenjonesfishing.com/articles/hermosa-beach-pier/)
  confirms both amenities. The individual uses remain uncertain.
  Sixteen taller clusters give the palm crowns and approximate stem
  positions. See the [plaza survey](https://www.hermosabeach.gov/home/showpublisheddocument/11181/637001018228830000#page=16).
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  tiles `m_3311813_ne_11_060_20240506` and
  `m_3311805_se_11_060_20240506` supply the pavement tones.
  Take the median RGB in the middle 39% of each of 40 deck sections
  and in the two adjacent 19.5% bands, then convert to Rec. 709 luma.
  Limit the result to 160–216 and reduce the edge contrast to avoid
  baking in old shadows. The sun and weather set the displayed tones.
  The source imagery and raw returns stay outside Git.

## Replays and limits

Hermosa announced a [March 28 closure](https://www.hermosabeach.gov/Home/Components/News/News/1520/28)
for The Strand in 2020, then [reopened the path](https://www.hermosabeach.gov/Home/Components/News/News/2650/28?arch=1&npage=16)
on May 23. The county closure is applied to the pier from March 27
until [June 15](https://patch.com/california/venice/restrictions-loosen-los-angeles-county-beaches).
The [July weekend restrictions](https://www.hermosabeach.gov/Home/Components/News/News/2724/28)
also affect these replays. Other temporary restrictions and intermediate
construction layouts have incomplete coverage. The historical clock
reuses the surveyed street geometry.

Run `blood test --release --guard -k Hermosa -k "South Bay"`.
Check the opening and closing ramps, fixture counts, tidal classes,
pavement boundaries, two directions of travel, leash length, weather,
depth, motion and exact rewind. The [shared camera tests](../../web/la/check.cjs)
compare browser frames to the native game. The [gallery
list](../../tools/la-shots.txt) records each crop and playback rate.

## Light on the waterfront

On December 30, 2026 we compared 14 cameras at zoom 1.65 and 26.4
against the previous shoreline. The Pacific clocks on July 18 used
1784406300000, 1784430270000 and 1784435654000 UTC ms for daylight,
dusk and night. Each measurement covers the central 124 × 60 finished
characters on the public survey. The neighboring sample is the rest of
the centered 248 × 120 rectangle. Luma uses Rec. 709 weights on the
displayed 0–255 values. Saturation counts pixels with a channel spread
over 100.

| Near view | Mean before → after | Surrounding mean after | Contrast after, standard deviation | Saturated after |
| --- | ---: | ---: | ---: | ---: |
| The Strand at midday | 153.2 → 176.0 | 177.0 | 46.7 | 0% |
| Pier Plaza at dusk | 57.6 → 65.7 | 77.9 | 26.6 | 0% |
| Hennessey’s at night | 42.2 → 32.8 | 30.9 | 25.8 | 0.3% |
| 10th Street tower at night | 16.5 → 17.0 | 16.4 | 3.9 | 0% |
| Long Beach AquaBus at midday | 103.4 → 119.2 | 112.7 | 47.2 | 3.6% |
| Marina del Rey rocks at midday | 150.0 → 129.2 | 115.4 | 51.6 | 0% |

At wider zoom no mean changed by more than 2.2. Sixteen close views
changed by over eight. The largest shift was at 13th Street, where the
pale pedestrian paving replaces asphalt. The new mean of 164.2 sits
close to 161.1 in the neighboring area. The [red and yellow
AquaBus](AQUABUS.md) accounts for the concentrated colour at its berth.

One separate winter check at 1795059840000 UTC ms looks down at
[the illuminated ice](WINTER-VILLAGE.md). The ice and stall lamps
raise the crop mean from 48.5 to 102.4 while the surrounding mean reaches
54.9. The extra light follows the seasonal opening hours.
