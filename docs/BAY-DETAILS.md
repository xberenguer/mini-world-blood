# Mandalay podium and convention roofs

<a href="gallery/readme-bay.webp"><img src="gallery/readme-bay.webp" alt="Mandalay Bay and its convention halls in daylight"></a>

Follow the low podium around the tower to the broad convention roofs.

Checked January 1, 2027 against the [south district survey](SOUTH-DISTRICT.md).
Metres from (664000, 3995000), UTM 11N. USGS Clark County B22 returns
and gaps over glass locate the rims. USDA NAIP 126219 (May 16, 2024)
supplies outlines and material cues.
Footprints © OpenStreetMap contributors, ODbL.

* **Podium 116660358**. The 19 m octagon (186.5, 912.6) and 22 × 13 m
  hip (197.1, 815) sit about 8 m east of their image positions. The
  octagon rises about 6 m. Two pairs of smaller lights span 6–7 m each.
  The round 10 m cap (177.3, 654.3) and green 12 × 8 m light (168, 617.4,
  long axis 28° west of north) rise roughly 3 m.
* **Halls 116660354**. The roof steps from 26 m to 13–16 m near E230–246.
  The south notch and service strip stay open. Six 10 × 12 m housings
  near E251, 297, 324, 361, 398 and 434 follow N130–133, tops about
  17–20 m. A wider 25 × 16 m return lies near (272, 129). Only the
  octagonal walk ends (171, 363) and (243, 382) override grey panel
  classifications.

## Integration and checks

Call `podium.finish_halls(m, e, n)` once after kind 19 classification.
Keep perimeter 1 and podium 12, 15–18. In `district_roof` select these
base colours within each kind before the fallback. Keep grain, night
mix and moving sunlight. Rib widths and colours are estimates. No new
heights, fixed shadows, emissive lights or water effects.

| Kind | Surface | Finish | Day | SDT1 half-sample (u, v) |
| --- | --- | --- | --- | --- |
| 18 | 19 | Round cap | `0x4c5d63` | 2824, 2125 |
| 18 | 20 | Green glass | `0x5c8077` | 2838, 2143 |
| 19 | 21 | Trim | `0x998f82` | 3090, 2285 |
| 19 | 22 | Pale top | `0xd2ccbf` | 3166, 2290 |
| 19 | 23 | Teal centre | `0x527471` | 2973, 2244 |

In `districtglasstests.blood` and `districtintegritytests.blood`, compare
`luma(district_roof(kind,9,s,64,u,v).day)` at fixed coordinates.
Expect surface order `19 < 17 < 20 < 18 < 16` for kind 18 and
`23 < 21 < 22 < 0` for kind 19. Check both PV banks and all six rims
in near and wide ASCII at noon, dusk and night.
