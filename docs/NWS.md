# A KLAS weather observation for the browser

Use the [National Weather Service latest station observation](https://api.weather.gov/stations/KLAS/observations/latest) only for the current scene. Its [documented API](https://www.weather.gov/documentation/services-web-api) and [OpenAPI schema](https://api.weather.gov/openapi.json) expose a GeoJSON feature with structured weather fields. The field `rawMessage` can be empty. Observations can be delayed, and the weather at Harry Reid International Airport may differ from weather across the valley.

An opt-in browser host can request `application/geo+json` using an ordinary HTTPS GET, the [browser's default User-Agent](https://github.com/weather-gov/api/discussions/312) and no credentials or location input. A December 28, 2026 check with the GitHub Pages origin returned HTTP 200 and `Access-Control-Allow-Origin: *`. The [Aviation Weather Center API](https://aviationweather.gov/data/api/) explicitly disallows cross-origin access. The existing native clients keep their own provider and parser.

## Integration

* Keep one `NwsReports{}` in memory. Stop reading at `NWS_LIMIT` (16,383 bytes), including after decompression. A successful refresh every 30 minutes matches the desktop. Respect cache headers and back off on failures. Pause polling when hidden or away from the current clock.
* Pass the complete byte slice and real Unix milliseconds to `nws_receive(mut state,raw,real)`. Invalid or older packets leave a fresh report intact. Repeating a report leaves its transition unchanged. Only a newer valid observation replaces it.
* Call `nws_conditions(mut state,real,current)` for each frame. The browser should gate both its independent time offset and the city dial. A held view receives no current weather. Returning to the present uses a still-valid observation. Turning the option off should reset the entire state.
* Display observation metadata from `state.report` only when current and `state.report.sky.at>0`. This is the station timestamp in milliseconds. Temperature is optional tenths of °C and visibility is optional whole metres. Neither quantity changes the shared renderer. An absent report means weather is unobserved.

## Translation

`nws_sample` checks the byte limit, JSON depth, unique field names on consumed objects, a single Feature, and the exact KLAS station identifier or canonical station URL. Both must agree when present. It reads the offset in the RFC 3339 timestamp and accepts the existing 90-minute age and 30-second future tolerances. It retains no input text.

The [WMO unit registry](https://codes.wmo.int/common/_unit?showStatus=accepted) and [NOAA wind conversions](https://www.aoml.noaa.gov/hrd/tcfaq/A14.html?print=yes) give 1 knot per 1.852 km/h. Accept explicit knots, km/h or m/s and directions in degrees. Convert speed to whole knots, reject values outside 0–180 and keep the desktop's 32-knot cap. A null or zero direction gives no fixed drift. The fountain effect caps its own wind at 18 knots. A supplied [MADIS quality flag](https://madis.ncep.noaa.gov/madis_sfc_qc_notes.shtml) must be C, S, V or G, with T also accepted for air temperature. Invalid optional measurements stay absent.

Require an explicit nonempty cloud observation and a present-weather array, each bounded to 12 entries. A lone CLR or SKC reports clear sky. Use the maximum mapped layer, with FEW, SCT, BKN and OVC represented by 2, 4, 6 and 8 eighths. Treat vertical obscuration (VV) as full cover for lighting. A valid empty weather array means no reported phenomena. Structured rain, drizzle, thunderstorms and compound [METAR codes](https://www.weather.gov/media/mhx/TAF_Card.pdf) drive the existing rain and diffuse glow. No weather is guessed from prose. Other recognized phenomena have no dedicated effects. New readings blend over 30 seconds.

Run `blood test --engine native --release --guard -k 'NWS KLAS'`. The tests use synthetic fixtures for leap day, offsets, clock boundaries, malformed inputs, cloud and wind data, missing values, duplicate deliveries, holds and transitions. One separate local check accepted a 4,381-byte station response, verified the decoded observation against its structured fields and expired it at the expected time. Recheck provider access and units after an API change.
