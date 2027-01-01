"""Rio Pavilion · ground casters only, on the existing city SUN1 grid.

Chinatown Overture Buildings 14/10399, December 2026, matched to OSM
133755242 (© OpenStreetMap contributors, ODbL). UTM 11N metres from
(650000, 3990000). USGS NV_ClarkCo_2_B22 nodes 262/384–385 support
approximate heights of 15–16 m at the north and east halls, 17–18 m
in the south centre, 6–8 m along the west and 9–11 m at the returns.
Encode once at 0.55 rise units/metre. No new material or receivers.
"""

import google_crc32c
import shapely as sh
from shapely.affinity import translate

from .blocksun import Footprints
from .districtsurvey import read
from .layers import project

# Every span is clipped to the original plan. Leave the low connector
# between the halls and the unmeasured edges at their registered rises.
# (name, encoded rise, west, south, east, north)
STEPS = (
    ("north", 9, 13148, 8795, 13222, 8865),
    ("north_strip", 6, 13222, 8795, 13253, 8865),
    ("south", 10, 13152, 8680, 13215, 8767),
    ("east", 9, 13216, 8725, 13269, 8780),
    ("west_steps", 4, 13106, 8666, 13152, 8785),
    ("southeast", 6, 13216, 8668, 13282, 8725),
)


def _plan(root):
    way = next(
        (
            sh.Polygon(points)
            for k, version, tags, points in read(root, "Chinatown-osm")
            if k == 133755242 and version == 1 and tags.get("building") == "pavilion"
        ),
        None,
    )
    plan = next(
        (
            sh.from_wkb(raw)
            for group, row, _, raw in read(root, "Chinatown-overture")
            if (group, row) == (14, 10399)
        ),
        None,
    )
    if (
        plan is None
        or way is None
        or not plan.is_valid
        or round(plan.area) != 28584
        or plan.symmetric_difference(way).area > 0.2
    ):
        raise ValueError("Rio Pavilion survey mismatch")
    return plan


def add(layer, survey, root):
    """Run with the city relief collector. Preserve every earlier plate word."""
    relief = layer.relief
    if not isinstance(relief, Footprints) or relief.west:
        raise ValueError("Rio Pavilion needs the SUN1 collector")
    plan = _plan(root)
    local = Footprints()
    for _, rise, x0, y0, x1, y1 in STEPS:
        cut = plan.intersection(translate(sh.box(x0, y0, x1, y1), 650000, 3990000))
        for part in sh.get_parts(cut):
            if part.geom_type == "Polygon":
                local.solid(project(part), rise)
    # The local table excludes a higher existing tile at the south edge.
    # Pin the exact height-only diff before changing the shared collector.
    # No reopening, clearing or replacing a neighbour's registration.
    rows = local.table(survey.sun)
    if len(rows) != 588 or google_crc32c.value(rows.tobytes()) != 0x4B1043EE:
        raise ValueError("Unreviewed Rio Pavilion caster registration")
    changes = {}
    for key, before, opened, after, covered in rows.tolist():
        if before != 3 or after <= before or opened != covered or key in relief.removed:
            raise ValueError("Conflicting Rio Pavilion relief")
        old = relief.raised.get(key)
        if old is not None and old != after:
            raise ValueError("Overlapping Rio Pavilion caster")
        if old is None:
            changes[key] = after
    relief.raised.update(changes)
    return {"raised": len(changes), "registered": len(rows), "camera": [-638, 417]}
