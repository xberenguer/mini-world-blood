# East Strip architectural details

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798410000000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-blocks-view.webp?v=city1" alt="The eastern edge of the illustrated Strip in afternoon light"></a>

The three Signature towers step down toward the right edge. Use them to line up the facade checks.

The coordinate system is the original 1280 × 832 illustration, measured right and down from its upper left. The survey covered x > 900 from the top to the bottom of the plate. The table gives half-open registration rectangles. Actual edits follow smaller wall profiles inside each rectangle. Street identities were cross-checked against [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The shapes and sample spacing are visual estimates on this projection.

| Site | x and y ranges | Evidence and interpretation |
| --- | --- | --- |
| Signature III, II, I | 1179–1191 × 519–563, 1199–1211 × 538–578, 1217–1230 × 565–597 | The [April 2022 end view](https://commons.wikimedia.org/wiki/File:The_Signature_at_MGM_Grand_2022-04-01.jpg) shows paired narrow gold glazing strips flanking a broad pale center. The [broad side](https://commons.wikimedia.org/wiki/File:The_Signature_at_MGM_Grand_Tower_I.jpg) has a different window pattern. Keep the separate entrance canopies and omit the top of I inside the golf range registration. |
| Marriott’s Grand Chateau | 1099–1145 × 569–613 | The [resort plan](https://ownerservices.marriottvacationclub.com/webcopy/images/resort-map/VG_sitemap.pdf#page=1) separates the three wings and fifth-floor pool terrace. The [exterior](https://assets.talentronic.com/photos/employers/239766/617383_l.jpg) supports warm piers, recessed windows, green roof edges and terrace fascia. Stop the left wing above the protected pavement. |
| Elara | 1075–1117 × 503–569 | [Hilton](https://www.hiltongrandvacations.com/en/resorts-and-destinations/las-vegas/elara-a-hilton-grand-vacations-club), [2019 glazing](https://commons.wikimedia.org/wiki/File:Elara,_Hilton_Grand_Vacations_-_Las_Vegas_02.jpg) and [pool elevation](https://www.intervalworld.com/images/_resd/jpglg/ii_phw8.jpg) support a sloping blue glass plane, vertical offsets and a thin plinth edge. Retain the red return, lettering and large reflection. |
| Polo Towers | 1086–1129 × 626–661 | [Hilton aerial, 2023](https://images.ctfassets.net/7wysglnggt4p/104ELfKykCfCVf91EYuxVf/17ed2866cba0ba82fd182b894b4a30c5/LASPT-EXT-AERIAL-2023-002.jpg) shows warm balcony rails with recessed dark openings on two returns. |
| Westin | 954–995 × 348–383 | [Marriott gallery](https://www.marriott.com/en-us/hotels/lasvw-the-westin-las-vegas-hotel-and-spa/photos/) and [front](https://qtxasset.com/quartz/qcloud1/media/image/hotelmanagement/1525152485/Westin-Las-Vegas-Exterior.jpg) show the dark upper band and pale piers across offset wings. |
| Platinum | 1072–1106 × 339–370 | [Architect’s elevation](https://ericmiller-architect.com/media/2023/1/platinum2.jpg) shows white balcony edges, ochre and terracotta around the setback. |
| 3800 and 3883 Howard Hughes Parkway | 1086–1104 × 117–144, 1050–1078 × 147–179 | [3800](https://s3.amazonaws.com/realnex.production/ListingAttachment/4007033/15158566.pdf#page=2) has salmon piers and an inset dark central strip. [3883](https://images4.loopnet.com/d2/Zcwrh0ZGKJZnFMCTPcdrrtVE9XVq3Dewxb8dVhCuPcs/document.pdf#page=1) has blue glazing with pale horizontal separators. |

## Scope and checks

Run `east_architecture(mut day,mut night)` once at the end of the registered extension branch of `join_exposures`. Each daylight RGB stamp must match independently. A changed site skips both exposures. The maximum daylight movement is 18 per channel. Night relief scales existing channels and leaves black, bright lights and both high bytes intact. No new lighting, signage, screen content, ground shadows or per-frame work.

Exact floor counts, coatings, hidden podium boundaries and current campaigns cannot be recovered from the illustration. Window rhythms represent groups of openings. Adjacent venues, uncertain roofs and existing detailed landmarks were excluded.

Three isolated guarded Blood tests cover registration failure, protected regions and exposure limits. A private original-plate run matched and changed all ten sites. It changed 3,975 daylight samples starting at x = 961 and retained the original golf range and pavement hashes. The isolated ASCII converter repainted changes and then stabilized at daylight, half blend and night using a synthetic dark exposure. Full joined lighting and live zoom remain unverified.
