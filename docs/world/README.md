# Earth and the first two cities

**[Open Earth](https://xberenguer.github.io/mini-world-blood/earth/)** · [Download Earth.html](https://github.com/xberenguer/mini-world-blood/releases/download/weather-trails-20261229/Earth.html) · [Weather replays](WEATHER.md)

| February 5 at 21:56 UTC | February 12 at 21:56 UTC |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35000000,-117000000,11700000,1"><img src="../gallery/weather-earth-storm.webp" alt="Storm over the eastern Pacific and Southern California at 21:56 UTC" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,35000000,-117000000,11700000,1"><img src="../gallery/weather-earth-clear.webp" alt="More of Southern California visible at the same hour one week later" width="100%"></a> |

The camera holds a point on the ground. The sun moves with the selected
UTC time. The first native globe uses the same 512 × 238 printable ASCII
cells as the city. The controls below make reproducible stills without
opening a window or moving the desktop.

[Drive the connected road from the Las Vegas Strip to Los Angeles](DRIVE.md).
The separate drive follows a single car through Jean, Primm and Cajon Pass,
then along I-10 and US 101 to City Hall.

## Native checks

Build `projector.main` with the normal [project instructions](../../README.md).
Run the binary from your local data directory. The globe needs `earth.bin`,
and the closer regional check uses `mojave.bin`.

```sh
./projector --earth-view 1783105200000 34053762 -118242921 11700000
./projector --earth-view 1783128600000 34053762 -118242921 11700000
./projector --earth-view 1783148400000 34053762 -118242921 11700000
./projector --mojave-view 1798488000000 512000 3872000 300 --route
```

Earth takes milliseconds since the Unix epoch, latitude and longitude
in signed millionths of a degree, then metres above the sphere. Each call
replaces `earth.ppm` after verifying every glyph. In the examples the camera
stays over Los Angeles from daylight into the night. Try either pole or the
date line. A ray that misses the planet leaves the camera where it was.

[Explore the passes offline](https://github.com/xberenguer/mini-world-blood/releases/download/weather-days-20261229/Regional.html).
The [50 m relief survey](MOJAVERELIEF.md) shows gullies and ridges
along the drive. Select Cajon, Halloran or Jean to compare slopes.

The [regional view](MOJAVEPACK.md) uses UTM 11N easting, northing and
metres per sample. Its [I-15 route](MOJAVEROAD.md) follows the centre of the
corridor for 432.981 km. The [solar calculation](MOJAVESUN.md) uses grid
convergence in this region. Daylight in one part of the map can differ
from another. Both city and global calculations use the same ephemeris.

## Rebuild the coarse global survey

Put the 15 files named in [the input manifest](../../tools/earth_inputs.txt)
in a directory outside the checkout. The last path component is the file
name. Run these commands with NumPy and Pillow with JPEG 2000 support.

```sh
python3 tools/test_pack_earth.py
python3 tools/pack_earth.py INPUT_DIRECTORY /path/to/earth.bin
```

The first build produced 58,321,092 bytes. Its SHA-256 was
`2223e7be369e238236784b788d32647ed043c267392083432203b13405510d48`.
The decoder checks the EAR1 header, exact length and trailing CRC32C.
No local files, screenshots, survey grids or wallpaper bytes are in Git.

* The 12 monthly colour measurements come from NASA's [Blue Marble Next
  Generation](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/)
  base maps for 2004. A single weighted palette keeps the months comparable.
* Warm settlement lights are estimated from NASA's [Black Marble
  2016](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)
  composite. This is historical coverage. Fires, current power use and
  live clouds are outside this layer.
* Land and seafloor elevation come from [GMT Earth Relief](https://www.generic-mapping-tools.org/remote-datasets/earth-relief.html)
  at four arc minutes, SRTM15+ V2.7, [Tozer et al. (2019)](https://doi.org/10.1029/2019EA000658).
  Heights are aggregated to eight arc minutes. Broad slopes are exaggerated
  sixfold for lighting. The globe's silhouette remains spherical.

## Handoff

The first fixed frames exercise the globe, poles, date line and regional
view. At this milestone the global chart has one sample per eight arc minutes,
about 15 km at the equator. Zooming into the chart alone cannot reveal streets.
The [Los Angeles viewer](../la/README.md) adds three detailed districts
and regional coverage. The [road and lighting survey](../../tools/terrain/LA_ROADS.md)
and [Angels Flight](../la/ANGELSFLIGHT.md) register against City Hall.

The public viewers have separate cameras. The [Linux wallpaper](DESKTOP.md)
holds one geographic focus across the globe, the Mojave and both cities.
Check pan, transitions, time, restart and web parity. At the southern
Las Vegas boundary, repeat the [Jean road checks](JEAN.md#release-checks).

Keep simulation, shading, geographic projection and the final glyph pass
in shared Blood. Keep each viewer anchored until its user moves it. Share
code and verified public survey instructions through GitHub. Each installation
can load permitted personal artwork locally. Never publish private map
layers, captures of them, session state or keys.
