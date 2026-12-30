"""Static OSM way evidence for passenger cars. No individual access grants."""
from ..valley_roads import HIGHWAYS
from ..valley_streets import TYPES

LOCAL = frozenset(TYPES)
MOTOR = set(HIGHWAYS) | LOCAL
MODES = ("motorcar", "motor_vehicle", "vehicle", "access")
NO = {"no", "0", "false"}
YES = {"yes", "1", "true"}
CLOSED = {"construction", "proposed", "abandoned", "disused", "demolished",
          "destroyed", "razed", "removed", "planned", "no", "closed"}
LIFECYCLE = sorted(k + ":highway" for k in CLOSED)
PATHS = {"footway", "cycleway", "path", "bridleway", "steps", "pedestrian", "corridor",
         "platform", "elevator"}
ACCESS = {"no": "blocked", "emergency": "blocked", "military": "blocked",
          "private": "private", "residents": "residents", "resident": "residents",
          "destination": "destination", "customers": "limited", "delivery": "limited",
          "agricultural": "limited", "forestry": "limited", "permit": "limited",
          "permissive": "permissive", "yes": "open", "designated": "open",
          "official": "open", "public": "open"}


def road_class(tags):
    return tags.get("highway") or next((k for k in LIFECYCLE if k in tags), "")


def resident_evidence(tags):
    """Explicit resident scope only. Never overrides a ban, gate or lock."""
    return (tags.get("private") == "residents" or
            any(tags.get(k) in ("resident", "residents") for k in MODES))


def access(t, side=""):
    # Mode-specific exceptions can refine a broad ban. An explicit conflict
    # never silently promotes a private/closed street to an ordinary one.
    found = []
    for mode in MODES:
        key = mode + ":" + side if side and mode + ":" + side in t else mode
        if key in t:
            v = t[key]
            found.append((ACCESS.get(v, "review"), key + "=" + v))
    if not found:
        return "open", "class default"
    result, code = found[0]
    if result in ("open", "permissive") and any(k not in ("open", "permissive") for k, _ in found):
        return "review", "conflicting access"
    return result, code


def classify(t):
    h = road_class(t)
    if h in CLOSED or h in LIFECYCLE:
        return "closed", 0, h
    if h == "track":
        return "track", 0, "separate track review"
    if h in PATHS:
        return "path", 0, h
    if h not in MOTOR:
        return ("review" if h == "road" else "other"), 0, h
    if t.get("area", "no") not in NO:
        return "area", 0, "area"
    if any(t.get(k, "no") not in NO for k in ("closed", "disused", "abandoned", "demolished")):
        return "closed", 0, "closed or disused"
    if t.get("smoothness") == "impassable" or t.get("impassable") in YES:
        return "closed", 0, "impassable"
    for k in t:
        root = k.split(":")[0]
        if root in (*MODES, "oneway") and ("conditional" in k or "lanes" in k):
            return "review", 0, k
    for k in ("construction", "proposed", "temporary", "military", "barrier", "ford", "seasonal", "winter_road"):
        if t.get(k, "no") not in NO:
            return "review", 0, k
    if t.get("opening_hours") not in (None, "24/7"):
        return "review", 0, "opening_hours"
    if t.get("service") == "emergency_access":
        return "blocked", 0, "emergency_access"
    default = "yes" if h == "motorway" or t.get("junction") == "roundabout" else "no"
    one = next((t["oneway:"+k] for k in MODES[:3] if "oneway:"+k in t), t.get("oneway", default))
    dirs = 1 if one in YES else 2 if one in ("-1", "reverse") else 3 if one in NO else 0
    if not dirs:
        return "review", 0, "oneway=" + one
    sides = [(bit, *access(t, side)) for bit, side in ((1, "forward"), (2, "backward")) if dirs & bit]
    if all(kind == "blocked" for _, kind, _ in sides):
        return "blocked", 0, sides[0][2]
    available = [(bit, kind, code) for bit, kind, code in sides if kind != "blocked"]
    if len({kind for _, kind, _ in available}) > 1 or available[0][1] == "review":
        return "review", 0, "mixed or unknown access"
    return available[0][1], sum(bit for bit, _, _ in available), available[0][2]


def node_passage(t):
    if (t.get("highway") in CLOSED or t.get("impassable") in YES or
            t.get("smoothness") == "impassable"):
        return "blocked"
    kind, _ = access(t)
    if kind == "blocked":
        return "blocked"
    barrier = t.get("barrier", "no")
    if barrier in ("gate", "lift_gate", "swing_gate", "sliding_gate", "chain", "cattle_gate"):
        return "gate"
    if barrier not in NO | {"entrance", "cattle_grid"}:
        return "barrier"
    if (kind not in ("open", "permissive") or t.get("opening_hours") not in (None, "24/7")
            or t.get("ford", "no") not in NO
            or any(k.startswith(MODES) and ":" in k for k in t)):
        return "restricted"
    return ""
