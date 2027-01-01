"""Visible Flamingo Wash beds, independent of county network connectivity.

UTM 11N metres. Portal faces and trough lows from Clark B22 (2022-07-27)
and World Imagery (2025-09-12). The 2026-06-15 Cambridge completion
report supersedes construction imagery for that reach only. No stage,
new route, or event timing is inferred here.
"""

from dataclasses import dataclass

import numpy as np
import shapely as sh

from ..premises.layers import cells
from ..south_district.grid import utm
from . import network

# Display-only key outside county ID space. The suffix identifies the next
# covered crossing, not an open county record or a hydrologic link.
PALOS = 0x40000000 | 1321
# If the network's own source pin advances, recheck these survey cuts
# before accepting the newer centre lines and construction statuses.
_CHANNELS = "26db9fb0ba900559f59f77b855165264d8b95c93b79f62e26e157c4695db4bc0"
_ORIGIN = np.array([664000.0, 3998000.0])
_OPEN = {1365, 1383, 1363}
_COVERED = {
    1333,
    1357,
    1367,
    1219,
    1311,
    1372,
    1324,
    1325,
    4700,
    1321,
    1322,
    1323,
    1320,
    1335,
    1113,
}
_PLANNED = {1279, 4699, 4698, 4695, 4694}
_CONSTRUCTION = {4711, 1364, 4710, 4709}


@dataclass(frozen=True)
class Bed:
    """Keep the county line for routing metadata, the exposed axis for taps."""

    data: dict
    line: sh.LineString
    axis: sh.LineString
    shape: sh.Geometry
    window: sh.Geometry

    @property
    def width(self):
        return self.data["W_FT"] * network.FT

    def item(self):
        return self.data, self.line, self.width

    def visible(self, east, north):
        # A quarter tap can cross a portal or a narrow deck. Keep the cell
        # centre on the exposed side too, while retaining antialiased banks.
        return sh.intersects_xy(self.window, east, north)

    def receivers(self, projected, cover):
        """Keep fractional coverage off the adjoining span and road edges."""
        x, y, count = cells(projected)
        if cover is not None and len(x):
            # scene.screen and Cover.protected still reject entire receivers
            # at their centres. Here reduce only contributing quarter taps.
            u = (x[:, None] + [-0.25, -0.25, 0.25, 0.25]).ravel()
            v = (y[:, None] + [-0.25, 0.25, -0.25, 0.25]).ravel()
            blocked = cover.protected(self.shape, *utm(u, v), True)
            blocked &= sh.contains_xy(projected, u, v)
            count -= blocked.reshape(-1, 4).sum(axis=1, dtype=count.dtype)
        return x, y, np.where(self.visible(*utm(x, y)), count, 0)

    def profile(self, taps):
        along = sh.line_locate_point(self.axis, taps)
        radius = self.width / 2
        if self.data["OBJECTID"] == 4710:
            # The inventory gives 47 ft mean. The description specifies
            # 40 to 54 ft along this straight, vertical-sided transition.
            radius = (20 + 7 * along / self.axis.length) * network.FT
        return along, sh.distance(taps, self.axis), radius


def _face(point, direction, radius=64):
    """Right and left ends of a cut normal to an eastbound direction."""
    dx, dy = direction
    normal = np.array([-dy, dx]) * (radius / np.hypot(dx, dy))
    return point - normal, point + normal


def _span(entry, outlet):
    return sh.Polygon([*entry, *reversed(outlet)])


def _strip(d, line, axis, window):
    radius = d["W_FT"] * network.FT / 2
    # Extend only to the independent cross cuts, without round cap bites
    # from adjoining conduits. All ordinary road/roof exclusions still apply.
    shape = axis.buffer(radius, cap_style="square").intersection(window)
    return Bed(d, line, axis, shape, window)


