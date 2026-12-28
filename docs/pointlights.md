# South Point exterior lighting and rooftop flags

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798456851400,6400,4736"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/quiet-rooms.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/quiet-rooms.gif?v=75324cd" alt="Gold rooflines and vertical piers outline South Point as lights change in individual rooms" width="740"></picture></a>

[Open the hotel after midnight](https://xberenguer.github.io/mini-world-blood/#view=1798456851400,6400,4736) · Watch one row of windows. The exterior trim stays lit as the rooms change.

## Photographic evidence

The [2026 NSTP venue photo](https://nstp.org/event/2026-ea-boot-camp-las-vegas)
and the [contractor's project gallery](https://www.jatiberticonstruction.com/viewprojects.php?name=southpoint)
show warm gold light on the hotel and a bright entrance. The
[night exterior on page 30](https://www.dentasys.it/wp-content/uploads/2018/07/05-SHU-Technology-ITA-1.pdf#page=30)
separates the yellow roofline, dark glazing and illuminated vertical piers.
The [valet view](https://vegasfoodandfun.com/south-point-parking/) helps
distinguish the sheltered drop-off from the adjacent casino roof.
Publication dates do not establish the capture dates of promotional photos.
The colors and falloff below are visual estimates. No fixture measurements,
photographs or sign artwork are embedded.

<details>
<summary>Photographs used for the two rooftops</summary>

* **South Point.** The [January 2026 Bowlers Journal exterior, page 13](https://images.bowl.com/bowl/media/assets/bowlersjournal/pdfs/2026-bji-january-magazine.pdf#page=13)
  and the [Nevada PERS brochure, page 5](https://www.nvpers.org/sites/default/files/publications/Registration%20Brochure%202022%20Liaison%20Conference%20-1.pdf#page=5)
  show a US flag above the hotel. The central tower is identifiable, but
  the views do not resolve the foot of the pole on the stepped roof.
* **Rio.** The [April 2025 night photograph](https://commons.wikimedia.org/wiki/File:Rio_Hotel_%26_Casino_Las_Vegas_at_Night.jpg)
  and [Rio's VooDoo Lounge exterior](https://www.riolasvegas.com/bars-lounges/voodoo-lounge)
  show a US flag high on the skyline. The visible Masquerade facade runs
  from (406, 679) to (442, 658) in the renderer's base map samples.
  That line does not establish the mast's setback or its height above the roof.

</details>

The [South Point survey](pointflag.md) resolves a column above the crown. The flag uses an estimated cloth size. The [Rio observations](rioflag.md) still leave its mast location unresolved.

## Registration

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782068400000,6428,4736"><img src="https://xberenguer.github.io/mini-world-blood/gallery/point-crown-day.webp?v=vegas1" alt="The South Point hotel wings around a turquoise pool and the low entrance roof in bright sun" width="735"></a>

[Compare the hotel at noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,6428,4736) · Follow the same piers down toward the pool. Only their daytime material is visible.

The model uses the [hotel footprint](https://www.openstreetmap.org/way/747285316),
[tower part](https://www.openstreetmap.org/way/747285317) and
[casino outline](https://www.openstreetmap.org/way/472813789) from
[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
The local grid starts at 36.0117° N, 115.1761° W and rotates 2.15°
counterclockwise. The u axis runs toward Las Vegas Boulevard and v toward
Silverado Ranch. Heights use the existing surveyed roof model. Each metre
of height raises the image by 0.55 world half-samples.

| Feature | Geometry and lighting | World sample | Screen at pan (6428, 4736) |
| --- | --- | --- | --- |
| Crown | Center (−4.6, −41). Gold lip at 88.5 m, square radius 6.3–8.2 m. Amber step at 81 m out to 12.5 m. | (7607, 5555) on lip | (1179, 819) |
| West wing | A pier nine samples below the roof and the next window ten below it | (7584, 5596), (7585, 5596) | (1156, 860), (1157, 860) |
| Valet | Hip centered at (162, −46.4), peak 16.2 m. Warm rim on the outer 3 m of the existing scaled roof profile. | (7712, 5538) under eave | (1284, 802) |

The wing parapets at 75.5 m cast a short amber gradient toward the membrane.
The regular eight-column pier spacing and alternating window rows follow
the existing material pattern. The gold wash leaves the window colors and
occupancy seeds intact. Day colors, heights and sample coverage stay fixed.
The shared solar blend fades the night colors. There is no additional
per-frame pass, clock, billboard or lettering.

## Renderer checks

The wall pass in `point_column` uses `point_lit_wall(p.part,x,z,shade)` for the visible
wall sample. It calls the original `point_wall` before changing the night
color. This feeds both the four cached ground alignments and the ASCII
foreground through the same occlusion test.

Run the tests matching `South Point lighting` and the existing South Point
camera checks. Compare local noon, twilight and night at x = 6428 and 6429,
y = 4736 and 4735. Check the locations above, dark gaps between piers,
steady trim as rooms dim overnight, and clean clipping on pan and release.
With identical sunlight and shadow inputs, full daylight should be unchanged.
