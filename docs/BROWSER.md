# Las Vegas in your browser

[Open the city](https://xberenguer.github.io/mini-world-blood/). It starts on the central Strip at Las Vegas local time, even if your device is in another time zone.

| To | Use |
| --- | --- |
| Move | Click toward a side, drag, swipe or use the arrow keys |
| Return to the central Strip | The target button or Home |
| Pick a spot or start a tour | Destinations |
| Stop a tour | Move the map or press Space |
| Move one minute | Tap a time arrow or press − or + |
| Speed up | Hold a time arrow, then release |
| Set a time | The clock between the arrows |
| Return to the present | Now or 0 |

## What runs locally

The renderer, city, camera and clock are written in Blood. A worker runs the compiled WebAssembly. JavaScript delivers browser events, reads files you choose and presents the finished 2560 × 1664 frames. The desktop and browser can show the same frame given the same version, time, map, observations and simulation state.

The public release runs a local simulation. It does not stream anyone’s desktop, publicize flight or bus reports, share a save or request your location. An animated Sphere show is simulated unless you select a supported local pack. The [desktop live mode](../DATA.md) can have different traffic and weather. Closing the page forgets your file selection.

Open **?** to select the matching `strip.png` and `margins.png` from [desktop preparation](../README.md#las-vegas) together. Only use artwork you have permission to use. Your browser reads both locally. The default public map needs no personal files.

The initial Strip download is about 23 MB of compressed map data plus the program. Downtown adds about 39 MB. Exploring the outer valley adds about 53 MB. A current browser with WebAssembly SIMD and gzip decompression is required.

### Local screens

Under **?**, the Sphere accepts a [local motion pack](SPHERE.md) up to 64 MiB. Each Resorts World tower accepts its own [local wall pack](rwglass.md) up to 32 MiB. Select `rwwest.bin` and `rweast.bin` separately or together. A file for the wrong wall or a damaged clip leaves the previous display intact. Both towers follow the same Las Vegas clock as the rest of the city. The files stay in memory on your device until you close or reload the page.

## Publishing a build

The [first release](https://github.com/xberenguer/mini-world-blood/tree/da77ae6dca1bef66610c811ec9ecf9e1fe441442/web) includes the browser bridge, controls and Linux build instructions in source form. Development continues on [the browser branch](https://github.com/xberenguer/mini-world-blood/tree/codex/browser-city/web). Each release selects a full tested commit so a newer desktop branch does not change what visitors see until it has been checked.

With Blood 0.0.22, Clang, LLD and Binaryen 133 on Linux, check out the desired browser revision and run these commands at the repository root.

```sh
site=$(mktemp -d)
web/build.sh "$site"
web/maps.sh "$site"
python3 -m http.server 8080 --bind 127.0.0.1 --directory "$site"
```

Visit the local site. Test a stationary scene, both directions of motion, the clock, the map extensions, a narrow screen and a reload. Run the [manual Pages release](https://github.com/xberenguer/mini-world-blood/actions/workflows/vegas-pages.yml) from main with that full commit ID. It builds on a clean Linux runner, checks the Wasm imports and publishes only the host, program and public data. Check the deployed page before announcing an update.

## Map and lighting credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [survey build](https://github.com/xberenguer/mini-world-blood/blob/da77ae6dca1bef66610c811ec9ecf9e1fe441442/web/maps.sh) verifies the [December 26 Nevada extract](https://download.geofabrik.de/north-america/us/nevada-261226.osm.pbf) from Geofabrik, then projects the south, north and valley layers and their solar companion. An identical local extract can be passed via an absolute `PBF` path. No desktop wallpaper is used to build these layers.

This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Elvidge et al., 2017](https://doi.org/10.1080/01431161.2017.1342050). The [lighting model](NORTH.md) interpolates medians of five 2025 monthly radiance composites to guide simulated street lighting.
