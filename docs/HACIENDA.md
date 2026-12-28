# Game days on the Hacienda Bridge

<a href="https://xberenguer.github.io/mini-world-blood/#view=1800938400000,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/hacienda-return.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/hacienda-return.gif?v=vegas1" alt="Bright clusters of walkers move diagonally up and right on the bridge above the freeway" width="738"></picture></a>

[Open the postgame crossing](https://xberenguer.github.io/mini-world-blood/#view=1800938400000,1360,1060) · Follow the crowd back toward the Strip on January 25. Headlights pass underneath in the opposite diagonal.

At the South Strip camera (1360, 1060), look just above Allegiant Stadium for a diagonal crossing over I-15. Follow a silver or dark jacket toward the north plaza before a game, then look for the denser wave heading back toward the Strip after the finish. The [visitor guide](https://visit.allegiantstadium.com/first-time-guest) describes a 0.3-mile, 10–15 minute walk from the east side to the stadium gate. The model draws a representative stream of guests. It does not observe individual people or read a live road closure feed.

## Route

The [walking line](../src/haciendapath.blood) follows the east approach, a 166.5 m span, the west ramp and a turn along Allegiant Stadium Way. It stops on the plaza approach. A future [north entrance project](https://www.raiders.com/news/las-vegas-stadium-authority-unanimously-approves-funds-for-raiders-allegiant-stadium-renovation-project) may change that turn. The existing [parking lot walks](STADIUMLOTS.md) stop short of the bridge.

[West Mandalay Bay Road](https://www.openstreetmap.org/way/128573091) and its [continuation](https://www.openstreetmap.org/way/1219476739) connect to [Hacienda](https://www.openstreetmap.org/way/172996095). The [deck](https://www.openstreetmap.org/way/1245756751) is about 24 m wide between the [south](https://www.openstreetmap.org/way/1245756749) and [north](https://www.openstreetmap.org/way/1245756750) walks. The [west approach](https://www.openstreetmap.org/way/172996094), [ramp](https://www.openstreetmap.org/way/1020486726), [plaza approach](https://www.openstreetmap.org/way/1245756752) and [sidewalk](https://www.openstreetmap.org/way/1245756764) guide the final turn. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated December 26, 2026.

The fitted centreline is 486.3 m long. Four streams spread across the closed roadway and narrow at the final turn. Temporary crowd rails, approach cones and staff are illustrative. I-15 traffic continues below. The simulation has no through-car route on the bridge. There is no change to the freeway or other vehicle paths.

## Calendar and demand

Use the same [dated fixture calendar](LANDMARKS.md#stadium-calendar) and Las Vegas clock as the stadium lights and traffic. The [closure model](../src/hacienda.blood) uses local time.

<details>
<summary>Game dates and the basis for the simulated closure windows</summary>

| Fixture | Start of pedestrian restriction in the simulation | Basis |
| --- | --- | --- |
| December 13, 2026 | 09:31 | [RTC report](https://content.govdelivery.com/accounts/NVRTC/bulletins/4363879) |
| December 20, 2026 | 09:16 | [RTC report](https://content.govdelivery.com/accounts/NVRTC/bulletins/4371790) |
| Other six Raiders home games in the calendar | 09:24 | Rounded midpoint of the two reports |
| December 31 Las Vegas Bowl | 08:30 | Estimated at lot opening |
| January 25, 2027 championship | January 18 through 27 | [Clark County file 26-2259](https://clark.legistar.com/LegislationDetail.aspx?GUID=693F81E3-9015-4999-A2F7-1BAECEAC2F19&ID=8256011) gives the planned closure at day precision |

</details>

RTC report times indicate when the closure was reported. Actual setup may have begun earlier. For ordinary games the model clears the restriction 70 minutes after the calendar finish. The championship uses whole local dates for setup and removal. Only game day generates a crowd, with arrivals starting at the 10:00 lot opening. No closure is inferred for a concert or rugby listing.

[An earlier game report](https://www.ktnv.com/sports/raiders/raiders-transportation-officials-respond-to-reported-traffic-woes-at-allegiant-stadium) put the number of walkers near 22,000 in each direction. To fit the display the model targets about 525 markers per direction during a game, each representing roughly 40 people. The seven historical replays scale activity by paid attendance. The remaining dates use the reference peak. These are estimates. No exact attendance or footfall measurement is implied.

The arrival rate peaks 84–52 minutes before kickoff. A trip lasts 10 minutes 24 seconds. Departures build from 14 minutes before the finish to a peak 7–19 minutes after it, with an 11 minute 13 second walk. Each ticket takes the demand at entry and keeps its side of the walkway. Removing a weak ticket does not change the position of any other group. The selected date controls access and intensity during a time preview. Movement follows the dial's motion clock and blends for half a second on release.

## Checks and replay

Run `blood test --release --guard -k Hacienda` with Blood 0.0.22. The [fixtures](../src/haciendatests.blood) check the ten game windows, setup days, path continuity, trip completion, clipped drawing, damage coverage and the release endpoints. An absent map or a mismatch at any of the 17 day/night registration pins disables this layer.

With a matching `sun.bin`, [solar clearing](../src/solarfield.blood) removes the fixed shadow at the eastern approach (1299, 1058) before registration. On the December 26 extract that day sample changes from `#1f1921` to `#5c4c4b`. The other 16 day samples, all 17 night samples and the route geometry are unchanged. The bridge accepts the complete cleared fingerprint only when the solar field is loaded. The original fingerprint still works without the optional file.

For a local replay, use `--event-check` or pan to (1360, 1060). On December 27 compare 12:03, 13:05, 16:19 and 17:10 PST. For an evening exit try January 25 at 20:40 PST. A separate replay of the integrated renderer matched all 512 forced redraws at 16 camera positions and 372 frames through acceleration, release and live reset. All 540 animation frames remained identical after isolating the pass to the mixed southern camera.

At the next survey, recheck the west landing and the connecting path to the north entrance. Replace estimated access windows and demand curves when more dated reports are available.
