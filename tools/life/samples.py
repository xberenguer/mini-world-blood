"""Dated offline comparisons at the regular Vegas cameras.

The anchors follow --life-day and the 27 Dec 2026 to 7 Jan 2027 clock
sheet. Household times and walking speeds are estimates. The 202 calls
are from a dated timetable. No observed passengers or live trips.
Offsets are milliseconds relative to the stated UTC anchor.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Cut:
    name: str
    ms: int
    offsets: range
    sites: str
    pan: tuple = (0, 0)
    quiet: str = "paris"


def centered(step):
    return range(-3 * step, 5 * step, step)


# Separate the exposed gate and the west walk. A second household arrives
# during the counter walk, and the other parked cars need not move at all.
# The quiet corner is inside the aggregate lot. Measure it here and
# enforce it independently in the west walk, which excludes the lot.
LOT = "rio riogate rioaisle riofoot riocorner"
RIO = (
    Cut("entry", 1798478589836, centered(1100), LOT),
    Cut("walk", 1798478683034, centered(1500), LOT),
    Cut("approach", 1798479427417, centered(1200), LOT),
    Cut("hold", 1798479435355, centered(900), LOT),
    Cut("release", 1798479453355, centered(1200), LOT),
)
CURB = (Cut("curb", 1798835199364, centered(1500), "miracle sidewalk"),)

# Connect both sides of the same commute. Boardings end before departure.
# Alighting samples extend on both sides of the call, including the walk
# back toward the shelter. Check nearby platforms as well as the target.
STOPS = "stop996 stop957 stop958 stop950"
BOARD = range(-8600, 0, 1200)
EXIT = range(-4200, 4201, 1200)
BUS = (
    Cut("stop996", 1798475637000, BOARD, STOPS),
    Cut("stop957", 1798476000000, EXIT, STOPS),
    Cut("stop958", 1798505340000, BOARD, STOPS),
    Cut("stop950", 1798505653000, EXIT, STOPS),
)

WALKS = (
    Cut("west-walk", 1798478664234, range(0, 48001, 1500), "riofoot", quiet="riocorner"),
    Cut("curb-walk", 1798835175364, range(0, 48001, 1500), "miracle sidewalk"),
)
PARK = (6900, 4400)
SOUTH = (
    Cut("antimony", 1798403013000, range(2000, 7800, 800), "antimony spelter pyle", PARK, "quiet i15"),
    Cut("park-held", 1798403383000, range(0, 2000, 500), "park stall", PARK, "quiet i15"),
    Cut("yield", 1798407540942, range(0, 9001, 1500), "park crossing", PARK, "quiet i15"),
    Cut("southpoint", 1798470694000, range(3500, 14001, 1500), "southpoint bay2", (6428, 4736), "quiet i15"),
)
QUIET = (Cut("overnight", 1798455600000, range(0, 2000, 1000), "",
             quiet=f"{LOT} {STOPS} paris miracle sidewalk"),)
GROUPS = dict(home=RIO + CURB + BUS, rio=RIO, route202=BUS, walks=WALKS, south=SOUTH, quiet=QUIET)


def plan(group, fields):
    """Keep controls disjoint from the targets when the fields become wide."""
    result = []
    for sample in GROUPS[group]:
        for field in fields:
            controls = sample.quiet
            if sample.pan == (0, 0) and sample.sites and field >= 768:
                # Paris and stop 957 can share a cell at full fit.
                controls = "i15"
            elif sample.pan == PARK and field >= 3072:
                # A cell at 3072 spans the sand control and the park.
                controls = "i15"
            result.append(dict(name=f"{sample.name}-{field}", ms=sample.ms,
                               pan=list(sample.pan), offsets=list(sample.offsets), fields=[field],
                               sites=sample.sites.split(), quiet=controls.split()))
    return result
