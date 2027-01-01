# Las Vegas rain history

[Water surfaces and channel flow](DRAINAGE.md)

[Runoff inputs](../src/runoffrain.blood) sample rain at a fixed catchment using the selected UTC clock. The result describes precipitation and an illustrative delayed response. **Only a separately matched water-level sensor can supply observed stage.** No routing, flooding, drainage capacity, water elevation or road closure follows from this input alone.

## Host calls

```blood
let field=runoff_rain_field(book,scans,history,klas,selected,wall,live)
let a=runoff_rain_at(field,scans,history,east,north)
let b=runoff_rain_cell(field,scans,history,x,y)
```

- Supply the observed `RegionBook`, validated MWX1 bytes, optional RNB1 bytes, and unblended KLAS `Conditions` or `Conditions{}`. Use `region_scans_valid` and `runoff_rain_valid` once per load. Use empty slices for absent or rejected inputs. Skip when weather is disabled. The caller owns loading and clock selection.
- Both clocks are UTC milliseconds. Set `live` only on the current clock. A future selection returns no data. The direct KLAS fallback requires `selected==wall`, live mode, a non-interpolated observation and age under 30 minutes. It contributes only a weather classification. A held clock uses the same replay inputs on each frame. Freeze the input snapshot too when holding time.
- Form one field per clock and input revision. Keep the identical byte slices until rebuilding the field, including when a replacement has the same length. Sample once per catchment. Cache absolute EPSG:32611 metres as `f64` where possible. The cell alternative takes integer 1× `strip_xy` coordinates and uses the fixed world projection. Never pass a viewport air sample, screen coordinates or animation time.
- MWX1 contributes the rate used by [RegionAir](../src/regionallocal.blood) at the queried site. Required observation, request and known posting times must all have arrived. A historical sky preview can therefore precede rain availability. An archive row with a known receipt also holds back the corresponding station copy. Old IEM records and plain RegionBook rows lack publication timestamps. Their fallback clock is observation time. They support a retrospective reconstruction, without proof of real-time delivery.

## What to use

| Field | Meaning |
|---|---|
| `mm1, mm6, mm24` | Accumulated precipitation in mm for represented slots in the preceding 1, 6 and 24 hours. −1 means unavailable. |
| `hours1, hours6, hours24` | Hours represented, including partial radar coverage. Keep incomplete totals labeled partial. |
| `rate` | Latest local MRMS estimate in mm/h. Zero is a dry pixel. −1 means unavailable or expired. |
| `intensity` | Visual rain strength 0–256. A fresh local return wins, including zero. Otherwise use the nearest recent station within 8 km. |
| `response` | Estimated lagged signal 0–256. Can persist after rain stops. Has no physical unit. |
| `at, source` | Latest contributing observation in UTC ms and combined evidence flags across the lookback. Zero flags mean no evidence. |

Source bits are gauge 1, radar 2, weather classification 4, trace 8, spatial transfer 16, RNB1 32, direct KLAS 64 and ambiguous amount 128. An ambiguous record alone cannot establish dry or wet volume. Flags may describe several hours. Use the coverage fields for each total.

[Gauge handling](../src/runoffrain.blood) takes one routine report per station per trailing hour at HND :56, LAS :56, VGT :53 and LSV :55. Each report counts at its end time. A just-ended hour can cover rain that started before the query window. Specials and multi-hour totals can overlap the same water and are excluded from gauge sums. Traces carry a flag and zero quantifiable depth. Frozen reports in RNB1 are skipped for depth. The existing station path skips reported snow.

[Spatial combination](../src/runoffrainfield.blood) is an estimate. It uses inverse squared distance with a taper to 26 km and weakens the result beyond 20 km. A direct station has priority for its own hour. For each slot, radar replaces the covered fraction with weight rising from zero within 500 m of a reporting gauge to full at 4 km. Radar alone contributes only covered minutes. [Rate integration](../src/runoffrainradar.blood) holds each sample forward to the next usable local sample or ten minutes, whichever comes first. Overlapping scans count once. An expired or missing pixel cannot establish a dry period.

The visual response weights each reported mm by a ten-minute rise and a 72% fast / 28% slow decay with 90 and 360 minute time constants. It tapers to zero over the last hour of a 24-hour history. Radar uses interval midpoints. The stronger remaining gauge or radar signal M gives `round(256*M/(M+4))`. This is an uncalibrated rendering choice. Avoid adding it to measured stage or repeatedly accumulating a rolling total.

## Live handoff

The unmodified AWC parser can round a 0.005 inch trace and a genuine 0.01 inch observation to the same value. The default field withholds that uncertain amount unless the supplement resolves it. The optional [trace helper](../src/runoffrainlive.blood) is `runoff_rain_precip(mut s,amount)` in the validated precipitation branch. Use `runoff_rain_inputs(book,scans,history,klas,selected,wall,live,true)` only for trace-preserving imports, including reliable IEM rows.

