# Bass Pro Shops south entrance

<a href="gallery/readme-silverton.webp"><img src="gallery/readme-silverton.webp" alt="The sidewalk along the south entrance of Bass Pro Shops"></a>

In the 12:03:27 Pacific replay, watch the approach to the doors near columns 276–277 in row 109.

One modeled shopper follows the store-side sidewalk, pauses on the paved
forecourt, approaches the entrance and walks back after an indoor interval.
The person has the same coat and pace on both legs. No vehicle, crossing,
queue, fixture or event is attached to the visit.

## Placement

East and north are nominal metres from `silver_origin`. Start at
(+9.9, −70.0) on [way 1374235971](https://www.openstreetmap.org/way/1374235971)
and follow it in reverse to node 12723974650. Take the east side of
[1374235970](https://www.openstreetmap.org/way/1374235970) as far as
[12723974645](https://www.openstreetmap.org/node/12723974645).
Keep clear of the marked crossing and the one-way
[frontage spur](https://www.openstreetmap.org/way/573692628).
Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The remaining bends approximate the paving in
[USDA NAIP 126221, 16 May 2024](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126221?f=pjson).
The [resort photograph](https://cdn.prod.website-files.com/61c26a9caf2ad746e4b810c0/6514f943b03677c18eb6ab95_In-Room%20Directory_Bass%20Pro%20Shops%20900x600.jpg)
and [roof contractor's views](https://commroof.com/portfolio/bass-pro-shops-at-silverton-casino/)
place the bridge on the south front. Fade at (+96.8, −138.4) about 2 m
short of [the footprint](https://www.openstreetmap.org/way/196508094).
The exact door and the path across the apron have no joined OSM entrance.
The pause at (+47.7, −136.3) is illustrative. The walk totals about 157 m.

## Schedule and rendering

Use [Silverton's store hours](https://silvertoncasino.com/hotel/bass-pro-shop-las-vegas/)
in Pacific time, 09:00–21:00 Monday through Saturday and 10:00–19:00 Sunday.
The [resort directory](https://resort.silvertoncasino.com/) starts Sunday an
hour earlier. The [store](https://stores.basspro.com/us/nv/las-vegas/8200-dean-martin-dr.html)
can publish extended or special hours. The model keeps the narrower window,
skips December 25 and stops at 17:00 on Thanksgiving, December 24 and 31
and January 1. These holiday limits are assumptions.

Each 20-minute interval allows at most one visit. The local date and
interval determine the coat, timing and whether to skip it altogether.
Each leg lasts 116–134 seconds including a roughly five-second pause.
Rain and storms fade activity to zero. These choices illustrate movement.
They do not measure attendance or track real shoppers.

After the Silverton foreground in `farview`, use the registered south
district and `SilverSite` with `bass_walk_visible(pan)`. The porch extends
past the lodge's east cutoff. Pass the selected date and `clock.now` through
`bass_walk_draw(mut pix,mut prev,mut tiles,site,pan,clock,t,level)`.
Two body samples use `silver_point`, the site mask, normal damage tracking
and the shared printable ASCII finish. Keep this route local to Las Vegas.
Other cities need their own evidence for access and hours.

## Replay

Use a dry sky, pan `4195,3805` and the closest normal view. Columns and
rows below start at zero. Times are Unix milliseconds.

| Replay | Pacific time | Look for |
|---|---|---|
| 1798401719000 | 2026-12-27 12:01:59 | West sidewalk near cell 264,109 |
| 1798401779000 | 2026-12-27 12:02:59 | Pause near 272,110 |
| 1798401807000 | 2026-12-27 12:03:27 | Approach near 276–277,109 |
| 1798402080000 | 2026-12-27 12:08:00 | Quiet while the shopper is inside |
| 1798402352000 | 2026-12-27 12:12:32 | Same place and coat, heading back |
| 1798423368368 | 2026-12-27 18:02:48 | Evening approach |
| 1798426947064 | 2026-12-27 19:02:27 | Sunday closed |
| 1798506183248 | 2026-12-28 17:03:03 | Weekday dusk pause |

Run the Bass Pro tests and the prepared projector ASCII check. Follow the
approach for several seconds. Compare holds, seeks and moving views on
both sides of scale 128/129 and at pan `5544,3805`. Check for a disappearing
porch, trails, roof overlap or a dot brighter than nearby figures. Include
a wet and a quiet comparison. The synthetic test alone cannot establish
visibility against the integrated ground.
