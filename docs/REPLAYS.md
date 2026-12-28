# What to watch by date

[Animation guide](WATCH.md) · [City details](DETAILS.md) · [Ideas in development](IDEAS.md) · [Open the city](https://xberenguer.github.io/mini-world-blood/)

**119 replay moments in Las Vegas time.** Browse the [place guide](EVENTS.md) for more scenes by neighborhood. Follow an arrival onto a taxiway, catch the last bus or return to a parking space after a concert. Choose **Play** to start the clock at the listed spot, then **Now** to return to the present. Published schedules can set the clock for a visit, while the people, drivers, queues, light patterns and aircraft movements are simulated.

To follow a story, start with the [evening arrivals](#sunday-december-27-2026) or the [New Year’s Eve departures](#thursday-december-31-2026). The local [Sphere](SPHERE.md) and [Resorts World](rwglass.md) programs run separately from this calendar.

### Reading the camera

The first pair of numbers is the camera offset from the central Strip. Positive values move right and down. The optional second pair locates the detail on the 2560 × 1664 picture, measured from the upper left. In a prepared [desktop build](../README.md#build), pass the three values in the final column to `./projector --view-proof` to save a local frame. Try a few seconds before and after the listed millisecond to see a turn or a door opening. A matching local map and, for some buses, the [local timetable](../DATA.md#transit) are required. The offline camera uses simulated aircraft.

For example, `./projector --view-proof 1798467062000 4160 789` follows a simulated plane turning off the runway at A5. Look near the middle at (1278, 1034).

## Sunday, December 27, 2026

| [7:41 p.m. · To the show](https://xberenguer.github.io/mini-world-blood/#view=1798429315738,0,0) | [10:36 p.m. · Back to the car](https://xberenguer.github.io/mini-world-blood/#view=1798439789513,0,0) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798429315738,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/guest-plaza.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/guest-plaza.gif?v=vegas1" alt="Two visitors arrive on foot." width="310"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798439789513,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/guest-return.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/guest-return.gif?v=vegas1" alt="The same pair head back to the parking row." width="310"></picture></a> |

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 6:25:42 PM | **High Roller** · Light around the rim | The High Roller rim passes through white before separating into two colors again. *Night cycle* | (0, 0) · (1686, 674) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798424742000,0,0) · `1798424742000 0 0` |
| 6:31:00 PM | **Paris tower** · Eiffel Tower light show | The top turns blue above white and red bands. Look for glints below the steady red tip. The color order and duration are estimated. *Schedule* | (0, 0) · (1795, 1043) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798425060000,0,0) · `1798425060000 0 0` |
| 6:35:23 PM | **South Point lot** · Arrival at the showroom | A car turns toward the showroom at 6:35:18 PM, parks and lets two people walk toward the doors. *Model* | (6400, 4736) · (1284, 744) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798425323000,6400,4736) · `1798425323000 6400 4736` |
| 7:15:16 PM | **South Point east valet** · Airport shuttle · 7:15 PM | A white and blue shuttle turns into the drive, slips under the canopy and reappears about ten seconds after 7:15 PM. Look for a short streak of blue heading down the bend. *Hotel schedule* | (6428, 4736) · (1293, 807) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798427716000,6428,4736) · `1798427716000 6428 4736` |
| 7:32:30 PM | **Allegiant Stadium** · The field rolls outside | Amber lamps come on. Grass appears at the opening around 7:27 PM, rolls out along the rails and settles at 8:05 PM. The model dims the lamps by 8:09 PM. *Model* | (1280, 1344) · (1296, 1143) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798428750000,1280,1344) · `1798428750000 1280 1344` |
| 7:41:55.738 PM | **Sphere** · Walk to the concert | Below and to the right of the Sphere, look for a blue figure and a pale one on the path to the entrance. *Scheduled · modeled motion* | (0, 0) · (1849, 399) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798429315738,0,0) · `1798429315738 0 0` |
| 8:29:09 PM | **Rancho Drive at Airport Drive** · Two queues pass at the airport | Look left of center. At 8:29:06 PM the opposing lines start to move. Follow their red taillights as the gap opens in the middle. *Modeled traffic* | (-6080, -2912) · (744, 927) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798432149000,-6080,-2912) · `1798432149000 -6080 -2912` |
| 8:31:26 PM | **Washington Avenue at Valley View** · Four seconds of amber | The light on the diagonal road changes from green to amber at 8:31:24 PM and red at 8:31:28 PM. *Modeled traffic* | (-4480, -2016) · (1180, 801) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798432286000,-4480,-2016) · `1798432286000 -4480 -2016` |
| 8:36:26 PM | **Washington Avenue from Decatur to Rancho** · Two greens six seconds apart | Look at the lower left when Decatur turns green at 8:36:21 PM. Then follow the diagonal toward the upper right. At 8:36:27 PM, traffic starts moving at Rancho. *Modeled traffic* | (-4480, -2016) · (505, 1279) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798432586000,-4480,-2016) · `1798432586000 -4480 -2016` |
| 8:42:08 PM | **South Point lot** · The return to the car | Find the same parking row. The showroom car backs out, pauses briefly and heads north. *Model* | (6400, 4736) · (1287, 744) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798432928000,6400,4736) · `1798432928000 6400 4736` |
| 8:45:16 PM | **South Point east valet** · Airport shuttle · 8:45 PM | A white and blue shuttle turns into the drive, slips under the canopy and reappears about ten seconds after 8:45 PM. Look for a short streak of blue heading down the bend. *Hotel schedule* | (6428, 4736) · (1293, 807) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798433116000,6428,4736) · `1798433116000 6428 4736` |
| 9:34:09.4 PM | **Paris Las Vegas** · Two doors and a third rider | At the Paris curb, watch the third person approach the front door as another rider comes out at the back. Follow the same bus to Wynn. *RTC Deuce · Modeled riders* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798436049400,0,0) · `1798436049400 0 0` |
| 9:38:42 PM | **Rio north lot** · Departure wave | Look down and left of center. Cars wait to merge on the private drive while more guests walk back. *Model* | (0, 0) · (747, 1193) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798436322000,0,0) · `1798436322000 0 0` |
| 9:48:14.2 PM | **Wynn** · The same bus reaches Wynn | Look for the northbound bus from Paris. It stays at the curb through the light, then eases up and left. *RTC Deuce · Modeled signal* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798436894200,0,0) · `1798436894200 0 0` |
| 9:48:34.2 PM | **South Point** · Across the parking aisles | Follow the blue Route 117 coach as it swings past the two parking approaches on its way to the hotel. *RTC 117 · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798436914200,6400,4736) · `1798436914200 6400 4736` |
| 9:59:45 PM | **Ethel M Cactus Garden** · Garden lights go out | Right of center, compare the colored paths and trees just before 22:00 with ordinary grounds just after. *Schedule* | (7226, -1344) · (1862, 698) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798437585000,7226,-1344) · `1798437585000 7226 -1344` |
| 10:18:58.2 PM | **South Point** · Passing at the curb | Look at opposite ends of the blue coach as one rider moves toward the front and another steps out at the rear. *RTC 117 · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798438738200,6400,4736) · `1798438738200 6400 4736` |
| 10:20:17 PM | **Harry Reid · 01L** · Touchdown from the south | Follow the jet from the lower right toward the upper left. It settles onto 01L and continues along the pavement. *Offline flight simulation* | (2560, 1416) · (1402, 949) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798438817000,2560,1416) · `1798438817000 2560 1416` |
| 10:26:07.2 PM | **Caesars Palace** · A brief stop on the approach | Watch the red lamps pause on the southbound approach, then follow the coach down and right until the road disappears. *RTC Deuce · Estimated arrival* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798439167200,0,0) · `1798439167200 0 0` |
| 10:36:29.513 PM | **Sphere** · Return to the same car | The pair from the earlier arrival goes back to the south parking rows. Look for the figures taking the bend in reverse. *Scheduled · modeled motion* | (0, 0) · (1849, 399) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798439789513,0,0) · `1798439789513 0 0` |
| 10:44:32 PM | **Gold Coast · Flamingo** · A brake light opposite the hotel | On the lower roadway, follow the eastbound coach up and right. Watch the brake lamps as it slows, pauses and pulls out. *RTC 202 · Estimated stop* | (-640, 878) · (1183, 797) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798440272000,-640,878) · `1798440272000 -640 878` |
| 10:47:45.15 PM | **Sphere** · A pause between gears | Below the Sphere, watch a car reverse out of the row, stop briefly and drive toward the bend. *Concert · Modeled parking* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798440465150,0,0) · `1798440465150 0 0` |
| 10:50:00 PM | **Venetian lagoon** · Gondola at the bridge | Above center, look for a tiny warm mark turning on dark water by the footbridge. This is the visible part of the 22:45 departure. *Schedule* | (0, 0) · (1274, 592) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798440600000,0,0) · `1798440600000 0 0` |
| 10:56:27 PM | **Harry Reid · 01R** · Back in the air from 01R | Return to the earlier arrival after its stop at D42. Follow its takeoff roll up and left and watch it climb away. *Offline flight simulation* | (2560, 968) · (1286, 691) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798440987000,2560,968) · `1798440987000 2560 968` |
| 11:40:29 PM | **Harry Reid · D14** · Backing around the corner | Above center, look for the jet backing down from D14. Its tail swings left and the nose rotates toward the right before it stops. *Offline flight simulation* | (4160, 789) · (1448, 511) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798443629000,4160,789) · `1798443629000 4160 789` |
| 11:48:21 PM | **Bellagio lake** · The last fountain sets | Below and right of center, watch the banks of jets close ranks and the tall central burst rise near the end. Midnight offers one more run. *Schedule* | (0, 0) · (1664, 1134) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798444101000,0,0) · `1798444101000 0 0` |
| 11:56:10.2 PM | **Paris Las Vegas** · One more rider steps off | Watch the rear door for a second rider. This same bus reaches Wynn after midnight. *RTC Deuce · Modeled riders* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798444570200,0,0) · `1798444570200 0 0` |

