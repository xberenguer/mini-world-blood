# South Point rooftop flag

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782068400000,6428,4736"><img src="https://xberenguer.github.io/mini-world-blood/gallery/point-mast-day.webp?v=vegas1" alt="A tiny dark mark just above the central South Point roof on a calm day" width="720"></a>

[Open the crown at noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,6428,4736) · Look near the center for the top of the mast. With no wind input the cloth hangs against the pole.

The [Nevada PERS venue photo, page 5](https://www.nvpers.org/sites/default/files/publications/Registration%20Brochure%202022%20Liaison%20Conference%20-1.pdf#page=5)
and [Amelicor's hotel exterior](https://www.amelicor.com/conference/sponsoring)
identify a US flag above the central tower. The pole position below
comes from the point cloud. This resolves the South Point omission in
the earlier lighting notes. The [Rio survey](rioflag.md) still leaves the mast location uncertain.

## Finding the mast

<details>
<summary>Point cloud method, measurements and uncertainty</summary>

The [USGS Clark County project report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf)
dates the survey to July and August 2022. In the
[3DEP work unit NV_ClarkCo_2_B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json),
follow the branch through the crown at elevation 790 m. EPT divides
the returns between levels. The top appears in three different nodes,
[4-8-10-7](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/4-8-10-7.laz),
[6-33-42-31](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/6-33-42-31.laz)
and [7-66-85-63](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/7-66-85-63.laz).
Include all ancestors of [11-1062-1373-1013](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/11-1062-1373-1013.laz)
to reproduce the sample.

Convert Web Mercator to longitude and latitude. Use the map's 90,000
and 111,000 metres per degree east and north of (36.0117, −115.1761),
then rotate into the South Point grid with the inverse of `point_pin`.

* Of the returns over the 25 m square crown, all ten above 783 m form
  one column. Within 1 m of its axis, 17 returns above 780 m span
  780.292–794.520 m. Their median local position is (−3.78, −40.49) m,
  about 36.011334° N, 115.176125° W. All lie within 0.64 m of the
  rounded axis.
* **All 17 are class 18, high noise.** The evidence for a narrow object
  is the vertical alignment, two point source IDs (37 and 39), and
  three class 1 returns at 778.725–779.001 m within 0.1 m of the same
  axis. Only source 39 reaches the top. The photographs support the
  identification. Keep class 18 excluded from ordinary roof measurements.
* In a 3 m square at the axis, 237 class 1 points in the upper roof
  band from 778.0 to 778.7 m have a median of 778.377 m. The median of
  the highest three hits is 794.456 m. Their difference gives an
  estimated 16.08 m above the existing 88.5 m crown. The extra digits
  allow reproduction of the projection. Survey uncertainty is larger.

</details>

## Size and sightline

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437930000,6428,4736"><img src="https://xberenguer.github.io/mini-world-blood/gallery/point-mast-night.webp?v=vegas1" alt="A tiny reddish mark just above the gold South Point crown in the same calm view" width="720"></a>

[Compare the mast at night](https://xberenguer.github.io/mini-world-blood/#view=1798437930000,6428,4736) · Look for a tiny warm fleck just above the crown. At this scale the fabric and pole share one character cell.

The pole projects from (7610.958, 5551.508) to (7610.958, 5542.664).
The far edge of the crown in column 7611 is at row 5546. The top
three rows of the pole clear it in the southwest view, with the lower
casino roof behind them.

The cloth dimensions are illustrative. The returns do not measure
unfurled fabric. [Flag Desk's size chart](https://www.flagdesk.com/flagpole-height-flag-size)
pairs a 50 ft commercial pole with a 10 × 15 ft flag. This gives
1.68 samples vertically and up to 3.52 across. The blue corner,
white band and red edges share the existing two-color printable cells.
Individual stripes and stars are below resolution. Wind comes from
the city's interpolated weather. Calm or missing wind lets the fabric
hang against the shaft.

## Rendering checks

Run the tests matching `South Point flag`. With camera (6428, 4736)
the mast runs from (1183, 816) up to (1183, 807). Inspect the world
box (7607, 5540) through (7615, 5552) before the 5 × 7 character fit.
Compare fresh and reused frames at x 6428 and 6429, y 4736 and 4735.

At 1798486920000 ms, use simulated 18 kt wind from 315° for a
rightward fly and 135° for a leftward fly. Compare calm, daylight,
dusk and night. Inspect the adjacent character as the free edge moves.
Check reverse time and release for a single anchored pole and no ghost
cloth. Pan to (5052, 3881) in the 315° case to leave two mast samples
at the bottom right, then pan away and back to check restoration.
