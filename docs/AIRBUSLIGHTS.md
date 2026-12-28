# Reading an Airbus departure

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798509914400,5177,119"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/airbus-roll.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/airbus-roll.gif?v=vegas1" alt="A simulated A321 turns on its white lights and starts rolling down a dark runway" width="730"></picture></a>

[Replay the A321 departure](https://xberenguer.github.io/mini-world-blood/#view=1798509914400,5177,119) · Watch for steady white light near the nose as the jet starts moving. The tips flash independently.

Watch the [simulated D-gate turn](AIRPORT.md) at Harry Reid. A warm taxi light sits behind the nose. At the hold, only the navigation lights and red beacon remain. White flashes join them during lineup. As the roll begins, the white nose-gear light and two steady inboard wing lights come on. The wing pair stays lit through liftoff, independently of the flashing tips and tail.

## Evidence and limits

The [Blood model](../src/airbuslights.blood) uses one conventional installation for the A319, A320 and A321 shapes, including their A19N, A20N and A21N equivalents. Airbus's July 2026 airport planning manuals dimension the nose gear 5.07 m aft of the nose. Section 2-10-0 shows landing lamps inboard of the engines, taxi and takeoff lamps on the nose gear, a red upper beacon forward of center and a white tail strobe.

<details>
<summary>Airbus manual pages for the A319, A320 and A321</summary>

| Aircraft | Gear station | Key and side view | Plan |
| --- | --- | --- | --- |
| A319 | [p. 44](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf?fileName=aca31901-jul-2026-2.pdf#page=44) | [pp. 103–106](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf?fileName=aca31901-jul-2026-2.pdf#page=103) | [p. 106](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf?fileName=aca31901-jul-2026-2.pdf#page=106) |
| A320 | [p. 46](https://mediaassets.airbus.com/pm_38_916_916266-iujedqawwy.pdf?fileName=aca32001-jul-2026-2.pdf#page=46) | [pp. 111–115](https://mediaassets.airbus.com/pm_38_916_916266-iujedqawwy.pdf?fileName=aca32001-jul-2026-2.pdf#page=111) | [p. 115](https://mediaassets.airbus.com/pm_38_916_916266-iujedqawwy.pdf?fileName=aca32001-jul-2026-2.pdf#page=115) |
| A321 | [p. 69](https://mediaassets.airbus.com/pm_38_916_916230-7u6neg4lfg.pdf?fileName=aca32101-jul-2026.pdf#page=69) | [pp. 144–148](https://mediaassets.airbus.com/pm_38_916_916230-7u6neg4lfg.pdf?fileName=aca32101-jul-2026.pdf#page=144) | [p. 148](https://mediaassets.airbus.com/pm_38_916_916230-7u6neg4lfg.pdf?fileName=aca32101-jul-2026.pdf#page=148) |

</details>

The wing and beacon offsets are estimates from the plan views, scaled to each silhouette. One dot represents both nose-gear lamps. We drop it at liftoff because the feed has no gear state. The upper beacon represents the red pair. The A320 and A321 manuals also show a multifunction LED option. Type alone cannot identify the installed package.

The [phase clock](FLIGHT-LIGHTS.md) follows [FAA AIM 4-3-24](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_3.html) as a visual convention. Simulated rollout, crossing and takeoff use the nose-gear white point with the wings. Airborne landing lights stay on below 10,000 ft. Switches, pulse timing, brightness and clearances are inferred or simulated. Generic categories and parked aircraft get no new lamps.

## Replay

These public survey views follow one A321 on December 28, 2026, around 6:05 pm Pacific. Use simulated flights and center the camera on the given offsets.

| Camera | UTC ms | Detail |
| --- | --- | --- |
| 5126, 67 | 1798509864883 | Beacon at the hold |
| 5186, 98 | 1798509895483 | Taxi lamp and strobes during lineup |
| 5177, 119 | 1798509917000 and 1798509917001 | Start of roll |
| 4275, 728 | 1798509959000 and 1798509959001 | Liftoff |
| 4219, 763 | 1798509960283 | Tail flash with steady wing lights |

Run `blood test --release --guard -k 'Airbus lamps' -k 'KLAS flight lights'`. The [paired checks](../src/airbuslighttests.blood) sample eight headings, two subpixel offsets and pale and dark backgrounds. All 384 active pairs changed after ASCII projection and all 96 stopped controls matched.

A local public-map comparison against `dc61ce5` checked 100 final ASCII views. The 68 affected Airbus crops changed. Twelve unlit or between-pulse crops and all 20 Boeing 737-900 controls matched. RGB fingerprints outside 49 × 49 pixel boxes around the moving Airbus aircraft matched in every view, including after a camera step and rewind.
