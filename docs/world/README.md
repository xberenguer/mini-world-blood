# Earth and the first two cities

**[Open Earth](https://xberenguer.github.io/mini-world-blood/earth/)** · [Download Earth.html](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Earth.html) · [Global relief and coastlines](RELIEF.md) · [50 m terrain](EARTHBANDS.md) · [Weather replays](WEATHER.md) · [Noon shadows and eclipses](SOLARALIGNMENT.md)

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

## Explore the Mojave offline

**[Download the 10 m terrain ZIP (793 MB)](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/Mojave-10m.zip)** · [Six matched views](MOJAVE10.md#three-views-away-from-the-highway) · [Release and checksums](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-ten-20261230)

Extract the ZIP and open `Choose.html` in a desktop browser. Click
**Open survey files**, enter `Terrain` and select all 246 files at once.
Choose **Panamint Range** in daylight. In **Layers & info**, switch
**10 m terrain** off and on to compare the shadows at the same zoom.
The [measured ground colour](MOJAVECOVER.md) stays at 25 m spacing.

For a smaller download, [Regional.html (71 MB)](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/Regional.html)
opens directly with [50 m relief](MOJAVERELIEF.md) and [seven road traces](MOJAVENETWORK.md).
Try Charleston Peak or Telescope Peak. The [10 m setup](MOJAVE10.md#open-the-regional-viewer)
uses extra local files. The [native desktop](ATLASTERRAIN.md#mountain-detail-at-desktop-zoom)
reads the same sections at close zoom. The hosted Earth page and
the I-15 drive each load their own layers.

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

The regional viewer can also load [historical weather](MOJAVEMATERIAL.md#compare-the-same-place-offline)
separately. Compare two February afternoons in Los Angeles or look at
the salt bed at Bristol Dry Lake. The [25 m terrain](MOJAVE25.md) covers
the survey at close range and [broader slopes and ground colour](MOJAVEMIDDLE.md)
remain visible as you zoom out.

With [all three survey files](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-regional-20261229) in the current directory, use these examples for the surrounding roads, the long route through Kelso and a position 176,124 m from its start.

```sh
./projector --mojave-view 1798480800000 617169 4014930 25 --roads
./projector --mojave-view 1798480800000 512000 3886000 300 --path 7
./projector --mojave-view 1798480800000 512000 3886000 35 --path 7 176124
```

To build the offline viewer, run the following from a checkout with the normal Blood web tools installed. Use a new output directory and the matching files from the release.

```sh
bash web/mojave/build.sh "$out/atlas.wasm"
python3 -BS web/mojave/assemble.py "$out/atlas.wasm" "$out/Regional.html" \
  --survey "$maps/mojave.bin" --relief "$maps/mojave-relief.bin" \
  --network "$maps/mojave-network.bin"
node tests/mojave.cjs "$out/Regional.html"
```

The [regional view](MOJAVEPACK.md) uses UTM 11N easting, northing and
metres per sample. Its [I-15 route](MOJAVEROAD.md) follows the centre of the
corridor for 432.981 km. The [solar calculation](MOJAVESUN.md) uses grid
convergence in this region. Daylight in one part of the map can differ
from another. Both city and global calculations use the same ephemeris.

## Connect the valleys, passes and roads between the two cities

The long-term goal is a continuous landscape where a traveler can leave
I-15, cross another valley and reach the same city. Track terrain, road
connectivity and drivable simulation separately. The existing
[Flamingo to City Hall drive](DRIVE.md) covers 427.324 km. Its measured
carriageway, lane profile and dated closures remain the reference drive.

| Step | Work | How to tell it works |
| --- | --- | --- |
| 1. Widen the terrain | Use the [regional survey](MOJAVEPACK.md) as a fixed 384 × 320 km frame. Extend 50 m relief across its entire footprint. Keep the 8 m drive survey at close range. | Compare heights, shadows, ridges and washes far from I-15. Test old and new survey files, tile joins, dawn, dusk and a pan back to the same place. |
| 2. Join the roads | Connect primary highways, secondary roads and mapped ramps from the three counties. Preserve real endpoints, grade separations and breaks in coverage. | Count disconnected sections. A line crossing another on screen cannot create a junction by itself. |
| 3. Demonstrate alternatives | Trace distinct connected itineraries through verified junctions. Allow selecting a road and following its distance in either direction. | Recompute the chain and length. Inspect the overlaps and actual changes of highway. Reject disconnected stops. Describe these as map traces while directions and turns are unknown. |
| 4. Make each route drivable | Verify each carriageway, ramp, crossing level, permitted turns, closure period and road profile. Add detailed ground strips around accepted roads. | Run the same vehicle continuously from an origin to a destination, in each supported direction. Check merges, waits, time jumps, replay, return trips and road closures. |
| 5. Fill out the region | Work outwards to local connectors, town streets and trailheads. Add drainage, rock, vegetation, land use, buildings, night lights and activity from dated evidence. | Check coverage by area and connected road length. Compare the same camera across seasons and weather. Retest Linux, macOS and the browser as each layer lands. |

The regional viewer now supports steps 1–3 with 50 m relief, 10,436.1 km of mapped edges and seven comparison paths. The 319 separate components include roads clipped at survey boundaries. For step 4, [follow the 5.39 km Baker Boulevard branch](BAKER.md#follow-the-boulevard) inside the existing detailed ground survey. The car stays on I-15 while the camera follows the surveyed ramps. Resolve the split and merge positions, lane choices and intersection controls before diverting traffic. Next, check the Foothill Freeway and I-605, the National Trails Highway through Helendale, and I-215 through San Bernardino. Confirm ramp direction and turns before moving a simulated car onto any of them.

Use one clock and geographic reference across the region. Load detail
near the camera, keep the existing offline view working and preserve
manual navigation. The [regional itinerary](MOJAVEROAD.md) and a simulated
car have different starting points. A highway line alone cannot establish
whether a turn is possible, a road is open or a street is safe to travel.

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
