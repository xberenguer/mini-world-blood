# Play Art at Silverado Ranch Park

<a href="https://xberenguer.github.io/mini-world-blood/#view=1771959615225,6900,4400"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/silverado-cranks.webp?v=28q"><img src="https://xberenguer.github.io/mini-world-blood/gallery/silverado-cranks.gif?v=28q" alt="A visitor follows the park path between four hand-powered instruments in the February replay" width="620"></picture></a>

At 11 AM on February 24, 2026, follow the turquoise jacket beside the
east parking lot. The pink hand turns five times at each instrument.
Watch the [harp](https://xberenguer.github.io/mini-world-blood/#view=1771959615500,6900,4400), [treble clef](https://xberenguer.github.io/mini-world-blood/#view=1771959645500,6900,4400),
[violin](https://xberenguer.github.io/mini-world-blood/#view=1771959693500,6900,4400) and [banjo](https://xberenguer.github.io/mini-world-blood/#view=1771959723500,6900,4400) in order.
All four replays use camera `6900 4400`. The scene is silent.

Compare the [empty path on February 14](https://xberenguer.github.io/mini-world-blood/#view=1771095600000,6900,4400),
[morning after the clock change on March 8](https://xberenguer.github.io/mini-world-blood/#view=1772992815500,6900,4400),
[quiet stands on March 31](https://xberenguer.github.io/mini-world-blood/#view=1774980615500,6900,4400) and
[cleared path on April 1](https://xberenguer.github.io/mini-world-blood/#view=1775066400000,6900,4400).

## Dates and location

[Clark County](https://www.clarkcountynv.gov/news/021926-naft-harmonies-unveiling) announced the unveiling of
LeMonde Studio's four hand-powered instruments. Its
[March report, page 36](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A94a55837-a158-4558-92a6-5912e8bc4575/original/as/03-10-2026-CCPA-Committee-Minutes.pdf#page=36) confirms the installation.
The [itinerary](https://www.clarkcountynv.gov/government/departments/parks___recreation/services/public_art/temporary-play-art) lists February 15 to April 1
at Silverado and April 1 to May 15 at Pearson Community Center.
The [May report, page 67](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A406ccdb0-e6ab-4241-9044-302b3427be29/original/as/ccpa-committee-minutes-5-12-2026.pdf#page=67) records the move.
No transfer time was published. The [replay](../src/harmonies.blood)
leaves April 1 clear and never repeats the exhibition in later years.

The [park map](https://www.clarkcountynv.gov/assets/documents/government/departments/parks___recreation/services/silverado-ranch-park.pdf), county photos,
[OpenStreetMap connector](https://www.openstreetmap.org/way/355755711) and
[USDA imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) from May 2024 support the path
near the parking lot, playground and outfield. Stand positions are
estimates. The [renderer](../src/harmoniesink.blood) checks eight
survey patches before showing the installation.

The model uses [usual park hours](https://www.clarkcountynv.gov/government/departments/parks___recreation/parks___trails/rules-regulations) for
visitors, with a ten-minute installation fade at 6 AM on February 15
and removal fade before 11 PM on March 31. Other nights retain the
stands. Weather, daylight and the selected time affect visits. The
141-second walk, hand motions and February 24 gathering from 10:57
to 11:15 AM are illustrative. No attendance was measured.

Sources reviewed December 28, 2026. Recheck positions if an installation
plan becomes available. The [tests](../src/harmoniestests.blood) cover
the transfer, rain, sun direction, camera clipping and ASCII rewind.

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
available.

On ordinary days, visitors arrive by repeatable five-minute draws.
Weekends, afternoon use, daylight and the existing [seasonal
temperature model](BREEZE.md) affect the chances. Rain and storms
reduce activity. The 141-second walk includes four 11-second pauses.
At each stop the hand completes five turns.

## Checks for this integration

Use public whole-cell crop `237 106 34 18` or `230 105 48 21` with
room for both illustrated credits. Start at `1771959600000` for 72
frames at 2,000 ms. For the five turns at the harp, start at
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

Run `blood test --release --guard -k 'Silverado Harmonies'`. Check arrival
and removal, the April 1 transfer, a later year, the spring clock change,
rain, the walk and hand motion. On a held camera, seek from the harp to
the clear path and back. Compare the returned frame with a fresh start.
Repeat one pixel to the right and down.

Use `tools/gallery.sh survey MAPS` with a prepared public survey directory
and `./projector --ascii-check` with the matching illustrated city. The
camera list includes the harp, banjo and cleared path. Confirm that the
hand turns and each stop remains legible on desktop and web before
marking [desktop replay D180](EVENTS.md#two-park-dates-and-three-regional-details)
as reviewed.
