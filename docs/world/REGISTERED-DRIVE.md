# Vegas to Los Angeles on Earth

Open **Vegas Places**. Search for I-15 south of Jean, Primm Boulevard, Mountain Pass
inspection station, Baker, Barstow, Victorville or Cajon Pass. Drag from
there or pinch with the pointer over the wallpaper. **Last Vegas view**
returns to your saved camera. SR 60 at Wilcox Avenue is a separate LA test
location for the freeway and the street underneath.

The 427.324 km [survey](DRIVE-SURVEY.md) joins the Earth view in ground
coordinates. The route uses UTM zone 11N, with the same projection and
metres per cell as the neighboring cities. Geographic pins register
the Vegas end against the existing city mesh. Each frame selects only
the visible part of the route. Sparse relief, surrounding roads, buildings
and vehicles fade with the size of the features. Mapped detail ends outside
the survey strip. Coverage of individual towns remains incomplete.

## What moves

The first connecting pass shows modeled traffic toward California between
the city layers, plus a simulated train on the Cajon alignment. It uses
the drive's timetable and vehicle mix. This pass does not measure lane
volumes or draw the opposing stream yet. Each city keeps its own traffic
network. Switching places preserves the simulation clock.

The 66 upper crossings use their mapped axes, the sun position and a modeled
5.8 m deck height. Night removes the cast. The roof and deck masks take
the strongest overlapping sunlight occlusion once. The 5.8 m approximation
cannot be used to determine clearance.

## Separate driving view

The [public drive](https://github.com/xberenguer/mini-world-blood/releases/tag/drive-i15-20261229)
follows one car. Its downloadable offline player stays byte for byte as
released. The native replay also stops before the Spring Street turn,
using [LADOT sign 47522](https://maps.lacity.org/lahub/rest/services/LADOT/MapServer/19/query?objectIds=47522&outFields=OBJECTID%2CSIGN_TYPE%2CTOOLTIP&outSR=32611&geometryPrecision=2&f=json).
The sign projects to 426,638.59 m, rounded to a 10 m station. The two
seconds at rest are simulated. Neither view reports current conditions.
