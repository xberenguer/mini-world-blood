# Las Vegas service counts

[service_counts.py](../tools/terrain/service_counts.py) prints public aggregates for checking fictional traffic. It runs offline, writes only to standard output and needs Python 3 with its standard library. Run from the repository root.

```sh
python3 -B tools/terrain/service_counts.py
python3 -B tools/terrain/service_counts.py --only fire
python3 -B -m unittest discover -s tools/terrain -p test_service_counts.py
```

Use `--only fsp`, `--only fire` or `--only police` for one section. Python callers can use `report()`. The integer `count` is the weight to use when selecting among eligible rows. The derived `per_day` divides the count by inclusive calendar days. It describes an average across the period. The tables have no hourly timing, real-time dispatches or individual calls. Keep the dates with each series.

## Freeway Service Patrol

[NDOT 2024 Annual Report, figure 1, printed p. 31](https://www.dot.nv.gov/home/showpublisheddocument/23875/638912969671070000#page=40) gives **2023** mitigations. Read the Las Vegas bars only. The denominator of `fsp.rows.*.share` is **40,931** across all covered Las Vegas freeways, or **112.14/day**.

| Category | Annual | Daily mean | Share |
| --- | ---: | ---: | ---: |
| Disabled vehicle | 19,810 | 54.27 | 48.40% |
| Scene safety | 8,103 | 22.20 | 19.80% |
| Crash | 4,055 | 11.11 | 9.91% |
| Abandoned vehicle | 3,918 | 10.73 | 9.57% |
| Debris | 3,001 | 8.22 | 7.33% |
| Left on arrival | 1,895 | 5.19 | 4.63% |
| Other | 149 | 0.41 | 0.36% |

Use this mix only after selecting a regional patrol contact. Some contacts need no recovery. [Figure 3](https://www.dot.nv.gov/home/showpublisheddocument/23875/638912969671070000#page=41) measures clearance. Arrival time, local tow volume, concurrent fleet size and the allocation to any one road remain unknown.

## County fire

[Clark County Fire Department 2025 summary, March 11, 2026](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A8bd041f0-8d57-46cf-b43f-2d3f570b9845/original/as/One-Page-CC-Fire-Dept-2025-Summary---FINAL.pdf) marks station and unit responses as initial calls in footnote 4. Read the urban section. Each table below uses its own total for `rows.*.share`.

| Table | Included rows | 2025 | Daily mean |
| --- | --- | ---: | ---: |
| `fire.stations` | All 33 full-time stations | 149,819 | 410.46 |
| `fire.engines` | 32 E rows including Reid airport E13 | 57,314 | 157.02 |
| `fire.rescues` | 30 R rows excluding SQ squads | 68,853 | 188.64 |

These are overlapping views. Station 11's 4,491 already include E11's 1,723 and R11's 2,768. The printed E17 value `2.482` reads as 2,482 initial responses. Adding R17, SQ17 and T17 gives the published 9,044. Other station totals may include trucks, chiefs and specialty units. Multiple units can attend one incident. The separate department count of 122,127 incidents cannot be used as the station denominator. Rescue responses give no ambulance transport count.

Keep `E30/E39`, `R215/R39` and `R66/R30` intact as the source prints them. Exclude these combined rows when a single unit is required. Station 39 opened August 11, 2025. Its 1,200 responses contribute to a full calendar-year average. Do not assign it earlier activity or infer a full year in service. The summary supplies no dated unit-to-station roster, routes or dispatch destinations.

## Metro police

- [FY 2026–27 final budget, printed pp. 17 and 19](https://www.lvmpd.com/home/showpublisheddocument/8370/639160692489130000#page=25) gives actual calls in **2025**. Read each column from January through December and check the total. `police.jurisdictions.county.months["2025-02"]` gives 32,824 over 28 days. Each month's share uses its own column's annual count. County excludes Airport, Resident and Laughlin. The budget omits unknown and other jurisdictions.

| Jurisdiction | 2025 calls | Daily mean |
| --- | ---: | ---: |
| City | 276,076 | 756.37 |
| County | 442,638 | 1,212.71 |
| Airport | 9,412 | 25.79 |
| Resident | 13,755 | 37.68 |

- [Statistical Activity Report, December 27, 2026](https://www.lvmpd.com/home/showpublisheddocument/9075/639341473901170000#page=2) gives **361 days** through that Sunday. Read the current year-to-date calls row under Field Activities on each even page from 2 through 22. `police.commands_ytd` uses the Metro count **761,407** (2,109.16/day) as denominator. The ten named commands sum to 711,125. Leave the 50,282 difference unallocated. Its cause is unspecified. The snapshot can be revised. No annual extrapolation is supplied.
- [Metro definitions, pp. 3–4](https://www.lvmpd.com/home/showpublisheddocument/6567/638732478665530000#page=3) count one closed event number under codes 401–447 by incident date and location. Car stops have a separate code. These counts give no responding officer's origin or number of vehicles. **Monthly counts by area command remain unavailable here.** Keep the two geographic series independent.

## Applying the counts

Compare like-for-like totals across the complete service area and period. [Valley Flow](VALLEY-FLOW.md) selects passing vehicles by ticket. The [I-15 sample](INCIDENTS.md) covers a narrow set of two-car stops. Neither measures the regional pool of calls. No source here converts a call to a passing-car probability, emergency-light duration or extra trip. Keep those choices explicitly simulated. Los Angeles needs independent local data.
