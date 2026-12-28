# Four hand cranks at Silverado Ranch Park

Try pan `6900 4400` on the Valley map. At 11 AM on February 24, 2026
look between the parking lot and the east edge of the baseball fields.
A turquoise jacket follows the path from upper left to lower right.
Watch for the pink hand moving in circles. The visitor tries a harp,
a treble clef box, a violin and a banjo. A few onlookers gather nearby.

Use public whole-cell crop `237 106 34 18` or `230 105 48 21` with
room for both illustrated credits. Start at `1771959600000` for 72
frames at 2,000 ms. For one complete turn at the harp, start at
`1771959610000` for 48 frames at 250 ms.

| Las Vegas time in 2026 | UTC milliseconds | Look for |
| --- | --- | --- |
| Feb 14 at 11 AM | 1771095600000 | The empty path |
| Feb 24 at 11:00:15.500 AM | 1771959615500 | The first crank near the lot |
| Feb 24 at 11:00:45.500 AM | 1771959645500 | The treble clef box |
| Feb 24 at 11:01:03 AM | 1771959663000 | A walk past the playground |
| Feb 24 at 11:01:33.500 AM | 1771959693500 | The orange violin |
| Feb 24 at 11:02:03.500 AM | 1771959723500 | The banjo beside the outfield |
| Mar 8 at 11:00:15.500 AM | 1772992815500 | A visitor after the spring clock change |
| Mar 31 at 11:10:15.500 AM | 1774980615500 | Four quiet stands |
| Apr 1 at 11 AM | 1775066400000 | Transfer day, path clear |

## A temporary exhibition

[Clark County's announcement](https://www.clarkcountynv.gov/news/021926-naft-harmonies-unveiling)
describes LeMonde Studio's four hand-powered instruments and gives
11 AM on February 24 for the unveiling. The [March committee report,
page 36](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A94a55837-a158-4558-92a6-5912e8bc4575/original/as/03-10-2026-CCPA-Committee-Minutes.pdf#page=36)
confirms installation at Silverado Ranch Park. The [May report,
page 67](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A406ccdb0-e6ab-4241-9044-302b3427be29/original/as/ccpa-committee-minutes-5-12-2026.pdf#page=67)
records the move to Pearson Community Center.

The [county itinerary](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/public_art/temporary-play-art)
lists February 15 to April 1, 2026 at Silverado and April 1 to
May 15 at Pearson. Neither lists a move time. This scene covers
Silverado through March 31 and leaves April 1 clear. It models only
the Silverado stop. It has no automatic annual repeat.

The model assumes the county's [usual 6 AM to 11 PM park hours](https://www.clarkcountynv.gov/government/departments/parks___recreation/parks___trails/rules-regulations)
for visitors. The stands remain in place overnight. Arrival and
removal fades take ten minutes at opening on February 15 and
before closing on March 31. The announced start anchors a simulated
gathering from 10:57 to 11:15 AM on February 24. Attendance, walking
route and hand movements are illustrative. No person is identified.
The four original ASCII silhouettes are silent.

## Locating the walk

The [county park locator](https://parkslocator.clarkcountynv.gov/Search/ParkDetail?parkId=16)
identifies the park at 9855 Gilespie Street. The [field map](https://www.clarkcountynv.gov/assets/documents/government/departments/parks___recreation/services/silverado-ranch-park.pdf)
places field one near the east parking area. The photographs in
the March report show parking, gravel, a paved curve by grass
and a yellow-capped outfield fence. They do not give coordinates.

The December 26, 2026 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
survey includes a [connector](https://www.openstreetmap.org/way/355755711)
between the [north lot](https://www.openstreetmap.org/way/428980007),
[playground](https://www.openstreetmap.org/way/428980012) and
[ballfield](https://www.openstreetmap.org/way/428980017). The
[USDA NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
in `m_3611563_se_11_060_20240516`, nominally 60 cm per sample,
supports this corridor. The exact four positions are estimates.
Recheck them if an installation plan or dated overview becomes
available. Public sources checked December 28, 2026.

On ordinary days, visitors arrive by repeatable five-minute draws.
Weekends, afternoon use, daylight and the existing [seasonal
temperature model](BREEZE.md) affect the chances. Rain and storms
reduce activity. The 141-second walk includes four 11-second pauses.
At each stop the hand completes five turns.

## Checks

Run `blood test --release --guard -k 'Silverado Harmonies'`.
The tests cover both ends of the installation, the transfer date
through the next midnight, spring daylight saving, leap day,
weather, walking speed, hand stops, clipped and odd cameras,
a rewind and the final ASCII pass. The local route check sampled
all 1,410 positions at 100 ms intervals. All centers and their
surrounding 5 by 5 neighborhoods lay over visible ground. Eight
survey patches match before and after sunlight correction.

Run `./projector --survey-check` on the public maps and
`./projector --ascii-check` with the matching illustrated plates.
Both checks include the harp, banjo and cleared path.
The local macOS release passed 1,601 guards, with two Linux-specific
tests skipped. Each ASCII check covered 421 frames. The updated
capture helper accepted both crops. The public release probe matched
120 cached and fresh frame pairs. Active foreground calls in the
last probe took 22 to 44 microseconds, excluding map registration,
the rest of the district and the final glyph fit. Times varied
during concurrent builds.