## Monday, December 28, 2026

| [9:20 a.m. · Pulling in](https://xberenguer.github.io/mini-world-blood/#view=1798478419558,0,0) | [11:47 a.m. · Pulling out](https://xberenguer.github.io/mini-world-blood/#view=1798487249067,0,0) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798478419558,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/stall-in.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/stall-in.gif?v=vegas1" alt="A car enters a space below the Sphere." width="310"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798487249067,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/stall-out.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/stall-out.gif?v=vegas1" alt="The car reverses out of its space." width="310"></picture></a> |

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 12:01:45 AM | **Mandalay Bay Road** · Overnight road crew | Look along the boulevard near the crossing. Cones fade in over 90 seconds. Watch amber beacons and a worker shuttling beside a pickup. *Work plan* | (1600, 1120) · (1208, 763) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798444905000,1600,1120) · `1798444905000 1600 1120` |
| 12:04:58.8 AM | **Paris Las Vegas** · The last colors give way to gold | Look right of center. The three bands fade back to gold while the red point at the top stays in place. *Modeled tower lighting* | (0, 0) · (1798, 1050) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798445098800,0,0) · `1798445098800 0 0` |
| 12:09:58.35 AM | **Wynn** · Across midnight to Wynn | The bus that stopped at Paris before midnight waits at Wynn. Watch the nose move toward the crossing. *RTC Deuce · Modeled signal* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798445398350,0,0) · `1798445398350 0 0` |
| 12:16:48 AM | **Gold Coast · Flamingo** · A westbound glimpse after midnight | Look a little left of the eastbound stop. A coach moves down and left along the opposite carriageway for just a few seconds. *RTC 202 · Interpolated movement* | (-640, 878) · (1151, 807) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798445808000,-640,878) · `1798445808000 -640 878` |
| 12:30:00 AM | **South Point** · Sunday service past midnight | Follow the blue bus around the lot. Look for the front-door and rear-door movements on the hotel side, then the turn onto Le Baron. *Scheduled · modeled motion* | (6400, 4736) · (1350, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798446600000,6400,4736) · `1798446600000 6400 4736` |
| 12:32:00 AM | **Luxor** · Pyramid beam fades | Watch the white column and blue haze above the pyramid fade. Compare the remaining edge lights just after 00:33. *Model* | (1280, 1120) · (1345, 762) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798446720000,1280,1120) · `1798446720000 1280 1120` |
| 1:02:02.2 AM | **Paris Las Vegas** · One on, one off | Compare this quiet stop with the evening queue. One rider boards as another walks away. *RTC Deuce · Modeled riders* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798448522200,0,0) · `1798448522200 0 0` |
| 1:05:41.5 AM | **Harry Reid · 01R** · Nine seconds at a standstill | Left of center, the taxiing jet eases to a stop. Watch it hold its position, then move down and right again. *Offline flight simulation* | (3200, 1434) · (1112, 868) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798448741500,3200,1434) · `1798448741500 3200 1434` |
| 1:29:00 AM | **South Point curb** · Last Route 117 bus | At the curb just right of center, follow the blue 117 through the turn, boarding pause and exit onto Le Baron. *Schedule* | (6400, 4736) · (1350, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798450140000,6400,4736) · `1798450140000 6400 4736` |
| 1:50:00 AM | **Fontainebleau Oasis** · Closing time on the ice | Find the two small ice sheets by the pools near center. Watch the circling skaters thin out ahead of 02:00. *Schedule* | (-320, -1344) · (1211, 926) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798451400000,-320,-1344) · `1798451400000 -320 -1344` |
| 2:02:00 AM | **Fremont Street** · The last canopy show | A band of color travels along the canopy at the last hourly start of the night. *Schedule* | (-1600, -3136) · (1338, 740) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798452120000,-1600,-3136) · `1798452120000 -1600 -3136` |
| 2:10:01.8 AM | **Paris Las Vegas** · Boarding at the front door | Watch the front door as the waiting rider steps aboard. *Scheduled · modeled motion* | (0, 0) · (1714, 1058) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798452601800,0,0) · `1798452601800 0 0` |
| 2:53:18.5 AM | **Wynn** · A late departure after midnight | After a long pause, the coach moves toward the covered crossing. The trip still belongs to the previous service day. *RTC Deuce · Modeled signal* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798455198500,0,0) · `1798455198500 0 0` |
| 2:57:50 AM | **Westgate monorail** · A pause at Westgate | Follow the northbound train into Westgate near center. It pauses from 02:57:38 to 02:58:02, then moves toward SAHARA. *Model* | (0, -1344) · (1290, 708) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798455470000,0,-1344) · `1798455470000 0 -1344` |
| 3:01:01.8 AM | **Paris Las Vegas** · Last Sunday night stop | Watch the northbound bus pause at the curb. In the timetable replay, no one gets on or off at this stop. *Scheduled · modeled motion* | (0, 0) · (1714, 1058) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798455661800,0,0) · `1798455661800 0 0` |
| 3:05:18.1 AM | **Caesars Palace** · Six seconds at the light | The bus from the previous service day waits on the approach, then starts again. Look for the brake lights dimming before the bus goes out of view. *RTC Deuce · Estimated arrival* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798455918100,0,0) · `1798455918100 0 0` |
| 3:08:00 AM | **Airport Terminal 1** · Red coach on Level Zero | Look just right of center at the Level Zero curb. A red articulated southbound coach pauses, then pulls away. *Schedule* | (3200, 672) · (1417, 771) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798456080000,3200,672) · `1798456080000 3200 672` |
| 3:20:01.8 AM | **Paris Las Vegas** · Monday service at Paris | Watch the front door as the waiting rider steps aboard. Another walker moves away from the rear door. *Scheduled · modeled motion* | (0, 0) · (1714, 1058) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798456801800,0,0) · `1798456801800 0 0` |
| 3:21:25 AM | **South Point windows** · Rooms going dark | Compare the hotel wings with Sunday at 6:35:23 PM. The room lights are fainter while the structural accents remain. *Model* | (6400, 4736) · (1211, 844) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798456885000,6400,4736) · `1798456885000 6400 4736` |
| 3:40:03.8 AM | **Paris Las Vegas** · One rider leaves by the rear door | The front of the bus stays quiet. Follow the one figure walking away from the rear door. *RTC Deuce · Modeled riders* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798458003800,0,0) · `1798458003800 0 0` |
| 3:45:47 AM | **Airport Green tram** · Green tram to C Gates | Below the terminal curb, look for warm windows on the exposed track toward C Gates. Green A is halfway through its outbound trip. *Recurring* | (3200, 672) · (1559, 874) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798458347000,3200,672) · `1798458347000 3200 672` |
| 4:18:40 AM | **Airport Terminal 1** · The first Route 108 bus | Return to the Level Zero curb. The first Monday blue 108 starts parked, then leaves at 04:19. *Schedule* | (3200, 672) · (1417, 771) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798460320000,3200,672) · `1798460320000 3200 672` |
| 4:24:47 AM | **Airport Green tram** · Another crossing to C Gates | Finish on the same lit two-car crossing toward C Gates. Compare with 03:45:47 to check repeatability. *Recurring* | (3200, 672) · (1559, 874) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798460687000,3200,672) · `1798460687000 3200 672` |
| 4:30:00 AM | **South Point** · First weekday Route 117 | Follow the blue bus around the lot. Look for the front-door and rear-door movements on the hotel side, then the turn onto Le Baron. *Scheduled · modeled motion* | (6400, 4736) · (1350, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798461000000,6400,4736) · `1798461000000 6400 4736` |
| 4:40:01.8 AM | **Paris Las Vegas** · Two doors open at Paris | Watch the front door as the waiting rider steps aboard. Another walker moves away from the rear door. *Scheduled · modeled motion* | (0, 0) · (1714, 1058) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798461601800,0,0) · `1798461601800 0 0` |
| 4:48:15.071 AM | **Wynn** · A shorter wait before dawn | Watch the bus pull away soon after its stop. Compare the longer waits here at other times. *RTC Deuce · Modeled signal* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798462095071,0,0) · `1798462095071 0 0` |
| 5:05:24.7 AM | **South Point** · The turn onto Le Baron | Look below and to the right of the hotel for the blue coach leaving the curb and turning east. *RTC 117 · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798463124700,6400,4736) · `1798463124700 6400 4736` |
| 5:20:36 AM | **Caesars Palace** · Still at the light | At the timetable estimate the bus is still waiting. Watch for it to start about four seconds later. *RTC Deuce · Estimated arrival* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798464036000,0,0) · `1798464036000 0 0` |
| 5:32:09 AM | **South Point** · At the curb before the bus | Look for a small figure walking toward the boarding point on the hotel side. The bus has yet to enter the lot. *RTC 117 · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798464729000,6400,4736) · `1798464729000 6400 4736` |
| 5:47:57 AM | **Meadows Lane** · The first eastbound 207 | Near the lower left, look for a blue coach arriving from the west. It stops, then heads up and right toward the mall. *RTC 207 · Estimated stop* | (-3840, -1452) · (573, 1144) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798465677000,-3840,-1452) · `1798465677000 -3840 -1452` |
| 6:00:16 AM | **South Point** · First east valet shuttle | A short blue and white shuttle turns out from under the canopy and follows the curve east. *Scheduled · modeled motion* | (6400, 4736) · (1322, 811) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798466416000,6400,4736) · `1798466416000 6400 4736` |
| 6:11:02 AM | **Harry Reid · 26L** · A curved exit at A5 | Follow the aircraft left after landing. It leaves the straight runway, turns down the screen and slows on the connector. *Offline flight simulation* | (4160, 789) · (1278, 1034) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798467062000,4160,789) · `1798467062000 4160 789` |
| 6:31:12.6 AM | **South Point** · The turn into the property | At the top of the lot, watch the coach take its first bend toward the hotel before it reaches the parking aisles. *RTC 117 · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798468272600,6400,4736) · `1798468272600 6400 4736` |
| 7:00:16 AM | **South Point** · The shuttle leaves first | At the east entrance, watch the blue stripe emerge from under the canopy. Stay here for Route 117 two minutes later. *Hotel timetable · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798470016000,6400,4736) · `1798470016000 6400 4736` |
| 7:01:59 AM | **South Point** · The second vehicle at the hotel | Look a little farther right for the longer blue bus. It pulls in, exchanges riders and leaves from its own curb. *RTC 117 · Modeled motion* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798470119000,6400,4736) · `1798470119000 6400 4736` |
| 8:00:16 AM | **South Point** · Two services at 8 AM | Watch the public bus stop farther right. As it leaves, look to the left for the shorter hotel shuttle coming out from under the canopy. *Scheduled · modeled motion* | (6400, 4736) · (1336, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798473616000,6400,4736) · `1798473616000 6400 4736` |
| 8:17:34.3 AM | **Wynn** · A longer wait in the morning | Watch for the brake lights to ease as the bus finally leaves the curb. The model holds it for more than a minute. *RTC Deuce · Modeled signal* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798474654300,0,0) · `1798474654300 0 0` |
| 9:01:14.263 AM | **Sphere south walk** · The first pair heads in | Below the Sphere, find the car at the end of the row. Two people start up the zigzag path about 15 seconds apart. *Parking pass* | (0, 0) · (1848, 400) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798477274263,0,0) · `1798477274263 0 0` |
| 9:20:19.558 AM | **Sphere** · Around the bend into a stall | Below the Sphere, look for a car pausing on the short approach, then turning into the south row. *Film · Modeled parking* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798478419558,0,0) · `1798478419558 0 0` |
| 10:00:49 AM | **Gateway Arches** · A curved rib casts a straight shadow | Look left of the crossing. [Compare three views](ARCH-ALIGNMENT.md) to see one shadow change which way it bends. *Modeled sunlight* | (-731, -1825) · (1285, 835) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798480849000,-731,-1825) · `1798480849000 -731 -1825` |
| 10:21:20 AM | **Terminal 1 · Level Zero** · Two coaches, one curb | Find the blue 108 at the curb. Look just to its west for a red articulated coach holding back before the covered approach. *RTC timetable · Simulated queue* | (3200, 538) · (1417, 905) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798482080000,3200,538) · `1798482080000 3200 538` |
| 10:23:33 AM | **Terminal 1 · Level Zero** · The waiting coach gets its turn | Return to the same curb. The red coach has taken the blue coach’s place. Look for tiny figures near the doors before it leaves. *RTC timetable · Simulated boarding* | (3200, 538) · (1417, 905) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798482213000,3200,538) · `1798482213000 3200 538` |
| 11:35:23 AM | **South Point Arena** · A turn into the north lot | Look right of the hotel. A car slows in the aisle, swings into the row and stops. Stay for the pair who walk away. *Basketball schedule* | (6400, 4736) · (1288, 747) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798486523000,6400,4736) · `1798486523000 6400 4736` |
| 11:44:21.413 AM | **Meadows Lane** · A pause on the crossing island | Just below the mall, follow a tiny figure leaving the eastbound stop. Look for a short pause on the island before the second half of the crossing. *RTC 207 · Simulated walk* | (-3840, -1452) · (977, 859) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798487061413,-3840,-1452) · `1798487061413 -3840 -1452` |
| 11:47:29.067 AM | **Sphere** · The same car backs out | Return to the morning parking space. Watch the car back into the aisle, pause and pull forward. *Film · Modeled parking* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798487249067,0,0) · `1798487249067 0 0` |
| 12:05:48.294 PM | **Spanish Trail · Lakes No. 3** · Along the south bank | On the left half of the map, follow a tiny cart around the bank and toward the left. Compare the bend with the straight stretch beside the water. *Clear-weather simulation* | (-2880, 4175) · (704, 854) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798488348294,-2880,4175) · `1798488348294 -2880 4175` |
| 12:28:05.4 PM | **Meadows Lane** · Back to the other curb | Look for the returning shopper waiting just across from the earlier stop. Watch the figure meet the westbound coach at its front door. *RTC 207 · Simulated boarding* | (-3840, -1452) · (964, 860) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798489685400,-3840,-1452) · `1798489685400 -3840 -1452` |
| 1:51:49.5 PM | **South Point** · One game leaves while another car stays | The first car backs out, pauses and heads up the aisle. The other reserved car stays for the next tip. *Scheduled · modeled motion* | (6400, 4736) · (1290, 746) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798494709500,6400,4736) · `1798494709500 6400 4736` |
| 1:55:00 PM | **South Point** · Public bus just before the second tip | Follow the blue bus around the lot. Look for the front-door and rear-door movements on the hotel side, then the turn onto Le Baron. *Scheduled · modeled motion* | (6400, 4736) · (1350, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798494900000,6400,4736) · `1798494900000 6400 4736` |
| 6:55:00 PM | **Circa · Stadium Swim** · Six strips of turquoise fade | Below the Circa name, compare the two short highlights on each of three pool tiers. They fade together over ten minutes. *Model · Regular weekday hours* | (-1280, -3172) · (873, 773) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798512900000,-1280,-3172) · `1798512900000 -1280 -3172` |
| 7:59:59 PM | **North Las Vegas Airport** · The light rows disappear | Watch the bright runway edges just before the hour. Compare the same field a few seconds later, when the rows are gone. *Tower hours · Modeled lighting* | (-6400, -3316) · (1060, 781) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798516799000,-6400,-3316) · `1798516799000 -6400 -3316` |
| 8:14:00 PM | **Meadows Lane** · Last westbound 207 at Valley View | Look near the middle of the road for the coach coming from the right. Its rear lights brighten at the stop before it moves down and left. *RTC 207 · Scheduled timepoint* | (-3840, -1452) · (1129, 754) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798517640000,-3840,-1452) · `1798517640000 -3840 -1452` |
| 8:59:11 PM | **Harry Reid · 19R** · A sweeping turn toward 19R | Look near the top right for an inbound jet. It curves down and left, then turns back toward the right as it lines up. *Offline flight simulation* | (640, -1774) · (1777, 739) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798520351000,640,-1774) · `1798520351000 640 -1774` |

