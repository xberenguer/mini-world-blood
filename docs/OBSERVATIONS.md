# Live observations on macOS

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798402811600,2682,1533"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/landing.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/landing.gif?v=vegas1" alt="A simulated aircraft descends over the airport approach." width="515"></picture></a>

[Replay an approach](https://xberenguer.github.io/mini-world-blood/#view=1798402811600,2682,1533) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/landing-view.webp?v=vegas1) · The capture uses the offline flight model. It contains no live aircraft reports.

The [Mac reader](../src/macfeed.blood) polls three fixed HTTPS endpoints in live mode. Start a window with `--city-weather` or a click-through desktop with `--desktop-live`. The desktop opens on the central Strip and keeps the camera still until you move it or explicitly select a tour. The **LV** menu reports source age or availability. You can switch to offline mode and quit from this menu. It uses the same [airport weather](../src/weather.blood), [trip update](../src/rtfeed.blood) and [aircraft](../src/flights.blood) parsers as Linux. All scheduling, filtering and animation logic is Blood. Foundation handles HTTPS with its default certificate checks.

| Source | Next request after success | Maximum body | Display |
| --- | ---: | ---: | --- |
| [adsb.fi](https://adsb.fi/) within [14 nautical miles](REGIONAL-AIRPORTS.md) of a fixed Las Vegas point | 5 s | 262,143 bytes | Interpolated tracks trail the clock by 18 s. [Eligible KLAS arrivals](AIRPORT.md#when-ground-reports-stop) can finish taxiing in amber. A packet older than 19.6 s cannot draw a track. |
| [RTC Southern Nevada](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/) GTFS Realtime trip updates | 35 s | 1,048,575 bytes | Positions between stops are estimates. Feed and trip timestamps must each be fresh within 90 s. |
| [NOAA Aviation Weather Center](https://aviationweather.gov/data/api/) KLAS, KHND, KVGT, KLSV and KBVU | 15 min | 262,143 bytes | The last 26 hours cover the rolling dial. Reports expire 90 minutes after observation. [Compare older dates](VEGASWEATHER.md#replay-a-storm). |

The [adsb.fi terms](https://github.com/adsbfi/opendata#terms) allow personal, noncommercial use and require attribution. The Deuce needs the matching local [timetable](../DATA.md#transit). The same response also supplies [direct Terminal 1 forecasts](TERMINAL.md#live-timing-at-terminal-1) for the 108 and RED LINE using their built-in schedule. The **LV** menu counts near-term T1 calls separately from Deuce trip updates. Neither total measures vehicles in view. A fresh header can have zero matches.

## Aircraft near North Las Vegas

The [VGT pavement filter](VGTAPRON.md) accepts a small set of explicitly typed, public light-aircraft and helicopter ground observations on selected runway, taxiway and apron surfaces. One [fixed query](../src/airarea.blood) covers both airports. The extra nautical mile brings the northern and western portions of VGT inside the search area. Gaps, ambiguous pairs and missing reports stay empty. Projected height and shadows blend toward the local runway grades. KLAS keeps its own ground filter.

## Weather across the map

Both hosts use one [KLAS airport observation](https://aviationweather.gov/data/api/) as a visual approximation for the whole city. Rain near the airport can differ from conditions on Fremont Street. The scene has no neighborhood radar, rainfall rate or observed lightning positions.

The [shared renderer](../src/weather.blood) eases changes over 30 seconds. Cloud cover dims the solar exposure by up to one seventh and softens aircraft shadows. The Pacific clock still sets sunrise and sunset. A fixed wind direction moves the fountain spray and falling rain, with the visual speed capped at 18 knots. A variable wind adds no directional drift.

Rain and drizzle use the same faint streaks across the original Strip, both margins, mixed views, the airport and Downtown. Thunder adds an occasional diffuse glow that rises and fades over 920 ms. These effects follow the camera. The renderer restores the touched terrain before drawing the next frame, including when a shower clears. Neither effect changes flight tracks or selects a runway. The [offline flight model](AIRPORT.md) and clock previews omit current weather.

Run `blood test --release --guard -k 'KLAS rain' -k 'KLAS solar' -k 'New reports' -k 'Airport holds' -k 'Aligned live' -k 'A preview hides'` without connecting to any feed. The synthetic reports cover opposing winds, cloud transitions and a return to dry weather. The checks compare held cameras and fractional pans with fresh projections.

An offline v2 map replay of `7ba9117` matched a fresh projection on all 1,452 frames across 17 cases, including the Fremont New Year event and the return from a clock shift. Compared with `e5fa7f7`, 935 shifted frames gained or repositioned precipitation and cloud light. The other 517 matched exactly. Vehicle reservations, bus state and reported aircraft counts agreed throughout.

On a shared Apple silicon machine, two release passes measured CPU time inside `window_observations` with cloud cover set to 6/8, no aircraft reports and an empty timetable. Each scene ran for 12 warm-ups followed by 120 measured steps around noon at a simulated 30 Hz. KLAS averaged 3.80 ms dry and 7.33 ms with rain. Fremont averaged 0.93 ms dry and 4.66 ms with rain. A separate 28-step glow over KLAS with rain averaged 10.34 ms. These timings exclude display upload. The next check is to measure delivery during a shower on each host.

## Data handling

[Regional rain and cloud scans](VEGASWEATHER.md#compare-live-and-historical-noaa-readings)
use a separate Blood worker and the system HTTPS client. It reads a
fixed grid for the selected time. The NOAA archive host can see the IP
address and requested UTC interval. Panning sends no location. The
worker retains at most one valid downloaded grid for the selected clock.
Its transfers do not run on the main queue.

Each airport, bus and aircraft session uses an [ephemeral configuration](https://developer.apple.com/documentation/foundation/urlsessionconfiguration/ephemeral) with the URL cache, cookie storage and credential storage disabled. Requests use fixed Las Vegas coordinates and an application user agent. The services see the requesting IP address. The project saves no response files, aircraft identifiers or credentials.

One request per source can run at a time. Foundation delivers chunks on the main queue while network I/O proceeds asynchronously. The delegate checks the final URL and HTTP status, bounds the accumulated bytes even without a declared content length and discards incomplete responses. Foundation may follow a redirect. A changed final URL cannot publish a sample.

Request inactivity is limited to 7.5 seconds and total transfer time to 9 seconds. The next frame discards tasks reaching 10 seconds or affected by a backward clock jump. Client errors, including HTTP 429, impose a 30-minute cooldown. Other transport failures wait two minutes. Unusable aircraft samples from successful HTTP responses wait 20 seconds. A missed poll never triggers a catch-up burst.

## Verification

Run `blood test --release -k 'Mac feed'` offline. The [tests](../src/macfeedtests.blood) use synthetic data and suspended tasks. They check session privacy, restart, body limits, transport errors, backoff, clock changes and expiry. Foundation tests run only on macOS.

The `mac_data_check` handler for `--data-check` runs for about 17 seconds without opening a window or loading artwork. It uses the same session and polling code as the renderer. Success requires two advancing aircraft packets, current aircraft coverage, a fresh RTC header and a valid recent KLAS observation. It reports aggregate counts. Both headless checks sample 11 seconds behind UTC and keep the 12.6-second packet limit so they can finish within the original request budget. The live display has a longer buffer. A successful probe can have zero visible aircraft or buses.

On Apple silicon with Blood 0.0.22 the eight transport tests passed in both development and release builds. A headless check correctly returned failure when only RTC and KLAS had current reports. After a two-minute cooldown the next check received four aircraft packets, ten matching RTC trip updates and fresh KLAS weather. These are sample counts. Availability varies.

The [host loop](../src/macwindow.blood) calls `mac_feed_tick` using real UTC milliseconds and closes the session when leaving live mode. During a clock preview, the renderer omits current observations. Covered windows pause polling. A useful follow-up is to measure frame times during refresh and after sleep with real map rendering enabled.
