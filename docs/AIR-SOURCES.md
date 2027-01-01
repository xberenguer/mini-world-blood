# Aircraft sources in the Linux picker

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798402811600,2682,1533"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/landing.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/landing.gif?v=75324cd" alt="A white jet descends from the upper right onto a sunlit diagonal runway at Harry Reid" width="740"></picture></a>

The [runway replay](AIRPORT.md) shows a modeled arrival at Harry Reid. Check the source indicator for the mode currently in use.

Flight data by [adsb.fi](https://adsb.fi/). The [provider terms and limits](https://github.com/adsbfi/opendata#terms) require attribution with that home link and restrict this feed to personal, noncommercial use. Public endpoints allow one request per second. Invalid requests count against the limit. Keep other live copies stopped and do not redistribute the aircraft data.

The existing live option requests a fixed Las Vegas circle of [14 nautical miles](REGIONAL-AIRPORTS.md). The provider sees the network address and this fixed query. Panning never sends the camera position. The label gives the age of the last accepted **packet**. A fresh response can contain zero aircraft. Motion needs two compatible observations and trails the clock by 18 seconds. A quiet airport or an empty view does not trigger an outage. Amber **MODELED** activity during an outage uses the airport schedule. While packets are fresh, an [amber arrival at Harry Reid](AIRPORT.md#when-ground-reports-stop) can finish a taxi after its own ground reports stop. It contributes zero to the live count. A preview uses the airport model without claiming a recorded track. LA has its own separate airport model.

## Reading the Planes row

| Source | Freshness |
|---|---|
| adsb.fi · live reports | Age of the last advancing packet, even if empty |
| adsb.fi · held report | A refresh failed. Buffered observations retain the original 19.6 s expiry |
| adsb.fi · stale | The report has expired. Live tracks are hidden |
| MODELED · adsb.fi outage | Scheduled activity after 30 s of confirmed failure and buffer expiry. Any age shown belongs to the last report |

Holding the clock for a preview selects the airport model. A held report describes a failed feed refresh during live time.

## Optional outage check

With the matching Linux picker helper installed, **Check adsb.lol once** is available only during confirmed modeled fallback, when the primary poll is idle and at least 15 seconds from retry. Pressing it sends one direct HTTPS request for the same fixed region to [adsb.lol](https://www.adsb.lol/). This discloses your IP to another provider. See its [privacy policy](https://www.adsb.lol/docs/privacy-license). No key, proxy, redirects, repeated background checks or automatic retries. Leave the button alone to make no secondary requests.

The count is fresh position records within the circle, potentially including ground reports. It does not identify aircraft, count unique flights, restore live animation, certify an empty airport or alter scheduled motion. Packet age is distinct from the age of each individual position. The count expires after 19.6 seconds of packet age or on leaving outage mode. It is unsuitable for navigation or safety decisions.

The [official point schema](https://api.adsb.lol/api/openapi.json) allows latitude, longitude and position age to be missing or null. A fresh, complete packet with no qualifying position shows **Positions unavailable** and its packet age. Only a valid empty list shows **0 positions**. Either costs one check with the usual 210 s minimum. The count never contributes motion.

Snapshot information comes from [adsb.lol](https://www.adsb.lol/docs/open-data/api) under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep the database credit and licence notice with publicly used output. Review any intended redistribution separately. The [keyless allowance](https://www.adsb.lol/docs/open-data/free-adsb-api) is 500 requests per IP per epoch-aligned day. The picker reserves no more than 420 attempts per day across versions sharing one State folder and requires 210 seconds between checks, so at most 412 normally fit. Other users of the public IP can still exhaust the allowance. A 4xx refusal, expired or malformed packet, or uncertain transport leaves a full-day hold. Longer server retry instructions take precedence. A damaged budget file blocks further checks pending review.

Only local timing, retry state and a request counter persist. The optional check never sends results to the renderer, writes a track archive or retains individual records in the launcher. Never clear or move the budget to obtain more requests. No status value contains a URL or an aircraft identifier.
