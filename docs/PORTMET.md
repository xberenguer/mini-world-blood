# Observed waves, wind and water on the LA coast

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-19732000,-10096000,7000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/la-playa-surf.webp"><img src="gallery/la-playa-surf.gif" alt="Modeled waves break onto the measured slope of Playa del Rey in the offline replay."></picture></a>

Click to visit Playa del Rey in the public viewer. This loop uses the
offline tide and wave model. To compare it with observations on a native
build, use the camera commands below.

The optional native worker provides a small time-stamped snapshot to
shared Blood code. The host decides when to run it. The snapshot contains
ten independent wave, wind and water level reports plus an optional sea
temperature. An absent reading has `at == 0`. A calm reading has a real
timestamp and a value of zero. Scene code must test the timestamp before
using a measurement.

## Station coverage

| Coastal area | Waves | Wind | Water level |
| --- | --- | --- | --- |
| Santa Monica Bay | 46221 | 9410840 Santa Monica | 9410840 Santa Monica |
| LA entrance and San Pedro | 46222 | 9410647 Angels Gate | 9410660 Los Angeles |
| Southern San Pedro Bay approach | 46253 | Nearest in range | Nearest in range |
| Long Beach | 46256 Long Beach Channel | 9410665 Pier J | 9410678 Fire Boat Pier |
| Huntington Dog Beach | 46256 Long Beach Channel | 9410665 Pier J | 9410678, then 9410660 Los Angeles |

