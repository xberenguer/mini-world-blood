"""Directed passenger-car access from a real street back to a real street."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import heapq
import itertools
import math

from .routing_targets import network

NO = {"no", "false", "0"}
YES = {"yes", "true", "1"}
ALLOWED = {"yes", "permissive", "designated", "official", "public"}
DEST = {"destination", "customers"}
MODES = ("motorcar", "motor_vehicle", "vehicle", "access")
SERVICE = {"", "parking_aisle", "driveway", "alley", "drive-through", "drive_through", "fuel"}
CLOSED = ("construction", "proposed", "military", "seasonal", "winter_road", "disused",
          "abandoned", "removed", "demolished", "temporary", "impassable", "ford", "locked",
          "tunnel", "bridge", "indoor", "private", "area", "closed", "motorroad")
MAX_LEG = 500.
TILE = 250


def blocked(t):
    if any(t.get(k, "no") not in NO for k in CLOSED):
        return True
    if t.get("barrier", "no") not in NO | {"entrance", "cattle_grid"}:
        return True
    if t.get("location") in ("indoor", "underground", "underwater") or t.get("smoothness") == "impassable":
        return True
    if t.get("layer", "0") != "0" or t.get("level", "0") != "0":
        return True
    if t.get("opening_hours") not in (None, "24/7"):
        return True
    if t.get("membership", "no") not in NO or t.get("toll", "no") not in NO:
        return True
    for key in t:
        root = key.split(":")[0]
        if root in (*MODES, "oneway", "turn", "restriction") and ("conditional" in key or
                root in MODES and "lanes" in key):
            return True
        if root in ("maxheight", "maxwidth", "maxweight", "maxlength"):
            return True
    return False


def access(t, side, service):
    """Keep customer/destination constraints separate from class default."""
    for mode in MODES:
        if any(k in t and t[k] not in ALLOWED | (DEST if service else set())
               for k in (mode, mode+":"+side)):
            return ""
    values = [t[k] for mode in MODES for k in (mode, mode+":"+side) if k in t]
    if "customers" in values:
        return "customers"
    if "destination" in values:
        return "destination"
    return "tagged" if values else "class"


def directions(t, service):
    if blocked(t) or service and (t.get("highway") != "service" or t.get("service", "") not in SERVICE):
        return {}
    if not service and (t.get("highway", "").endswith("_link") or t.get("highway") == "trunk"
                        or t.get("junction") in ("roundabout", "circular")):
        return {}
    one = t.get("oneway", "yes" if t.get("junction") == "roundabout" else "no")
    for mode in MODES[:3]:
        if "oneway:"+mode in t and t["oneway:"+mode] != one:
            return {}
    sides = [1] if one in YES else [-1] if one in ("-1", "reverse") else [1, -1] if one in NO else []
    if "oneway" not in t and t.get("service") in ("drive-through", "drive_through"):
        # Do not manufacture a reverse trip down an unsigned drive-through.
        sides = [1]
    return {d: result for d in sides
            if (result := access(t, "forward" if d == 1 else "backward", service))}


@dataclass(slots=True, eq=False)
class Arc:
    way: int
    index: int
    d: int
    a: int
    b: int
    length: float
    service: bool
    access: str
    t: dict
    end: bool
    version: int

    def key(self):
        return self.way, self.index, self.d


def heading(a, b, c):
    """Signed change of bearing in metric space, positive for left."""
    x, y = b[0]-a[0], b[1]-a[1]
    u, v = c[0]-b[0], c[1]-b[1]
    return math.degrees(math.atan2(x*v-y*u, x*u+y*v))


def arrows(arc, angle):
    if not arc.end:
        return True
    side = "forward" if arc.d > 0 else "backward"
    for prefix in ("turn:lanes", "turn"):
        raw = arc.t.get(prefix+":"+side, arc.t.get(prefix))
        if not raw:
            continue
        terms = set(raw.replace(";", "|").split("|"))
        if terms & {"", "none"}:
            continue
        action = "through" if abs(angle) < 28 else "left" if angle > 0 else "right"
        if not any(k == action or k in ("slight_"+action, "sharp_"+action) for k in terms):
            return False
    return True


class Graph:
    def __init__(self):
        self.xy = {}
        self.controls = {}
        self.closed = set()
        self.before = defaultdict(list)
        self.after = defaultdict(list)
        self.mouths = set()
        self.rules = defaultdict(list)
        self.stops = {}
        self.audit = Counter()

    def restriction(self, rid, t, members):
        modes = set(t.get("except", "").replace(",", ";").split(";"))
        if modes.intersection(MODES[:3]):
            return
        keys = ["restriction:"+k for k in MODES[:3]]+["restriction"]
        conditional = any(key+":conditional" in t for key in keys)
        kind = next((t[k] for k in keys if k in t), "")
        if not kind and not conditional:
            return
        if conditional:
            kind = "review"
        origin = {i for entity, i, role in members if entity == "w" and role == "from"}
        via = {i for entity, i, role in members if entity == "n" and role == "via"}
        through = {i for entity, i, role in members if entity == "w" and role == "via"}
        dest = {i for entity, i, role in members if entity == "w" and role == "to"}
        for w in origin:
            self.rules[w].append((rid, kind, via, through, dest))
        # A local path cannot prove where the driver entered a via-way.
        # Never enter a linked restricted turn in the middle of its chain.
        for w in through:
            self.rules[w].append((rid, "via", set(), set(), dest))

    def move(self, a, b):
        if a.b != b.a or a.a == b.b:
            return False
        if a.service and b.service and a.b in self.mouths:
            return False
        for _, rule, via, through, dest in self.rules.get(a.way, ()):
            if through:
                if b.way in through or rule.startswith("only_") or rule == "review":
                    return False
                continue
            if via and a.b not in via:
                continue
            if rule == "review":
                return False
            if rule.startswith("only_"):
                if b.way not in dest:
                    return False
            elif b.way in dest or not dest:
                if rule != "no_u_turn" or a.way != b.way or a.d != b.d:
                    return False
        angle = heading(self.xy[a.a], self.xy[a.b], self.xy[b.b])
        if abs(angle) > 135 or not arrows(a, angle):
            return False
        # No unsigned left across a carriageway or median. A right or
        # continuing movement must still satisfy the restriction relations.
        return (a.service and b.service) or angle <= 27

    def edges(self, wid, version, t, segments, count, service):
        opts = directions(t, service)
        for i, a, b in segments:
            if a == b or a not in self.xy or b not in self.xy:
                continue
            if not service:
                self.mouths.update((a, b))
            length = math.dist(self.xy[a], self.xy[b])
            if length < .08:
                continue
            if not opts or a in self.closed or b in self.closed:
                self.audit["held_segments"] += 1
                continue
            for d, mode in opts.items():
                p, q = (a, b) if d == 1 else (b, a)
                endpoints = {access(self.controls[n], side, service)
                             for n in (p, q) if n in self.controls for side in ("forward", "backward")}
                if "" in endpoints:
                    continue
                if "customers" in endpoints:
                    mode = "customers"
                elif "destination" in endpoints and mode != "customers":
                    mode = "destination"
                arc = Arc(wid, i, d, p, q, length, service, mode, t,
                          i == (count-2 if d == 1 else 0), version)
                self.after[p].append(arc)
                self.before[q].append(arc)
                if service:
                    self.stops[arc.key()] = arc
                self.audit["service_arcs" if service else "road_arcs"] += 1

    def load(self, folder, city, candidates):
        from pyproj import Transformer
        xy = Transformer.from_crs(4326, 32611, always_xy=True).transform
        cells = set()
        for choices in candidates.values():
            for item in choices:
                x, y = item["stop"]
                for u in range(int((x-MAX_LEG)//TILE), int((x+MAX_LEG)//TILE)+1):
                    for v in range(int((y-MAX_LEG)//TILE), int((y+MAX_LEG)//TILE)+1):
                        cells.add((u, v))
        for _, uid, lon, lat, t in network(folder, city, b"n"):
            x, y = xy(lon/1.e7, lat/1.e7)
            if (int(x//TILE), int(y//TILE)) not in cells:
                continue
            self.xy[uid] = x, y
            if t:
                self.controls[uid] = t
                if blocked(t) or not all(access(t, side, True) for side in ("forward", "backward")):
                    self.closed.add(uid)
        for row in network(folder, city, b"srt"):
            kind, wid, version, tags, data = row[:5]
            if kind == "s":
                self.edges(wid, version, tags, ((j, a, b) for j, (a, b) in
                           enumerate(zip(data, data[1:]))), len(data), True)
            elif kind == "r":
                self.edges(wid, version, tags, data, row[5], False)
            else:
                self.restriction(wid, tags, data)
        return self

    def legs(self, stop, inbound, permitted):
        """Independent searches with the actual incoming arc as turn state.
        The search terminates on first reaching a street in either direction.
        """
        seq = itertools.count()
        todo = [(0., next(seq), stop, ())]
        best = set()
        found = []
        mouths = set()
        while todo and len(found) < 10:
            dist, _, current, path = heapq.heappop(todo)
            if current in best:
                continue
            best.add(current)
            node = current.a if inbound else current.b
            choices = (self.before if inbound else self.after).get(node, ())
            for arc in choices:
                if arc in best or (arc.service and arc.t.get("service") in ("drive-through", "drive_through")
                                   and arc.way not in permitted):
                    continue
                a, b = (arc, current) if inbound else (current, arc)
                if not self.move(a, b):
                    continue
                if not arc.service:
                    if (node, arc.way, arc.d) not in mouths:
                        mouths.add((node, arc.way, arc.d))
                        found.append((dist, (arc, *reversed(path)) if inbound else (*path, arc)))
                    continue
                nxt = arc.a if inbound else arc.b
                if nxt in (stop.a, stop.b) or any((e.a if inbound else e.b) == nxt for e in path):
                    continue
                cost = dist+arc.length
                if cost <= MAX_LEG:
                    heapq.heappush(todo, (cost, next(seq), arc, (*path, arc)))
        return found

    def through(self, t, permitted):
        candidates = []
        why = set()
        for d in (1, -1):
            at = self.stops.get((t["way"], t["segment"], d))
            if not at:
                continue
            if at.t.get("service") in ("drive-through", "drive_through") and at.way not in permitted:
                why.add("unrelated_drive_through")
                continue
            if (at.a, at.b) != ((t["a"], t["b"]) if d == 1 else (t["b"], t["a"])):
                raise ValueError("unregistered target way")
            incoming = self.legs(at, True, permitted)
            outgoing = self.legs(at, False, permitted)
            if not incoming:
                why.add("no_legal_entry")
            if not outgoing:
                why.add("no_legal_exit")
            for left, incoming_path in incoming:
                for right, outgoing_path in outgoing:
                    chain = incoming_path+(at,)+outgoing_path
                    if len(chain) > 128 or len(set(chain)) != len(chain):
                        why.add("overlap")
                        continue
                    if incoming_path[0].a == outgoing_path[-1].b and incoming_path[0].b == outgoing_path[-1].a:
                        why.add("street_reversal")
                        continue
                    before = left+math.dist(self.xy[at.a], t["stop"])
                    after = right+math.dist(self.xy[at.b], t["stop"])
                    if min(before, after) < 2:
                        why.add("stop_at_mouth")
                        continue
                    if max(before, after) > MAX_LEG:
                        why.add("leg_limit")
                        continue
                    score = left+right+at.length
                    candidates.append((score, chain, len(incoming_path)))
        if not candidates:
            return None, why or {"closed_terminal_way"}
        return min(candidates, key=lambda item: (item[0], tuple(e.key() for e in item[1]))), set()
