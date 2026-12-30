# Mini World Blood

An animated ASCII city written in [Blood](https://blood-lang.org/). Las Vegas keeps local time, down to the queues at traffic lights and the last fountain show at midnight.

**[Explore live Las Vegas](https://xberenguer.github.io/mini-world-blood/)** · **[Full map](https://xberenguer.github.io/mini-world-blood/?region=full)** · [195 things to find](docs/EVENTS.md) · [Build](#build) · [macOS](#macos) · [Linux](#linux) · [Still gallery](docs/GALLERY.md) · [What’s simulated](DATA.md#what-is-real)

**[Explore Los Angeles](https://xberenguer.github.io/mini-world-blood/la/)** · [Offline download](https://github.com/xberenguer/mini-world-blood/releases/download/la-dog-beach-20261230/Los-Angeles.html) · [Los Angeles guide](docs/la/README.md) · [2 m ground comparison](docs/la/GROUND.md) · [Earth and the Mojave](docs/world/README.md)

**[Download Barcelona](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-harbor-20261230/Barcelona.html)** · [Zoom from Earth into Barcelona](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-harbor-20261230/Earth.html) · [Metro guide and replays](docs/BARCELONA-METRO.md)

**[Drive from Vegas to LA](https://xberenguer.github.io/mini-world-blood/drive/)** · [Download the offline drive](https://github.com/xberenguer/mini-world-blood/releases/download/weather-trails-20261229/I-15.html) · [Route and controls](docs/world/DRIVE.md) · [Cajon Wash in February 2024](docs/world/DRIVE.md#cajon-wash)

**[Download the Mojave with 10 m relief (793 MB)](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/Mojave-10m.zip)** · [Setup and six mountain views](docs/world/MOJAVE10.md) · [Smaller offline viewer (71 MB)](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-ten-20261230/Regional.html) · [25 m ground colour](docs/world/MOJAVECOVER.md) · [Seven ways across the desert](docs/world/MOJAVENETWORK.md)

**[Explore Earth](https://xberenguer.github.io/mini-world-blood/earth/)** · [Offline globe](https://github.com/xberenguer/mini-world-blood/releases/download/earth-bands-20261230/Earth.html) · [Zoom into 50 m terrain](docs/world/EARTHBANDS.md) · [Las Vegas at night and the San Gabriels at 200 m](docs/world/EARTHMOJAVE.md) · [Weather and historical replays](docs/world/WEATHER.md)

[Valley coverage](docs/VALLEYPLAN.md) · [57 city animations](docs/WATCH.md) · [56 Sphere designs in pictures](docs/SPHERE-SHOWS.md) · [Replays by date](docs/REPLAYS.md) · [City details](docs/DETAILS.md) · [Ideas](docs/IDEAS.md)

<a href="https://xberenguer.github.io/mini-world-blood/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/strip-day.webp?v=day-hold-2"><img src="https://github.com/xberenguer/mini-world-blood/releases/download/strip-day-1/strip-day.gif" alt="A day on the Las Vegas Strip. The sun rises, hotel shadows turn and the Sphere lights up again after sunset." width="100%"></picture></a>

[A day in 17 seconds](https://xberenguer.github.io/mini-world-blood/gallery/strip-day.gif?v=day-hold-2) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/vegas.webp?v=two-expressions-1) · [Replay the opening view](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0) · [Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira · Map data © Google and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

Choose **Full map** in the viewer, then **Load map** to add the outer neighborhoods, mountains and Lake Mead at your current position. The extra download is about 293 MB.

[Watch the skaters at Fontainebleau](https://xberenguer.github.io/mini-world-blood/#view=1798428600000,-368,-1243) or [visit the same deck in summer](https://xberenguer.github.io/mini-world-blood/#view=1782070200000,-368,-1243). Click or drag to move. Tap a time arrow for one minute, hold to speed up, or pick a time on the clock. Reload a replay to start it again. **Now** returns to live Vegas time without moving the camera. Try **Destinations → City tour** to explore hands-free.

The [browser view](docs/BROWSER.md) runs the same Blood scene at Las Vegas time. The illustrated edition uses [Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira, map data © Google, and [RTC Southern Nevada](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/) bus schedules. [Explore the street survey](https://xberenguer.github.io/mini-world-blood/?map=survey) to see the underlying terrain. Traffic is simulated. Live desktop reports can change the vehicles and weather you see. This is an independent project.

## Follow the February 2024 storm

[Two Sundays at Griffith Park](docs/la/GRIFFITHRUN.md) · [The Jean flood diversion](docs/world/JEANFLOOD.md#follow-the-same-driver) · [Game week at Allegiant](docs/STADIUMFEBRUARY.md)

Click a picture to open that exact scene. Press **Play** in Los Angeles to watch the approach.

| February 5 from orbit | One week later |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35000000,-117000000,11700000,1"><img src="docs/gallery/weather-earth-storm.webp" alt="Storm over the eastern Pacific and Southern California at 21:56 UTC" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,35000000,-117000000,11700000,1"><img src="docs/gallery/weather-earth-clear.webp" alt="More of Southern California visible at the same hour one week later" width="100%"></a> |

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707099660000,-16030000,-13060000,6800,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/weather-la-lax.webp"><img src="docs/gallery/weather-la-lax.gif" alt="Runway lighting and a modeled arrival through the rain at LAX" width="760"></picture></a>

[Still landing frame](docs/gallery/weather-la-lax.webp) · [Weather from orbit to street level](docs/world/WEATHER.md) · [The race moved ahead of the storm](docs/la/COLISEUM.md#a-saturday-race-before-the-february-2024-storm) · [Mountain Pass snow](docs/world/I15SNOW.md)

[Flamingo Wash rising at Nellis](docs/FLAMINGOWASH.md) · [I-15 reopening at Halloran](docs/world/HALLORAN.md) · [Long Beach sandbag pickup](docs/la/VETERANS.md) · [Ballona Creek after the storm](docs/la/BALLONA.md)

[The Mojave from Earth](docs/world/EARTHMOJAVE.md) · [Low tide at Playa del Rey](docs/la/BALLONA.md#playa-del-rey) · [Mojave River at Victorville](docs/world/VICTORVILLE.md) · [Umbrellas on Fremont](docs/VISITORRAIN.md) · [Practice resumes](docs/CLUBRAIN.md)

Satellite, radar, weather station and stream gauge records constrain these scenes. Individual aircraft, road spray, cloud texture and races are animated in Blood. The [source guide](docs/world/OBSERVATION-SOURCES.md) lists the dates and limits.

### What changed on the ground

| February 5 · Park closed | February 12 · Simulated ride |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,22136000,-23274000,4200,wx"><img src="docs/gallery/weather-la-buena-rain.webp" alt="Rain across the two motionless towers and the empty track" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,22136000,-23274000,4200,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/weather-la-buena.webp"><img src="docs/gallery/weather-la-buena.gif" alt="A violet train climbs the arch, turns and returns to the launch area" width="100%"></picture></a> |

[Why Knott’s closed](docs/la/BUENAPARK.md) · [Ride over Rio Hondo](docs/world/ELMONTE.md) · [The road closure in Las Vegas](docs/PUEBLA.md) · [Water pickup in Kyle Canyon](docs/KYLEWATER.md)

## Waiting at the Nevada state line

| February 2023 · Primm wind closure | Same road · estimated restart |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,2264927,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/weather-drive-primm.webp"><img src="docs/gallery/weather-drive-primm.gif" alt="Brake lights in a southbound queue at Primm" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054173073,16673927,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/weather-drive-primm-release.webp"><img src="docs/gallery/weather-drive-primm-release.gif" alt="The line starts to move in the estimated reopening window" width="100%"></picture></a> |

[Follow the queue at Primm](docs/world/PRIMM.md) · [Count the headlights](docs/world/IVANPAHFLOW.md) · [Dust at the airport](docs/world/TRIPDUST.md) · [A ballgame postponed](docs/AVIATORS.md#the-september-2023-rainout)

## Across Los Angeles

[Explore the 128 × 96 km map](docs/la/BASIN.md) from the San Gabriels to the coast. At street level, [Holiday Ice](docs/la/PEACOCKPLACE.md) opens for the winter and [the Coliseum](docs/la/COLISEUM.md) fills on game days. Select a picture to open that view, then press **Play**.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1288000,-8814000,19"><img src="docs/gallery/la-basin.webp" alt="The whole survey from the Santa Monica coast to the San Gabriel Mountains" width="100%"></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798428735000,-2136000,-1032000,20000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/la-holiday.webp"><img src="docs/gallery/la-holiday.gif" alt="Skaters circling the holiday tree at L.A. Live" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](docs/la/SOURCES.md)

[Compare the morning and afternoon on one low-rise block](docs/la/YARDS.md). Then try a [summer evening at the Music Center](docs/la/MUSICCENTER.md) or [takeoff at LAX](docs/la/README.md#flight-and-street-level).

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798389000000,-7480000,-45000,5200"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/la-houses.webp"><img src="docs/gallery/la-houses.gif" alt="Sunlight moves across low houses, streets and trees in Los Angeles" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](docs/la/SOURCES.md)

### Along the beach

[Walk a dog on The Strand](docs/la/HERMOSA.md) or [follow a rescue pickup to the tower](docs/la/TENTH.md).
At Pier Plaza, [pull up a chair on the roof](docs/la/HENNESSEY.md).

| The Strand | 10th Street |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784406310670,-14961001,-21027692,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/la-strand-dog.webp"><img src="docs/gallery/la-strand-dog.gif" alt="A leashed dog pauses, lowers its nose and resumes walking on the paved Strand."></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784418423500,-14992000,-21281000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/la-tenth-tower.webp"><img src="docs/gallery/la-tenth-tower.gif" alt="A red rescue pickup slows between the cones at the blue 10th Street tower."></picture></a> |

### At the port

[Follow the Catalina ferry, a pilot boat and a working container berth](docs/la/HARBOR.md). [Watch sailboats pass at Marina del Rey](docs/la/MARINADELREY.md).
The public replay simulates traffic. Click to open the same camera and press **Play**.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798569694500,-47000,-40520000,1720"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/la-pilot.webp"><img src="docs/gallery/la-pilot.gif" alt="A pilot boat runs beside the starboard side of a loaded container ship leaving Los Angeles."></picture></a>

## On the Strip

[Play the fountains](https://xberenguer.github.io/mini-world-blood/#view=1798437795200,0,0) · [Find the Rio](https://xberenguer.github.io/mini-world-blood/#view=1798437930000,0,0) · [Ride the High Roller](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0) · [Catch the fireworks](https://xberenguer.github.io/mini-world-blood/#view=1798790456600,-1540,-3212)

| Bellagio fountains | Plaza fireworks |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.gif?v=two-expressions-1" alt="Banks of white jets arc across the blue lake, then fall away in sequence" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/plaza.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/plaza.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/plaza.gif?v=two-expressions-1" alt="Gold and pink fireworks expand above Downtown Las Vegas near the Plaza" width="100%"></picture></a> |

| Rio | High Roller |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/rio.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rio.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rio.gif?v=two-expressions-1" alt="Violet and blue light travels up the two curved Rio towers" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/high-roller.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/high-roller.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/high-roller.gif?v=two-expressions-1" alt="Colored cabin lights rotate around the High Roller observation wheel" width="100%"></picture></a> |

| [Big Apple Coaster](docs/COASTER.md) | [Mandalay Bay tram](docs/TRAM.md) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1786212056000,1009,795"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/apple-coaster.webp?v=28a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/apple-coaster.gif?v=28a1" alt="A yellow train drops down the left side of the hotel, runs across the bottom and climbs toward the red rooftop loop." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798574893800,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bay-tram.webp?v=28t1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bay-tram.gif?v=28t1" alt="Two blue trains pass diagonally alongside Luxor. The train moving down to the right stops under a silver canopy while a rider crosses the footbridge." width="360"></picture></a> |

[A lap of the MGM Grand lazy river](docs/LAZYRIVER.md) · [Three stops on Flamingo](docs/EVENTS.md#rides-and-crossings)

Watch [a blush turn to tears](docs/WATCH.md#sphere-expressions) on the Sphere. Play [Flushed](https://xberenguer.github.io/mini-world-blood/#view=1798437512000,0,0) and [Crying](https://xberenguer.github.io/mini-world-blood/#view=1798437558000,0,0), then follow the water into [BEPIS](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,0,0). You can also [pick one of 56 simulated shows](docs/SPHERE-SHOWS.md) or [watch the countdown through midnight](https://xberenguer.github.io/mini-world-blood/#view=1798790391000,0,0). The [public ASCII edition](docs/SPHERE.md#bepis) can share a cycle with verified local recordings. See the [Paris tower, hotel and Strip lighting notes](docs/STRIP-LIGHTS.md). Each clip shows a continuous interval. The examples span different times and seasons. The two Rio towers share a lighting sequence, while the High Roller follows its own opening hours.

## Eight hours of sunlight

Watch the same tower from 8 AM to 4 PM in Las Vegas. A second of animation covers about an hour. The low winter sun carries the shadow much farther across the pavement. [Open both views with the full city](docs/WATCH.md#follow-the-sun) · [How the light moves](docs/SHADOWS.md)

| December 21 | June 21 |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/sun-winter.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sun-winter.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-winter.gif?v=two-expressions-1" alt="A winter tower shadow crosses the pavement" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/sun-summer.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sun-summer.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-summer.gif?v=two-expressions-1" alt="The same tower casts a short midday shadow in June" width="100%"></picture></a> |

## A year at Spanish Trail

<p align="center">
  <a href="docs/gallery/spanish-trail-year.gif"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/gallery/spanish-trail-year.webp"><img src="docs/gallery/spanish-trail-year.gif" alt="Tan winter fairways turn green in spring and fade again in fall around the ponds and houses at Spanish Trail" width="640"></picture></a>
</p>

Watch the fairways green up in spring. The small putting greens hold their color through more of the winter. Each frame advances three days, starting on January 1.

[Visit Spanish Trail in January](https://xberenguer.github.io/mini-world-blood/#view=1768507200000,-2880,3984) · [Compare July](https://xberenguer.github.io/mini-world-blood/#view=1784145600000,-2880,3984) · [How the seasons work](docs/GROWING.md)

<sub>Public survey · © OpenStreetMap contributors · Microsoft building footprints (ODbL) · Contains modified Copernicus Sentinel data 2023–2026.</sub>

## Neighborhoods beyond the Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798412400000,-9984,-5952"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-clock.webp?v=28n1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-clock.gif?v=28n1" alt="Sunlight leaves the roofs and different windows switch on and off around the park overnight." width="800"></picture></a>

[Start at three in the afternoon](https://xberenguer.github.io/mini-world-blood/#view=1798412400000,-9984,-5952) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-highlands-clock-view.webp?v=28n1) · 15 minutes per frame · Dec 27, 2026 · 3:00 PM PST

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-11518,-1368"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/city-bossa.webp?v=29g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/city-bossa.gif?v=29g1" alt="The light changes over the homes and long avenue at Bossa Nova Drive in Summerlin." width="580"></picture></a>

[Explore Summerlin](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-11518,-1368) · [Hope Valley Street](https://xberenguer.github.io/mini-world-blood/#view=1798412115000,1250,4736) · [More neighborhoods](docs/INNERBLOCKS.md)

The original map now includes [**41,542 more building outlines**](docs/INNERDEPTH.md) along residential streets. The small city download includes their roofs, windows and moving shadows, plus [measured road colors](docs/PAVEMENT.md) and [3.7 million ground samples](docs/GROUND.md) across seven city surveys. Choose **Full map** for [outer neighborhoods](docs/RIMBLOCKS.md), [measured roof colors](docs/ROOFCOLORS.md) and [I‑11 through Henderson](docs/OUTERHOMES.md#past-college-drive). The regional download adds 293 MB.

Explore [214,334 outer building outlines](docs/OUTERHOMES.md) and
[watch the headlights on I-15](docs/REGIONALTRAFFIC.md). On the
[connected Linux wallpaper](docs/world/DESKTOP.md), follow the same
camera south through [Jean](docs/world/JEAN.md#release-checks) to Los
Angeles. The [road checks](docs/ROADCHECKS.md) distinguish scheduled
trips, crossings and visible cars. The [three arterial replays](docs/ARTERIALS.md)
use historical counts. [Spring Mountain and Sands](docs/ROADCHECKS.md#counter-and-branch-checks)
still lack the turn counts needed to reconcile both sides of the Strip.

## New Year’s Eve

| Fontainebleau | Fremont Street |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/rink.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rink.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rink.gif?v=two-expressions-1" alt="Skaters move across a lit winter rink beside the blue hotel tower" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/fremont.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/fremont.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/fremont.gif?v=two-expressions-1" alt="Light patterns move down the Fremont Street canopy between downtown hotels" width="100%"></picture></a> |

At midnight fireworks rise over the Plaza. Downtown, the [street closures](docs/NEWYEAR.md) change where cars and pedestrians can go. The [winter rink](docs/OASIS.md) occupies the same deck as the summer pool.

## From the airport to the Strip

| Harry Reid International Airport | I-15 |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/landing.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/landing.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/landing.gif?v=two-expressions-1" alt="A simulated jet touches down and rolls along the runway in daylight" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/assistance.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/assistance.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/assistance.gif?v=two-expressions-1" alt="Emergency lights mark a simulated roadside stop beside passing traffic" width="100%"></picture></a> |

| Las Vegas Boulevard | Arena traffic |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/boulevard.gif?v=two-expressions-1"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/boulevard.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/boulevard.gif?v=two-expressions-1" alt="Headlights approach a queue near the Bellagio lake as brake lights brighten" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/traffic.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/traffic.webp?v=two-expressions-1" alt="Traffic entering the south Strip and parking areas before an arena event" width="100%"></a> |

Follow a simulated [aircraft](docs/AIRPORT.md) from the runway to a gate. On the freeway, a [roadside incident](docs/INCIDENTS.md) can close a lane. Closer to the Strip, brake lights brighten as cars slow. [Arena events](docs/ARENA.md) change demand on the approach roads.

## Game day and after dark

| Kickoff at Allegiant | An evening concert |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/gameday.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gameday.webp?v=two-expressions-1" alt="A brightly lit stadium roof and full parking lots during a daytime game" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/concert.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/concert.webp?v=two-expressions-1" alt="The same arena after dark with a violet concert glow beneath the roof" width="100%"></a> |

| Summer at the pool | Winter at the rink |
|:---:|:---:|
| <a href="https://xberenguer.github.io/mini-world-blood/gallery/summer.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/summer.webp?v=two-expressions-1" alt="A blue curving tower and the Fontainebleau pool deck in summer daylight" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/gallery/winter.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/winter.webp?v=two-expressions-1" alt="The same deck lit up for skating in winter" width="100%"></a> |

The [stadium calendar](docs/LANDMARKS.md) changes the roof lighting, crowds and parking. Arrivals fill the [lots](docs/STADIUMLOTS.md) before kickoff. After the game, traffic reverses.

<a href="https://xberenguer.github.io/mini-world-blood/gallery/south-strip.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/south-strip.webp?v=two-expressions-1" alt="Las Vegas Boulevard at night, from Bellagio to the beam on Luxor" width="100%"></a>

[See the Luxor beam up close](https://xberenguer.github.io/mini-world-blood/gallery/luxor.webp?v=two-expressions-1) · [Explore Downtown](https://xberenguer.github.io/mini-world-blood/gallery/downtown.webp?v=two-expressions-1) · [View the airport](https://xberenguer.github.io/mini-world-blood/gallery/airfield.webp?v=two-expressions-1)

## Build

The final frame is a 512 × 238 character grid. Everything shares one printable 5 × 7 ASCII font, including the airport trains, planes, pedestrians and fountain jets. Motion is sampled between cells, then resolved to a character, ink and background for each affected cell. The top and bottom rows lose one scanline each to fit 2560 × 1664.

Use Blood 0.0.22. Both targets use the same simulation, clock, projection and ASCII renderer. See [package.blood](package.blood) for the native links.

- On Apple silicon, install the Xcode Command Line Tools. Blood calls AppKit, Core Graphics, Image I/O and Core Animation directly.
- On ARM64 Linux, install LLVM, Clang, LLD, GTK 4.16 or newer, gtk4-layer-shell, GdkPixbuf, GLib, Cairo, libGL, GStreamer with gstapp and libcurl. On GTK 4.16–4.22 the Linux timing log uses presentation timestamps. [GDK 4.24 and newer](https://docs.gtk.org/gdk4/method.FrameTimings.get_result.html) can also report discarded frames.

```sh
blood test --release
blood build --release -o projector
./projector --time
```

## Las Vegas

Save the original [Las Vegas City 1 desktop wallpaper](https://themini.world/wallpapers/#las_vegas) at 7680 × 4320 as `strip-8k.jpg` in the project directory. Use it under the creator’s terms.

```sh
./projector --prepare
./projector --pan-prepare
./projector --city-proof
```

Open `proof.ppm` to check a frame without starting a window or desktop layer. Keep the source illustration, prepared PNGs, optional timetable and any renders containing the downloaded illustration local.

For the southern resorts, Allegiant Stadium and airport, follow [the optional map instructions](MAP.md). The extra coverage is drawn locally from OpenStreetMap data. Both platforms can pan in two dimensions when it is present. The [Luxor beam and stadium lights](docs/LANDMARKS.md) follow sunset and dated fixtures. On game days, [lots and pickup areas](docs/STADIUMLOTS.md) fill and empty around Allegiant. The [airport model](docs/AIRPORT.md) follows aircraft through landing, taxi, parking and takeoff.

The optional [moving shadows](docs/SHADOWS.md) follow the Vegas sun across the survey. Compare the [South Point pool and marquee](docs/SOUTHPOINT.md) at breakfast and after dark, or watch [blue and mint lights travel across Resorts World](docs/rwglass.md). Reported aircraft use [model dimensions](docs/jettypes.md) and [estimated paint](docs/airpaint.md).

Run `./projector --city-weather` on either platform to add [live observations](DATA.md#live-inputs) to the city. Flight data from [adsb.fi](https://adsb.fi/) is for personal, noncommercial use. In the airport view, **cyan tails** identify reported aircraft. **Amber tails** identify simulated aircraft. Parked aircraft and service carts follow a model even when reports are on. A nearby report takes priority. Only the offline city and time previews use the simulated runway traffic.

For the STRAT, Arts District and Downtown, follow [the optional north map instructions](docs/NORTH.md). Use the same public Nevada extract. The camera can then cross the original view in any direction, from the airport to Fremont Street. Both hosts share the [walks and gathering times](docs/NORTHWALK.md).

The [optional valley extension](docs/VALLEY.md) adds Town Square, Sunset Park, Silverton and South Point. With the north and south maps installed, run `./projector --valley-prepare` in the same directory. This uses the public Nevada extract already on disk. It leaves the two existing maps and original artwork alone.

The [west valley](docs/WEST.md) adds North Las Vegas Airport, Springs Preserve and [Lake Sahara](docs/SAHARA.md). Use `./projector --sun-prepare` and `./projector --west-prepare` with the same Nevada extract. Pan left or pick **LV → West valley** on macOS. The view stays where you put it. You can also [capture a fixed camera and time](DEVELOPMENT.md#reproduce-a-camera-view-on-linux-or-macos) without opening a window.

Continue to [Summerlin](docs/SUMMERLIN.md) with `./projector --summerlin-prepare` after preparing the matching west survey. In the browser, choose **Las Vegas Ballpark** or **Desert Shores** to load the next map. On the Mac both stops are under **LV → West valley**. [Catch the first pitch](https://xberenguer.github.io/mini-world-blood/#view=1774663860000,-9728,3780) or [watch the paddle boat](https://xberenguer.github.io/mini-world-blood/#view=1784395854000,-10080,-700).

For an [offline frame on macOS or Linux](DEVELOPMENT.md#reproduce-a-camera-view-on-linux-or-macos), run `./projector --view-proof 1798428750000 1361 1061` in the prepared data directory. It writes `view-proof.ppm` without opening a window, contacting a feed or moving the desktop.

### macOS

Run `./projector --city` or just `./projector` for a resizable, offline window. The full 2560 × 1664 raster fits inside the window at its original aspect ratio. Tap near an edge to move one step, hold to keep moving or drag to position the view. The focused window also accepts **W A S D** for a tap or hold in any cardinal direction and **H** or **Home** to center on the Strip. Vertical travel requires the optional map. Tap ← or → for one minute earlier or later. Hold either arrow to scroll through the last 24 hours. Press **L** for live time or **Esc**, **⌘W** or **⌘Q** to quit. Restarting restores the current clock and centered view.

`./projector --desktop` opens a click-through window behind the desktop icons. Both `--desktop` and `--desktop-live` start on the central Strip and keep the camera there until you move it. The live version enables observations. To start a tour, choose **LV → Tour the map** or run `--desktop-tour` offline with the extended map. The **LV** menu changes district, moves time by an hour, resets to now or switches the live feeds on and off. It shows feed status and source credits. Choose **LV → Quit Mini World** in the menu bar to remove it. The app never changes the wallpaper, installs a login item or saves settings. The window targets 60 updates per second and desktop mode targets 30. Both suspend drawing while hidden or fully covered.

Use **LV → Move map** for left, right, up or down. A step stops the tour. **Hold this view** stops the camera mid-trip and lets the city keep moving. **LV → Central Strip** returns smoothly in under a second without changing the clock. Finder keeps the desktop clicks. [Camera controls and map limits](docs/CAMERA.md) cover smaller maps and the focused window.

On the south map choose [**Tropicana & Ballpark**](docs/BALLPARK.md), [**Allegiant Stadium**](docs/FIELD.md) or [**UNLV · Thomas & Mack**](docs/MACK.md) in the **LV** menu. The north and valley maps give the camera more room to center each building.

With the north map, choose **LV → North Strip & The STRAT**, **Downtown & Fremont Street** or [**Fontainebleau & Oasis**](docs/OASIS.md). The valley extension adds **Town Square**, **Sunset Park**, **Silverton**, **South Point** and [**Ethel M Cactus Garden**](docs/GARDEN.md). **Tour the map** resumes the loop. Each stop lasts 40 seconds on the north map or 24 seconds in the expanded valley. Travel takes eight seconds.

### Linux

Run `./projector --city` offline or `./projector --city-weather` for [optional live data](DATA.md). The wallpaper needs Wayland layer shell and defaults to `eDP-1` at 2560 × 1664. Set `MINI_WORLD_OUTPUT` to another connector name if needed. Drag anywhere on the exposed wallpaper. Spread two fingers over the map to zoom in around the pointer or pinch to zoom out. A click in the middle leaves the map still. Within 200 pixels of an edge, tap for a diagonal step or hold to travel toward the nearest corner. See [the four click areas](docs/CAMERA.md#moving-around).

Once the clock is ready, it accepts `SIGUSR1` for one minute earlier, `SIGUSR2` for one minute later and `SIGWINCH` for live time. No global shortcuts are installed.

[Optional clock and camera shortcuts](docs/CAMERA.md#omarchy) · Tap **Command + F11 / F12** to step two weeks earlier or later. Hold to keep stepping. **Command + F6** returns from preview to live time. · On an Apple keyboard, press **Command + F3** when configured.

Hosts can send action `6` to return to the original Strip and Sphere framing at `(0, 0)`. It cancels an edge hold, drag or glide, leaves the map loaded and preserves the selected time. On Linux the action uses the same [ordered input queue](src/shift.blood) as the clock controls. The window host can pass it to `window_controls`.

Both platforms run at real speed. A held key accelerates through the previous 24 hours. Release to keep the selected time running at 1×. Moving details settle over half a second. A new press or live reset takes effect immediately.

## Verification

Run `python3 tools/vegas_check.py` with Blood on your path to test the shared renderer offline. It exercises 56 moving frames and two fixed scenes without a display or artwork.

- Run [`tools/gallery.sh check`](DEVELOPMENT.md#ascii-gallery) to verify the survey archive. The [illustrated release](DEVELOPMENT.md#ascii-gallery) checks its own stills and animation frames with the same font.
- Run `./projector --ascii-check` with the registered city and prepared valley, including the airport people mover, to verify each character in the finished frames.
- On either system, run `./projector --show-proof` and `./projector --nye-proof` separately. Each overwrites `proof.ppm`. Compare it before the next run. For a direct comparison, use identical `strip.png` and `margins.png` on both systems and omit `deuce.json`. Native JPEG decoding and resampling can produce different input pixels.
- On macOS, run `./projector --window-check` twice to exercise startup, animation, three resizes and clean exit. Each run requires 96 updates, changing frame pixels and at least four distinct backing sizes.
- With the extended map, run `./projector --event-check` for a Rio arrival, after-midnight lounge departure, pregame rush, postgame exit and quiet evening. Inspect the five local `event-*.ppm` files and six `stadium-*.ppm` frames covering game day, a concert and a quiet evening.
- Run `./projector --frame-check` to compare the Strip at fixed times. With the extended map, `./projector --tour-check` also measures moving and stationary views, then checks each final frame against a full redraw. See [timing notes](docs/PERFORMANCE.md). On the full map, [check all 17 regional camera paths](docs/PERFORMANCE.md#regional-camera-motion) with `./projector --ridge-motion-check`.
- With the north extension, `./projector --north-check` verifies the map, redraws the show and exports eleven local views. The tour check then covers 14 scenes.
- With all three maps, run `./projector --valley-check` for 120 ground comparisons, 121 full redraws and twelve pictures of the eastern and southern valley.
- Use `./projector --valley-events` on the [registered v2 survey](docs/VALLEY.md#follow-a-journey) to check 68 dated views, including the ballpark, UNLV, both seasonal venues, [Symphony Park performances](docs/SYMPHONY.md) and [museum visitors](docs/DISCOVERY.md). Follow a [KLAS landing](docs/AIRPORT.md), [Route 117 at South Point](docs/RTC117.md) or a [simulated freeway clearance](docs/INCIDENTS.md).
- With both extensions, run `./projector --newyear-check` to inspect six [fixed New Year views](docs/NEWYEAR.md#inspect-the-scene-offline) at any time. The `newyear-*.ppm` files stay local.
- See [data and checks](DATA.md) for offline diagnostics and the optional Deuce timetable.

## Source

[main.blood](src/main.blood) selects the output mode. [living.blood](src/living.blood) advances the scene and [macwindow.blood](src/macwindow.blood) or [onepic.blood](src/onepic.blood) presents the output. The clock, roads and landmarks are specific to Las Vegas. See [development notes](DEVELOPMENT.md) for the frame loop, camera and input. See [progress and next checks](PROGRESS.md).