## Tuesday, December 29, 2026

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 12:00:00 AM | **High Roller** · The cabins stop while the rim keeps moving | Above and right of center, compare the small cabins before and after midnight. Their glow softens and they stop moving while the color wave carries on. *Modeled weekday close* | (0, 0) · (1686, 674) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798531200000,0,0) · `1798531200000 0 0` |
| 6:00:01.1 AM | **North Las Vegas Airport** · Runway lights before sunrise | Compare the dark field with the rows of runway lights that appear across it. Look for blue taxiway lights between the runways. *Tower hours · Modeled lighting* | (-6400, -3316) · (1060, 781) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798552801100,-6400,-3316) · `1798552801100 -6400 -3316` |
| 9:35:23 AM | **South Point** · Earlier Tuesday tip | Watch the white car slow and swing into the first reserved stall. A pair then heads toward the hotel. *Scheduled · modeled motion* | (6400, 4736) · (1288, 746) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798565723000,6400,4736) · `1798565723000 6400 4736` |
| 6:14:53.992 PM | **New York-New York garage** · A two-second cab stop | Follow the yellow cab around the bend above the arena. Watch its red tail lights brighten as it pauses at the drop-off. *Arena schedule* | (960, 896) · (1228, 818) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798596893992,960,896) · `1798596893992 960 896` |
| 7:04:05.711 PM | **Sphere** · First south approach after concert parking opens | Follow the walk up from the south parking rows. One walker crosses the short open stretch. *Scheduled · modeled motion* | (0, 0) · (1849, 399) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798599845711,0,0) · `1798599845711 0 0` |

