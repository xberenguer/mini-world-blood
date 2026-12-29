# A reported flood closure at Alexander and Puebla

[Watch the southbound approach at 4:10:58 p.m.](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1693696258500,-1604,-8354,wx)
on Saturday, September 2, 2023. Look for the orange marks near the center
of the three-way junction. Cars hold back on Puebla Street and at the end
of East Alexander Road. [Compare the same minute a week later](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1694301058500,-1604,-8354,wx).

| 4:10 p.m. · Reported closure | 4:16 p.m. · Ordinary traffic model |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1693696258500,-1604,-8354,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-puebla.webp"><img src="gallery/weather-vegas-puebla.gif" alt="Orange marks at Alexander and Puebla hold back cars during the closure replay" width="250"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1693696560000,-1604,-8354,wx"><img src="gallery/weather-vegas-puebla-later.webp" alt="Same camera at 4:16 p.m. after the modeled hold" width="250"></a> |

The second view is a control. The actual reopening time is unknown.

## What the reports establish

[KTNV's Saturday updates](https://www.ktnv.com/news/flood-watch-stay-updated-as-las-vegas-could-experience-rain-gusty-winds)
list this junction among the flash flood closures announced by Clark County
officials at the 4:10 p.m. update. The [Las Vegas Review-Journal](https://www.reviewjournal.com/local/weather/flash-flood-watch-issued-for-most-of-clark-county-for-labor-day-weekend-2897728/)
also reported a Friday closure here, citing county spokesperson Stacey Welling.
The accounts leave the duration, continuity and reopening time unknown.

The replay marks **only the Saturday bulletin minute**, 16:10 PDT
(23:10 UTC, Unix milliseconds `[1693696200000, 1693696260000)`).
This clock works with weather on or off. The independent [regional weather
survey](world/MOJAVEWEATHER.md) for 23:10 shows cloud cover and a radar
rate of 0 mm/h at the junction. That rate cannot tell us how much water
remained on the road. The replay adds no rain or standing water here.

## Position and traffic model

The September 2 map puts [node 137481209](https://www.openstreetmap.org/node/137481209)
at 36.2328283, -115.0712442. Puebla runs through the junction. Both
carriageways of Alexander lie to its west. To repeat the check, run this
query in [Overpass Turbo](https://overpass-turbo.eu/).
Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0.

```text
[out:json][timeout:20][date:"2023-09-02T23:10:00Z"];
(node(137481209); way(id:14306075,176605213,1083098179,1043347758););
out geom;
```

| Direction | Historical ways | Regional route index | Free-flow time at junction |
| --- | --- | ---: | ---: |
| Puebla north | 14306075, 176605213 | 6196 | 17.097 s |
| Puebla south | 176605213, 14306075 | 39063 | 63.548 s |
| Alexander east | 1083098179 | 41179 | 268.568 s |
| Alexander west | 1043347758 | 35493 | 0 s |

The [regional traffic model](REGIONALTRAFFIC.md) supplies every car.
The orange marks are map symbols. Stop positions, queue lengths and the
release pattern are simulated. Cars due at the holding point during the
bulletin minute brake about 25 m short of the junction. Each approach
keeps its arrival order. The westbound route starts here, so four scheduled
departures wait off the map and one following departure shifts to keep its
place. Each stream resumes at two-second intervals as the marks clear.
The model tracks delayed cars for up to seven more minutes so they can
finish their trips through the ordinary signals.

## Replay checks

Run `projector --weather-proof 1693696258500 -1604 -8354` with the
regional packs, or use `--mountain-proof` for the traffic alone. The
native frame matches the ordinary simulation at 23:09:59.999 and 23:16 UTC,
a week later and at the nearby camera `1726 -8640` during the bulletin.
The Blood tests matching `Puebla` cover both minute boundaries, ticket
order, continuous motion on all three approaches, pan edges and occlusion.
