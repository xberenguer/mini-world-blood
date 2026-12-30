# Passenger apron lighting at LAS

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798434000000,3672,392"><img src="https://xberenguer.github.io/mini-world-blood/gallery/apron-light.webp?v=vegas1" alt="A diagonal row of illuminated stands beside the dark apron at Harry Reid" width="710"></a>

[Open the apron at 9 p.m.](https://xberenguer.github.io/mini-world-blood/#view=1798434000000,3672,392) · Follow the pools of light along the bridge ends. They stay in place when a stand empties.

With the public south survey loaded, pan to (3672, 392) at 21:00 Pacific on December 27, 2026. Look for pools of light on the concrete around the aircraft noses. The effect follows the mapped boarding positions, including vacant ones. The open fields, runways and taxi lights keep their original exposure.

## Evidence and limits

* [Bechtel's Terminal 3 construction record](https://www.bechtel.com/press-releases/bechtel-marks-major-milestone-at-mccarran-airport-expansion-project/) identifies apron lighting separately from taxiway lighting. The [Illuminating Engineering Society](https://ies.org/lda/las-vegass-mccarran-airport-retrofits-to-led-2/) and [2017 retrofit announcement](https://airportimprovement.com/article/las-vegas-mccarran-international-airport-retrofits-lighting-for-quality-efficiency-and-reduced-maintenance/) describe LED replacements on more than 170 poles near the gates. [Musco](https://intl.musco.com/es/harryreid/) describes fitting the original poles. The airport's [exterior lighting standard](https://fsweb.harryreidairport.com/fswebfile/88e00892-8a6e-493c-a6f3-ddc2dc8bcbb6/1401500/26%2056%2000%20Exterior%20Lighting.pdf?t=20211220-162838) calls for LEDs on new work and replacements.
* The [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) used here is dated December 26, 2026. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). No local street-lamp node was close enough to identify a terminal mast. The [stand survey](../src/gatemap.blood) matches parking lead-ins to jet bridges. It found 106 usable lines across A–E before the moving-aircraft clearance check. Two lines can serve one gate.
* The [USGS 3DEP Clark County point cloud](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22) covers July 8 through August 1, 2022. The [45 measured positions](../src/apronreturns.blood) represent compact elevated objects near terminal faces. Their spacing, height and shape are consistent with potential lighting supports. The point cloud cannot identify individual luminaires, tell whether they still exist or measure their output.

These are simulated work lights. Exact aim, color, brightness and operating hours are unknown. No live feed or certified photometric plan is used.

## Reproducing the location check

<details>
<summary>Reproduce the survey and lighting mask</summary>

1. Use the [public point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) at depths 6 and above. Around 110 OSM gate nodes, the local check retained 8,699,028 returns within 71 m of a gate. Estimate ground height in 3 m cells using class 2 returns, filling sparse cells from the nearest populated cell and averaging over a 3 × 3 neighborhood.
2. Group elevated returns on a 0.5 m grid. Expand by one cell and use eight-way connectivity. Outside the terminal roofs the repeated elevations differ by concourse. Use a 14 m floor at A/B, 22 m at C/D and 16 m at E. Keep groups within 31 m of a gate with at least six returns, horizontal bounding diagonal 1–4.3 m and vertical range at most 2 m. Check the repeated median-height bands of 14.9–16.4 m, 23.6–25 m and 17–17.6 m respectively. Round coordinates to five decimal places and heights to tenths of a metre.
3. The [bake](../src/apronlamps.blood) uses the nearest plausible candidate to a point 44 m toward the terminal, accepting only 22–70 m ahead of the aircraft center and at most 30 m to either side. In this survey 37 candidates served 57 lead-ins. For the other 49 lines, the model centers the beam on the lead-in using an estimated 17.3 m mounting height.

Each work area tapers over ground distance and spreads with height. Overlapping beams use their maximum intensity. A sample needs four unobstructed concrete taps and no prior lamp glow or taxiway mask. The final pass adds reflected light after bloom, preventing spill onto a neighboring surface. Only the offline [south preparation](../MAP.md) changes. The cache format, runtime rendering and private plate stay unchanged.

</details>

## Checks

Run `blood test --release --guard -k 'Gate floodlights' -k 'KLAS' -k taxiway -k runway -k 'Gate ' -k 'gate '`. Prepare a fresh public map in a separate directory with `--sun-prepare` to keep the solar file bound to the new south checksum.

Against `2a2212c`, the December 26 survey changed 20,439 night samples, raising their average 8-bit luma from 32.7 to 74.4. All daylight and traffic bytes matched. An independent check of the four subpixel positions against five runway, 343 taxiway and 30 taxilane ways found no intersection with their pavement or casing. The December 27 noon, 16:52, 21:00 and following 01:00 crops were checked at native scale with and without the experimental darker night exposure. Both noon comparisons matched exactly. Every changed pixel in the other six comparisons fell inside the 3,439 affected character cells.

At the next survey, compare the candidate positions with an airport fixture inventory if one becomes public. Recheck the fixture directions and terminal changes before making stronger claims about individual stands.

## Prepared survey adjustment on December 30, 2026

The [viewer](../src/klaslight.blood) now softens the return on the concrete
once, after validating the southern survey and its road and solar joins.
It identifies the warm contribution only where the day slab and clear
ground mask agree. Six local diffusion steps weight horizontal and
vertical distances separately. The filter cannot carry light across a
missing sample. Keep the original grain and beam centres, and taper the
middle of the return. This is an optical approximation. A bright patch
at an aircraft position does not imply a fixture at every nose. The
prepared composite includes 106 beams, of which 57 have a corresponding
parked-aircraft record. Replaying the gate roster would double the light.

The neutral shoulders of the bright white runway edge lights get a
separate bounded lift. Their cores, painted markings, coloured fixtures,
taxiway edges, aircraft, cars and day surfaces retain their own lighting.
No full-scene path tracing runs every frame. The correction follows the
survey's ordinary blend toward the independent regional image.

Compare pan `4070 576` for the apron and `3718 1118` for 08L at fields
64 and 256. With the December 26 data the 400 by 240 central crop of the
field 64 apron at 03:00 Pacific changed from 33.67 to 34.86 mean luma.
The runway crop changed from 12.25 to 12.32. Both noon crops were
identical. Use `1798455600000`, `1798660800000` and `1798677660000`
to reproduce night, noon and sunset. These are display-space comparisons.
