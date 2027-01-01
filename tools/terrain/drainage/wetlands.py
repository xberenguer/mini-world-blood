"""Add only reviewed open-water cells of the Wetlands Wash and lower Duck Creek.

The private EPSG:32611 polygons follow selected, visible NAIP patches. Neither
the guide lines, the county bank works nor the stream gauges define an extent.
Run after ordinary WDR1 surfaces. No network or new hydraulic model is needed.
"""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh

from ..premises.layers import NC, cells, project, tile
from ..south_district.grid import utm
from .conveyance import DATA

# Digest of the decompressed, reviewed May 16/19 2024 vector. Changing even
# one polygon, island or downstream guide requires another registration check.
EDITION = "4babcb9acf4f02525072e60c286fe771f1989243195aeeef3cd3654c2c21a18b"
# Private section IDs, not county OBJECTIDs. 0 = Wash, 1 = Duck Creek.
FIRST = 0x57000000
# Index 2 onward. Pins are rounded catalogue locations, often on banks.
# Local association only. The existing 3936 and 4041 links stay upstream.
# 09419756 measures lake overflow, never the normal bypass discharge.
PINS = (
    ("09419698", 680053, 3995952),
    ("09419700", 681343, 3995529),
    ("09419747", 682563, 3995811),
    ("09419749", 684087, 3996333),
    ("09419753", 685141, 3997040),
)
BRIDGES = (271339756, 1416012959, 670670291)
# The longest centre-to-corner distance here is 2.27 m. Keep even the
# outer corner of a native receiver off the protected road or deck.
CORNER = 2.5
# Registration limits only. Nothing fills a box or a search radius.
LIMITS = {
    "wash": (678000, 3995500, 685936, 3997719),
    "duck": (678040, 3995901, 678848, 3995962),
}


def read(path):
    """Return reviewed UTM guides and polygons, retaining holes and splits."""
    with gzip.open(Path(path), "rb") as f:
        raw = f.read(512 * 1024)
    if hashlib.sha256(raw).hexdigest() != EDITION:
        raise ValueError("review the Wetlands vector edition")
    src = json.loads(raw)
    if src["epsg"] != 32611:
        raise ValueError("Wetlands registration")
    result = {}
    for name, bounds in LIMITS.items():
        guide = sh.LineString(src["guides"][name])
        patches = sh.from_geojson([json.dumps(g) for g in src["patches"][name]])
        if not (
            len(patches)
            and np.all(sh.is_valid(patches))
            and np.all(sh.covered_by(patches, sh.box(*bounds)))
            and 0 < guide.length < 16384
        ):
            raise ValueError(f"recheck {name} patches and direction")
        result[name] = guide, patches
    return result


def _section(e, n, name):
    """Choose the local archive, never a nearest station along the whole Wash."""
    if name == "duck":
        return np.ones(e.shape, dtype=np.uint8)
    section = np.zeros(e.shape, dtype=np.uint8)
    for i, (_, x, y) in enumerate(PINS, 2):
        # 100 m is a display selection limit, not measured hydraulic influence.
        local = (e - x) ** 2 + (n - y) ** 2 <= 100**2
        if i == 2:
            local &= e >= 680000  # omit the upstream confluence arms
        section[local] = i
    return section


def _record(rivers, index):
    """Keep Discharge's exact accepted L/s samples, clock and gaps."""
    if index < 2:
        return 0, 0, []
    short, e, n = PINS[index - 2]
    key = "USGS-" + short
    point = rivers.stations.get(key)
    if point is None or not rivers.rows.get(key) or key not in rivers.periods:
        return 0, 0, []
    if point.distance(sh.Point(e, n)) > 2 or rivers.periods[key] not in (300, 900):
        raise ValueError(f"recheck Wetlands gauge {key}")
    return int(short), rivers.periods[key], rivers.rows[key]


