# Morning board check at Hermosa Beach

[Carry the board](https://xberenguer.github.io/mini-world-blood/la/#view=1784393358940,-14993306,-21108598,24500) ·
[Turn it flat](https://xberenguer.github.io/mini-world-blood/la/#view=1784393364800,-14989894,-21115036,32000) ·
[Watch from the balcony](https://xberenguer.github.io/mini-world-blood/la/#view=1784406300000,-15003366,-21107633,32000) ·
[After dark](https://xberenguer.github.io/mini-world-blood/la/#view=1784437800000,-14995679,-21107050,20100)

Look just south of [Hermosa Pier](HERMOSA.md). A guard carries a yellow
board to the parked pickup, rolls it flat, kneels to check the grips
and walks back. Another guard crosses the upper balcony and stops to
look out to sea. The [10th Street tower](TENTH.md) is a separate stop.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784393355940,-14993306,-21108598,24500"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-hq-board.webp"><img src="../gallery/la-hq-board.gif" alt="A lifeguard brings a yellow rescue board out to the red pickup at the Hermosa yard."></picture></a>

Select a picture and press **Play**. Watch the guard roll the board
flat beside the truck. The lower view shows the same yard after dark.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784393364800,-14989894,-21115036,32000"><img src="../gallery/la-hq-flip.webp" alt="The yellow rescue board turns flat next to the pickup."></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784437800000,-14995679,-21107050,20100"><img src="../gallery/la-hq-night.webp" alt="Only the dim office bay and nearby pier approach lights remain after dark."></a>

## What the crew does

The [city directory](https://www.hermosabeach.gov/Home/Components/FacilityDirectory/FacilityDirectory/135/)
locates the County's Southern Section headquarters at 1201 The Strand.
A [city service study](https://www.hermosabeach.gov/home/showpublisheddocument/8838/637001018228830000#page=8)
describes year-round staffing. The County lists
[daylight beach coverage](https://beaches.lacounty.gov/hermosa-beach/).
Its [ocean lifeguard job specification](https://www.governmentjobs.com/careers/lacounty/classspecs/1064777)
includes rescue board checks when opening a tower.

The depot check is a simulation of that duty. Its location within the
yard, crew, binoculars, route and timing are estimates. A 50-second
sequence begins between 9:45 and 10 am Pacific. On July 18, 2026 it
begins at 9:49:13 am. Use a clear replay for the links above. The
outdoor scenes fade near dawn and sunset and stop in storms or rain.
The board stays inside in strong winds. The balcony can stay active
longer. These limits describe the animation. They give no indication
of actual safety coverage, emergencies or crew locations.

The [board dimensions](https://suntechrescue.com/en/producto/106-soft-rescue-board/)
come from a 3.20 × 0.64 × 0.13 m example. The vehicle uses the same
[County pickup model](BEACH-PATROL.md) as Playa. Equipment make, paint
and assignment to this station are illustrative.

## Survey fit

Use the [pier axes](HERMOSA.md) in metres. Station s increases seaward
and q is negative south of the pier. The building at s 55, q −10.2
projects to E −14996.824, N −21106.472. This is EPSG:32611 relative to
385288 E, 3768814 N. [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
identify the [lifeguard base](https://www.openstreetmap.org/way/439544597),
[operations point](https://www.openstreetmap.org/node/14106040578) and
[separate service building](https://www.openstreetmap.org/way/111204693)
in the December 30, 2026 07:57:48 UTC snapshot, ODbL.

The [USGS 3DEP B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
crossed this site on December 8, 2023 between 08:30 and 08:59 UTC.
Reproject the returns into the axes above, include lower bounds,
exclude upper bounds and group by elevation. The table lists the
median survey elevations before subtracting the apron level.

| Feature | s in m | q in m | Elevation filter in m | Returns | Median |
| --- | --- | --- | --- | ---: | ---: |
| Board path | 38.3 to 51.9 | −22.6 to −20.71 | All | 354 | 4.05 m |
| South deck | 48.4 to 61 | −17.45 to −15.95 | 7 to 7.39 | 193 | 7.24 m |
| Upper seaward deck | 60.45 to 62.55 | −14.8 to −5.24 | 10 to 10.50 | 116 | 10.25 m |
| Roof | 46.70 to 62.32 | −15.78 to −4.87 | 13 to 13.95 | 2,216 | 13.53 m |
| Roof unit | 51 to 54.55 | −10.05 to −8.2 | 14.95 to 15.50 | 68 | 15.26 m |
| Roof unit | 56 to 58.21 | −10.85 to −9.17 | 14.95 to 15.50 | 48 | 15.27 m |

The yard boundary follows low returns around s 55.23 and q −32.67.
An opening runs from s 40.90 to 45.19. Within the yard, the raised
cluster around s 51.5, q −19.25 fits a pickup with a lower bed and
hood. Relative lidar intensity separates the flat paving from the
sand. It guides modest differences between panels. Joints, rail
details, windows, finishes and night lighting are estimates.

The LAH1 building at byte 4242700 keeps its 9.6 m moving solar cast.
Only the surface gives way to the measured decks, eaves and roof
equipment, with a check on pack length, record offset, origin and
height. The adjacent service building retains its original depth.
The paving and pickup receive the same shadows as the beach.

## Replay checks

At 32× on the dry morning replay, advancing 1.237 seconds changed
6,036 samples in the affected portion of the central 120 × 60 character
crop. Seeking back restored the exact frame. After dark, the affected
area averaged 20.1 on a 0–255 luma scale, down from 40.2 with the
generic office windows. Adjacent unchanged samples averaged 23.7.
The new night scene keeps one dim office bay and the separate pier
lamps. At 1× the affected area averaged 23.3 and nearby samples 19.3.

The `LA Hermosa HQ` guards cover the footprint, board path, parked
vehicle clearance, yard opening, rain, wind, winter hours, depth and
printable-frame replay. A 48-frame dry run covered day, dusk and
night from 0.19× through 32×, including reversal and a hold.
