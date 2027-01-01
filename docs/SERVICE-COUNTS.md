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

## When a warning bar lights

[Dispatch duty](../src/dispatchduty.blood) separates a vehicle's equipment from an assignment. Each supplemental journey has one unwrapped booking number across all its sections. A service vehicle can work an urgent trip and travel quietly the next time it appears. Both the moving light and the limited queue response use the same decision, even after a seek. Passing assistance pickups use ordinary lamps. A stopped [shoulder visit](../src/assistance.blood) or [I-15 incident](INCIDENTS.md) owns its warning lamps for the scene. Keep the distinction between a disabled vehicle, a pickup working at the scene and a pickup simply driving by.

The initial four-day duty estimate uses moving unit time. Its purpose is to avoid filling the valley with flashing lights. It does not predict a dispatch or identify a car in a particular department.

* Metro reported 718,714 combined city and county calls for 2025. A provisional one unit on 10% of calls for 331 seconds would average 0.75 responding units. The priority share is assumed. The time is borrowed from county fire until police travel times are available.
* [County fire](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A8bd041f0-8d57-46cf-b43f-2d3f570b9845/original/as/One-Page-CC-Fire-Dept-2025-Summary---FINAL.pdf) reported 149,819 initial unit responses and 331 seconds mean emergency first arrival travel. For the city, model one initial unit per [129,413 calls](https://files.lasvegasnevada.gov/finance/2026_Fiscal_Year/CLV_Budget-in-Brief_FY-2025-2026.pdf#page=7). The [older city study](https://dam.clarionengage.com/content/dam/ffn/migrated/downloads/icmafirestudy.pdf#page=152) supplies 252 seconds and the approximate 75% emergency share. Applying that share to both terms gives 1.95 units in motion. Calls, first vehicles and agency responses have different denominators. Mutual aid, other cities, private ambulance trips and transport to hospital remain unresolved. The red/white class stands in for this combined activity.
* Divide those estimates by occupied service vehicles in the supplemental schedule to choose the two per-journey probabilities. Repeat the audit when the schedule changes. A section is short and a single real unit may cross many sections. Never report the number of bookings as an agency call count.
* Linked central routes form a separate sample. Only assigned outbound bookings use their lights. Rates of 10% and 75% are scenarios for those departures. A local stop can explicitly light a returning patrol car. The trained driver's open-road pace persists on the return.

Run `./projector --service-audit 1799136000000 1799395200000 1799481600000 1799568000000` beside the admitted surveys. Each argument is an ordinary Pacific midnight in UTC milliseconds. The reference dates are January 5, 8, 9 and 10, 2027. The tool rejects clock transitions and the historic flood replays.

| Output | What to count |
| --- | --- |
| dense | Divide wall, duty and lit milliseconds by 86,400,000 per day for mean simultaneous vehicles, assignments and positive pulses. Wall time includes queues. Lit time includes endpoint fades, before map cover, camera, weather and ASCII reduction. |
| sample | A full pass through actual movement at 2 AM, 8 AM and 5 PM, before visibility tests |
| bar | A lit scheduled vehicle at a sample instant with an approximate close-view camera centre |
| paired | Separate 14-stream central roster at dispatch, before local diversions and roadside overrides. The return can be on another date. |
| regional | Raw outer allocations. This roster has no corresponding warning-bar assignment. |

During the first test, average positive pulses changed from 112.79 to 0.68 patrol, 88.02 to 1.67 red/white and 122.89 to zero routine assistance vehicles across the supplemental roster. The shoulder scenes stay separate. On linked streets, 37 of 353 outbound patrol journeys and 242 of 334 outbound rescue journeys requested priority. None of the 684 routine returns requested it. These are game measurements, with no claim that the fractions match a live fleet.

## Two-hour duty after removing duplicate traffic

[The supplemental schedule](VALLEY-DEMAND.md) changed the available fleet.
[Recalculate the probabilities](../tools/terrain/response_duty.py) for two-hour
departure blocks in local time. Read `shift` rows as the part of each day's
vehicle time contributed by bookings from that block. This includes the tail
of yesterday's bookings. Each role's twelve rows must sum to its daily
occupied and assigned times. Daylight saving boundaries use the offset at
the booking origin in the game. Fit only on ordinary days.

[Metro's calls for service](https://services.arcgis.com/jjSk6t82vIntwDbs/ArcGIS/rest/services/LVMPD_Calls_For_Service_2026/FeatureServer/0)
give 680,644 published records for January–November 2026 in the reviewed
snapshot. Group by Hour, count Year where Year = 2026 and Month is 1 through
11 and sum adjacent pairs from midnight. Use the relative distribution,
keeping the annual total and provisional 10% share above. Public call data
cannot tell us which cars used warning lights.

[The Las Vegas fire study, table 50](https://www.jems.com/wp-content/uploads/2012/11/ICMAfirestudy.pdf#page=157)
reports hourly counts and travel times for a historical sample from July
2011 to June 2012. Use 64,229 out of 85,226 and weight each pair of hours
by its rounded mean travel seconds. The estimates are 0.754 patrol and
1.964 combined fire and ambulance units in motion at once. These are
scenario targets. Distinct transports, secondary units, mutual aid, city
boundaries and private assistance all limit the comparison.

```sh
./projector --service-audit 1799136000000 1799395200000 1799481600000 1799568000000 2> fit.log
./projector --service-audit 1799049600000 1799222400000 1799308800000 2> other.log
python3 -B tools/terrain/response_duty.py fit.log
python3 -B tools/terrain/response_duty.py other.log
```

Only the first set supplies [the runtime probabilities](../src/dispatchduty.blood).
The second set tests different dates under the same model. Use its active
column for comparison. A seven-day replay averaged 0.781 patrol and 1.965
combined fire and ambulance units on urgent trips, with 0.673 and 1.694
positive warning pulses respectively. Passing service trucks contributed zero
warning pulses. The separate shoulder and linked-trip scenes are outside
those totals. Apparent lights also depend on the camera, fixtures, weather,
overpasses, occlusion and pulse phase.
