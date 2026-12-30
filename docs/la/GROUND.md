# Los Angeles underfoot

[Get the terrain edition](https://github.com/xberenguer/mini-world-blood/releases/tag/la-terrain-20261230) · [Open Mount Wilson](https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,17356000,18795000,3200)

Download **Los-Angeles.html** and **la-terrain.zip**. Open the HTML file
in a desktop browser. In **Detailed ground**, choose **Open terrain ZIP**
and select the ZIP without extracting it. To compare the very same moment,
pause and use **Remove**. Both files work offline. The viewer reads only
the selected file and does not upload it. The offline build captures the
release date. The hosted viewer tracks the current browser build.

Each pair below uses the same camera and morning light. Click a picture
to visit that spot. Choose the ZIP in the viewer to see the right column.

| Regional survey | With detailed ground |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,17356000,18795000,3200"><img src="../gallery/la-regional-wilson.webp" alt="Mount Wilson buildings and paths with the regional survey."></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,17356000,18795000,3200"><img src="../gallery/la-ground-wilson.webp" alt="Mount Wilson buildings and paths with local ground detail enabled."></a> |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,28884000,29888000,6350"><img src="../gallery/la-regional-sg.webp" alt="Sun and shade in the San Gabriel Mountains with the regional survey."></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,28884000,29888000,6350"><img src="../gallery/la-ground-sg.webp" alt="Sun and shade in the San Gabriel Mountains with local ground detail enabled."></a> |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,-20742000,15386000,4400"><img src="../gallery/la-regional-valley.webp" alt="A San Fernando Valley neighborhood with the regional survey."></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,-20742000,15386000,4400"><img src="../gallery/la-ground-valley.webp" alt="A San Fernando Valley neighborhood with local ground detail enabled."></a> |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,-7165000,9000000,32000"><img src="../gallery/la-regional-canyon-high.webp" alt="A hillside at maximum zoom with the regional survey."></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798480800000,-7165000,9000000,32000"><img src="../gallery/la-ground-canyon-high.webp" alt="A hillside at maximum zoom with local ground detail enabled."></a> |

**What to look for.** At Mount Wilson, follow the ground in between
the domes. Look along the unbuilt slope in the San Gabriel Mountains,
then between houses in the San Fernando Valley. The final pair is at
maximum zoom. Several characters can still share one measurement.

## What the distances mean

| Spacing | What it changes |
| --- | --- |
| 32 m | The [regional surface](BASIN.md) supplies the broad land cover and relief. Roads, individual buildings and the shoreline have separate geometry. |
| 8 m | Relative tone and vegetation classes distinguish smaller patches within the broader land cover. |
| 2 m | Local bright and dark samples recover finer texture within each 8 m patch. Their strength fades with distance and light. |

The 128 by 96 km region consists of 192 possible 8 km tiles. **149 tiles
contain classified land**. They include inland patches far from any road.
The other tiles have no supported land in this edition. Of 135,736,432
8 m land patches, 132,970,556 carry measurable fine contrast. A neutral
patch can stay flat. No texture is invented to fill an unsupported tile.
At 2 m we have surface contrast. Building heights, terrain elevations,
paths, tides and moving shadows keep their own measurements and clocks.
The pack contains classifications only. It excludes the source photographs.

## Native viewers and verification

Extract the ZIP beside the existing LA survey when using the native
projector. Keep data outside the checkout. The projector checks the
8 m base and holds at most four 2 m tiles in each active ground cache.
A missing layer falls back to coarser data. The browser validates the
selected stored ZIP and uses the same Blood decoder and projector.

```sh
./projector --la-view 1798480800000 17356000 18795000 3200
```

For a rebuild, use the pinned 2024 windows in the [basin notes](BASIN.md)
and the [tile manifest](../../tools/la_detail_inputs.txt). Supply an
external directory with the public LA survey in `MAPS`. The gallery
requires the original survey and the checked ground files together.
The capture directory and archive must be new and outside the repository.

```sh
python3 -B tools/pack_la_grain.py "$WINDOWS" "$MAPS/la-basin.bin" "$MAPS/la-material.bin"
python3 -B tools/la_detail.py "$MAPS/la-basin.bin" "$MAPS" --download
python3 -B tools/archive_la_detail.py "$MAPS" --output "$OUT/la-terrain.zip"
tools/gallery.sh render --la-ground "$MAPS" "$OUT/ground-pairs"
tools/gallery.sh check
```

The gallery fails if a requested land tile is missing or unrecognized.
It renders the regional frame and detailed frame through the same ASCII
conversion. Every image is a whole-cell crop.

Based on [USDA Farm Production and Conservation imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
and a modified [ESA WorldCover](https://esa-worldcover.org/en) 2021
v200 land mask © ESA WorldCover project 2021 under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Map data © OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
See the [dataset notices](../../web/terrain-notice.html) for other surveys.