[Huntington Dog Beach](la/HUNTINGTON.md#what-moves-the-water) uses
a fixed point on its surveyed reach outside the harbor chart. Panning
along the beach keeps the same stations. If Fire Boat Pier lacks an
accepted water level, the native sampler tries Outer Harbor. Replay
`./projector --la-sea 1758211200000 19479812 -42295020 32000`
with the September 2025 archive to exercise that case. Without an
accepted observation the model uses a fit to 2020–2028 Outer Harbor
predictions, fading to mean level beyond those years.

The four [Scripps buoys](https://www.ndbc.noaa.gov/activestations.xml)
report through NOAA NDBC. The [NDBC field definitions](https://www.ndbc.noaa.gov/faq/measdes.shtml)
describe significant wave height in metres, dominant period in seconds
and wave direction at the dominant period, measured **from** true north.
The reported height summarizes a spectrum of waves. Local shelter,
individual crests, foam and vessel response still require modeling.

The [Santa Monica Bay buoy](https://www.ndbc.noaa.gov/station_page.php/?station=46221)
also reports water temperature in degrees Celsius. Read `WTMP` from the
same [latest summary](https://www.ndbc.noaa.gov/data/latest_obs/latest_obs.txt),
[station series](https://www.ndbc.noaa.gov/data/realtime2/46221.txt)
or replay files. No extra request is made. The parser verifies the
column and unit and accepts 0–35 °C for this region. A missing wave
direction can leave a usable thermometer reading, and vice versa.
Only the [Playa del Rey swimmers](la/BEACH-VISITORS.md#offshore-temperature-and-swimming)
respond to this offshore estimate.

[NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/) publishes
[water levels](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json?type=waterlevels)
and [wind](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json?type=met).
The [LA and Long Beach PORTS display](https://www.tidesandcurrents.noaa.gov/ports/textscreen.shtml?port=ll)
provides a comparison for the harbor stations. Wind speed and gust are
in m/s with direction from true north. Water levels are observed metres
relative to **local mean lower low water** (MLLW). A gauge cannot give
the depth under a hull or a uniform vertical offset for all of LA.
These approximations are for the scene only. Never use them for navigation.

`portmet_sample(met, ms, east, north)` takes LA-local metres in UTM zone
11N relative to (385288, 3768814). Use a coastal water anchor, never a
screen pixel. The Santa Monica area uses its own stations with range
limits of 36.5 km for offshore waves and temperature and 33 km for
gauges. San Pedro Bay and the harbor approaches take the closest
eligible report separately for each variable within 26.5 and 21 km
respectively. The Long Beach
Channel buoy does not supply the western LA entrance. These boundaries
are regional approximations, independent of the land mask. Use the
existing water mask and shelter model at the point of rendering.
The source station and acquisition time remain available in each field.

## Time and quality

* The live clock asks for the latest CO-OPS observations and NDBC station
  summary. If a buoy row is missing or lacks direction, only the missing
  stations are retried using their individual NDBC files. The same age
  and quality limits apply. Replays request a dated CO-OPS interval in UTC. The wave reader
  selects only rows at or before that instant from the 45-day rolling
  series, monthly files for the current year or annual files for earlier
  years. The first 45 minutes of a new archive can also need its predecessor.
  See the [NDBC data guide](https://www.ndbc.noaa.gov/docs/ndbc_web_data_guide.pdf).
  An unpublished month, interrupted series or missing file can leave a gap.
* Water levels and wind expire after 18 minutes. Waves and offshore
  temperature expire independently after 75 minutes live or 45 minutes in
  replay. These are scene freshness limits.
  The data can lag the clock. A replay uses observations by acquisition
  time, including subsequent archive revisions. It does not reconstruct
  the exact publication state a viewer saw at that instant.
* The [CO-OPS flag definitions](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html)
  distinguish an outlier count in a preliminary reading from an inference
  flag in a verified reading. The worker preserves this count, excludes
  inferred or flagged levels and checks wind flags, gust and units. Missing
  wave fields, out-of-range values, bad timestamps, unexpected station
  identifiers, malformed responses and damaged gzip files leave gaps.
* New reports replace older ones independently. A correction at the
  same timestamp changes the backdrop key for wind, levels or waves.
  A temperature update affects only moving figures and leaves the water
  cache intact. Verified levels take precedence over preliminary values
  at the same timestamp. Unchanged samples leave that key alone. When a field expires, use the existing local model or
  leave it unknown. Never report that fallback as observed.

## How the shore responds

Each station reports levels above local mean lower low water. For the
shore model, subtract the local difference to mean sea level in metres.
The NOAA 1983–2001 epoch gives 0.849 at [Santa Monica](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410840/datums.json?units=metric),
0.861 at [Los Angeles](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410660/datums.json?units=metric)
and 0.863 at [Long Beach](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410678/datums.json?units=metric).
Playa del Rey's measured profiles instead use NAVD88, 0.057 m above
Santa Monica MLLW. The measured portion of the profiles limits the
usable range. The animation retains the tide over each terrain interval.

The swell period drives the advancing crests. Wave height drives runup
and foam, while direction shifts the phase across the mapped beach.
Local wind and gusts affect smaller, crossing ripples. Each missing
component falls back separately. The harbor's sheltered channels retain
their own appearance. Wind or waves do not establish a vessel position.

### Santa Monica Bay beyond the breakers

With a matching [NDBC 46221 report](https://dods.ndbc.noaa.gov/thredds/dodsC/data/stdmet/46221/46221h9999.nc.html),
look offshore from Playa del Rey or Santa Monica Pier. Long swells cross
the bay. Shorter ripples become visible as you zoom in. The wind sensor
at [Santa Monica 9410840](https://tidesandcurrents.noaa.gov/stationhome.html?id=9410840)
can supply a second direction even when the buoy has no report.

The [Blood surface model](../src/laseaswell.blood) uses the measured
dominant period T in seconds and a [deep-water spacing](https://www.soest.hawaii.edu/oceanography/courses_html/OCN201/littlepages/waves.html)
of about 1.56 T² metres. Crests travel away from the reported bearing.
Convert true north to the local UTM grid by adding 0.91448° at the buoy
and 0.83910° at the pier. Significant height scales contrast. The secondary
periods, angular spread, crest positions and reflections are illustrative.
The approximation cannot reconstruct individual wave trains, currents
or [refraction in shallow water](https://www.noaa.gov/jetstream/ocean/waves/jetstream-max-anatomy-of-wave).

The existing beach model handles the waterline. Open-water variation
eases in from 42 to 100 m off the mapped shore, fades near observation
limits and only touches water with a clear depth buffer. The shelter
around Ballona Creek and Marina del Rey uses the [Ballona survey axes](la/BALLONA.md)
and encloses all 2,382 modeled moorings. King Harbor has a separate
shelter. The field adds no lamps. It fades with daylight, leaving the
original water intact at full night. Without a valid local swell or wind
report the previous coastal rendering remains unchanged.

## Host integration

On the Linux geographic desktop the worker starts only with online
weather and at least seven task lanes. It requests reports while a
coastal or port camera is close enough. A dial change cancels the old
set, and a corrected or expired report invalidates queued landscape
frames. The worker uses `/usr/bin/curl`. A missing executable or
unavailable network leaves the model usable. Mac and Linux share the
opt-in capture command. The Mac's Vegas desktop and the browser do not
poll the marine stations.

Use this only with explicit online weather enabled in an interactive
native host with a spare worker beyond the existing regional worker.
Static frames, packaged pages and offline hosts default to `PortMet{}`.
The shared sampler performs no I/O.

1. Build capacity-one `std.sync.Channel<PortMetRequest>` and
   `std.sync.Channel<PortMetReply>` queues, `std.sync.Atomic.new(0u64)`
   and `std.sync.Latch.new(1)` as in `noaaworker.blood`.
2. Fork `portmet_worker(inq,outq,serial,started)` only when available.
   Immediately call `started.count_down()` on the caller. Keep a
   `PortMetCache{}` in the interactive host. The worker owns no scene or
   window state.
3. Before rendering, call
   `portmet_update(mut cache,inq,outq,serial,real,city.now,city.dial,enabled)`.
   Set the scene field to `portmet_now(cache,city.now)` even on opt-out.
   Both time arguments are UTC milliseconds. A changing dial, a seek,
   a clock discontinuity, or disabling the source clears the previous
   generation. Allow 800 ms of stillness for live and 1.8 s for replay.
   The enabled flag must reflect actual worker availability.
4. Use `portmet_key(met,ms)` for cached water backgrounds. Sample local
   positions outside inner pixel loops. Each of `wave`, `wind`, `water`
   and `sst` has a timestamp and station. Only `met.live && field.at > 0`
   identifies a fresh latest observation. Compute the final visible
   result through the common ASCII pass.
5. Call `portmet_stop(inq,outq,serial)`, join the worker and release the
   channels when the host exits. The worker can finish a single bounded
   transfer in flight before quitting.

The host polls without blocking. The worker admits up to 14 requests
and 3 MiB of body data per cycle. Each transfer allows three seconds
plus a host safety timeout. It starts no new request after 24 seconds.
The UI discards replies aged 30 seconds or more. Normal polling is every
five minutes with earlier retry after a full failure. Recent complete
wave sets skip redundant downloads. A selection change invalidates the
worker generation before another request begins.

Requests use direct HTTPS to the two fixed NOAA hosts with empty process
environment, no inherited curl configuration, no shell and no redirects.
The provider receives the fixed station or directory path, a UTC query
interval for dated requests, the application name where used and ordinary
network metadata. No coordinates from the camera, user files, saved state
or keys are sent. The worker writes no cache or history. Keep private
diagnostic logs and all response bodies outside Git.

## Verification

The guarded tests use local fixtures and closed local queues.

```sh
blood test --release --guard -k "LA swell" -k "LA coast" -k "Port met" -k "LA Beach" \
    -k "LA Marina" -k "LA Ballona" -k "Port traffic" -k "Cabrillo" \
    -k "NOAA desktop" -k "NOAA HTTPS" -k "NOAA MRMS"
```

The following explicit foreground checks contact NOAA. The diagnostic prints original station
times, coverage and quality flags to standard error.

```sh
./projector --portmet-check now
./projector --portmet-check 1790798400000
./projector --portmet-check 1735693200000
```

From a directory with the LA survey files, each of these commands
writes a printable `la.ppm`. Save each frame separately before the
next command. Only `--la-sea` requests marine data. It prints the
station IDs used for each field, with 0 indicating model fallback.

```sh
./projector --la-view 1790798400000 -16020000 -18646000 15500
./projector --la-sea 1790798400000 -16020000 -18646000 15500
./projector --la-sea now -16020000 -18646000 15500
./projector --la-sea 1722716760000 -19618984 -10222519 32000
./projector --la-sea 1797884760000 -19780000 -10440000 1000
./projector --la-sea 1797884760000 -23573000 -4705000 4000
./projector --la-sea 1797884760000 -22125000 -10416000 32000
```

For `--portmet-check`, exit codes are 0 for ten usable reports, 1 for
invalid input, 2 for no coverage and 3 for partial coverage. The optional
temperature is reported separately and does not affect that count.

The 2026-12-30 native check returned ten reports at 03:20 UTC, ten
from the rolling replay one hour earlier, ten from the 2026-09-30
20:00 UTC monthly replay and eight from the
2025-01-01 01:00 UTC annual replay. The missing annual readings were
Santa Monica wind and Long Beach water level. Coverage can change as
providers revise their records. At Manhattan Beach the September frame,
rewind and January frame agreed byte for byte between Mac and Linux.
An offline Linux check matched the unobserved frame at the same clock.

### Offshore checks on December 30, 2026

For the last three cameras the rolling buoy series at December 21,
20:26 UTC reported 3.0 m at 7 s from 274°. The [20:24 wind report](https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20261221%2020:08&end_date=20261221%2020:26&station=9410840&product=wind&time_zone=gmt&units=metric&format=json&application=MiniWorld)
gave 10.2 m/s from 286° and a 12.8 m/s gust. The controlled comparison
used just these two inputs with the 18 public LA survey files. The
foreground command can also bring in the local tide. As the rolling
files expire, the archived edition may differ or be absent.

The native comparison covered four coastal cameras from 0.3× to 32×
at 20:26, 23:26, 00:26 and 04:26 UTC on December 21–22. All 112 visits
returned to the same printable cells on rewind. Full night and protected
close views inside Marina del Rey stayed identical to the prior version.
Across 80 distinct views the maximum change in mean brightness and its
standard deviation each stayed under 2 on a 0–255 scale. The count of
pixels with a channel at 255 stayed unchanged.

At 0.3× the 7 s waves fell below the display resolution. The
[February 20, 2024 archive](https://www.ndbc.noaa.gov/data/historical/stdmet/46221h2024.txt.gz)
at 20:26 UTC had a 13.33 s dominant period, 3.02 m significant height and
262° direction. That longer swell still moved at 0.3× over the buoy.
These tests exercise an illustrative surface. They cannot establish
water safety or predict navigation conditions.

Two native macOS runs sampled 70 frames at 100 ms steps per camera.
The final run's 2,560 × 1,664 render times exclude validation, encoding
and display scheduling. The first frame includes rebuilding local ground.

| Camera | First frame | Median warm | 95th percentile warm |
|---|---:|---:|---:|
| Playa 1× | 173.5 ms | 5.8 ms | 8.0 ms |
| Santa Monica Pier 4× | 88.2 ms | 8.2 ms | 8.7 ms |
| Offshore 32× | 56.0 ms | 7.3 ms | 8.1 ms |

The earlier pier run reached 20.5 ms at the 95th percentile. These
single-host timings vary with load. Each centered 640 × 476 crop
contained 128 × 68 whole cells. All 210 decoded frames matched their
native captures byte for byte.