## Wednesday, December 30, 2026

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 9:01:21.324 AM | **Sphere** · One walker on the Wednesday approach | Follow the walk up from the south parking rows. One walker crosses the short open stretch. *Scheduled · modeled motion* | (0, 0) · (1849, 399) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798650081324,0,0) · `1798650081324 0 0` |
| 1:35:23 PM | **South Point** · Later Wednesday tip | Watch the white car slow and swing into the first reserved stall. A pair then heads toward the hotel. *Scheduled · modeled motion* | (6400, 4736) · (1288, 746) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798666523000,6400,4736) · `1798666523000 6400 4736` |
| 2:00:16 PM | **South Point east valet** · The shuttle clears the canopy | Look just east of the hotel. A white roof with a blue stripe comes out of the covered drive and curves away. *Hotel timetable* | (6400, 4736) · (1325, 808) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798668016000,6400,4736) · `1798668016000 6400 4736` |

## Thursday, December 31, 2026

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 6:52:13.3 AM | **Gold Coast · Flamingo** · Two coaches pass in opposite directions | Watch the eastbound coach start away. A second coach appears just to its left, moving the other way for a few seconds. *RTC 202 · Modeled overlap* | (-640, 878) · (1167, 803) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798728733300,-640,878) · `1798728733300 -640 878` |
| 8:40:17.9 AM | **Allegiant Stadium** · One early Lot A arrival | Look left of the stadium for a parking marker fading in. The bright ends settle into a parked roof. *Scheduled · modeled motion* | (1280, 1344) · (1113, 1049) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798735217900,1280,1344) · `1798735217900 1280 1344` |
| 11:14:27.751 AM | **New York-New York garage** · Three yellow cabs in turn | Follow the yellow roofs around the bend. The first cab brakes by the garage, then two more reach the same stop. *Arena schedule* | (960, 896) · (1228, 818) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798744467751,960,896) · `1798744467751 960 896` |
| 9:02:26.572 PM | **Sphere** · A turn signal in the south lot | Watch the left end of the two short rows below the Sphere. A car stops, signals and turns into the first space. Look here again after midnight. *Concert parking* | (0, 0) · (1819, 427) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798779746572,0,0) · `1798779746572 0 0` |

