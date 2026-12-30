# Zooming from the regional map to Earth

![The Sierra and snow cover above Southern California in daylight](../gallery/atlas-sun.webp)

The light on the Sierra and the dark offshore water use the same UTC
sun as the close map. The center is 36.1142° N, 115.1728° W at 5,400 km
on December 28, 2026 at 20:00 UTC.

![LA lights meet the dark Pacific after sunset](../gallery/atlas-lamps.webp)

The second frame centers on LA at 34.0500° N, 118.2500° W at 1,800 km.
The clock reads December 29, 2026 at 03:21:48 UTC. Both frames are
120 × 70 characters. They use the [public maps and capture recipe](ATLASTERRAIN.md#zooming-out-across-the-mojave).

The native geographic camera keeps its original projection, survey
coordinates and UTC sun. Once the view spans the entire Mojave, each
displayed character covers many terrain records. Sampling the light at
a different set of spots in one frame used to change entire districts
at once. The desktop now brings new samples in over a range of camera
altitudes. The browser Earth page uses a separate renderer.

| Camera altitude | Distance between samples in the 1280 × 832 working surface |
| --- | --- |
| Through 450 km | Original 10 × 10 |
| 450–750 km | Blend the 10 × 10 and 4 × 4 views at each screen position |
| 750–1,350 km | 4 × 4 |
| 1,350–2,250 km | Subdivide rows to reach 4 × 2 |
| 2,250–3,600 km | 4 × 2 |
| 3,600–6,000 km | Subdivide columns to reach 2 × 2 |
| Above 6,000 km | Original 2 × 2 |

Vertical steps cover more ground through the angled lens. Refining the
rows first preserved more detail in reference comparisons. Each new row
and column keeps the old coordinates and includes additional rays halfway
between them. All samples use the same instant. The foreground, weather
and printable 5 × 7 character stage follow the normal desktop path. No
animation, pointer speed or previous frame controls the selected pitch.

## Reproduce the transition

In a prepared desktop data directory, compare the same point over Las
Vegas on both sides of the former switch. Repeat at 1,800,000 and
5,400,000 m and at night with 1798514508000. Use 34053762 and -118242921
for Los Angeles. The final pair also checks that reversing a zoom returns
to the same image. Keep private frames local.

```sh
./projector --atlas-views \
  1798480800000 36114200 -115172800 599999 \
  1798480800000 36114200 -115172800 600000 \
  1798480800000 36114200 -115172800 600001 \
  1798480800000 36114200 -115172800 600002 \
  1798480800000 36114200 -115172800 600001 \
  1798480800000 36114200 -115172800 600000
```

## Desktop checks on December 30, 2026 UTC

Mean absolute luminance change on the 0–255 scale, measured in the
finished characters over the Strip during a one-metre daylight step.

| Step | Previous | Filtered |
| --- | ---: | ---: |
| 600,000 to 600,001 m | 0.9820 | 0.0010 |
| 1,800,000 to 1,800,001 m | 1.1815 | 0.0003 |
| 5,400,000 to 5,400,001 m | 1.1071 | 0.0002 |

All 24 zoom reversals, 18 repeated poses and 24 comparisons across
the date line matched byte for byte. The last set included both poles.

For an independent check of sampling error, a local comparison build
traced one ray at each of the 1,064,960 input positions, then ran the
same ASCII stage. The three routes started above the Strip at daylight,
downtown Los Angeles at night and the Bering Sea at a third UTC time.
Each used 12 views from 450 to 15,600 km. In glyphs with reference
luminance above 3 the average absolute error fell from 0.796 to 0.673.
The share above five units fell from 3.67% to 2.78%. Mean bias rose from
+0.047 to +0.150. Across all frames, 70,155 colour channels reached 255,
compared with 68,521 previously and 71,985 in the reference. The twelve
frames outside the new interpolation ranges stayed identical.

Median serial render time on a Mac was 31.0 ms, previously 33.5 ms.
The mean was 34.6 ms, previously 33.9 ms. The full reference took a
median 267.6 ms. The first transition draws two surfaces and can take
longer than either alone. The finest orbit still has substantial CPU
cost. Concurrent work affects these times. They exclude display and
file output. The reference checks sampling fidelity only. Its terrain
and night observations have the same limitations as the running camera.
