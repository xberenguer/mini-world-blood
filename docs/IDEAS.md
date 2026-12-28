# Twenty ideas for Las Vegas

[Open the city](https://xberenguer.github.io/mini-world-blood/) · [Animations](WATCH.md) · [City details](DETAILS.md) · [Replay calendar](REPLAYS.md)

## Two patches awaiting integration

These two scenes are being tested. The links describe what you can see in the current version. The times and camera positions are for reviewing the proposed changes.

| Candidate | Replay date and pan | What to compare |
| --- | --- | --- |
| [Silverton pool lunch](SILVERTON.md) | July 4, 2026, pan `4195,3805` | At 11:00:21.568 (`1783188021568`) a guest walks toward the counter empty-handed. At 11:00:46.968 (`1783188046968`) the same guest passes the same spot carrying a tray. The resort published food service hours. The detour and pickup are simulated. |
| [Sunset Park boat wake](SUNSET-MODELS.md) | April 12, 2026, pan `6072,365` | Follow the fastest model boat at 08:54:04.450 (`1776009244450`) and 08:54:13.700 (`1776009253700`). The wake fans outward on opposite bends. LiveRC records six one-lap boats. The course placement and spray are estimates. |

## Twenty open opportunities

The starting point is the [visitor guide](EVENTS.md) and the source at `c47a23e`. Each entry describes what the model already does and the evidence needed for a visible change. Dates come from the project’s saved references. Check the [calendar notes](CALENDAR.md) for coverage limits. A blank date says only that the model has no entry.

### The ten properties

1. **Sphere · follow an early arrival to the line.** The [January 6 CES model](SPHERE.md#january-6-arrivals) already brings cars in early. The organizer gives a 14:30 queue opening. Find a dated entrance plan showing where the line met the [plaza walk](../src/plaza.blood) before letting an existing party stop there.

2. **South Point · unload at east valet.** The [hotel shuttle](SOUTHPOINT.md#east-valet-and-the-airport-shuttle) waits under cover for a scheduled departure. A hotel-side arrival record and a view of the unloading door would tell us when and where a returning passenger could step onto the pavement. The airport pickup column alone leaves the drive time unknown.

3. **Allegiant Stadium · catch the first strip of grass.** The [field tray](FIELD.md) takes 65 minutes to move. The December 27, 2026 replay assumes a three-hour wait after the game. Use a timestamped view of the south opening or a crew log to place the return on that date. Keep the hidden portion of the trip.

4. **Wynn · watch a Media Days coach pull out.** The [mapped driveway](../src/wynn.blood) accepts [small cars](../src/drives.blood). The [CES flyer](https://www.ces.tech/media/kyeokwbt/cesmediadaysshuttleflyer_2027.pdf?v=639293244642600000#page=1) names the South Gate tour bus area for January 4–5, 2027. Locate the bay, check whether a coach clears the trees in this view and verify an actual departure minute.

5. **Palazzo · look for a change of direction on the bridge.** The [east span across Sands](../src/northwalks.blood) already carries parties both ways. The [resort map](https://www.venetianlasvegas.com/resort/maps-and-parking.html) establishes the connection. Compare anonymous directional counts before and after a [dated performance](https://www.ticketmaster.com/shin-lim-las-vegas-nevada-12-29-2026/event/1700633A012D959E) with a quiet day before changing the mix.

6. **Mandalay Bay · show the Trophy Trot runners leaving the start.** The [south road survey](WORKZONES.md) covers the approach near the parking entrance. The [race organizer](https://jusrun.com/trophy-trot/) lists the January 24, 2027 starts. Match the [course start](https://www.mapmyrun.com/routes/view/6736864420/) to a dated lane and barrier plan before drawing even the first few strides. Road reopening needs separate evidence.

7. **Paris · settle the last tower show.** The [tower model](parisiron.md) starts a five-minute sequence at midnight. The resort describes service through midnight. A dated operator cue sheet or continuous view from 23:29 through 00:06 could resolve whether the tower returns to gold for the night after the preceding show.

8. **Caesars Palace · reveal the corner marquee on approach.** The [illustration](FACADES.md) has a red panel farther up the resort drive. Locate the separate [2026 YESCO installation](https://www.yesco.com/yesco-unveils-colossal-marquee-for-caesars-palace/) against a matching street survey. Check which edges clear the foreground before adding the structure. Screen playback requires separately reviewed motion.

9. **Resorts World · watch the narrow wall change independently.** The [two tower inputs](rwglass.md) already run separately. Only two sample columns show the east face. Find a permitted, complete East Tower recording and check the installed angle, frame order and legibility at that width. Keep the lower building display separate.

10. **Luxor · follow the beam as the edges stay lit.** The [beam](LANDMARKS.md) uses about eight elapsed hours from sunset. The pyramid trim follows twilight independently. Compare timestamped shutdowns across seasons before changing the fade or adding a dated exception.

11. **South Point · resolve the March showroom arrivals.** The [dated calendar](SOUTHPOINT.md#special-doors-and-late-arrivals) leaves March 17–18, 2027 unresolved. Reconcile the [showroom listing](https://southpointcasino.com/entertainment/showroom) with individual tickets. Use a confirmed start to adjust existing arrivals and keep overlapping events from claiming the same bay twice.

12. **Allegiant Stadium · follow a jacket around the last corner.** The [Hacienda walk](HACIENDA.md) narrows at the west ramp and ends on the plaza approach. Compare an updated north entrance plan with a dated view of the finished approach before continuing that same walker toward a gate. Keep the separate parking-lot parties distinct.

### Home and the central Strip

13. **Bellagio · catch a photo at the high jets.** [Rail guests](../src/guests.blood) already pause and take occasional pictures on an independent timer. Compare anonymous flash counts during high and low sections of several [fountain shows](../DATA.md) before tying the odds to a curtain of water.

14. **Venetian · see the bow slow under the bridge.** The [outdoor ride](GONDOLAS.md) follows a fitted loop with hidden time at both ends. Time several clear passages between fixed bridge and bank landmarks. Use the measured pace to ease the return while keeping the hull behind the deck where covered.

15. **Sphere · let the two pools catch different colors.** The [Sphere player](../src/localled.blood) sends both pools the same frame-average hue at different strengths. A fixed-exposure recording showing the display and both pools together could establish whether each reflects a different part of the cap. Use only reviewed frames.

16. **Paris · see who waits for the next Deuce.** At [stop 1332](RIDERS.md), riders who miss a short boarding window walk away. Check aggregate observations of closely spaced coaches and the usable waiting space. If riders commonly stay, let an existing rider board the next eligible coach without duplicating anyone in line.

### Other mapped places

17. **Gold Coast · give the westbound 202 a visible stop.** [Eastbound buses](GOLDCOAST.md#route-202) already brake at stop 1000. Westbound buses pass between stops 997 and 1001. Resolve the platform offset with a dated stop inventory and curb view, then check the timetable and signal clearance before opening doors.

18. **Harry Reid Airport · spot the second tram returning to service.** The [Green and Blue lines](APM.md) hold a second train overnight under a low-demand assumption. Measure paired departures on each line across the early morning or obtain an operating plan before moving the second train’s first trip.

19. **DISCOVERY · let the last group wait at the coach door.** The [school visit](DISCOVERY.md) already includes a 58-second simulated stop and a return trip. Verify the pickup bay, door side and group release procedure. Fit any pause inside the existing stop so the Downtown Loop still clears the curb.

20. **Town Square · catch the splash pad waking up.** The [park calendar](TOWNSQUARE.md) limits the jets to a documented part of 2026. Obtain the next dated opening notice and a timed view of the first water cycle before adding a new season or staggering the jets.
