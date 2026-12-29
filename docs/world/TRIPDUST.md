# Blowing dust near Harry Reid International Airport

Compare the same [I-15 drive](DRIVE.md) at **5.75 km and 7×** on February 22, 2023 UTC.
At [05:46 UTC](https://xberenguer.github.io/mini-world-blood/drive/#drive=1677044459241,5750000,7000,wx)
look for streaks moving nearly straight up the screen, across both carriageways
and under the raised crossing. At [09:00 UTC](https://xberenguer.github.io/mini-world-blood/drive/#drive=1677056099241,5750000,7000,wx)
the airport reported dust only in the vicinity. The local streaks are absent.

Use a [weather archive](WEATHERARCHIVE.md) that includes the February 22
station and regional observations. The timestamps below are departures.
The car reaches the crossing 300.759 seconds later.

```sh
./projector --drive-at 1677044459241 5750000 7000 --weather
./projector --drive-at 1677056099241 5750000 7000 --weather
```

## Evidence and limits

| 9:46 p.m. PST · blowing dust | 1 a.m. PST · dust in the vicinity |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1677044459241,5750000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-dust.webp"><img src="../gallery/weather-drive-dust.gif" alt="Dust bands passing under the highway bridge" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1677056099241,5750000,7000,wx"><img src="../gallery/weather-drive-dust-later.webp" alt="The same crossing later without blowing dust" width="100%"></a> |

* At 05:46 the nearest reporting site, LAS, is 1,583 m away. The latest
  [routine or special airport report](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LAS&data=metar&sts=2023-02-22T04%3A00Z&ets=2023-02-22T09%3A05Z&tz=Etc%2FUTC&format=onlycomma&latlon=no&missing=M&trace=T&report_type=3%2C4)
  was at 04:56 UTC. It recorded blowing dust, visibility of three statute
  miles and wind from 220° true at 35 knots gusting to 55. The next report
  at 05:56 gave 16 knots and six miles. [Clark County, figure 3.3-7](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3Aa96b04b0-dffd-4803-a020-8a406b3ae89b/original/as/20230221-highwinddust-ee-narrative.pdf#page=94)
  also records that evening's visibility minimum on February 21 local time.
* At 05:46 MRMS measured zero rain at the car and GOES-West reported
  full cloud cover there. The [ground layer](../../src/regionaldust.blood)
  uses the station dust code. Reduced visibility, overcast and wind
  alone cannot trigger it. It requires a known wind direction, at least
  18 knots and visibility below six miles. It abstains on fog, haze,
  precipitation, recent wet ground at the site or a positive radar rate
  at the car. A newer report always replaces the earlier one.
* The wind transports the broad pattern at 18.01 m/s in the first replay.
  Correcting for grid convergence gives 11.31 m/s east and 14.01 m/s north
  on the UTM grid. The gust spread bends the finer streaks. The shapes,
  colour, contrast and five-kilometre support radius are illustrative.
  No individual source of sediment or local concentration was measured.
  Strength falls to zero from two to five kilometres and from 50 to 60
  minutes after observation, independently of the regional haze.
* At 7×, a fixed camera projects one second of wind travel about nine
  output pixels left and 68 up. A moving camera from 300.759 to 301.759
  seconds shifts the pattern about 83 left and 119 up. Both agreed to the
  nearest pixel in a comparison of the finished ASCII frames with and
  without the layer. Vehicles, buildings and decks draw above the dust.

## The same moment in Las Vegas

| Airport · February 21 | Airport · February 22 |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1677044760000,3365,1715,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-vegas-dust.webp"><img src="../gallery/weather-vegas-dust.gif" alt="Dust moves across open ground near the lit airport runways" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1677056400000,3365,1715,wx"><img src="../gallery/weather-vegas-dust-later.webp" alt="The same runway lights with no local dust streaks" width="100%"></a> |

With the public valley survey and the same archive, compare the I-15
crossing and the airport at 05:46 UTC, then the airport at 09:00 UTC.
These times select the frame directly. The clearest movement is over
the dark ground between the illuminated runways.

```sh
./projector --weather-proof 1677044760000 2543 2342
./projector --weather-proof 1677044760000 3365 1715
./projector --weather-proof 1677056400000 3365 1715
```

The [Vegas pass](../../src/vegasdust.blood) projects the broad streaks
in the same UTM coordinates as the drive. Every contributing sample
must be open ground in SUN1, including both sides of a half-sample pan.
The pass also excludes raised VIB1 and VLB1 surfaces and the central
plate. Traffic and foreground activity draw afterwards. A change in
station, report time, camera or scene time invalidates an earlier sample.
Switching weather off restores the original ground even at a held camera.
