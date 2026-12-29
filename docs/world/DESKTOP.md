# One continuous Earth on the Linux wallpaper

The desktop uses one geographic focus and the same clock through both
city views, the Mojave and the globe. Pinch inward to pull away. Drag to
recenter, then spread two fingers over the place you want to approach.
The downtown LA area and Echo Park occupy only a portion of the basin.
Use Vegas Places to go straight to a surveyed landmark. Command + F3
returns to the Las Vegas Strip. The closest city view always uses the
Las Vegas projection. The upstream diagnostic commands retain their
original scales for inspecting survey data.

## Registration and coverage

The shared local projection uses two oblique ground vectors. Their
determinant is 0.104025233969. Each working sample covers about
9.61 square metres at the closest scale. As the view turns north, its
basis changes continuously with unit relative area. The globe uses a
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