## Friday, January 1, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 12:00:02.38 AM | **Downtown Plaza** · Midnight over the Plaza | Start ten seconds before midnight. A warm streak rises from the north wing and opens into a ring of white tips with long trails. *Plaza announcement* | (-1600, -3136) · (1109, 627) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798790402380,-1600,-3136) · `1798790402380 -1600 -3136` |
| 12:26:29.597 AM | **Sphere** · Return walk across the year boundary | Follow the return toward the south parking rows. One walker crosses the short open stretch. *Scheduled · modeled motion* | (0, 0) · (1849, 399) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798791989597,0,0) · `1798791989597 0 0` |
| 12:35:00.296 AM | **Sphere south walk** · Back to the same row | Follow the lone walker down the crooked path. The car from the evening is still parked to the left of the path. Keep watching for its reversing lights. *Concert simulation* | (0, 0) · (1849, 400) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798792500296,0,0) · `1798792500296 0 0` |
| 12:35:50.344 AM | **Sphere south lot** · Reverse lights and a gear change | At the left end of the row, watch the car back out, pause, then drive toward the bend. Its lights disappear behind the building. *Concert simulation* | (0, 0) · (1822, 431) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798792550344,0,0) · `1798792550344 0 0` |
| 4:01:24 AM | **Westgate monorail** · A train at four in the morning | Follow the lit windows from the left. The train waits at Westgate for 24 seconds, then curves down toward the Convention Center. *Holiday service* | (0, -1344) · (1286, 713) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798804884000,0,-1344) · `1798804884000 0 -1344` |
| 4:40:00 AM | **South Point** · Holiday first call ten minutes later | Follow the blue bus around the lot. Look for the front-door and rear-door movements on the hotel side, then the turn onto Le Baron. *Scheduled · modeled motion* | (6400, 4736) · (1350, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798807200000,6400,4736) · `1798807200000 6400 4736` |
| 4:01:37 PM | **Las Vegas Monorail** · Two trains meet at Westgate | Watch both tracks. One train pulls away just as the other arrives. Their roofs line up briefly, then separate. *Holiday service* | (0, -1344) · (1288, 710) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798848097000,0,-1344) · `1798848097000 0 -1344` |
| 7:02:05.249 PM | **Sphere** · First south guest after the 7 PM lot opening | Follow the walk up from the south parking rows. One walker crosses the short open stretch. *Scheduled · modeled motion* | (0, 0) · (1849, 399) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798858925249,0,0) · `1798858925249 0 0` |

