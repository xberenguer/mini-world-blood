# Night contrast

| [Sunset Park at noon](https://xberenguer.github.io/mini-world-blood/#view=1798401600000,6072,365) | [The same ground at night](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,6072,365) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798401600000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-day.webp?v=vegas1" alt="The pond and surrounding green spaces in full daylight." width="332"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-dark.webp?v=vegas1" alt="The park falls into shadow between lit streets." width="332"></a> |

The [exposure curve](../src/nightexposure.blood) lowers the brightness of unlit ground while preserving the strongest lights. It uses the greater of weighted display luma and two thirds of the brightest RGB channel. From code 16 to 80 it smoothly increases the gain from 40/256 to full strength. A lamp with luma at least 80 or any channel at least 120 keeps its original color. Stored flags survive the calculation.

The registered plate and margins receive this curve once, after the joins. Survey rows apply it to newly exposed night samples before the sky blends them with daylight. Reused rows retain the previous result. Programmed vehicles, events and LEDs draw afterward. A custom pair of user-supplied day and night images retains its own exposure.

## Reference and measurements

[NASA astronaut photograph ISS067-E-369057](https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?mission=ISS067&roll=E&frame=369057) provides a rough aerial contrast reference. Use weighted display RGB `0.2126 R + 0.7152 G + 0.0722 B` and split the 5568 × 3712 image into 64 × 64 tiles. In the 978 tiles whose 95th percentile falls in [60, 100), the median tile has a tenth percentile of 3.1 and a median of 12.5. Among 739 brighter tiles with a 95th percentile in [100, 150), those values are 5.8 and 25.4. The camera altitude, exposure, date, field of view and atmosphere differ from the model. The figures describe a broad visual target.

With the [continuous grid](VALLEY.md#night-light), softer diamond lighting and exposure curve, the Sunset Park frame at 17:41 Pacific on December 27, 2026 moved from 21.2 / 31.9 to 4.3 / 11.7 for the same two statistics. The central view at 02:38:55 moved from 22.0 / 44.1 to 4.9 / 29.0. These local measurements used the December 26 survey and the registered plate with no live feeds. They precede the separate shadow and airport lighting revisions.

## Checks

Run `blood test --release --guard -k 'Night exposure' -k 'Fremont spill restores' -k 'Both I-15 directions' -k 'The district camera restores'`. The tests cover the neutral ramp, saturated lamps, map metadata, both wings, split spans, held frames, rewinds and independently reconstructed scenes. On macOS and Linux ARM64 the four portable fixed images matched byte for byte. Next compare survey light pools at the airport with the surrounding highways and check the full tilt from daylight to night at the mixed plate boundaries.
