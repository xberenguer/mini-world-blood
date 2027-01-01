# Southern and western Las Vegas Valley roof checks

These are fitted heights from the 2022 USGS Clark County B22 survey
(NV_ClarkCo_2_B22) matched to the registered local map. The survey predates
the 26 December 2026 street extract. None of the three fits establishes
a present-day facade, sign or business occupant. Building geometry ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

| Site | Observations and implementation | Repeat check in the desktop renderer |
|---|---|---|
| Iris near South Point, way 472813585 | Replace a single 42 m extrusion with approximately 32 m wings and two supported upper bands near 35.5 and 38.4 m. Constrain the steps to the observed footprint and retain mixed pixels at the adjoining building. | Pan 6428, 4736. Inspect the back edge at fields 128 and 224 in sun, twilight and darkness. Rebuild both overview planes. |
| Resort at Summerlin, way 135562000 | 336 samples support about 12.1 m across 84 complete casino tiles. Raise outgoing solar rays only. Keep the separate hotel and low roof gaps. | Pan −9250, 1430 at UTC ms 1798844405000. Look for a small change at the upper edge at both fields. The cast must disappear at night. |
| Sunset Station east tower | Raise only the high hotel core from the low casino shadow height. Retain measured tiers around 58–63 m. Combine occlusion by maximum so the existing shade does not compound. | Pan 10226, −1974 at UTC ms 1797876000000, 1797883200000, 1797890400000 and 1797904800000. Check the moving ground shadow at field 128 and a clean night frame. |

The Henderson correction affects near ground lighting. The field 224 comparison
showed no visible change there. Distant lighting, the detailed hotel profile and
a recent facade survey remain open. The unconfirmed commercial outline east
of Iris is still open ground. No new building or surface was inferred from a
land-use tag. Keep each city's enrollment tied to local evidence.
