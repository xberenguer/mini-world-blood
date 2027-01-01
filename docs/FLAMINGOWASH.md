# Storm runoff at Nellis Boulevard

| Feb 3 · 3.72 ft³/s | Feb 5 · 643 ft³/s |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1706996700000,4069,-4620,wx"><img src="gallery/weather-vegas-wash-low.webp" alt="A narrow stream runs under the two sides of Nellis Boulevard" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1707159329000,4069,-4620,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-wash-peak.webp"><img src="gallery/weather-vegas-wash-peak.gif" alt="High flow widens across the concrete just before the drop" width="100%"></picture></a> |

[Still · Feb 3 · 3.72 ft³/s](gallery/weather-vegas-wash-low.webp) · [Still · Feb 5 · 643 ft³/s](gallery/weather-vegas-wash-peak.webp)

Centre the [regional weather replay](VEGASWEATHER.md) at **4069, −4620**
with the outer map loaded. Follow Flamingo Wash from the lower left,
under both carriageways of Nellis Boulevard and into the green belt.
Watch the thin stream spread over the concrete and brighten at the drop.
Each time below coincides with a sky sample in the weather archive.

| Pacific time in 2024 | UTC ms | Discharge, ft³/s | Gauge height, ft |
| --- | ---: | ---: | ---: |
| Feb 3, 13:45 | `1706996700000` | 3.72 | 11.13 |
| Feb 5, 10:55:29 | `1707159329000` | 643 | 12.29 |
| Feb 5, 13:56 | `1707170160000` | 483 | 12.10 |
| Feb 12, 13:56 | `1707774960000` | Outside replay | Original terrain |

## What was measured

[USGS 094196781](https://waterdata.usgs.gov/monitoring-location/USGS-094196781/)
provides 631 approved readings each of
[discharge](https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?monitoring_location_id=USGS-094196781&parameter_code=00060&datetime=2024-02-03T19%3A30%3A00Z%2F2024-02-06T00%3A00%3A00Z&limit=900&f=json)
and [stage](https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?monitoring_location_id=USGS-094196781&parameter_code=00065&datetime=2024-02-03T19%3A30%3A00Z%2F2024-02-06T00%3A00%3A00Z&limit=900&f=json).
The [Blood layer](../src/valleyflamingo.blood) uses the last measurement
at or before the selected time from **Feb 3, 11:30 to Feb 5, 16:00 PST**,
inclusive. The peak above occurred at 10:55. The 13:56 replay uses 13:55.
Outside that interval, without a valid file or with weather off, the
ground stays unchanged.

The [USGS station description](https://pubs.usgs.gov/wdr/wdr-nv-03-1/WDR-NV-03-1.pdf#page=130)
places the gauge on the west side of the box culvert. The published
point is about 90 m north of the bed. Use **36.14221738, −115.06555373**
for the local origin. The [flood district survey](https://gustfront.ccrfcd.org/pdf_arch1/fis/13-09-2974R%20-%20Las%20Vegas%20Wash%20-%20Sloan%20Channel%20to%20Bonanza%20Road%20and%20Flamingo%20Wash%20-%20Below%20I-515%20-%20Conditional%20Letter%20of%20Map%20Revision%20and%20Letter%20of%20Map%20Revision.pdf#page=90)
identifies the Nellis drop and grass-lined channel. The [wash](https://www.openstreetmap.org/way/676455412)
and [southbound](https://www.openstreetmap.org/way/676455404) and
[northbound](https://www.openstreetmap.org/way/676455407) spans follow
the Dec 26, 2026 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0.

Cross sections from [USGS 3DEP Clark County B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
give a roughly 28 m concrete floor upstream and a 34 m apron falling
about 3.7 m between 36 and 75 m east. Use class 2 returns in 3.6 m
strips across the bed and class 17 for the deck and projecting walls.
The measured stage change of 1.16 ft (0.354 m) sets the spread of
the water. Gauge height is relative to the instrument's datum.
Width between banks, turbulence, colour and eastward ripple speed are
modeled for this 635 m reach. The scene makes no claim of a road closure
or water overtopping the banks.

## Reproduce the checks

Run `python3 tools/weather/flamingo.py --sources` and save each response
under its printed name in an empty directory outside the checkout.
In the commands below, `$scratch` denotes that directory.

```sh
python3 tools/weather/flamingo.py --build "$scratch" "$scratch/flamingo-wash.bin"
python3 tools/weather/flamingo.py --verify "$scratch/flamingo-wash.bin"
python3 tools/weather/test_flamingo.py
blood test --release --guard -k 'Flamingo Wash'
```

WSH1 is 2,540 bytes. Its 16-byte little-endian header gives the magic,
station number, first UTC second and 300-second step. Each unsigned
16-bit pair stores hundredths of ft³/s and hundredths of a foot.
Validate with `flamingo_valid` at load. Assign `RidgeAtlas.flamingo`
and enable `flamingo_active` only in the opted-in weather view.
The hook runs on fresh ground before traffic and the shared ASCII fit.

A focused Mac replay at **4069, −5000** checked 24 final frames,
including half-step pans, repeats, reverse jumps and a disabled layer.
Seven ASCII crops matched with the full 18-scan archive and the subset
covering their times. The storm pass took about 0.14 ms per draw.
None of the 18,570
projected deck returns overlapped the active samples. Recheck those
clearances with the next survey and keep the downstream confluence
separate until supported by its own gauge.

## Exposed bed west of Charlie Frias Park

At **−1372, 2030** on the normal Las Vegas camera, follow the wash
southwest from the park toward Jones Boulevard. The December 26, 2026
Nevada extract marks [this reach](https://www.openstreetmap.org/way/1460865483)
as intermittent. [USDA NAIP, May 16, 2024](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126220?f=pjson)
shows a pale bed with irregular margins. The [NDOT drainage inventory,
entry 1111](https://www.dot.nv.gov/home/showpublisheddocument/19918/637695474930330000#page=11)
lists riprap. The exposed bed is a default material. There is no local
flow estimate. The Nellis gauge replay remains specific to its own reach.

South painted a pond right up to the Valley boundary at row 1536.
The [registered correction](../src/friaswash.blood) continues the Valley
wash texture across 1,424 full samples and 79 mixed bank samples.
Only 1,366 full samples also match the unlit pond at night. The other
night colours, roads, roofs, [Jones culvert](https://www.openstreetmap.org/way/1460865484)
and permanent water keep their original treatment. The overview applies
the same changes before sunlight and zoom filtering.

Check the run list with pyosmium and Python 3.11 or later. Supply the
original Nevada extract and the directory with the matching neutral
South and solar files. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0.

```sh
python3 -IB tools/terrain/frias/wash.py "$pbf" "$survey"
blood test --release --guard -k Frias
```
