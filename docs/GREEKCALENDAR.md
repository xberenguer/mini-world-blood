# El Camino Road parish calendar

Watch the parking rows around the church as the Saturday food festival opens.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1790451300000,-1052,3036"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/greek-feast.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/greek-feast.gif?v=vegas1" alt="Cars appear around the church and courtyard during the September festival." width="660"></picture></a>

[Open festival Saturday](https://xberenguer.github.io/mini-world-blood/#view=1790451300000,-1052,3036) · September 26, 2026 during the first hour after the gates open.

The [parish](https://www.vegasgreekorthodox.com/) at 5300 S El Camino Road, Las Vegas, publishes Sunday Orthros at 08:45 and Divine Liturgy at 10:00. The [Blood calendar](../src/greekcalendar.blood) uses Las Vegas local time. Its snapshot covers 2026 and 2027 and was checked on December 28, 2026. The simulation reads no personal records or live feeds.

## Public starts

The [parish calendar](https://www.vegasgreekorthodox.com/calendar/) supplies 33 additional dated service days from June 2026 through January 2027. They include daytime and evening liturgies, Vespers, Paraklesis and the September 23 evening service. A combined vesperal liturgy brings a single arrival wave. Christmas Eve begins at 18:00, Christmas Day and New Year's Day at 09:00 with liturgy at 10:00. The January 5 evening service starts at 18:00. Office hours, untimed entries and internal meetings do not trigger crowds.

The weekly rule extends past the last dated January entry. The simulation leaves the special Pascha dates of [April 12, 2026](https://www.goarch.org/chapel/paschalion?year=2026) and [May 2, 2027](https://www.goarch.org/chapel/paschalion?year=2027) quiet because local service times were unavailable. Silence on the map says nothing about actual attendance.

The [parish festival page](https://www.vegasgreekorthodox.com/events/greek-festival/) identifies the [festival organizer](https://lasvegasgreekfestival.com/). Only five confirmed public festival dates contribute activity.

| Local date | Event | Public hours | Church tour |
| --- | --- | --- | --- |
| January 10, 2026 | [Winterfest](https://lasvegasgreekfestival.com/winterfest/) | 11:00–18:00 | |
| September 25, 2026 | Greek Food Festival | 15:00–23:00 | 16:00 |
| September 26, 2026 | Greek Food Festival | 12:00–23:00 | 14:00 |
| September 27, 2026 | Greek Food Festival | 12:00–22:00 | 14:00 |
| January 9, 2027 | [Winterfest](https://www.vegasgreekorthodox.com/calendar/) | 10:00–20:00 | |

The second Winterfest entry gives its finish in the public title. No September event is projected for 2027. The [sponsor page](https://lasvegasgreekfestival.com/sponsors/) estimates about 30,000 attendees across a typical annual festival. This supplies a sense of scale only. There are no observed hourly counts.

## Access and motion

The organizer's [parking instructions](https://lasvegasgreekfestival.com/parking/) describe free parking at Durango High School, 7100 W Dewey Drive, and continuous complimentary shuttle service to the festival entrance. The [FAQ](https://lasvegasgreekfestival.com/faqs/) also names Durango. Additional locations vary between that page and the [tickets page](https://lasvegasgreekfestival.com/tickets/). The model makes no assignment to a secondary lot. The organizers give no verified headway, capacity, exact stop or street route. The shuttle cue runs during the September public hours only. Neither Winterfest has a verified shuttle.

`greek_day(t)` returns start minutes or −1 for missing entries. `greek_activity(ms,t)` takes matching epoch milliseconds and a Vegas clock. Its `festival_open` flag includes the opening instant and excludes the close. Other fields are independent weights from 0 to 256, with these assumptions.

* `service` models one congregation across Orthros and liturgy. Liturgy lasts 90 minutes in the model. Standalone evening prayers last 60. `indoor` includes a short preparation and closing interval and a smaller pulse for a 30-minute tour. Apply darkness separately when rendering lamps.
* `festival` follows gate times with higher lunch and evening activity. Winterfest uses a lower peak. `parking` represents local demand, reduced during the September event because of off-site access. `shuttle` represents relative transfer demand.
* `arrive` and `depart` can overlap on festival Sunday. Festival exits taper over 75 minutes, so Friday and Saturday departures continue briefly past midnight. Service exits clear within 45 minutes. The clock alone determines each value, including during rewind and restart.

## Checks and updates

Run `blood test --engine native --release --guard -k 'Greek parish'`. Tests cover the two years, both clock changes, festival boundaries, tours, midnight exits and quiet periods. A separate local comparison checked all 730 dates against the public calendar and recurring rules. A one-minute sweep over both years checked all 1,051,200 minutes. Gates were open for 46 hours and shuttles eligible for 29 hours. Every weight stayed in bounds.

On refresh, compare timed service entries and dated festival notices, check the winter closing time in the title, and verify parking against the organizer's dedicated page. Confirm exceptional Sunday hours before filling either Pascha gap. Keep only aggregate times and source notes in the repository.
