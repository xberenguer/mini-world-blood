# A noon opening at Tailgate Beach Club

<a href="gallery/readme-bay.webp"><img src="gallery/readme-bay.webp" alt="The pool grounds beside Four Seasons at Mandalay Bay"></a>

This June view locates the small pool by Four Seasons. Use the January replay below for the opening.

On **Monday, January 25, 2027**, look just below and left of the small freeform pool next to Four Seasons at Mandalay Bay. At pan `1666 1366`, follow a faint change from one character to its neighbor around screen position (1369, 807). The second walk goes the other way. The larger [Mandalay Bay Beach wave pool](MANDALAY.md) stays quiet in January.

## What is scheduled

Checked January 1, 2027 UTC. The [club's announcement](https://www.tailgatebeachclub.com/nutrl-ultimate-tailgate/) and [reservation listing](https://booketing.com/microsite/jtclique/event/133/40919405411/?eventcode=EVE4091940541100020270125) give noon doors for the poolside Ultimate Tailgate watch party. [MGM](https://mandalaybay.mgmresorts.com/en/nightlife/tailgate-beach-club.html) shows a special January 23–25 opening. Only the January 25 event supplies the date and time used here. Noon in Las Vegas is 20:00 UTC.

The [model](../src/tailgatedeck.blood) shows at most one guest at a time. The two walks, clothing, pace and 900 ms fades are estimates. The last fade ends the illustration. The venue gives no closing minute. No other day, annual repeat, attendance total, queue, swimming, screen content or stadium activity is inferred. Rain and storms suppress the walks as a visual precaution. The selected clock controls both walks on a replay or seek.

| Las Vegas time (PST) | Unix milliseconds | Clue |
| --- | ---: | --- |
| 11:59:59 | `1800907199000` | Quiet comparison |
| 12:00:00 | `1800907200000` | Published opening, fade begins at zero |
| 12:00:01 to 12:00:06 | `1800907201000` to `1800907206000` | Slate coat moves right across the deck |
| 12:00:07 | `1800907207000` | First walk has cleared |
| 12:01:56 | `1800907316000` | Second fade begins |
| 12:02:00 | `1800907320000` | Muted brown coat moving left |
| 12:02:04 | `1800907324000` | Last walk has cleared |
| January 26, 12:02 | `1800993720000` | No repeat |

## How the deck was located

The [MGM property map, page 2](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/bltd297e03f0042e0b7/mandalay-bay-hotel-property-map-casino.pdf#page=2) separates Tailgate from Moorea and the wave pool. The operator describes the [retained pools after the remodel](https://www.tailgatebeachclub.com/neon-vibra/) and shows the [outdoor deck and cabanas](https://www.tailgatebeachclub.com/private-events/). The [club pin](https://www.openstreetmap.org/node/13784004882) falls **inside** [pool 128158102](https://www.openstreetmap.org/way/128158102). The walk stays on the pale apron west of the water and clear of the [north](https://www.openstreetmap.org/way/364846555), [east](https://www.openstreetmap.org/way/364846556) and [south](https://www.openstreetmap.org/way/364846557) structures. Geometry from the December 26, 2026 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

The [USDA NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson) of May 16, 2024 (tile `m_3611563_ne_11_060_20240516`, 0.6 m samples) shows continuous pale paving. [USGS 3DEP lidar](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22) from July–August 2022 provides a separate height check. Both surveys predate the remodel. The party's temporary seating and exact walking route remain unknown. Recheck the deck if a newer survey or dated event layout shows furniture, barriers or overhead cover here.

The curve runs about 7.3 m from approximately (36.089422, -115.174836) to (36.089359, -115.174821). An independent check at 1 ms intervals found at least 3.79 m from the centerline to the mapped pool. Each of the 17 permitted foreground sample centers was over 2 m from that outline and over 13 m from those buildings. The district height projection also left these positions open. These are map clearances, with survey and registration uncertainty. Each foot and shoulder contribution is clipped before the shared 5 × 7 glyph fit. At most eight input positions change per frame. Color fitting can affect the rest of a touched character.

## Integration and replay checks

In [the shared view](../src/farview.blood), compute `let tailgate=tailgate_deck_view(p.south.dark,pan,t,clock)` beside the beach state. Include `tailgate.power==0` in the held-frame early return. Beside the beach draw, use `if tailgate.power>0 {tailgate_deck_draw(mut pix,mut prev,mut tiles,pan,tailgate)}`. The 8 × 6 local survey check only runs in view during a walk. It accepts the two checked south material exports. The optional urban night pass changes none of those samples. Unknown or missing coverage leaves the scene quiet.

The [focused tests](../src/tailgatedecktests.blood) cover the date, quiet interval, fades, weather, path, camera alignment, damage tracking and printable output. Run them with `blood test --release --guard -k "Tailgate"`. Use the [prepared maps](VALLEYWORK.md#download-prepared-data) for the two whole-cell crops below. Save each sequence separately because the numbered output names repeat.

```sh
./projector --mountain-sequence 1800907199000 1666 1366 37 250 1330 769 120 84
./projector --mountain-sequence 1800907315000 1666 1366 41 250 1330 769 120 84
```

Compare a fresh frame to a held frame at both ends of each walk and after seeking backward. Check adjacent pans `1667 1366`, `1666 1367`, `1667 1367` and the wave-pool camera `1664 1364`. The mark should fade naturally at wider zooms. A numerical check on the prepared daylight colors places the first walk in character columns 273 then 274, row 115, at the suggested camera. Verify that subtle change in the finished moving ASCII with the integrated lighting and weather.
