# Four Las Vegas airfields

**1 January 2027 · desktop.** The live option polls one fixed [adsb.fi](https://github.com/adsbfi/opendata#terms) circle every five seconds after success. The radius around 36.08°, −115.15° grows from 9 to **14 nautical miles** to include Nellis. Henderson was already in range. Panning sends no coordinates. Flight data is for personal, noncommercial use.

| Airport | Where ground reports qualify |
| --- | --- |
| [Harry Reid (KLAS)](AIRPORT.md) | Existing airport boundary. An amber taxi completion after report loss counts as modeled. |
| [North Las Vegas (KVGT)](VGTAPRON.md) | Three runways, 19 taxi sections and 11 apron regions. Its existing 11 civil type and category pairs still apply. |
| Henderson Executive (KHND) | Two inset runway strips, 16 straight taxi sections with 2 m tolerance on each side and 13 interior boxes on two mapped aprons. |
| Nellis (KLSV) | Two inset runway strips only. No modeled arrivals, apron traffic, military tracking or assumption of civil access. The view may stay empty. |

## What counts as live

Both new fields and the added ring screen for **likely civilian reports**. Two advancing packets must give compatible positions 0.5–11 s apart with public ICAO addresses, acceptable flags, ADS-B ICAO source and matching known shapes from [45 allowed types](../src/regionalairreports.blood) paired with [emitter categories](https://www.faa.gov/sites/faa.gov/files/air_traffic/technology/equipadsb/resources/ADS-B_Out-In_Installation_Tech_Paper%289-25-17%29.pdf). Remembered types cannot qualify. These checks cannot establish the operator or destination.

Position age in the packet must be at most 10 s and fix age at receipt 0–11 s. Ground requires explicit status, speed and course or heading. Both endpoints must share one pavement patch and pass motion checks. Mixed air/ground pairs and speeds of at least 50 knots require a shared runway. Numeric altitudes stay airborne. Surface grade, visual lift and sun shadows use published end elevations.

Motion trails the clock by **18 s**. The last fix fades in place over 1.6 s. Refresh failures cannot extend the 19.6 s packet limit. Only confirmed failure lasting 30 s and buffer expiry permit modeled fallback. Replay clocks cannot recover actual flights.

The pool holds 48 tracks with six fixes each. A crowded two-packet test with 255 synthetic rows per packet expects 23/23/1/1 in table order. Real peak sizes remain unknown. Linux accepts 262,142 bytes and macOS 262,143. The optional [Linux outage check](AIR-SOURCES.md#optional-outage-check) counts fresh civil candidates on request in the same circle. It supplies no animation. Data © [adsb.lol](https://www.adsb.lol/docs/open-data/api), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Survey and illustration

The [FAA supplement](https://aeronav.faa.gov/afd/24DEC2026/SW_402_24DEC2026.pdf), [diagram](https://aeronav.faa.gov/d-tpp/2613/06514AD.PDF) and [HND](https://www.airnav.com/airport/HND) and [LSV](https://www.airnav.com/airport/LSV) records effective 24 December 2026 establish runway dimensions. Henderson’s western asphalt strip measures 6,501 × 100 ft and the eastern one 5,001 × 75 ft. Paint follows [FAA conventions](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html). Nellis retains concrete and existing markings.

With the matching survey, the daytime layer uses 46 Henderson and 110 Nellis features from [Nevada, 26 December 2026](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Its 59,046 and 150,572 color samples use broad tones from modified [Copernicus Sentinel-2 data](TERRAIN-BUILD.md), July–August 2024. They convey materials without recording occupancy.

The model places 144 Henderson and 230 Nellis edge and end lights using [FAA spacing guidance](https://www.faa.gov/documentLibrary/media/Advisory_Circular/150-5340-30j.pdf#page=189). Placement, power and activation are estimates. Henderson has pilot-controlled lighting. The illustration uses daylight and [06:00–20:00 local tower hours](https://hnd.aero/pilot-information) with two-second fades. Nellis follows daylight alone. Neither indicates runway use.

## Native field 128 checks

Use `--mountain-proof TIMEMS PANX PANY` with the regional survey. Times are UTC milliseconds. Wider views refresh these aircraft in cached sections and fade their detail out by field 256. Runway lights use a separate pass.

| Pan X Y | Clock | Check |
| --- | --- | --- |
| `10700 5070` | `1798401600000` and `1798423200000` | Henderson lengths and lights, 27 December 2026 at noon and 18:00 PST. |
| `40 -9530` | `1798430398000` and `1798430400000` | Nellis stays lit across Henderson’s 20:00 cutoff. Repeat at Henderson for the fade. |
| `10457 5107` or `-6465 -3051` | `1798834586000` and six seconds later | Illustrative van motion at Henderson or North Las Vegas, 1 January 2027 at 12:16:26 PST. Parked examples and vans never count as reports. |

**Synthetic test only.** At pans `10696 5034` and `40 -9743`, use the [moving pair](../src/regionalairtests.blood) starting at `1798361742000` and spanning 20 m in five seconds. Expect nothing with one fix, the midpoint at `1798361762500` and expiry at `1798361766600`. Selecting this clock alone supplies no aircraft.