## Saturday, January 2, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 1:58:49 AM | **North monorail** · One more run toward SAHARA | Follow the train left from Westgate. It slips behind a tower, reappears and heads toward the SAHARA roof. *Holiday service* | (0, -1344) · (1000, 615) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798883929000,0,-1344) · `1798883929000 0 -1344` |
| 4:40:00 AM | **South Point** · Saturday first call | Follow the blue bus around the lot. Look for the front-door and rear-door movements on the hotel side, then the turn onto Le Baron. *Scheduled · modeled motion* | (6400, 4736) · (1350, 812) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798893600000,6400,4736) · `1798893600000 6400 4736` |
| 4:00:05 PM | **Thomas & Mack Center** · A place opens on the steps | The arena queue moves up one place as modeled admission begins. The Pavilion has a separate schedule. *Scheduled · modeled motion* | (2560, -224) · (1079, 740) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1798934405000,2560,-224) · `1798934405000 2560 -224` |

## Sunday, January 3, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 5:00:01 PM | **Ethel M Cactus Garden** · Last holiday switch-on | The model switches on the holiday lighting at 5 PM on the final evening. Individual bulbs then vary in brightness. *Seasonal hours · modeled lights* | (7226, -1344) · (1862, 698) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799024401000,7226,-1344) · `1799024401000 7226 -1344` |

