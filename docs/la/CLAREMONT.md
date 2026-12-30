# Claremont launch, Long Beach

[Headquarters](https://xberenguer.github.io/mini-world-blood/la/#view=1784147700000,9656000,-33488000,32000) ·
[Public rinse](https://xberenguer.github.io/mini-world-blood/la/#view=1784147700000,9667000,-33463000,32000) ·
[Ramp and sand](https://xberenguer.github.io/mini-world-blood/la/#view=1784147700000,9655000,-33469000,11200) ·
[After dark](https://xberenguer.github.io/mini-world-blood/la/#view=1784178780000,9656000,-33483000,22000)

The city [opened its new Junior Lifeguard headquarters](https://lbpost.com/news/city-officials-mark-opening-of-new-junior-lifeguard-facility/)
on June 23, 2023. Replays from that local date show the station
seaward of the public restroom. The earlier facility is omitted.
[COAR Design Group](https://www.coargroup.com/long-beach-junior-guard)
describes the modular building and raised deck. The blue-gray siding,
red trim and glazing are interpretations of the opening views in
[Marina Reader](https://myemail.constantcontact.com/Marina-Reader-July---August-Newsletter.html?aid=6zTEIWxFSMI&soid=1128522681879)
and [COAR's announcement](https://www.coargroup.com/news/cityoflongbeachcelebratesnewjuniorlifeguardheadquarters).

## Check the geometry

* The [USGS B23 point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  contains 187,940 returns in the local clip from October 3, 2023
  at 04:30–04:36 UTC. Use the LA grid between east 9570 and 9702 m,
  north −33526 and −33385 m, elevation 0–11 m NAVD88. At the local
  origin (9670, −33460) the ramp axis points inland (0.545, 0.8384).
  Its right-hand normal is (0.8384, −0.545).
* The rooftop occupies roughly 14.1 by 8.7 m including overhangs.
  The platform median near the seaward end was 6.82 m, about 3.4 m
  above grade. The adjoining roof falls from 8.2 m near the platform
  to 7.1 m inland. A high cluster above the outer corner reaches
  10.93 m. The model uses the flagpole visible there in the opening
  coverage. The existing restroom uses the standard county layer.
* The [2019 plans](https://documents.coastal.ca.gov/reports/2019/11/W17e/w17e-11-2019-exhibits.pdf#page=7)
  show more paving than the [commission's requested revisions](https://documents.coastal.ca.gov/reports/2019/11/W17e/w17e-11-2019-report.pdf#page=6).
  The scene keeps the narrow pedestrian approach and leaves out the
  broad driveway, link between buildings, illuminated sign and
  proposed sand-side cycle pad. The revision places the pad inland
  of the regional bicycle route. Exact paving limits remain uncertain.
* [Ramp](https://www.openstreetmap.org/way/120305804) and
  [side path](https://www.openstreetmap.org/way/1065922035) follow
  mapped centerlines near the restroom. The local paving fades at
  both ends of the surveyed area. Only this section is detailed.
  [Drinking fountain](https://www.openstreetmap.org/node/5636479723)
  and [outdoor shower](https://www.openstreetmap.org/node/5636490722)
  use their mapped positions. Fixture sizes are illustrative. Geometry
  © [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright),
  December 30, 2026 at 01:50:36 UTC. The [local school](https://socalkitesurfing.com/contact)
  confirms the paved approach and outside showers.
* Ground shade uses 283 four-metre bins on the dry beach. As at
  [Venice Skatepark](VENICE-SKATEPARK.md), the axes follow the two LA
  projection rows. Median B23 class 2 ground heights span 2.84 to
  3.55 m. The solar dot product uses slopes between adjacent bins.
  A small offset based on median near-infrared return strength
  separates darker ground near the paths from adjacent sand. It
  does not measure visible reflectance, moisture or individual tracks.

## Verification

At 1×, 11.2× and 32×, the isolated static pass measured 0.003, 0.191
and 1.096 ms respectively on one local release run, using 20 warm
samples. The final 32× frame at (9656, −33480) changed from 199
to 190 mean luma around the new detail by day, 45 to 45 at dusk and
10 to 15 at night. The surface loses brightness where the station
replaces sand. Unchanged pixels nearby average 226, 51 and 12 for
the same three views. Fewer than 0.04% of changed pixels had a channel
spread over 85. The quiet nighttime roof has no billboard light.
Run the `LA Claremont` guards for registration, opening date, depth
and a shifted-camera comparison.
