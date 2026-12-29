# Light on glass and water

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437930000,-400,-880"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rw-glass-night.webp?v=vegas1" alt="Light on the glass at Resorts World after sunset." width="310"></a>

Compare the illuminated panels with the glass beside them.

Look near the top of the Home view. The concave face at Wynn looks in
different directions along its length. Encore curves the other way.
The white roof of the gold tower and the two Resorts World video meshes
stay separate from the reflective panes. At the lake, compare a scheduled
Bellagio burst and a quiet minute with the same light.

The shared renderer uses the registered city, SUN1 and the local north
map when present. A missing or changed surface keeps its existing
exposure. The illustrated central Strip and its screen programs are
independent inputs. All reflections pass through the same 5 × 7 ASCII
fit as the rest of the scene.

## What travels along a ray

* The [orthographic camera](../src/lighttransport.blood) uses east, north
  and up in metres. [First hits](../src/beamtrace.blood) step from one
  height column boundary to the next. A nearer wall can cut off a lamp.
  The fronts of four registered towers trim the stepped height field.
  [Curved glazing](../src/paneground.blood) uses two circle fits to the
  2022 USGS laser returns. The gold tower has stepped south and west
  faces. [Resorts World](rwglass.md) uses its near footprint segments.
* [Water and glass](../src/reflectors.blood) have separate masks. Water
  needs a registered wet interior with no conflicting foreground.
  A known raised pool may use its own local elevation. The test heights
  for the Trump and Encore pools are 24.8 m and 3 m respectively.
  The remaining water uses local grade. Painted edges, ambiguous steps,
  roof markers, illuminated lettering and screens are excluded.
* [Paths](../src/raypaths.blood) store a location on the first visible
  surface. A second specular event requires a match to another registered
  surface in both position and elevation. The sky fills open upward rays.
  The three strongest visible area sources per sample use a finite shadow
  ray and a GGX distribution with Smith masking. Sources are inferred
  from peaks in the night plate. Their physical output, coating colors,
  roughness and local light heights are estimates.
* [Lighting](../src/raylayer.blood) follows the sun clock and cloud cover.
  Glass and water have distinct Fresnel coefficients. Three angular
  samples of the lake mix in linear light. [Illuminated spray](../src/jetreflection.blood)
  uses the same ballistic droplets and travelling wave slopes. Direct and
  reflected colors are collected before any pane is written, so one
  receiver cannot accidentally read another's completed result.

## Coverage and limits

This is CPU ray tracing on a height field with selected measured faces.
It cannot recover unseen backs of buildings, room interiors or all layers
under a deck. It is limited to two specular events and an estimated sky.
The camera looks steeply down, so open water mostly sees sky. It is
normal for a quiet lake to stay dark at night. There is no whole-city
path tracing, diffuse interreflection or measured light meter input.

Fixed geometry is prepared once. Up to 144 samples from a central receiver,
a visible source reads current traffic, room, facade and screen colors.
Distant and northern sources use registered day and night exposures.
A constant margin around a partial view keeps the source the same during
dragging. Calendar changes refresh direct sunlight with the shadow field.

## Evidence and rechecks

The registration uses [USGS 3DEP](https://www.usgs.gov/3d-elevation-program),
May 2024 USDA NAIP water controls, [Trump](https://enclos.com/project/trump-international-hotel-tower/),
[Wynn](https://enclos.com/project/wynn-las-vegas/),
[Encore](https://enclos.com/project/encore/) and
[Resorts World](https://enclos.com/project/resorts-world-las-vegas/)
facade descriptions. Footprint data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. See [moving shadows](SHADOWS.md) for the ground, roof and
solar references. Pool lighting and hotel occupancy are simulated.

For a matching native map, capture the Home view at 1798358482000 and
1798488000000 UTC milliseconds. Compare both against pans (−110, −140)
and (200, −252) on the same character grid. Include the northern view at
(−570, −882), a partial lake at (1540, 882), motion across each boundary,
and an evening with no jet display. Changing the clock or returning from
a wide view must not create a second copy of a reflected light.