## Tuesday, January 5, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 12:00:00 AM | **Fontainebleau** · Midnight on the Oasis deck | The model replaces the rink with the pool at midnight between January 4 and 5. *Seasonal calendar · modeled change* | (-320, -1344) · (1236, 932) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799136000000,-320,-1344) · `1799136000000 -320 -1344` |
| 12:51:18 PM | **DISCOVERY Children’s Museum** · The school coach comes back | Watch for the amber door light. About 30 seconds into the replay, the [last pair](MOMENTS.md#discovery) pauses for 1.8 seconds before boarding. *Simulated school visit* | (-1600, -2912) · (1006, 908) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799182278000,-1600,-2912) · `1799182278000 -1600 -2912` |

## Wednesday, January 6, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 5:01:15 PM | **LVCC West Hall** · Two paths feed the CES shuttle | The West Hall boarding queue thins and the modeled route 7 coach leaves the bay. *Published service · modeled boarding* | (320, -1120) · (882, 880) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799283675000,320,-1120) · `1799283675000 320 -1120` |

## Friday, January 8, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 7:59:15 AM | **South Strip** · The cone line fades at shift end | The last planned southbound restriction ends at 8 AM. The model fades the cone lights over the final 90 seconds. *Work planned work · modeled clearing* | (1600, 1120) · (1093, 682) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799423955000,1600,1120) · `1799423955000 1600 1120` |
| 7:34:03.375 PM | **Sphere** · Eagles · from parking to the plaza | The first modeled parking arrival is followed by a group of three starting the walk to the plaza. *Parking pass · modeled walk* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799465643375,0,0) · `1799465643375 0 0` |