def _layout(rows):
    beds = {}

    # No exposure under the garage or the E822–839 span. Never convert a
    # historical garage outflow into a permanent bed on the E810–820 paving.
    d, _ = rows[1357]
    inlet = sh.LineString(_ORIGIN + [(840, 640), (853.5, 627)])
    lip = sh.Polygon(
        _ORIGIN + [(840, 644), (845, 646), (859, 632), (848, 622), (839, 631)]
    )
    d = dict(d, W_FT=14.4 / network.FT, portal=True)
    beds[1357] = Bed(d, inlet, inlet, lip, lip)

    # The return from under Koval and the narrower channel share one cut.
    # Laser returns disappear well before the 1219/1311 graph junction.
    d, line = rows[1365]
    a, b = np.asarray(line.coords)
    joint = _face(b, b - a)
    entry = _face(_ORIGIN + (1246, 520), (1, 0))
    beds[1365] = _strip(d, line, line, _span(entry, joint))
    d, line = rows[1383]
    end = _ORIGIN + (1601, 440.5)
    axis = sh.LineString([*line.coords[:-2], end])
    # Measured edge from (1602,436) to (1600,445).
    beds[1383] = _strip(d, line, axis, _span(joint, _face(end, (9, 2))))

    # Palos Verdes to University Center. Retain only the inner half of the
    # narrower 12 m portal along the observed natural trough. Stop at both
    # existing box faces even where they disagree with the older returns.
    lows = [
        (2452, 392.5),
        (2500, 411),
        (2580, 427),
        (2650, 436),
        (2700, 446),
        (2760, 454),
        (2817, 466),
    ]
    axis = sh.LineString(_ORIGIN + lows)
    west = rows[4700][1].coords[-1]
    east = rows[1321][1].coords[0]
    window = _span(_face(west, (1, 0)), _face(east, (1, 0)))
    d = {
        "OBJECTID": PALOS,
        "FACNAME": "FLAMINGO WASH",
        "FACTYPE": 1,
        "FAC_DESC": "",
        "W_FT": 6 / network.FT,
    }
    beds[PALOS] = _strip(d, axis, axis, window)

    # Cambridge to Maryland. Use only the completed open concrete work,
    # never the upstream 4711 boxes or downstream 4709/1335 crossing.
    d, line = rows[1364]
    a, b = np.asarray(line.coords[:2])
    transition, widening = rows[4710]
    c, e = np.asarray(widening.coords)
    direction = e - c
    window = _span(_face(a, b - a), _face(c, direction))
    # The two exposed axes run east from the Cambridge portal to the
    # Maryland box. This sets the visible direction only, without adding
    # a through connection or assuming that adjacent works are open.
    if not (a[0] < c[0] < e[0]) or sh.Point(line.coords[-1]).distance(sh.Point(c)) > 2:
        raise ValueError("review Cambridge orientation")
    beds[1364] = _strip(dict(d, cambridge=True), line, line, window)
    flare = _span(
        _face(c, direction, 20 * network.FT), _face(e, direction, 27 * network.FT)
    )
    # Render the concrete transition as lined, without changing type 41 in
    # the county record. Its 0:1 sides and mean width remain in the metadata.
    beds[4710] = Bed(
        dict(transition, FACTYPE=3, cambridge=True),
        widening,
        widening,
        flare,
        _span(_face(c, direction), _face(e, direction)),
    )

    # Maryland east lip and the approximately three-metre Algonquin span.
    # 1363 continues underneath the pedestrian deck without restarting.
    d, line = rows[1363]
    start = _ORIGIN + (3622, 599)
    axis = sh.LineString([start, *line.coords[1:]])
    a, b = np.asarray(axis.coords[-2:])
    window = _span(_face(start, (1, 0)), _face(b, b - a))
    cross = _face(_ORIGIN + (4015, 696), b - a)
    deck = sh.LineString(cross).buffer(1.5, cap_style="flat")
    # Preserve scene.py's minimum three-metre clearance at the separate
    # Algonquin pipe mouth beyond the pedestrian deck (1113 has W_FT=0).
    window = window.difference(deck).difference(rows[1113][1].buffer(3))
    beds[1363] = _strip(d, line, axis, window)
    return beds


def surfaces(folder, accepted):
    """Register only this surveyed edition against the selected network."""
    if network.PINS["Channels"][2] != _CHANNELS:
        raise ValueError("review Flamingo Wash county edition")
    network.validate(folder, "Channels")
    expected = {oid: "open" for oid in _OPEN}
    expected.update(dict.fromkeys(_COVERED, "underground"))
    expected.update(dict.fromkeys(_PLANNED | _CONSTRUCTION))
    if PALOS in accepted or any(accepted.get(k) != v for k, v in expected.items()):
        raise ValueError("review Flamingo Wash network visibility")
    rows = {}
    for d, geometry in network.records(folder, "Channels"):
        oid = d["OBJECTID"]
        if oid not in expected:
            continue
        status = ("TN1", "P") if oid in _PLANNED else ("COM", "E")
        if oid in _CONSTRUCTION:
            status = ("CON", "E")
        if (d["STATUS"], d["STATUS_MPU"]) != status or len(geometry["paths"]) != 1:
            raise ValueError(f"review Flamingo Wash facility {oid}")
        rows[oid] = d, sh.LineString(geometry["paths"][0])
    if rows.keys() != expected.keys():
        raise ValueError("incomplete Flamingo Wash registration")
    return _layout(rows)


def register(folder, accepted, items):
    """Preserve the position and paint priority of each existing channel."""
    beds = surfaces(folder, accepted)
    pending = dict(beds)
    result = []
    for item in items:
        oid = item[0]["OBJECTID"]
        if oid in pending:
            result.append(pending.pop(oid).item())
        elif oid not in beds:
            result.append(item)
    # The old inlet retains its slot after the generic reaches.
    result.extend(bed.item() for bed in pending.values())
    return result, beds
