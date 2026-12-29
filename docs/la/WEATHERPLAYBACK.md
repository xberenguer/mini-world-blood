# A wet Monday and a clear one

| Rain over Los Angeles | The same camera one week later |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707170160000,-1000000,-7900000,61,wx"><img src="../gallery/weather-la-storm.webp" alt="Low clouds over the Los Angeles basin and the Santa Monica mountains" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707774960000,-1000000,-7900000,61,wx"><img src="../gallery/weather-la-clear.webp" alt="Hills, street grid and Pacific shoreline visible a week later" width="100%"></a> |

Try **Feb 4 · LAX landing** in the places menu for Sunday evening. [More replays and data](../world/WEATHER.md)

These six sampler tests compare the [February 2024 atmospheric river](https://www.wpc.ncep.noaa.gov/storm_summaries/event_reviews.php?YYYYMMDD=20240204&product=h2)
with two dry controls. Choose a station and the UTC milliseconds below.
Reports are the latest at or before playback, zero to nine minutes old.
Local times are PST in both cities. Visibility is in statute miles.

| UTC ms | February 2024 PST | What to check |
|---|---|---|
| `1707094560000` | 4, 16:56 | Burbank BUR rain and mist, 2 mi, 110° at 21 kt gusting to 38. Las Vegas LAS dry, 10 mi. |
| `1707105360000` | 4, 19:56 | Downtown LA USC CQT heavy rain and mist, 1¾ mi, broken at 700 ft. LAS dry. |
| `1707162960000` | 5, 11:56 | Santa Monica SMO heavy rain, 2 mi. LAX light rain, 6 mi just 10.76 km away. Henderson HND wind missing. |
| `1707170160000` | 5, 13:56 | SMO heavy rain and mist, 1½ mi. Van Nuys VNY light rain, 7 mi. LAS and North Las Vegas VGT light rain, 10 mi. HND has no present rain code. |
| `1707645360000` | 11, 01:56 | All nine CLR and 10 mi. LAX calm, SMO variable 4 kt, LAS 340° at 20 kt gusting to 27. |
| `1707774960000` | 12, 13:56 | Same hour one week later. All dry, 10 mi. LAS few clouds at 25,000 ft, eight stations CLR. |

Use [present weather](https://www.weather.gov/media/surface/SFCTraining.pdf)
for light `-RA`, moderate `RA`, heavy `+RA` and mist `BR`.
[IEM](https://mesonet.agron.iastate.edu/request/download.phtml?network=CA_ASOS)
`p01i` accumulates since the previous hourly reset. Never sum special reports.
[NOAA LCD v2](https://www.ncei.noaa.gov/products/land-based-station/local-climatological-data)
processes overlapping station reports. At 13:53 on the 5th Long Beach LGB
had light rain with 0.52 in IEM and 0.12 in LCD hourly precipitation.
The 4th and 5th together gave 7.03 inches at CQT and 0.44 at LAS by NOAA daily totals.
Trace, missing and zero differ. Preserve missing winds separately from calm
`00000KT` and variable `VRB`. Keep IEM's fourth cloud layer when LCD has three.

## Recheck the archives

The [checker](../../tools/weather/check_la_cases.py) prints four bounded URLs.
Keep the CSVs outside the checkout. IEM times are UTC, LCD times local standard.
The checks cover 38 paired reports and eight NOAA daily totals.

```sh
cache=$(mktemp -d)
python3 tools/weather/check_la_cases.py --sources | while read -r name url
do
  curl -fsSL --retry 2 --max-time 60 "$url" -o "$cache/$name" || exit 1
done
python3 tools/weather/check_la_cases.py --verify "$cache"
```
