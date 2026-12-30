"""Two reviewed resident-only interiors in the pinned survey, never public ports.

The evidence lists original entrance and exit gates, then the two surveyed
residential arms just outside them. Those arms are only for verifying which
side is inside. Never generate points on the exterior or its service roads.
"""
import json

from .home_estates import Mouth, checkpoint
from .home_paths import signal_control

# © OpenStreetMap contributors, ODbL 1.0. Recheck on a different census.
REVIEWED = (
    (9681955932, 9681955933, 1211598777, 1211598776),  # East Craig access
    (9694632544, 9694632545, 1055024817, 1467180539),  # West Oquendo access
)


def resident_ways(db):
    result = set()
    for w, raw in db.execute(
        "SELECT id,tags FROM ways WHERE highway='residential' AND access='private'"
    ):
        t = json.loads(raw)
        if (t.get("private") == "residents" and t.get("access") == "private"
                and t.get("surface") == "asphalt" and not any(
                    k.startswith(("motorcar", "motor_vehicle", "vehicle", "access:",
                                  "opening_hours", "locked", "service", "junction"))
                    for k in t)):
            result.add(w)
    return result


def trace(net, resident, entry, exit_gate, before, after):
    """Require one closed resident-only component between two known cut nodes."""
    if entry == exit_gate or not net.access_checked or not all(checkpoint(net, g) for g in (entry, exit_gate)):
        return
    arms = []
    for g, w, inside, outside in (
        (entry, before, net.outgoing, net.incoming),
        (exit_gate, after, net.incoming, net.outgoing),
    ):
        edges = [k for k in outside.get(g, ()) if net.blocks[abs(k)].way == w]
        if len(edges) != 1 or w not in resident:
            return
        k = edges[0]
        h = net.blocks[abs(k)]
        if (h.dirs == 3 or not h.gate or h.way not in net.restricted or h.way in net.controls[2]
                or any(x in net.barrier for x in h.nodes if x != g)):
            return
        others = {abs(j) for j in (*inside.get(g, ()), *outside.get(g, ()))} - {abs(k)}
        if len(others) != 1:
            return
        signed = [j for j in inside.get(g, ()) if abs(j) in others]
        if len(signed) != 1:
            return
        arms.append(signed[0])

    back, out = arms
    queue = [abs(back)]
    members = set(queue)
    gates = {entry, exit_gate}
    for i in queue:
        h = net.blocks[i]
        if (h.way not in resident or h.way not in net.restricted or not h.gated
                or h.way in net.controls[2] or not h.local):
            return
        for v in h.nodes:
            if v in gates:
                if (v, i) not in ((entry, abs(back)), (exit_gate, abs(out))):
                    return
                continue
            t = net.tags.get(v, {})
            if v in net.port or v in net.barrier or "barrier" in t or signal_control(t) or t.get("highway") == "mini_roundabout":
                return
            for j in (*net.incoming.get(v, ()), *net.outgoing.get(v, ())):
                if abs(j) not in members:
                    members.add(abs(j))
                    queue.append(abs(j))
    if abs(out) not in members or len(members) < 3:
        return
    scope = frozenset(members)
    if all(net.blocks[i].dirs == 3 for i in members):
        if net.end(back) == net.start(out):
            return Mouth(out, back, (), scope)
        return
    if any(net.blocks[i].dirs == 3 for i in members):
        return
    # A simple one-way chain has just one choice on every step. It is
    # split at the same midpoint in both legs without reversing a lane.
    flow = [back]
    while flow[-1] != out:
        k = flow[-1]
        onward = net.outgoing.get(net.end(k), ())
        if len(onward) != 1 or len(flow) >= len(members) or not net.permit(k, onward[0]):
            return
        flow.append(onward[0])
    if set(map(abs, flow)) == members:
        return Mouth(out, back, (), scope, tuple(flow))


def survey(net, db):
    resident = resident_ways(db)
    return tuple(m for row in REVIEWED if (m := trace(net, resident, *row)))
