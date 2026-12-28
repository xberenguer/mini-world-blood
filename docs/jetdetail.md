# Swept jet detail

<a href="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.gif?v=vegas1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.gif?v=vegas1" alt="A broad simulated Boeing 747-400 passes a runway exit, with a cyan mark at its tail" width="750"></picture></a>

[Open the simulated 747-400](https://xberenguer.github.io/mini-world-blood/gallery/example-flight-jumbo.gif?v=vegas1) · Look at the span on either side of the runway centerline. This offline example uses a synthetic B744 report.

## Reported 737-800 and MAX 8

The [737-800 with winglets, section 2.2.12](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737_RevA.pdf#page=60) and [737-8, section 2.2.2](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf#page=26) both show a 3.76 m fuselage width. For the exact B738 and B38M shape records the body half-width in fine units is 14 times 376 cm divided by the catalog span in cm. The map side stroke uses half that offset. The fine pass and shadow share the new plan. The soft rim, length, wings, engines and tail approximation remain unchanged. Generic, category and scheduled shapes retain their old width.

## Widebodies

A342, A343, A345, A346, A388, B741 to B744, B748 and BLCF use two nacelles per wing. The A333 and A343 share 6370 × 6029 cm in the local table. Only the A343 sets the alternate flag to keep their records distinct. The renderer compares complete named records once per pass. Future records that duplicate a quad's size, quality, form and flags need disambiguation too. Category-only reports retain the generic swept outline.

## Reference drawings

- [Airbus A380, §2-2-0](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-12/ac_a380_1223.pdf#page=34) shows the staggered pairs. The transverse spans of 29.6 and 51.4 m over 79.75 m give station magnitudes of about 5.2 and 9.0 on the 14-unit half-wing.
- [Airbus A340-200/300](https://mediaassets.airbus.com/pm_38_947_947439-n8sqa3xb3t.pdf?fileName=ac-a340-200-300-dec-2026.pdf#page=40) and [A340-500/600](https://www.airbus.com/sites/default/files/2022-08/Airbus-Commercial-Aircraft-AC-A340-500_600.pdf#page=38) show the four engines and swept placement. The later family has slightly larger drawn nacelles.
- [Boeing 747-400, §2.2.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-400_Rev_F.pdf#page=31) informed the approximate 11.68 and 21 m offsets. [Boeing's 747-8 compatibility notes](https://www.boeing.com/Commercial/airports/7478-airport-comp) explain the similar engine span across different wing spans. Older 747s and the Dreamlifter use the same approximation.

## Scope and checks

Fuselage widths, intake widths and longitudinal offsets are stylized for small projected images. The wings, tails, map axes, physical length and span, clipping limits, lighting and shadow height are unchanged. No separate upper deck, cargo bulge, engine subtype, military or regional quad treatment. The coarse view uses the same engine positions as the detail pass.

The new tests count signed engine intervals and compare both SIMD lanes against the scalar edge and opacity. A small independent calculation checked the rim, shadow mask and opacity on 65,536 samples across eight profiles. Normalizing the vector splats and operators gave identical scalar and vector distance expressions.
