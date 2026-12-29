# Strip facades by property

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1540,920"><img src="https://xberenguer.github.io/mini-world-blood/gallery/luxor.webp?v=vegas1" alt="Reference view from the existing gallery showing the Luxor roof and beam." width="637"></a>

Review date 29 December 2026. The gallery above shows the original viewing
angle. Compare the same camera in the current build. The centre is a
registered illustration. Outside that image, use survey coordinates.
Photos support identity, materials and relative placement. Room occupancy,
exact lamp intensity and the first day a design appeared are estimates.
Publication and capture dates can differ.

## Venetian, Palazzo and Venezia

The [resort report](https://www.venetianlasvegas.com/content/dam/vlvweb/resort/about/business/venetian-csr-report-2026.pdf#page=34),
[Palazzo night exterior](https://www.publicdomainpictures.net/en/view-image.php?image=237861&picture=palazzo-casino-night-photography)
and [Venetian frontage](https://www.thomaskeller.com/las-vegas-nevada/bouchon-bistro/experience-venetian)
support amber stone, darker repeated glazing, a vertical Palazzo blade
and horizontal Venetian identification. Each wing follows its own
cornice and the silhouette of the roof in front of it. Top and bottom
curves differ. Scattered occupied rooms use the same keys and clock as
before. The room lights have separate paths on each visible face.

[Venezia](https://www.schuff.com/project/the-venetian-venezia-tower/)
is a distinct hotel addition. Its name lighting remains unconfirmed.
Leave it off. The [media guide](https://www.venetianlasvegas.com/content/dam/vlv/meetings/downloadable-pdfs/conventions-digital-media-guide.pdf#page=3)
documents other screens around the clock tower, pylons and Sands frontage.
Their existence supplies no evidence for a particular campaign. Keep
the gondolas, entrance, canals, pylons and clock tower separate from
the hotel walls. See [display evidence](STRIP-LIGHTS.md).

## Luxor

The [August 2020 announcement](https://sports.betmgm.com/en/blog/the-luxor-and-betmgm-reveal-new-ad-wrap/)
and [photograph on page 26](https://s22.q4cdn.com/513010314/files/doc_financials/2020/q3/3Q20-MGM-Resorts-Earnings-Presentation_vF.pdf#page=26)
support a gold lion and BetMGM lettering on the west pyramid. The
[pool reopening coverage](https://www.casinos.com/us/news/luxor-pool-reopens-after-months-long-makeover-what-s-new)
provides another exterior check. [Tower location](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt5733301aa5cc771e/luxor-hotel-property-map.pdf#page=2)
and [early photos](https://www.thewackyduo.com/2019/03/luxor-hotel-las-vegas-new-tower-room.html)
inform the separate Blue Man Group print above the pool.
The [north pylon](https://www.yesco.com/lasvegas/luxor-blue-man-group/)
is a different surface.

Both designs use original Blood shapes and the shared font. The west
tower uses the visible elevation of [way 136520124](https://www.openstreetmap.org/way/136520124)
from the [Nevada survey](../MAP.md) © OpenStreetMap contributors.
The 1 March 2019 and 14 August 2020 replay boundaries follow the month
of the earlier evidence and the announcement respectively. Recheck when
newer evidence shows a change. Short campaigns and the other pyramid
faces remain unresolved. The film darkens at night and stays present
after the [beam](LANDMARKS.md) shuts down. Zoomed-out coverage includes
the glass between the letters. At this scale the small type merges into
bands of ink.

## Grand Prix Plaza

The [481-foot shaped F1 roof](https://www.f1lasvegasgp.com/2024/11/samsung-fuels-race-day-thrills-at-formula-1-las-vegas-grand-prix/)
uses two curved strokes and an independent slanted numeral. The model
shows its resting mark. No race-day video is implied.

## Check the result

Run these with the registered local survey. Only the first command needs
source. The three views below are the hotel towers, Luxor and the paddock.

```sh
blood test --release --guard -k "Grand towers" -k "Changing hotel" -k Luxor -k "Printed area" -k Paddock
./projector --mountain-views 1798603200000 0 0 1798603200000 1280 1090 1798585200000 1220 46
./projector --ascii-check
```

Inspect the same sites at noon, dusk and night, then pan by one sample and
rewind. No name should illuminate a sky gap, canal or adjoining roof. At
city scale the brightest details should average into the wall without
becoming fixed-size icons. Keep local captures outside the repository.
