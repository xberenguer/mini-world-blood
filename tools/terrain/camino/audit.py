"""Checks on the complete native-cell retouch, including projected conflicts."""

import hashlib

from .masks import mask, roads
from .plate import CATEGORY, TYPES
from .sources import HEIGHT, LEFT, SHAPE, TOP, WIDTH, X, Y, np, project, world

# Controls in the delivered coordinates. These hit physically different
# wings, both infields, the centre and perimeter of the track and yards.
CONTROLS = (
    ("heliport cross", -141, 2133, "heliport", 0),
    ("hospital west", -154, 2177, "medical_roof", 6),
    ("hospital east", -130, 2175, "medical_roof", 4),
    ("hospital SW", -155, 2195, "medical_roof", 7),
    ("Durango main", -281, 2317, "school_roof", 6),
    ("Durango north", -260, 2300, "school_roof", 3),
    ("Durango west infield", -294, 2283, "playing_surface", 0),
    ("Durango east infield", -239, 2250, "playing_surface", 0),
    ("Durango inner grass", -246, 2254, "playing_surface", 0),
    ("Durango track", -200, 2292, "playing_surface", 0),
    ("Durango midfield", -184, 2287, "playing_surface", 0),
    ("Sawyer hardstand", -4, 2154, "campus", 0),
    ("Sawyer courts", -30, 2175, "playing_surface", 0),
    ("Sawyer dirt west", 5, 2191, "playing_surface", 0),
    ("Sawyer dirt east", 38, 2168, "playing_surface", 0),
    ("Earl playground", -298, 1972, "campus", 0),
    ("parish", 103, 1934, "untouched", 0),
    ("Durango existing east", -240, 2295, "untouched", 0),
)


def verify_geometry(rows, guard):
    assert rows.ndim == 2 and rows.shape[1] == 5 and len(rows) > 0
    x, y, day, night, z = rows.T
    assert (
        x.min() >= LEFT
        and y.min() >= TOP
        and x.max() < LEFT + WIDTH
        and y.max() < TOP + HEIGHT
    )
    assert np.all(np.diff(y * WIDTH + x) > 0), "Rows not strictly ordered and unique"
    assert (
        day.min() > 0
        and day.max() < 1 << 24
        and night.min() > 0
        and night.max() < 1 << 24
    )
    for shift in (0, 8, 16):
        assert ((night >> shift) & 255).max() <= 85, "Unexpected emitter"
    assert z.min() == 0 and z.max() == 7
    j, i = y - TOP, x - LEFT
    at = np.zeros(SHAPE, bool)
    at[j, i] = True
    receiver = at.copy()
    for offset in range(1, 1 + (int(z.max()) + 1) // 2):
        take = z > 2 * (offset - 1)
        assert np.all(j[take] >= offset)
        receiver[j[take] - offset, i[take]] = True
    for key, m in vars(guard).items():
        if key != "tone" and np.any(receiver & (m != 0)):
            raise ValueError(f"Old {key} hit by a source or projected pixel")
    return at, receiver


def validate(rows, plan, ways, ph, pts):
    at, receiver = verify_geometry(rows, plan.guard)
    assert np.array_equal(at, plan.role != 0)
    assert np.array_equal(plan.rise > 0, plan.role >= CATEGORY["medical_roof"])
    assert sum(item["written"] for item in plan.audit) == np.count_nonzero(plan.rise)
    assert np.all(rows[:, 4] == plan.rise[at])
    for item in plan.audit:
        assert item["hits"] >= 2 and item["written"] > 0
        assert abs(0.55 * item["height_m"] - item["code"]) < 0.505
    for label, x, y, kind, code in CONTROLS:
        j, i = y - TOP, x - LEFT
        assert plan.role[j, i] == CATEGORY[kind] and plan.rise[j, i] == code, label
    # Independently check four nominal, unbuffered protected areas.
    assert not receiver[1888 - TOP : 1976 - TOP, 58 - LEFT : 171 - LEFT].any()
    assert not np.any(receiver & mask([project(ways[27525093][1])], touch=True))
    a, b = X + 823.9107853112, Y - 2415.6879021932
    e, n = 1.87768864 * a - 2.57400046 * b, -1.79164220 * a - 2.66357488 * b
    course = (e >= -1475) & (e <= 1585) & (n >= -258) & (n <= 459)
    assert not np.any(receiver & course)
    streets = roads(ways)
    assert not np.any(receiver & streets)
    # The transform must agree over the whole plate, including all joins.
    dx, dy = world(ph.e[::10, ::10], ph.n[::10, ::10])
    error = float(np.hypot(dx - X[:, ::10], dy - Y[::10, :]).max())
    assert error < 0.00001
    stats = {}
    for k in (
        27525093,
        144461369,
        484062637,
        1008744069,
        217507231,
        217507234,
        1560300205,
        144461359,
        263420886,
    ):
        t, g = ways[k]
        m = mask([project(g)])
        stats[str(k)] = {
            "label": t.get("name") or t.get("sport"),
            "cells": int(m.sum()),
            "free": int((m & ~plan.blocked).sum()),
            "written": int(at[m].sum()),
            "raised": int((plan.rise[m] > 0).sum()),
        }
    assert stats["27525093"]["written"] == 0
    assert stats["484062637"]["written"] == 36
    assert stats["1560300205"]["written"] == stats["1560300205"]["free"]
    assert all(
        stats[str(k)]["raised"] == 0
        for k in (484062637, 217507231, 217507234, 1560300205)
    )
    counts = np.bincount(plan.role.ravel(), minlength=len(TYPES))
    return {
        "rows": len(rows),
        "bounds": [LEFT, TOP, LEFT + WIDTH - 1, TOP + HEIGHT - 1],
        "controls": len(CONTROLS),
        "utm_round_trip_world_error": round(error, 8),
        "lidar_height_candidates": len(pts),
        "site_counts": stats,
        "roles": {name: int(v) for name, v in zip(TYPES, counts)},
        "rise_histogram": np.bincount(rows[:, 4]).tolist(),
        "excluded": {
            key: int(np.count_nonzero(m))
            for key, m in vars(plan.guard).items()
            if key != "tone"
        },
        "protected_union": int(plan.blocked.sum()),
        "osm_street_mask": int(streets.sum()),
        "protected_conflicts": int((receiver & plan.blocked).sum()),
        "prior_ground_tone": int((at & plan.guard.tone).sum()),
        "roofs": plan.audit,
    }


def read_back(path, rows):
    """Check raw rows, delimiters and final newline without a second table."""
    digest = hashlib.sha256()
    total = 0
    with path.open("rb") as stream:
        for line in stream:
            if total >= len(rows) or line != b"%d\t%d\t%d\t%d\t%d\n" % tuple(
                rows[total]
            ):
                raise ValueError(f"Unexpected TSV record {total + 1}")
            digest.update(line)
            total += 1
    if total != len(rows):
        raise ValueError(f"Truncated TSV at {total} rows")
    return digest.hexdigest()
