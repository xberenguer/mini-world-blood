# Width and overhead checks for the I15B drive

[The shared tables](../../src/tripaxes.blood) use metres along the
[Flamingo to Broadway path](I15ROUTE.md). The road data include
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The June 20, 2025 [National Bridge Inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0)
from FHWA and USDOT/BTS supplies deck dimensions. The numerical tables
are illustrative. They omit many short changes and crossings.

## Lanes and speed context

`trip_lane_count(metres)` reads 45 ordered breakpoints, taking the
outgoing count at each transition. It describes one mapped carriageway,
including some auxiliary lanes. N Broadway has one axis for both directions
so its five lanes describe the whole road. A 3.66 m nominal freeway lane
follows [Caltrans design guidance](https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-dec-2020-changes-a11y.pdf#page=1).
Lane lengths, shoulders and widths vary. A 3.3 m city lane is a modeling
choice. These counts are independent of traffic volumes.

For the highway check, query [Overpass](https://overpass-api.de/) for
`highway=motorway` and `motorway_link` ways with geometry, plus bridges
in a 160 m buffer on each side of the drive. The four sections overlap
at their boundaries. The source dates below are December 29, 2026 UTC.

| Drive metres | Area | OSM base |
| --- | --- | --- |
| 0–63,000 | Vegas | 08:15:49 |
| 62,000–248,000 | Desert | 09:35:05 |
| 247,000–358,500 | Cajon | 08:15:49 |
| 357,500–end | LA | 09:35:05 |

Sample every 5 m starting at 2.5 m. Use the normalized tangent between
adjacent samples. Within 40 m choose the eligible directed segment
minimizing distance in metres plus 48 times one minus the direction
dot product. Require a dot product above 0.75. Match an exact I 15,
I 10 or US 101 reference among aliases. The downtown branch includes
the US 99 historic alignment signed for Los Angeles. Keep links on ramp
stages. Exclude separately tagged truck and express roadways. All 84,886
mainline samples on stages 2, 4 and 5 found a match. Their largest
distances from the mapped axes were 13.96, 12.27 and 4.20 m respectively.

Use dominant `lanes` values for consecutive freeway runs. Mainline groups
minimize mismatched length with an 800 m penalty per change. Retain the
short plaza, ramp and downtown changes explicitly. The following three
uninterrupted two-lane desert runs total 117,660 m. All 88 ways in these
runs have `lanes=2`.

| First metre | End exclusive | Way count | First and last OSM ways |
| ---: | ---: | ---: | --- |
| 88,285 | 110,700 | 20 | 119371582 to 85756722 |
| 140,330 | 170,230 | 30 | 119371564 to 35777590 |
| 176,425 | 241,770 | 38 | 93698048 to 674653748 |

Separate freight and passenger paths near Mt. Pass. At 73,162 m the
profile models only the chosen inspection lane. It restores three lanes
after the booth at 73,355 m. The Flamingo left pocket uses way 27831413.
The Spring exit has no full lane count. Model one lane approaching the
ramp end and two right turns on 405183748. W Arcadia uses two then
three lanes at the bridge. N Broadway uses 607788624 and 186076371.

The table below records speed context in mph from `maxspeed`, rounded
to the survey interval. Speeds for the driver, turns, merges, truck
movement and inspection delays are simulated. Local signs and active
restrictions can differ.

| From metre | Context |
| ---: | --- |
| 0 | W Flamingo 35, changing to 45 at about 506 m |
| 865 | Entrance ramp, no speed tag |
| 1,343 | I-15 south 65 |
| 21,020 | 70 |
| 73,160 | Inspection lane 35 |
| 73,530 | 70 |
| 74,525 | 55 |
| 75,625 | 70 |
| 348,715 | 65 |
| 359,491 | Ontario connector, no speed tag |
| 360,178 | I-10 west and downtown branch 65 |
| 424,975 | US 101 north 55 |
| 426,466 | Exit and local context, W Arcadia 25 |

## Selected overhead crossings

Each `TripSpan` references the **lower** road by route distance. Project
the listed OSM bridge ways into EPSG:32611. Intersect their axes with
the drive and measure the bridge tangent using up to 5 m on either side.
For a divided crossing, average the two distances and align the tangents
before averaging and normalizing. Only use spans above the route layer.
At the Ontario interchange, the N15 to W10 flyover spans the drive
twice on layer 3. At Arcadia use the drive's exact crossing at 426,527.53 m,
1.44 m beyond the projected OSM intersection. Keep the upper visit at
426,779.86 m clear. The local axis points along the bridge at that visit.

Match structure numbers to NBI field 008 and use deck width 052 in
metres. The Tropicana approaches reflect newer mapping so their widths
are estimates. Haven combines the paired 20.1 m decks. Arcadia uses
an estimated 14 m over the exit. The NBI reference point can fall on
another part of a long bridge. Actual placement follows the mapped road
axes. These are selected crossings, without surveyed deck heights.

`de,dn` describes the upper axis. `width` is normal to it. `reach`
is the modeled distance to redraw on each side **along** that axis.
Provide at least 24 m and enough to cover the lower road's half width,
4 m at the verge and the skew of the deck corners. Run
`tools/check_i15_route.sh /tmp/i15-route.bin` to check those margins for
all 66 crossings, including the repeated Arcadia position.

| Metre | Crossing | OSM way IDs | NBI 008 | Deck m |
| ---: | --- | --- | --- | ---: |
| 1630.79 | Harmon | 174448878, 624320278 | H2263 | 26.1 |
| 2448.40 | Tropicana | 1355642931, 1452953949 | estimate | 54.0 |
| 2503.81 | Tropicana flyover | 27831314 | estimate | 10.7 |
| 3256.44 | Hacienda | 172996095 | H2092 | 24.9 |
| 4086.38 | Russell | 309854184, 309854182 | I1940 | 42.7 |
| 5755.25 | Sunset | 310300004, 643975305 | H2915 | 17.9 |
| 7296.94 | Warm Springs | 145644461, 549655316 | H 788 | 28.7 |
| 12175.80 | Silverado Ranch | 39476290, 39476296 | I2802 | 43.9 |
| 13732.34 | Cactus | 610426293, 197210193 | I2991 | 40.2 |
| 70414.37 | Yates Well | 1312515276 | 54 0542 | 10.4 |
| 78353.39 | Nipton | 172566661 | 54 0612 | 10.4 |
| 86352.71 | Bailey | 25542379 | 54 0613 | 10.4 |
| 100408.55 | Cima | 172566662 | 54 0363 | 10.4 |
| 111925.76 | Halloran Summit | 25516346 | 54 0347 | 10.4 |
| 121521.57 | Halloran Springs | 172566619 | 54 0338 | 10.4 |
| 142279.20 | Baker SR 127 | 25507109 | 54 0610 | 10.4 |
| 152573.86 | Zzyzx | 172691756 | 54 0398 | 10.4 |
| 162156.35 | Rasor | 172691750 | 54 0391 | 10.4 |
| 168274.39 | Basin | 172691741 | 54 0383 | 10.4 |
| 182487.41 | Afton Canyon | 172739795 | 54 0364 | 10.4 |
| 195297.46 | Field | 172739801 | 54 0640 | 10.4 |
| 201957.03 | Alvord Mountain | 172734180 | 54 0635 | 10.4 |
| 206904.39 | Harvard | 172734207 | 54 0634 | 10.4 |
| 219652.17 | Minneola | 172734210 | 54 0632 | 10.4 |
| 223030.38 | East Yermo | 172734212 | 54 0631 | 13.0 |
| 241219.89 | Riverside | 26751299 | 54 0547 | 12.2 |
| 242269.36 | I-40 west | 172444064 | 54 1175L | 13.0 |
| 242722.02 | Muriel | 174411619 | 54 1174 | 14.6 |
| 243700.26 | Barstow SR 247 | 35776766 | 54 1173 | 26.1 |
| 295376.04 | Roy Rogers | 35772695 | 54 1118 | 26.8 |
| 296872.53 | Palmdale SR 18 | 35772624 | 54 0470 | 26.8 |
| 301553.69 | Bear Valley | 35769662 | 54 0625 | 30.5 |
| 310028.53 | Joshua | 35742474 | 54 0666 | 10.4 |
| 310827.48 | N15 to N395 | 26427097 | 54 0665G | 10.4 |
| 313150.04 | Ranchero | 693608577, 437695185 | 54 1285 | 42.5 |
| 325270.43 | Cajon SR 138 | 35742116 | 54 0778 | 17.7 |
| 350184.94 | W210 to S15 | 35345167 | 54 0961F | 13.0 |
| 350507.10 | SR 210 | 35345158, 35345160 | 54 0961 | 61.0 |
| 350745.80 | E210 to N15 | 35345169 | 54 0966G | 11.6 |
| 359759.30 | Ontario flyover A | 35104909 | 54 0908G | 11.6 |
| 359881.37 | Ontario flyover B | 35104904 | 54 0908G | 11.6 |
| 360963.84 | Milliken | 37060756 | 54 0539 | 42.6 |
| 362592.90 | Haven | 37060765, 61866402 | estimate | 40.2 |
| 364210.78 | Archibald | 402936010, 1216025339 | 54 1166 | 53.9 |
| 370148.10 | Euclid SR 83 | 38218364, 38218361 | 54 1348 | 51.1 |
| 382279.16 | Dudley | 34398388 | 53 0851 | 20.1 |
| 385068.72 | SR 71 west | 156942951 | 53 1999L | 12.5 |
| 385071.82 | SR 71 east | 156942990 | 53 1999R | 12.5 |
| 385094.60 | SR 57 | 172601757, 156942957 | 53 2003 | 37.8 |
| 385122.01 | E10 to N57 | 156943005 | 53 2004G | 10.4 |
| 392233.41 | Barranca | 1213006516, 402424407 | 53 1303 | 32.9 |
| 401536.48 | Baldwin Park | 39495748 | 53 3026 | 21.8 |
| 403263.64 | I-605 | 28901332, 28314174 | 53 1632 | 35.4 |
| 414266.10 | Almansor | 13400369 | 53 0650 | 13.0 |
| 418686.72 | I-10 busway | 24706670 | 53 2541L | 8.5 |
| 419022.94 | I-710 north | 31549615 | 53 1445R | 16.7 |
| 419047.05 | I-710 south | 31549644 | 53 1445L | 17.9 |
| 420850.75 | Herbert | 181425659 | 53 0643 | 25.6 |
| 422701.90 | Soto | 518080098, 185887397 | 53 0133 | 29.3 |
| 423575.80 | State | 1331431307 | 53 1328 | 17.1 |
| 423785.90 | I-5 | 148252604, 29687770 | 53 1316 | 47.9 |
| 426092.55 | Alameda | 186220856 | 53 0782 | 30.2 |
| 426253.55 | Los Angeles | 186076369 | 53 0629 | 30.5 |
| 426357.59 | Main | 29042889 | 53 0628 | 28.3 |
| 426483.05 | Spring | 148385464 | 53 0627 | 30.5 |
| 426527.53 | Arcadia | 148385367 | estimate | 14.0 |
