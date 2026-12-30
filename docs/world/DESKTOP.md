# One continuous Earth on the desktop

The desktop shares the map, clock and projection across the cities,
the Mojave and the globe. On macOS use [LV → Explore the world](../CAMERA.md#beyond-las-vegas-on-macos).
On Linux or Omarchy, pinch inward to pull away. Drag to
recenter, then spread two fingers over the place you want to approach.
The downtown LA area and Echo Park occupy only a portion of the basin.
Use Vegas Places to go straight to a surveyed landmark. Command + F3
flies to the Las Vegas Strip from the current view. The three cities
share the original Las Vegas angle and the standard 1× limit.

## Watch a takeoff

Start with the regional Vegas files, `earth.bin` and the [LA basin](../la/BASIN.md),
including the matching `la-basin.bin` and `la-regional-roads.bin`. The
simulation works offline. The named replay uses clear air on both
desktops. Normal LAX visits use available local weather.
Both Linux modes, `--city` and `--city-weather`, use the same
[simulated LAX departures](../../src/laxclock.blood). They follow a
historical hourly traffic pattern. The live Las Vegas aircraft feed
covers a different airport.

* On macOS choose **LV → Explore the world → Replay LAX takeoff · 24L**.
  Choose **Last Las Vegas view** to restore the previous camera and clock.
* On Omarchy select **Replay LAX takeoff · 24L** in Vegas Places or run
  `python3 tools/vegas_places.py --go 24L` with the updated desktop running.
  Choose **LAX** to return to the wide airport and resume your previous clock.

The first presented frame starts the last six seconds of the roll. The
A321neo lifts at 10:01:12.044 Pacific on December 29, 2026. It climbs about
44 m in eight seconds. At the normal airport view that much rise is only
about one and a half character rows. At 1× with the camera still centered
on the airport, the aircraft center leaves the frame about seven seconds
after liftoff. To watch at your own time, pan west along the northern
inner runway before zooming in. The replay holds a 1.60× camera farther
west so you can see the separation from the shadow.
The jet flies out of view and time keeps running. Repeat the command
to rewind. There is no automatic loop or camera tour.

<picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/atlas-lax-lift.webp"><img src="../gallery/atlas-lax-lift.gif" alt="Runway 24L at a fixed angle. The A321neo accelerates to the left and gains height as its ground shadow falls away."></picture>

The animation crops 26 full ASCII frames from 2.1 seconds before
liftoff to 15.4 seconds after. Each step spans 700 ms, shown at 7× speed.
These two 4.3× crops compare daylight and a separate predawn departure.
The day shadow fades with altitude. Direct sun casts no shadow at night.

![Daylight flight with a separate shadow on the airport surface](../gallery/atlas-lax-day.webp)
![Predawn aircraft lights without a sun shadow](../gallery/atlas-lax-night.webp)

Use `tools/gallery.sh render --atlas "$SURVEY" "$NEW_OUTPUT"` and
`tools/gallery.sh check --atlas` to repeat the crops. On macOS,
`./mini-world --atlas-menu-check` uses a hidden window to exercise the
actual menus, first presentation, takeoff and return. Include the
[Barcelona metro survey](../BARCELONA-METRO.md) for the Barcelona check.
With the [Mojave survey](ATLASTERRAIN.md#use-the-survey-offline) installed,
the command also visits three mountain locations at 1× in daylight.
It checks twelve printable frames in total and reports whether the 10 m
layer contributed at each stop. A compact installation without `mojave.bin`
checks the original nine frames. The command leaves the running wallpaper
and its menu alone.

## Inspecting Los Angeles and Barcelona

On Linux or Omarchy, prefix your usual wallpaper launch command with
`MINI_WORLD_CITY_INSPECTION=1` for a session. The starting camera stays
put. Select a surveyed destination, then spread two fingers or press
the zoom-in key to approach. Zoom reset returns to 1× over the same
point. Omit the variable on the next launch for the standard limit.

The [camera](../../src/planetdetail.blood) checks the installed survey.
The LA basin is required to inspect LAX. A central LA survey alone
allows inspection downtown. In Barcelona the installed city or metro
edition sets the boundary. Up to 32× is available at least 3.8 km
inside the boundary. The limit eases back to 1× as you move out.
Vegas, the Mojave and the rest of the world keep their 1× limit.
Magnification preserves the map's angle and exposes existing geometry.
It cannot add measurements beyond the source resolution.

The diagnostic `--atlas-views` command enables inspection explicitly.
Run this example in its own staging directory with the desktop and
city packs. It writes five printable ASCII frames. Camera height
3,007 m is 1×, 699 m is about 4.3×, 301 m is about 10× and 94 m
selects the 32× limit.

```sh
./mini-world --atlas-views \
  1798567272044 33948342 -118419774 699 \
  1798567287044 33947055 -118432339 699 \
  1798567287044 33947055 -118432339 301 \
  1798644662041 33941576 -118400224 94 \
  1798490400000 41387000 2170000 94
```

Compare the simulated departure from LAX runway 24L and its shadow
15 seconds later, then the same instant at higher magnification.
The last two cameras inspect an aircraft at LAX and central Barcelona.
The [camera tests](../../src/planetdetailtests.blood) cover the
default limit, point held under a pinch, cancellation, zoom reset,
survey edges and the return to Vegas.

## Returning to the Strip

From orbit or another region, Command + F3 and the Central Strip
destination share one animation. Translation and scale follow one
smooth curve. The route crosses the shorter longitude interval, including
at the date line. From street level across a long distance, the camera
pulls away to cross the intervening land. From maximum altitude it
only descends. Animation time comes from the display, independent of
the season and time of day. Each refresh can advance the trip by up to
48 milliseconds so a missed frame cannot swallow the descent.

A repeat press keeps the route in progress. A fresh drag, pinch,
destination or zoom request takes control. Last Vegas view still
restores the saved city view directly. Verify both actions from orbit,
the poles, Los Angeles and within the valley. Check the night exposure
as city lights resolve into individual sources, the heading during the
whole trip and the exact centre and 1× field on arrival.

## Checking the change in light over the valley

The smaller views sample the same registered night map used in the valley.
Three filtered copies retain the position and relative strength of the
Strip, individual neighborhoods and dark terrain. They overlap the
regional night measurements as the camera pulls away. Existing lamps
enter the exposure curve before daytime light, traffic and printable
characters. An absent regional map leaves the measurement underneath.
This is a visual exposure model. Pixel brightness does not measure lux.

The desktop proof uses the interactive geographic compositor, ground
cache and printable output with the selected UTC instant. Run it in a
private staging directory with the desktop maps, including the matching
region pair. It accepts up to 48 groups of UTC milliseconds, latitude
and longitude in millionths of a degree, and altitude in metres.

```sh
./mini-world --atlas-views \
  1798434000000 36119627 -115173984 78000 \
  1798434000000 36119627 -115173984 103999 \
  1798434000000 36119627 -115173984 104000 \
  1798434000000 36119627 -115173984 104001 \
  1798434000000 36119627 -115173984 220000 \
  1798434000000 36119627 -115173984 78000
cmp atlas-0.ppm atlas-5.ppm
```

Check the **same geographic areas** at each height. A screen rectangle
changes its ground footprint with every step. Compare a bright commercial
strip, housing, a park and an unlit ridge separately. Repeat at midday
and both sides of sunset. Compare matching source and input hashes across
hosts, including optional layers. Keep private captures out of Git.

## Registration and coverage

The shared local projection uses two oblique ground vectors. Their
determinant is 0.104025233969. Each working sample covers about
9.61 square metres at 1×. The same two ground vectors
set the viewing angle in every frame. A radial correction keeps the globe
circular at the horizon. It changes no bearing and preserves the scale at
the centre. Both gestures and rendering use that projection. The globe uses a
mean radius of 6,371,008.8 m. Altitude is a field-of-view parameter,
not an observed flight height. Camera registration uses the original
Strip affine, the regional WGS84 UTM zone 11 survey and the LA City
Hall origin. Road tests convert all 397 [Census points](MOJAVEROAD.md)
to geography and back. They test numerical alignment. They do not
establish lane or building accuracy along the route.

The [global layer](README.md) includes 12 historical NASA months and
a 2016 night composite. Its samples are about 15 km at the equator.
Zooming past available observations enlarges measured terrain. No
generated street grid fills gaps.

The [Mojave desktop setup](ATLASTERRAIN.md) covers 200 m seasons, 50 m
and 25 m surface detail and optional [10 m mountain shadows](ATLASTERRAIN.md#mountain-detail-at-desktop-zoom).
The [orbital zoom checks](ATLASGRID.md) cover the transition to the full globe.

The optional corridor.bin MJC1 edition is an independent five-byte
subset of the [Mojave fields](MOJAVEPACK.md). Use tools/pack_corridor.py
with the two registered GLO-90 and ESA WorldCover grids, the local
2025 VIIRS median grid, the published LA terrain and a new output path.
It stores only height, the two leading cover classes, their relative
weight and log-scaled radiance. It has no unverified seasonal codes.
All 9,216 overlapping LA samples must agree with the published terrain.
The byte digest for the radiance floats differs from the main survey.
This edition uses the same five months, verifies the quantized night
codes separately and does not substitute for the full MJV1 file.
The regional color cache updates from the selected sun in 30 s bins.
Aggregate light is attenuated close to the ground. Relative nighttime
brightness is estimated. See also the [LA credits](../la/SOURCES.md).

## Southwest at regional distances

The optional PAC2 zoom level spans the western United States and adjacent
areas. Its cells are one arcminute across, eight per axis in an EAR1
cell. The angular rectangle starts at global column 2752, row 2560 and
contains 2048 × 1536 cells. The desktop blends near the outside edges
and out toward orbit. The date selects colour before any solar shading.

NASA Earth Observatory, Reto Stöckli, [Blue Marble Next Generation base
maps](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/).
January, April, July and October 2004 give historical season colours.
These are composites, with no claims about current vegetation or snow.

This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/)
data produced by the Earth Observation Group, Payne Institute for Public
Policy, Colorado School of Mines. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Elvidge et al. 2017](https://doi.org/10.1080/01431161.2017.1342050).
The raw [Esri service](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer)
provided the 2025 Suomi NPP monthly observations for January through
October and December. November was unavailable. The local median retains
zeros. It has no cloud-count weighting. The display uses a logarithmic
response and suppresses dim background light. These regional measurements
describe combined outdoor light and cannot establish fixture positions.

Run tools/pack_pacific.py with the four pinned arrays, the independent
radiance.npy and an output file. The packer verifies the input hashes.
The renderer verifies header and CRC before use. If the pack is absent
or damaged the original Earth survey still works.

## Extra LA ground

The optional la-near.bin layer applies the existing material palette to
70.00406 km² adjoining the three detailed districts. It uses derived
two-metre classes from USDA Farm Production and Conservation Business
Center, Geospatial Enterprise Operations, [NAIP California imagery](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery)
acquired May 6, 2024. Ambiguous hard surfaces use neutral material.
The 35 samples without reliable near-infrared data keep the lower layer.
The packet excludes every registered district cell and carries no fixed
illumination, building geometry or traffic. Its outermost 256 m blend
into the regional terrain. Its SHA-256 is
515b6bce2043bb33df468546b436cdb76c5b9bac2bcbd4e979b1ba173f76be6f.