## Sunday, January 10, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 6:00:00 AM | **North Las Vegas Airport** · Runway 7 before sunrise | At 6 AM the scheduled runway lighting turns on in the model if it is dark and the western lighting layer is present. *Tower hours · modeled lighting* | (-6080, -2912) · (740, 377) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799589600000,-6080,-2912) · `1799589600000 -6080 -2912` |

## Tuesday, January 12, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 6:55:36 AM | **South Point** · On foot across the service lane | The model sends a pair of walkers across the hotel service lane before the 7 AM opening. *Scheduled · modeled motion* | (6400, 4736) · (1279, 786) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1799765736000,6400,4736) · `1799765736000 6400 4736` |

## Friday, January 15, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 5:22:30 PM | **Boman Pavilion** · Windows warm up for Myron’s | Compare the modeled window lighting at 5 PM, 5:22:30 PM and 5:45 PM ahead of the 7 PM listing. *Listed curtain · modeled lights* | (-1600, -2912) · (1024, 867) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1800062550000,-1600,-2912) · `1800062550000 -1600 -2912` |

## Tuesday, February 9, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 2:45:00 PM | **South Point** · Photo Booth Expo arrivals | Compare the hotel approach 15 minutes before the 3 PM PST exhibit opening with the opening itself and 16 minutes later. The model doubles its arrival cue, then halves it again. *Exhibit opening · modeled arrivals* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1802213100000,6400,4736) · `1802213100000 6400 4736` |

## Wednesday, February 10, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 8:45:00 AM | **South Point** · Photo Booth Expo arrivals | Compare the hotel approach 15 minutes before the 9 AM PST exhibit opening with the opening itself and 16 minutes later. The model doubles its arrival cue, then halves it again. *Exhibit opening · modeled arrivals* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1802277900000,6400,4736) · `1802277900000 6400 4736` |

## Saturday, March 13, 2027

<a href="https://xberenguer.github.io/mini-world-blood/#view=1804995162454,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/spring-night.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/spring-night.gif?v=vegas1" alt="The first modeled parking arrival before an evening concert." width="385"></picture></a>

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 7:32:42.454 PM | **Sphere** · Metallica · from parking to the plaza | The first modeled parking arrival is followed by a pair starting the walk to the plaza. *Parking pass · modeled walk* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1804995162454,0,0) · `1804995162454 0 0` |

## Sunday, March 14, 2027

<a href="https://xberenguer.github.io/mini-world-blood/#view=1805044294483,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/spring-morning.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/spring-morning.gif?v=vegas1" alt="A visitor starts the walk to a morning film on the first day of daylight time." width="385"></picture></a>

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 10:11:34.483 AM | **Sphere** · Morning film · from parking to the plaza | The first modeled parking arrival is followed by one visitor starting the walk to the plaza. *Parking pass · modeled walk* | (0, 0) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1805044294483,0,0) · `1805044294483 0 0` |

## Friday, April 2, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 7:45:00 AM | **South Point** · Glass Craft & Bead Expo arrivals | Compare the hotel approach 15 minutes before the 8 AM PDT exhibit opening with the opening itself and 16 minutes later. The model doubles its arrival cue, then halves it again. *Exhibit opening · modeled arrivals* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1806677100000,6400,4736) · `1806677100000 6400 4736` |

## Saturday, April 3, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 8:45:00 AM | **South Point** · Glass Craft & Bead Expo arrivals | Compare the hotel approach 15 minutes before the 9 AM PDT exhibit opening with the opening itself and 16 minutes later. The model doubles its arrival cue, then halves it again. *Exhibit opening · modeled arrivals* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1806767100000,6400,4736) · `1806767100000 6400 4736` |

## Sunday, April 4, 2027

| Pacific time | Place and moment | What moves | Camera · focus | Play · frame arguments |
|---|---|---|---|---|
| 9:45:00 AM | **South Point** · Glass Craft & Bead Expo arrivals | Compare the hotel approach 15 minutes before the 10 AM PDT exhibit opening with the opening itself and 16 minutes later. The model doubles its arrival cue, then halves it again. *Exhibit opening · modeled arrivals* | (6400, 4736) | [Play](https://xberenguer.github.io/mini-world-blood/#view=1806857100000,6400,4736) · `1806857100000 6400 4736` |

## Timing notes

For two earlier scenes, [compare the wake at Sunset Park and the tray at Silverton](MOMENTS.md) using the same camera before and after each change.

[South Point](SOUTHPOINT.md) · [Venue arrivals](VENUE.md) · [RTC buses](RTC117.md) · [Airport trams](APM.md) · [Concert parking](SPHERE.md) · [Overnight work](WORKZONES.md) · [West valley](WEST.md) · [Airport](AIRPORT.md)

The [illustrated gallery](GALLERY.md) uses the central artwork and the street survey. Recording packs, live reports and saved history stay local.

[Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira · Map data © Google and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