def _unclaimed(keys, previous):
    """Block all earlier WDR1 work, including channels and the lake, by tap."""
    touched = np.zeros(NC, dtype=bool)
    touched[keys >> 16] = True
    nearby = []
    for block in previous:
        other = block["key"]
        match = other[touched[other >> 16]]
        if len(match):
            nearby.append(match)
    if not nearby:
        return np.ones(len(keys), dtype=bool)
    return ~np.isin(keys, np.concatenate(nearby), kind="sort")


def _candidate(scene, screen, name, guide, patch):
    x, y, a = cells(project(patch))
    e, n = utm(x, y)
    # A quarter-tap grazing an island or the far bank is insufficient.
    good = sh.contains_xy(patch, e, n) & screen(scene.survey, x, y)
    good &= ~scene.cover.protected(patch, e, n)
    # Cover.protected checks centres. Tighten only around nearby transport
    # lines. The pinned cover's largest road radius is below 20 m.
    cover = scene.cover
    nearby = cover.idx.query(patch, predicate="dwithin", distance=24)
    roads = nearby[cover.kind[nearby] == 3]
    if roads.size:
        points = sh.points(e, n)
        for i in roads:
            good &= ~sh.dwithin(points, cover.shape[i], cover.width[i] + CORNER)
    if name == "wash":
        # Terminate on the upstream side of the inlet. No lake/overflow paint.
        good &= (e < 685936) & ((e < 685800) | (n <= 3997290))
    else:
        # Broadbent box 4040 and an untraced reed bed bracket open 1629.
        good &= (e > 678040) & (e < 678848)
    if not good.any():
        return None
    e, n = e[good], n[good]
    # The guide is used for longitudinal phase only, never as a buffer.
    along = sh.line_locate_point(guide, sh.points(e, n))
    return x[good], y[good], a[good], along, _section(e, n, name)


def add(scene, path, screen):
    """Append reviewed cells once, last before Map.write. Return added tap count.

    Pass scene.screen from the builder. Coverage protection is mandatory,
    including permanent water. An absent section record means unknown Q.
    """
    if scene.cover is None:
        raise ValueError("Wetlands requires the registered bridge and cover layer")
    for bridge in BRIDGES:
        match = np.flatnonzero(scene.cover.ids == bridge)
        if len(match) != 1 or scene.cover.kind[match[0]] != 3:
            raise ValueError(f"missing Wetlands bridge {bridge}")
    parts = []
    for name, (guide, patches) in read(path).items():
        for patch in patches:
            batch = _candidate(scene, screen, name, guide, patch)
            if batch is not None:
                parts.append(batch)
    if not parts:
        return 0
    x, y, a, along, section = (np.concatenate(v) for v in zip(*parts))
    keys = (tile(x, y) * 65536 + (y % 256) * 256 + x % 256).astype("<u4")
    if np.unique(keys).size != len(keys):
        raise ValueError("overlapping Wetlands patches")
    keep = _unclaimed(keys, scene.cells)
    groups = np.unique(section[keep]).tolist()
    # Check the complete set before adding any zones or records.
    observations = {j: _record(scene.rivers, j) for j in groups}
    count = 0
    for j in groups:
        take = keep & (section == j)
        site, period, rows = observations[j]
        if j < 2:
            e, n = utm(x[take], y[take])
            k = len(e) // 2
            east, north = round(e[k]), round(n[k])
        else:
            _, east, north = PINS[j - 2]
        # WDR1 kind 0 holds discharge, not stage. Set no Manning, catchment
        # or sensor flags. A zero cap prevents guessed rainfall expansion.
        zone = len(scene.zones)
        scene.zones.append(
            (east, north, len(scene.records), len(rows), site, period, 0, 0, FIRST + j)
        )
        scene.records.extend(rows)
        scene.meta.append(bytes(DATA.size))
        # Material 8 distinguishes perennial Wash water from lake reflections. Threshold 10
        # is the protocol minimum, not a measured depth or elevation.
        count += scene.add(x[take], y[take], zone, 10, 8, a[take] * 58, along[take])
    return count
