"""Audit the dated I15N survey, turns and optional directional state controls."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
from shapely import STRtree, linestrings, points

if __package__:
    from . import i15_return as route
    from . import i15_return_profile as profile
else:
    import i15_return as route
    import i15_return_profile as profile


def reject(what, fn, *args):
    try:
        fn(*args)
    except ValueError as exc:
        if what in str(exc):
            return
        raise
    raise ValueError(f"expected rejection: {what}")


def controls(ways, nodes, rules):
    by_id = {w["id"]: w for w in ways}
    if len(by_id) != 644 or len(rules) != 8:
        raise ValueError("review way and restriction counts")
    # Reject a reversed connector, truck-only route and toll variant.
    for k, stage, tag, text in [
        (186076371, 0, {"turn:lanes:forward": "||through"}, "turn"),
        (156927268, 4, {"oneway": "-1"}, "travel direction"),
        (437693825, 5, {"ref": "I 15 Truck"}, "carriageway"),
        (35737764, 3, {"toll": "yes"}, "passenger access"),
        (14282644, 6, {"junction:ref": "38B"}, "destination"),
    ]:
        reject(text, route.direction, k, by_id[k]["tags"] | tag, stage)
    # Matching coordinates alone must not join unrelated roads.
    broken = copy.deepcopy(ways)
    broken[12]["nodes"][0] += 1
    reject("disconnected", route.path, broken, nodes, rules)
    # Deliberately apply a restriction to our actual Broadway right turn
    # and a second one spanning the three Ontario connector ways.
    for i, j in [(4, 5), (287, 291)]:
        rule = {"id": 0, "tags": {"restriction": "no_right_turn"}}
        via = [{"type": "way", "role": "via", "ref": w["id"]} for w in ways[i+1:j]]
        if not via:
            via = [{"type": "node", "role": "via", "ref": ways[i]["nodes"][-1]}]
        rule["members"] = [{"type": "way", "role": "from", "ref": ways[i]["id"]},
                           *via, {"type": "way", "role": "to", "ref": ways[j]["id"]}]
        reject("prohibited turn", route.restrictions, ways, [rule])


def state_lines(path):
    obj = json.loads(path.read_bytes())
    if obj["spatialReference"]["wkid"] != 32611 or obj.get("exceededTransferLimit"):
        raise ValueError(f"check EPSG and feature count of {path}")
    return obj["features"]


def compare(rows, states):
    ca, nv = map(state_lines, states)
    # Equal-distance split between the two independent surveys at Primm.
    groups = [
        ("US 101 south", ca, 1000.06, 2022.16, "LA.101", "SB"),
        ("I-10 east", ca, 2431.45, 66447.67, ("LA.010", "SBD010"), "EB"),
        ("I-15 north CA", ca, 67945.96, 363891.80, "SBD015", "NB"),
        ("I-15 north NV", nv, 363891.80, 425119.63, "1CL", "NB"),
    ]
    xyz = np.asarray(rows, dtype=float)[:, :3]/100
    for name, source, start, stop, prefix, direction in groups:
        segments = []
        for row in source:
            t = row["attributes"]
            if source is nv:
                if t["RouteID"] != prefix:
                    continue
            elif (not t["PMRouteID"].startswith(prefix) or t["Direction"] != direction or
                  t["PMRouteID"] == "LA.010S..R"):
                continue
            for line in row["geometry"]["paths"]:
                segments.extend((a[:2], b[:2]) for a, b in zip(line, line[1:]))
        survey = STRtree(linestrings(segments))
        d = np.arange(start, stop, 5.0)
        p = points(np.interp(d, xyz[:, 0], xyz[:, 1]), np.interp(d, xyz[:, 0], xyz[:, 2]))
        _, error = survey.query_nearest(p, return_distance=True, all_matches=False)
        print(name, len(error), "samples, median/p95/max (m)", np.quantile(error, [.5, .95, 1]).round(2))
        if len(error) != len(d) or np.max(error) > 16:
            raise ValueError(f"review registration of {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("osm", type=Path)
    parser.add_argument("nbi", type=Path)
    parser.add_argument("--states", nargs=2, type=Path, metavar=("CALTRANS", "NDOT"))
    args = parser.parse_args()
    survey = route.survey(args.osm)
    rows = route.vertices(route.path(*survey))
    if hashlib.sha256(route.pack(rows)).hexdigest() != route.SHA256:
        raise ValueError("changed route")
    controls(*survey)
    source = Path(__file__).resolve().parents[2] / "src/returnaxes.blood"
    if source.read_text() != "\n".join(profile.generate(args.osm, args.nbi)) + "\n":
        raise ValueError("lane or bridge mismatch")
    print("644 connected ways, 8 restrictions, 8 negative controls, 46 lane runs, 86 overheads")
    if args.states:
        compare(rows, args.states)


if __name__ == "__main__":
    main()
