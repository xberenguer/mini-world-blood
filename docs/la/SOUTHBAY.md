# South Bay street crossings

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784406021700,-14772813,-21138085,32000"><img src="../gallery/la-hermosa-turn.webp" alt="A driver turns past the striped crossing at 11th Street, Hermosa Beach."></a>

[Watch a driver leave Lot A](https://xberenguer.github.io/mini-world-blood/la/#view=1784405995000,-14846178,-21133661,23500)
in Hermosa Beach. Follow the car to
[the right turn on 11th](https://xberenguer.github.io/mini-world-blood/la/#view=1784406021700,-14772813,-21138085,32000).
The driver uses the western exit and signals while waiting at the zebra.
[Move forward to the waiting lines](https://xberenguer.github.io/mini-world-blood/la/#view=1784406043800,-14772813,-21138085,13700).
The first few vehicles brake, wait and pull away in sequence.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784405807500,-15748153,-18542284,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-manhattan-scramble.webp"><img src="../gallery/la-manhattan-scramble.gif" alt="Two groups take the diagonal crossings at Manhattan Beach Boulevard while cars wait."></picture></a>

A little farther north, [watch the Manhattan Beach scramble](https://xberenguer.github.io/mini-world-blood/la/#view=1784405807500,-15748153,-18542284,32000).
Vehicles in both directions wait while two groups use the diagonal
crossings. Compare with [the Boulevard phase](https://xberenguer.github.io/mini-world-blood/la/#view=1784405744000,-15748153,-18542284,23000).

## Which streets are covered

The public regional road pack has 58 links in the Hermosa test window
and 41 in the Manhattan Beach window. None belongs to its freeway
traffic pack. These short examples fill two of those gaps starting in
2024. They stay clear of The Strand, Pier Plaza and the pedestrian
end of Manhattan Beach Boulevard. With [local trips](LOCALTRIPS.md)
loaded, the separate street graph owns all pavement and motion here.
The example, including its signals and people, stands down to avoid
independent, conflicting movement clocks.

* At Hermosa Avenue, [11th Street](https://www.openstreetmap.org/way/340193913)
  connects to the [outbound](https://www.openstreetmap.org/way/116574119)
  and [inbound](https://www.openstreetmap.org/way/116574097) driveways.
  One car can follow the signed aisle, exit and southbound turn. The
  [two-part crossing with a refuge](https://www.openstreetmap.org/way/1334916451)
  and [short zebra](https://www.openstreetmap.org/way/1334916452) have
  separate walk opportunities.
* [Lot A](https://www.hermosabeach.gov/Home/Components/FacilityDirectory/FacilityDirectory/96/232)
  has 143 spaces. The city lists a twelve-hour limit and early morning
  sweep restrictions. The model samples 111 positions in five strips
  within the [lot outline](https://www.openstreetmap.org/way/116574099).
  The rows and angles are estimates from USDA NAIP, May 6, 2024.
  Simulated stays run for at most five hours between 6 am and 11 pm.
  Empty samples outside that period make no claim about overnight use.
  The departing car joins in the aisle. It has no assigned stall.
* The [Hermosa traffic study](https://www.hermosabeach.gov/home/showpublisheddocument/11175/637001018228830000#page=15)
  used August 2015 counts, adjusted to 2016. The peak direction at
  intersection 5 changes between weekday morning and evening.
  Saturday midday has substantial demand both ways. The model uses
  that pattern with a single representative stream per direction.
* At Manhattan Avenue, the [first](https://www.openstreetmap.org/way/1042010978)
  and [second](https://www.openstreetmap.org/way/1042010979) diagonals
  meet at the same point. Local reporting describes [the all-stop
  pedestrian phase](https://patch.com/california/manhattanbeach/scrambled-crosswalks-now-play-downtown-manhattan-beach)
  in 2020 and [the 2021 markings](https://patch.com/california/manhattanbeach/crossing-street-just-got-more-interesting-manhattan-beach).
  The blue markings here use simple bands. No city artwork is included.

Geometry © [OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright)
as of December 30, 2026 at 01:50:36 UTC. Distances are in UTM zone 11N.
The 84 and 100 second cycles, lamp placement, lane widths, curb finishes,
driver counts, pedestrian calls and vehicle mix are illustrative.
There is no feed of live phase, occupancy, foot traffic or closures.
Recheck the crossings and event restrictions before extending either route.

## Checks on December 30, 2026

Run `blood test --release --guard -k "LA South Bay"`. Four checks cover
turn continuity and parking, queue spacing and red-light clearance,
body separation through both phases at 50 ms intervals, clock selection,
depth, wet pavement, printable ASCII, zoom and local graph exclusion.
A 2.5 cm path sweep against county and OSM building outlines left at
least 3.52 m of vehicle and 1.11 m of walker clearance. The lot exit
cleared the parked sample by 1.26 m. These are model checks.

Final ASCII comparisons at zoom 32 used the same public 2 m ground
on 5e2aff09. Bright counts luma at least 220. Saturated counts a channel
span of at least 100.

| View | Mean luma before → after | Standard deviation | Bright | Saturated |
| --- | --- | --- | --- | --- |
| 11th by day | 139.91 → 141.67 | 61.30 → 56.17 | 18.84% → 15.50% | 0.000% → 0.019% |
| 11th at dusk | 54.27 → 52.81 | 26.31 → 26.35 | 0.181% → 0.185% | 0.301% → 0.308% |
| 11th at night | 38.34 → 34.17 | 26.07 → 26.36 | 0.355% → 0.358% | 0.803% → 0.808% |
| Manhattan by day | 129.12 → 131.12 | 61.09 → 60.42 | 15.80% → 15.96% | 0.491% → 0.492% |
| Manhattan at dusk | 66.21 → 66.78 | 31.42 → 31.44 | 0.376% → 0.380% | 1.109% → 1.110% |
| Manhattan at night | 50.96 → 50.99 | 32.12 → 32.22 | 0.606% → 0.608% | 2.006% → 2.008% |

Light roofs account for most of the daytime highlights. The wider
divided road replaces some pale ground in Hermosa. At night the
intersection averaged 24.94 between adjacent samples of 20.78 and
45.91. The road change alone left both tide crops intact. In the combined
release, the right edge also picks up the [10th Street tower](TENTH.md).
The lot enters the wider view.

For 120 moving-camera samples per view at zoom 32 the added ground
averaged 0.11–1.18 ms and the motion layer 0.012–0.056 ms. A held view
reuses its ground. Those timings cover these layers only.


On 2181ab06 all 286 selected checks passed with the new pier, Plaza,
Cyclery and road masks alongside the two signals. Four held views
changed with time and matched again on rewind. Eight zoom sweeps from
0.19 through 48 reproduced every corresponding frame in reverse.

## Optional street graph

A local trip can refer to an older regional road even where the
first block now shows a pedestrian street. For those trips the
renderer checks the six original LRS1 bytes, road class, position and
direction before painting the body or lamps. It hides parallel cars
on the reviewed sections only. A car returning to the same street
inland fades back over 6 m after clearing the end by 2.85 m.

The December 30 survey covers 48 regional records.

* In Hermosa Beach these are 20 links on The Strand, its
  [turn toward the steps](https://www.openstreetmap.org/way/34547387),
  [Pier Plaza](https://www.openstreetmap.org/way/545584978) and 21
  [street ends](../../src/lahermosaaccess.blood) tagged pedestrian or closed to motor vehicles.
* In Manhattan Beach these are three links on The Strand
  [south](https://www.openstreetmap.org/way/1452721131) and
  [north](https://www.openstreetmap.org/way/29195528) of the pier and
  the west ends of [11th](https://www.openstreetmap.org/way/13389724)
  and [13th](https://www.openstreetmap.org/way/1469589448).

The filter preserves perpendicular crossings. The four Hermosa access
lanes and the Manhattan pier parking approach stay open. This filter
changes visibility only. Route choice, trip timing and the admission
of local data remain unchanged. Recheck the exact records after a
regional road update.

Three additional South Bay tests include a generated 32 m LST1
segment through the real car renderer in both directions, by day
and night at zoom 1, 12 and 48. The car test fails with the filter
disconnected. The optional trip pack was unavailable for a full replay.
A separate sweep against the validated public road pack checked
18,784 samples on the mapped paths and their projections to the
regional lines, including perpendicular crossings. All matched.
On 10e6edbf with the filter included, 292 selected release checks passed.