For a worker that replaces its current scan, call `runoff_rain_extend(history,packet,wall)` once per newly accepted live MWX1 packet. Replace the in-memory supplement only on nonempty return. Keep the original archive for reset. This appends the Vegas plane with its receipt rounded up to a second and drops expired session planes on later arrivals. Archive planes remain fixed. A session restart loses unarchived scans. The hooks make no requests and add no host behavior on their own.

## Offline preparation

Keep original observations, manifests and generated files outside the checkout. The [writer](../tools/terrain/rainbook/rainbook.py) accepts any combination of repeatable input flags. Python 3.10+ suffices for station and MWX1 data. Only optional raw GRIB2 extraction uses Pillow and pyproj. A native CRC32C package is optional.

```sh
python3 -B tools/terrain/rainbook/test_rainbook.py
python3 -B tools/terrain/rainbook/rainbook.py \
  --iem "$scratch/hourly.csv" --awc "$scratch/vegas.json" \
  --mwx "$scratch/regional-skies.bin" --mrms "$scratch/radar.tsv" \
  --out "$scratch/rainbook.bin"
```

- [Iowa Environmental Mesonet routine station export, October 10–12 UTC](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LAS%2CVGT%2CHND%2CLSV&data=p01i&data=wxcodes&data=metar&sts=2026-10-10T00%3A00Z&ets=2026-10-12T00%3A00Z&tz=Etc%2FUTC&format=onlycomma&latlon=no&elev=no&missing=M&trace=T&direct=no&report_type=3) provides `station,valid,p01i,wxcodes,metar`. Change the bounds for other months. The writer checks nonzero amounts against the raw P group and skips missing or disabled sensors.
- [Aviation Weather Center current reports](https://aviationweather.gov/api/data/metar?ids=KLAS,KHND,KVGT,KLSV,KBVU&format=json&hours=26) supply raw P groups and receipt times. Missing P alone supplies no dry amount. See the [ASOS guide](https://www.weather.gov/media/asos/aum-toc.pdf#page=28) for P0000 and the [North Las Vegas observation history](https://forecast.weather.gov/data/obhistory/KVGT.html) for a rolling local check.
- Use [MWX1](world/MRMSRATE.md) or the [NOAA MRMS archive](https://registry.opendata.aws/noaa-mrms-pds/). The optional TSV has no header. Its four tab-separated fields are the exact gzipped PrecipRate basename, object Last-Modified in UTC epoch seconds, SHA-256 hex and NOAA HTTPS object URL. Keep files beside the manifest. [The decoder](../tools/terrain/rainbook/radar.py) checks the hash, product, grid, packing and observation time.

RNB1 uses a 64-byte little-endian header with magic, byte length, station count, scan count, four station lengths and grid words `608000 4032000 96 96 1000 12 18444 0`. Four sorted station series use 12-byte rows with observation and availability in unsigned UTC seconds, unsigned 16-bit hundredths of an inch (65535 trace), a weather byte (0–3 rain class, 4 frozen) and origin byte (0 archive, 1 AWC). Sorted radar planes carry observation and availability seconds, a 32-bit origin (0 archive, 1 session), and 96×96 north-first unsigned 16-bit hundredths of mm/h (65535 missing). CRC32C covers everything before the last four bytes. Limits are 32,768 reports per station, 2,048 planes and 40 MiB.

## Replay checks

Use separate archived and current clocks with the [Blood fixtures](../src/runoffraintests.blood). Repeat a historical query after moving the camera and seeking to the present. Compare all fields using unchanged inputs. For the checks below, include the indicated station days and the corresponding NOAA object. Values are point samples, never valley-wide observations.

| UTC selected | Expected result |
|---|---|
| 2026-10-11 12:40 | [12:36 radar](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20261011/MRMS_PrecipRate_00.00_20261011-123600.grib2.gz) gives 26.70 mm/h at VGT (662407,4008876), 5.90 at LAS (665387,3993484), zero at LSV (676654,4011939). |
| 2026-10-11 13:10 | VGT 12:53 gauge reported 14.224 mm for the hour. Six completed reports total 30.48 mm. Compare the weaker response at 18:10. |
| 2027-01-01 08:46 | [08:42 radar](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20270101/MRMS_PrecipRate_00.00_20270101-084200.grib2.gz) gives 3.60 mm/h at VGT, zero at LAS. |
| 2027-01-01 10:22 | [10:18 radar](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20270101/MRMS_PrecipRate_00.00_20270101-101800.grib2.gz) gives zero at both. VGT recorded 0.254 mm at 08:53 and trace at 09:53. Its earlier rain can still drive a weak response. |

These examples require pinned data. Gauge coverage has gaps and the cropped radar examples are intermittent. A missing day must remain unknown. See [Vegas weather](VEGASWEATHER.md) for the separate sky clock.
