# Las Vegas data

## Transit

The Deuce uses [RTC Southern Nevada](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/) stop times and route geometry. The optional timetable importer uses Python 3 and the standard library. It expects the **August 2026_20261103** release of [google_transit.zip](https://developer.rtcsnv.com/transitData/google_transit.zip).

```sh
python3 tools/make_deuce.py google_transit.zip
./projector --rtc-check
./projector --ride-check
```

The importer verifies the archive and the generated `deuce.json` against known hashes. RTC replaces the ZIP periodically. If it changes, the city still runs without a timetable. Check the new route, shape and stop IDs before updating the importer.

## Live inputs

On macOS and Linux, `--city-weather` can fetch [NOAA airport weather](https://aviationweather.gov/data/api/) for KLAS, [RTC trip updates](https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs) and aircraft near Las Vegas from [adsb.fi](https://adsb.fi/). Flight data is for personal, noncommercial use under [adsb.fi’s terms](https://github.com/adsbfi/opendata#terms). Bus locations between stops are estimates. Shifted time omits current observations. [Airport movements](docs/AIRPORT.md) use an 11-second buffer. Reports can be late, partial or absent.

On macOS, `--desktop-live` starts a live tour. `--city`, `--desktop` and `--desktop-tour` start offline. Use **LV** in desktop mode to switch sources. Requests use fixed Las Vegas locations. The [Mac transport notes](docs/OBSERVATIONS.md) describe limits, storage and source credits. The platform hosts handle HTTPS. Shared Blood code parses and renders the observations.

Run `./projector --data-check` once with an internet connection and a current timetable to check the three inputs without a display. Stop other live copies first to avoid duplicate requests. Compare aggregate freshness and matching trip counts. A zero in-view count can be accurate between flights or buses.

## Local simulation

* [NDOT TRINA](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) hourly counts inform traffic demand. [RTC FAST](https://challenger.nvfast.org/SPM/) observations inform representative signal cycles. Neither reports the current traffic light color.
* [Bellagio’s schedule](https://bellagio.mgmresorts.com/en/entertainment/fountains-of-bellagio.html) sets show times. Jet patterns and building displays are local animations.
* [District lighting](src/districts.blood) uses [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. The grid combines five monthly composites from 2025 via [Esri](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer), taking rounded, capped medians. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Elvidge et al., 2017](https://doi.org/10.1080/01431161.2017.1342050).

## Offline checks

After preparing the map, `--city-check` exercises the scene, `--motion-check` checks animation seams and `--pan-check` measures camera updates. These modes run without a desktop layer.

A normal checkout keeps history in memory. For persistent history on Linux, [history.blood](src/history.blood) expects a dedicated release directory with a matching marker in `../../State`. Only one process can hold the write lock.
