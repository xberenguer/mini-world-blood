# A rainy morning on Fremont and at the Welcome sign

On Monday, February 5, 2024, visitors bought umbrellas on Fremont Street
and queued for photographs at the Welcome sign. The [Las Vegas Review-Journal](https://www.reviewjournal.com/?p=2993879)
documented both scenes. A [July 2022 shower](https://www.reviewjournal.com/local/weather/monsoon-rain-returns-to-las-vegas-minor-flooding-reported-2612537/)
also brought umbrella sales and people sharing cover at the sign.

## Two views at 10:01 a.m. PST

| Rain at the Welcome sign | Dry comparison |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707156052600,2350,1408,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-sign-rain.webp"><img src="gallery/weather-vegas-sign-rain.gif" alt="Bright umbrellas move through the photo line at the Welcome sign" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707760864600,2350,1408,wx"><img src="gallery/weather-vegas-sign-dry.webp" alt="Queue on the same island a week later" width="100%"></a> |

[Still of the Welcome sign](gallery/weather-vegas-sign-rain.webp)

| Rain on Fremont Street | Dry comparison |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707156061200,-1540,-3212,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-fremont-rain.webp"><img src="gallery/weather-vegas-fremont-rain.gif" alt="Small colored umbrellas travel past the Fremont Street storefronts" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707760864600,-1540,-3212,wx"><img src="gallery/weather-vegas-fremont-dry.webp" alt="Same Fremont storefronts in dry conditions" width="100%"></a> |

[Still of Fremont Street](gallery/weather-vegas-fremont-rain.webp)

Use the public survey with [weather replay](VEGASWEATHER.md) on. Both
comparisons use the same local clock one week later.

| Camera | Monday, February 5 | Monday, February 12 |
| --- | --- | --- |
| [Photo island](WELCOME.md) · 2350, 1408 | [Join the line](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707156052600,2350,1408,wx) · [Watch the flash](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707156064600,2350,1408,wx) | [Dry morning](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707760864600,2350,1408,wx) |
| [Fremont](NORTHWALK.md) · −1540, −3212 | [Follow the bright T shapes](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707156064600,-1540,-3212,wx) | [Dry morning](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707760864600,-1540,-3212,wx) |

The [Iowa Environmental Mesonet archive](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LAS&station=VGT&data=wxcodes&data=vsby&data=p01i&year1=2024&month1=02&day1=05&hour1=17&minute1=00&year2=2024&month2=02&day2=05&hour2=19&minute2=00&tz=UTC&format=onlycomma&report_type=3&report_type=4)
records rain, mist and three miles of visibility at VGT at 9:53 a.m.
and LAS at 9:56 a.m. Hourly totals were 0.12 and 0.09 inches, respectively.
At 10:01:04.6 the [regional replay](world/WEATHER.md) also supplies a
radar estimate of 1.60 mm/h at the downtown camera and 1.20 mm/h near
the sign. These estimates describe areas around the cameras. Neither
station measured the rain on a particular visitor.

The [response](../src/visitorrain.blood) is simulated whenever a current
local reading shows falling rain. Each group has a stable preference.
At the sign a party folds its umbrella to pose and opens it on the way
back. On the Fremont sidewalks and diagonal crossings, selected walkers
use a colored `T` in their usual `i` cell. The canopy audience, walking
routes, signals, queue order and flash times stay on their existing
clocks. The model makes no claim about closures or exact visitor counts.

Run `blood test --release --guard -k "Rainy visitors"` for clock limits,
weather transitions, photo timing, camera motion and printable output.
