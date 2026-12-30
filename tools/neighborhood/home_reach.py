"""Identify the exact middle chord of an unambiguous divided-road no-U-turn."""

import json
from collections import Counter, defaultdict
from copy import copy

from .home_paths import signal_control


# Call with the complete, hash-checked ownership ledger.
def windows(db, owners):
    """Keep the whole-way hold unless the relation has one unique simple span."""
    via = {}
    count = Counter()
    for raw, members in db.execute("SELECT tags,members FROM turns"):
        parts = json.loads(members)
        count.update(w for role, k, w in parts if k == "w")
        if (
            json.loads(raw) != {"type": "restriction", "restriction": "no_u_turn"}
            or len(parts) != 3
            or sorted((r, k) for r, k, w in parts) != [("from", "w"), ("to", "w"), ("via", "w")]
        ):
            continue
        ways = {r: w for r, k, w in parts}
        if len(set(ways.values())) == 3:
            via[ways["via"]] = (ways["from"], ways["to"])
    result = {}
    for w, (f, t) in via.items():
        if count[w] != 1:
            continue
        roads = {
            a: (h, dirs, ac, size, json.loads(tag))
            for a, h, dirs, ac, size, tag in db.execute(
                "SELECT id,highway,dirs,access,node_count,tags FROM ways WHERE id IN (?,?,?)",
                (f, w, t),
            )
        }
        if len(roads) != 3:
            continue
        kind, dirs, _, size, tags = roads[w]
        if (
            kind not in ("residential", "tertiary")
            or dirs != 3
            or size < 3
            or not tags.get("name")
            or any((w, i) in owners for i in range(size - 1))
        ):
            continue
        if any(
            r[2] != "open"
            or any(
                k in r[4]
                for k in (
                    "private",
                    "junction",
                    "construction",
                    "covered",
                    "tunnel",
                    "bridge",
                    "layer",
                    "area",
                )
            )
            for r in roads.values()
        ):
            continue
        if roads[f][0] != roads[t][0] or roads[f][0] not in ("primary", "secondary"):
            continue
        # Both outside arms must arrive/depart at an actual one-way end.
        a, b = roads[f], roads[t]
        if a[1] not in (1, 2) or b[1] not in (1, 2):
            continue
        if not a[4].get("name") or a[4]["name"] != b[4].get("name"):
            continue
        rows = list(
            db.execute(
                """SELECT x.seq,x.node_id,y.way_id,y.seq FROM way_nodes x
            JOIN way_nodes y USING(node_id) WHERE x.way_id=? AND y.way_id IN (?,?)
            ORDER BY x.seq""",
                (w, f, t),
            )
        )
        if len(rows) != 2:
            continue
        (i, u, _, _), (j, v, _, _) = rows
        if j != i + 1 or u == v:
            continue
        if {r: s for _, _, r, s in rows} != {
            f: a[3] - 1 if a[1] == 1 else 0,
            t: 0 if b[1] == 1 else b[3] - 1,
        }:
            continue
        result[w] = (i, u, v, kind)
    return result


def supplemental(net, seen):
    """Separate search. The original network retains every complex hold."""
    extra = copy(net)
    extra.n = Counter()
    banned, only, held = net.controls
    extra.controls = banned, only, held.difference(net.windows)
    # No relay through a previously paired block or another local service.
    # Keep empty port keys so even an unavailable handoff blocks through use.
    extra.incoming = defaultdict(list)
    extra.outgoing = defaultdict(list)
    extra.port = {}
    for i, b in enumerate(net.blocks[1:], 1):
        if i in seen or b.gated or b.gate or b.way in net.restricted:
            continue
        if any(n in net.barrier or signal_control(net.tags.get(n, {})) for n in b.nodes):
            continue
        for k, mask in ((i, 1), (-i, 2)):
            if b.dirs & mask:
                extra.outgoing[net.start(k)].append(k)
                extra.incoming[net.end(k)].append(k)
        for n in (b.nodes[0], b.nodes[-1]):
            if n not in net.port or n in extra.port:
                continue
            extra.port[n] = [
                (w, m)
                for w, m in net.port[n]
                if w in net.arterials and (w not in net.windows or n not in net.windows[w][1:3])
            ]
    return extra


def releases(net):
    """Keep existing choices and record positions. Append open pairs only."""
    seen = set()
    for i, a, b in net.tours():
        seen.add(i)
        yield net, i, a, b
    if not net.windows:
        return
    extra = supplemental(net, seen)
    for i, a, b in extra.tours():
        if i in seen:
            raise ValueError("repeated home")
        net.n["no paired access"] -= 1
        yield extra, i, a, b
