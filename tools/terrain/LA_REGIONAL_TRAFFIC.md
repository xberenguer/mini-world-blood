# Greater Los Angeles freeway traffic

Fifteen pairs of separated carriageways use the exact lines in [the regional road file](LA_REGIONAL_ROADS.md). The two directions together cover 1,044.54 km. The dedicated [US 101 and Broadway streams](LA_ROADS.md) remain independent.

## Load and replay

Read at most `LA_REGIONAL_TRAFFIC_BYTES` from `la-regional-traffic.bin`. Validate the regional roads and `la_regional_traffic_valid(survey)` once before drawing. Leave the moving layer out if either file fails. LRT1 is 40,656 bytes, CRC32C `aab1e4c3`, SHA-256 `43aa93f9563d23cb532a41b8ee84deafdb3e579c7c653282fa41773297799bcb`.

Call `la_regional_traffic(mut view,depth,roads,survey,v,ms,day,active)` on a copy of the cached 1280 × 832 RGB scene. Supply the same camera, light level and district bits as the road pass, UTC milliseconds and the building depth plane. Nonzero depth hides traffic. The return value counts visible vehicles. The layer starts at zoom 0.012.

At I-10 and I-405 try City Hall offsets (−17647, −2258) m, zoom 1.0, light 0 and UTC 1798513200000. Two seconds later the 219 visible vehicles change 3,430 working samples on the isolated road test. At light 256 and UTC 1798473600000, 253 vehicles increase to 255 after two seconds.

## Source and interpretation

The [Caltrans Traffic Census Program](https://dot.ca.gov/programs/traffic-operations/census) publishes [2024 traffic volumes](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-traffic-volumes-ca-a11y.xlsx). We use the `AHEAD_AADT` and `AHEAD_PEAK_HOUR` fields of the `2024 AADT DATA` worksheet. Each row describes a reference section in Los Angeles County. Extending its two-way totals along the corresponding pair and splitting them equally by direction are modeling assumptions.

| Route | Worksheet row | Reference section | Daily vehicles | Peak hour |
| --- | ---: | --- | ---: | ---: |
| I-5 | 550 | Valley View Ave | 158,000 | 10,100 |
| I-5 | 575 | Western Ave | 217,000 | 13,800 |
| I-5 | 598 | Calgrove Blvd | 193,000 | 12,300 |
| I-10 | 972 | I-405 | 243,000 | 14,700 |
| I-10 | 1016 | I-605 | 216,000 | 13,100 |
| SR 60 | 2700 | Crossroads Pkwy | 242,000 | 14,800 |
| SR 91 | 3680 | I-710 | 269,000 | 18,300 |
| I-105 | 4714 | Crenshaw Blvd | 283,000 | 17,300 |
| I-110 | 4793 | Century Blvd | 317,000 | 19,000 |
| SR 110 | 4820 | Avenue 52 | 110,000 | 6,600 |
| SR 118 | 4999 | I-405 | 224,000 | 18,400 |
| I-210 | 6165 | I-605 | 243,000 | 16,500 |
| I-405 | 6872 | Century Blvd | 322,000 | 20,000 |
| I-605 | 7020 | Beverly Blvd | 237,000 | 15,200 |
| I-710 | 7114 | I-405 | 176,000 | 11,300 |

Every ordinary 24-hour simulation day conserves the reference daily total. Weekdays assign the peak number to both 08:00 and 17:00 Pacific time. The remainder and the weekend hours follow the local US 101 model. The Pacific clock observes daylight saving changes. Speeds, headways, vehicle types and hourly variation are simulated. Current congestion and closures are unknown.

A single stream follows each direction's centerline. At zoom 1 and above, one in eight admissions supplies an individual moving vehicle. Smaller scales retain progressively sparser subsets, with the same vehicle identities when panning or replaying. Lights and bodies fade out before path ends and active detailed districts. Regional lines have no grade information. There are no simulated lane changes, ramp maneuvers or interchange underpasses here.

## Rebuild and check

Use the regional road packer's environment plus openpyxl 3.1.5. The Los Angeles County ZIP is the same 2026 TIGER/Line All Roads source used by LRS1. Credit the U.S. Census Bureau and Caltrans. Download the workbook linked above and keep all inputs outside Git. All three inputs are checked by SHA-256.

```sh
python3 tools/test_pack_la_regional_traffic.py
python3 tools/pack_la_regional_traffic.py /tmp/la-regional-roads.bin \
  INPUT/tl_2026_06037_roads.zip INPUT/2024-traffic-volumes-ca-a11y.xlsx \
  /tmp/la-regional-traffic.bin
blood test --release --guard -k 'LA traffic'
tools/check_la_roads.sh /tmp/la-regional-roads.bin /tmp/new-freeway-frames \
  --highways /tmp/la-regional-traffic.bin
```

The signed Census LINEARIDs in `RUNS` specify source order and reviewed half-open link slices. A negative ID reverses the path before slicing. The packer requires contiguous primary lines, excludes duplicated links and checks right-hand travel at 41,676 stations. Each test uses the local tangent over 30 m, a nearest opposing line within 125 m and a signed lateral clearance of at least 4 m. Stations are 25 m apart outside 50 m end margins.

The 64-byte little-endian header includes the LRS1 CRC32C. Thirty 32-byte path records store the link range, length in cm, daily and peak counts, route number, source row and a reserved word. Each of the 4,954 eight-byte links stores its LRS1 index in bits 0–19, tile in bits 20–29, reverse flag in bit 30, then cumulative distance in cm.

The release probe checks every link and all counts, replays time jumps and a fully covered depth plane, exports twelve printable 5×7 frames and checks 48 timestamps at each of fourteen cameras. In the 672-frame sweep, every changed working sample must land on a regional road and outside active detailed roads.
