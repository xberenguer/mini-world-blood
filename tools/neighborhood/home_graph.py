"""Offline connection of residential blocks to the public network.

Work in original Nevada node and way space. A line crossing in the projected
scene is never a join. Paths stop at the boundary with an existing service.
Do not write names, addresses or source IDs into the live motion pack.
"""

import csv
import heapq
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from ..outer_curves import ground
from ..valley_roads import SHA, width

AREA = -18944, -10752, 13824, 10752
CITY = -6243, -1664, 4893, 3200
LOCAL = ("residential", "living_street", "unclassified")
PERIMETER = ("primary", "secondary", "tertiary", "trunk")
TURNS = (
    "no_left_turn",
    "no_straight_on",
    "no_right_turn",
    "no_u_turn",
    "only_right_turn",
    "only_left_turn",
    "only_straight_on",
    "only_u_turn",
)
OFF = ("no", "0", "false")
PAVED = (
    "asphalt",
    "concrete",
    "paved",
    "concrete:lanes",
    "paving_stones",
    "concrete:plates",
    "chipseal",
)
RESERVED = {
    1386920091,
    1424820666,
    1390842039,
    1417647967,
    1182180285,
    240203826,
    438650324,
    1186358527,
    1472499740,
    1472499741,
}
ACTIVE = {
    "las vegas boulevard",
    "main street",
    "4th street",
    "fourth street",
    "casino center boulevard",
    "washington avenue",
    "rancho drive",
    "durango drive",
    "alexander road",
    "russell road",
    "hacienda avenue",
    "university center drive",
    "paradise road",
    "tropicana avenue",
    "frank sinatra drive",
    "koval lane",
    "dean martin drive",
}


def inside(p, box):
    l, t, r, b = box
    return l * 64 <= p[0] < r * 64 and t * 64 <= p[1] < b * 64


def velocity(tags, direction):
    key = "maxspeed:forward" if direction == 1 else "maxspeed:backward"
    v = tags.get(key, tags.get("maxspeed", ""))
    limit = re.fullmatch(r"([0-9]{1,3}(?:\.[0-9]+)?)\s*(mph|km/h|kph)?", v)
    scale = (
        5.2
        if tags["highway"] == "living_street"
        else 8.9
        if tags["highway"] == "residential"
        else 10.2
    )
    if limit:
        signed = float(limit[1]) * (0.44704 if limit[2] == "mph" else 1 / 3.6)
        if signed > 0:
            return min(scale, signed)
    return scale


def controls(db, port_ends=None):
    """An unknown conditional/complex turn never acquires an implicit grant."""
    banned, only, holds = defaultdict(set), defaultdict(set), set()
    strict = set()
    for t, arcs in db.execute("SELECT tags,members FROM turns"):
        tags = json.loads(t)
        members = json.loads(arcs)
        rules = next(
            (
                tags[k]
                for k in (
                    "restriction:motorcar",
                    "restriction:motor_vehicle",
                    "restriction:vehicle",
                    "restriction",
                )
                if k in tags
            ),
            "",
        )
        if not rules and not any("conditional" in k for k in tags):
            continue
        frm = [x for a, b, x in members if a == "from" and b == "w"]
        to = [x for a, b, x in members if a == "to" and b == "w"]
        via = [x for a, b, x in members if a == "via" and b == "n"]
        if (
            len(via) != 1
            or not frm
            or not to
            or rules not in TURNS
            or any(k == "except" or "conditional" in k for k in tags)
            or any(a == "via" and b == "w" for a, b, x in members)
        ):
            involved = {x for a, b, x in members if b == "w"}
            holds.update(involved)
            # A no-turn via way forbids a specific chain. Only its perimeter
            # ends may connect to a street outside every held chain.
            links = [x for a, b, x in members if a == "via" and b == "w"]
            if (
                port_ends is not None
                and links
                and len(frm) == len(to) == 1
                and len(members) == 2 + len(links)
                and rules in TURNS
                and rules.startswith("no_")
                and not any(k == "except" or "conditional" in k for k in tags)
            ):
                port_ends.update(frm + to)
                strict.update(links)
            else:
                strict.update(involved)
            continue
        for f in frm:
            (only if rules.startswith("only") else banned)[f, via[0]].update(to)
    if port_ends is not None:
        port_ends.difference_update(strict)
    return banned, only, holds


def allowed(rules, a, via, b):
    banned, only, held = rules
    if a in held or b in held:
        return False
    if b in banned.get((a, via), ()):
        return False
    return (a, via) not in only or b in only[a, via]


@dataclass(slots=True)
class Block:
    way: int
    seq: int
    nodes: tuple
    dirs: int
    offset: float
    speed: tuple
    length: float
    local: bool
    gated: bool
    gate: bool
    name: str
    width_dm: int
    pressure: float = 0.0
    units: float = 0.0
    population: float = 0.0


def usable(way, access, dirs, t, held):
    if not dirs or access not in ("open", "permissive", "destination", "private", "residents"):
        return "access:" + access
    if way in RESERVED:
        return "dedicated"
    if way in held:
        return "restriction review"
    if any(t.get(k, "no") not in OFF for k in ("indoor", "tunnel", "bridge", "covered", "area")):
        return "grade"
    if t.get("layer", "0") != "0" or t.get("location") in ("underground", "indoor", "underwater"):
        return "grade"
    if t.get("surface", "paved") not in PAVED:
        return "surface"
    if t.get("service") in (
        "parking_aisle",
        "drive-through",
        "emergency_access",
        "driveway",
        "alley",
    ):
        return "dedicated service"
    if t.get("junction") in ("roundabout", "circular") and dirs == 3:
        return "review circulation"
    if t.get("highway") == "unclassified" and not t.get("name") and access == "destination":
        return "unsigned destination"
    if any(
        "conditional" in k
        and k.split(":")[0] in {"maxspeed", "access", "vehicle", "turn", "oneway"}
        for k in t
    ):
        return "conditional"
    name = t.get("name", "").casefold()
    if re.sub("^(north|south|east|west) ", "", name) in ACTIVE:
        return "dedicated"
    if width(t, 1)[0] < 26:
        return "width"
    return ""


class Network:
    def __init__(self):
        self.xy = {}
        self.tags = {}
        self.controls = ({}, {}, set())
        self.port_ends = set()
        self.windows = {}
        self.arterials = set()
        self.restricted = set()
        self.access_checked = False
        self.barrier = {}
        self.port = defaultdict(list)
        self.incoming = defaultdict(list)
        self.outgoing = defaultdict(list)
        self.blocks = [None]
        self.excluded = Counter()
        self.reasons = {}
        self.n = Counter()

    def hold(self, way, i, reason, length):
        self.excluded[reason] += length
        self.reasons[way, i] = reason

    def start(self, k):
        return self.blocks[abs(k)].nodes[0 if k > 0 else -1]

    def end(self, k):
        return self.blocks[abs(k)].nodes[-1 if k > 0 else 0]

    def direction(self, k, at_start):
        seq = self.blocks[abs(k)].nodes
        i = 0 if at_start == (k > 0) else -1
        d = self.xy[seq[1 if i == 0 else -2]] - self.xy[seq[i]]
        return (d if at_start else -d) / max(0.01, abs(d))

    def potential(self, signed, entering):
        n = self.start(signed) if entering else self.end(signed)
        if n not in self.port or self.barrier.get(n) not in (None, "gate"):
            return False
        way = self.blocks[abs(signed)].way
        for other, bit in self.port[n]:
            rules = self.controls
            if other in self.port_ends and way not in rules[2]:
                rules = rules[0], rules[1], ()  # retain all via-node restrictions
            if entering:
                if bit & 1 and allowed(rules, other, n, way):
                    return True
            elif bit & 2 and allowed(rules, way, n, other):
                return True
        return False

    def permit(self, k, j):
        if k == -j:
            return False
        a, b = self.blocks[abs(k)], self.blocks[abs(j)]
        n = self.end(k)
        if n != self.start(j) or n in self.port:
            return False
        if not allowed(self.controls, a.way, n, b.way):
            return False
        if n in self.barrier and self.barrier[n] != "gate":
            return False
        # Never plan a hairpin reversal at a street node.
        return (self.direction(k, False) * self.direction(j, True).conjugate()).real > -0.80

    def add(self, block):
        if block.length <= 0.30:
            return False
        i = len(self.blocks)
        self.blocks.append(block)
        for j, bit in ((i, 1), (-i, 2)):
            if block.dirs & bit:
                self.outgoing[self.start(j)].append(j)
                self.incoming[self.end(j)].append(j)
        return True

    def paths(self, inbound, extend=None):
        """Directed shortest paths. Resolve restrictions at each actual via node.
        Resident trips may enter their own branch, never use it as a shortcut."""
        forward = self.outgoing if inbound else self.incoming
        cost = {}
        link = {}
        queue = []
        for n in self.port:
            for i in forward.get(n, ()):
                if self.potential(i, inbound):
                    c = self.cost(i)
                    heapq.heappush(queue, (c, i))
                    cost[i] = c
                    link[i] = 0
        while queue:
            d, k = heapq.heappop(queue)
            if d != cost[k]:
                continue
            a = self.blocks[abs(k)]
            via = self.end(k) if inbound else self.start(k)
            if extend is not None and not extend(k, via, link[k] == 0):
                continue
            for j in forward.get(via, ()):
                b = self.blocks[abs(j)]
                if a.gated and not b.gated:
                    continue
                permitted = self.permit(k, j) if inbound else self.permit(j, k)
                if not permitted:
                    continue
                turn = 0 if a.name and a.name == b.name else 3
                w = d + self.cost(j) + turn
                if cost.get(j, 1e10) > w:
                    cost[j] = w
                    link[j] = k
                    heapq.heappush(queue, (w, j))
        return cost, link

    def cost(self, signed):
        a = self.blocks[abs(signed)]
        return a.length / a.speed[int(signed < 0)] + (6 if a.gate else 0)

    def tours(self):
        out, down = self.paths(False)
        ret, up = self.paths(True)
        for i, block in enumerate(self.blocks[1:], 1):
            choices = []
            for k in (i, -i):
                # On a one-way home street the inbound portion reaches the
                # home from behind. Never reverse the arrow to return.
                j = -k if block.dirs == 3 else k
                if k in out and j in ret:
                    choices.append((out[k] + ret[j], k, j))
            # A divided inlet and a different outlet can put both trips on
            # the same side of a two-way block. Prefer an existing pair.
            if not choices and block.dirs == 3:
                for k in (i, -i):
                    if k in out and k in ret:
                        choices.append((out[k] + ret[k], k, k))
            if not choices:
                self.n["no paired access"] += 1
                continue
            _, k, j = min(choices)
            outward = chain(down, k)
            home = chain(up, j)[::-1]
            yield i, outward, home


def chain(links, k):
    result = []
    while k:
        result.append(k)
        k = links[k]
        if len(result) > 1024:
            raise ValueError("invalid route chain")
    return tuple(result)


def ownership(path):
    users = {}
    if path:
        with open(path, encoding="utf8", newline="") as src:
            for row in csv.DictReader(src, delimiter="\t"):
                users[int(row["way_id"]), int(row["seq"])] = (int(row["mask"]), int(row["held"]))
    return users


def load(db, owners, include_outer=False, *, reach=False):
    net = Network()
    meta = dict(db.execute("select key,value from meta"))
    if meta.get("sha256") != SHA or meta.get("verified") != "1":
        raise ValueError("Require the validated Dec 26 valley inventory")
    net.controls = controls(db, net.port_ends)
    if reach and owners:
        from .home_reach import windows

        net.windows = windows(db, owners)
    # Endpoint affiliation comes from common original nodes only. Never
    # attach the nearest street in a two-dimensional image.
    db.execute("""CREATE TEMP TABLE link AS SELECT id,highway,dirs FROM ways
          WHERE valley_m>0 AND highway IN ('residential','living_street','unclassified')""")
    db.execute("CREATE INDEX lnk ON link(id)")
    query = """SELECT v.node_id,v.x64,v.y64,count(*),n.tags,p.kind FROM vertices v
      JOIN link l ON l.id=v.way_id JOIN nodes n ON n.id=v.node_id
      LEFT JOIN passage p ON p.node_id=n.id GROUP BY v.node_id"""
    junction = set()
    points = {}
    for n, x, y, count, t, flag in db.execute(query):
        points[n] = x, y
        net.xy[n] = ground((x / 64, y / 64))
        if t != "{}":
            net.tags[n] = json.loads(t)
        if flag:
            node = net.tags.get(n, {})
            if node.get("locked") in ("yes", "1", "true") or node.get("opening_hours") not in (
                None,
                "24/7",
            ):
                flag = "blocked"
            net.barrier[n] = flag
        if (
            count > 1
            or flag
            or net.tags.get(n, {}).get("highway") in ("traffic_signals", "stop", "give_way")
        ):
            junction.add(n)
    for (
        way,
        node,
        seq,
        last,
        dirs,
        t,
        access,
    ) in db.execute("""SELECT w.id,v.node_id,v.seq,w.node_count-1,w.dirs,w.tags,w.access
            FROM ways w JOIN way_nodes v ON w.id=v.way_id
            WHERE w.dirs>0 AND w.valley_m>0 AND w.highway IN ('primary','secondary','tertiary','trunk')
             AND w.access IN ('open','permissive','destination')"""):
        if node not in points or node in net.barrier:
            continue
        tags = json.loads(t)
        if any(tags.get(k, "no") not in OFF for k in ("tunnel", "bridge", "covered", "area")):
            continue
        if tags.get("layer", "0") != "0":
            continue
        if net.windows and access == "open" and not tags.get("private"):
            net.arterials.add(way)
        note_port(net, way, node, seq, last, dirs)
        junction.add(node)
    rows = []
    destinations = []
    deferred = []
    scoped = set()
    for way, access, dirs, t in db.execute("""SELECT w.id,w.access,w.dirs,w.tags
            FROM ways w JOIN link l ON w.id=l.id ORDER BY w.id"""):
        tags = json.loads(t)
        nodes = tuple(
            n
            for (n,) in db.execute(
                "SELECT node_id FROM way_nodes WHERE way_id=? ORDER BY seq", (way,)
            )
        )
        reason = usable(way, access, dirs, tags, () if way in net.windows else net.controls[2])
        width_dm = width(tags, 1)[0]
        speed = (velocity(tags, 1), velocity(tags, -1))
        offset = 0.0 if dirs != 3 else min(1.51, max(0.45, width_dm / 40 - 0.19))
        local = tags["highway"] != "unclassified"
        gate = (
            access in ("residents", "private", "destination") or tags.get("private") == "residents"
        )
        if gate:
            scoped.add(way)
        if access != "open" or tags.get("private"):
            net.restricted.add(way)
        lengths = []
        for i, (u, v) in enumerate(zip(nodes, nodes[1:])):
            d = abs(net.xy[u] - net.xy[v])
            own, held = owners.get((way, i), (0, 0))
            excluded = reason
            if way in net.windows and i == net.windows[way][0]:
                excluded = "restriction review"
            if not excluded:
                if not inside(points[u], AREA) or not inside(points[v], AREA):
                    excluded = "map cut"
                elif not include_outer and not (
                    inside(points[u], CITY) and inside(points[v], CITY)
                ):
                    excluded = "outer inventory pending"
                elif blocked(net, u, access, i == 0) or blocked(
                    net, v, access, i + 2 == len(nodes)
                ):
                    excluded = "barrier"
                elif own or held:
                    excluded = "existing service" if own else "ownership unresolved"
                elif min(speed) < 1.0:
                    excluded = "walking speed"
                elif d < 0.02:
                    excluded = "coincident"
            if excluded == "existing service" and not held and access == "destination":
                destinations.extend(((way, u, 0, own & dirs), (way, v, 1, own & dirs)))
            if own and not held and not reason and not gate:
                # Only use the observed direction at the boundary, never
                # convert an unresolved owner into an automatic destination.
                note_port(net, way, u, 0, 1, own & dirs)
                note_port(net, way, v, 1, 1, own & dirs)
                junction.update((u, v))
            if excluded:
                net.hold(way, i, excluded, d)
            lengths.append(0 if excluded else d)
        rows.append(
            (way, nodes, dirs, offset, speed, local, gate, tags.get("name", ""), width_dm, lengths)
        )
    for way, nodes, dirs, offset, speed, local, gate, name, width_dm, lengths in rows:
        begin = 0
        metres = 0.0
        for i, (d, n) in enumerate(zip(lengths, nodes[1:])):
            if not d:
                begin = i + 1
                continue
            metres += d
            if n in junction or i + 1 == len(lengths) or not lengths[i + 1]:
                part = nodes[begin : i + 2]
                checkpoint = any(net.barrier.get(v) == "gate" for v in part)
                entry = Block(
                    way,
                    begin,
                    part,
                    dirs,
                    offset,
                    speed,
                    metres,
                    local,
                    gate or checkpoint,
                    checkpoint,
                    name,
                    width_dm,
                )
                if way in net.windows and entry.length > 0.30:
                    deferred.append(entry)
                elif not net.add(entry):
                    for k in range(begin, i + 1):
                        net.hold(way, k, "degenerate", lengths[k])
                begin = i + 1
                metres = 0.0
    # An owned destination-only chord can hand off a local trip at a
    # single restricted branch. Never use it to join two public streets.
    for way, n, side, dirs in destinations:
        if n in net.barrier:
            continue
        adjacent = {abs(i) for i in net.incoming.get(n, ())}
        adjacent.update(abs(i) for i in net.outgoing.get(n, ()))
        if len(adjacent) == 1 and net.blocks[next(iter(adjacent))].way in scoped:
            note_port(net, way, n, side, 1, dirs)
    # Preserve all primary indices. Keep the crossing chord out of both searches.
    for entry in deferred:
        net.add(entry)
    net.access_checked = True
    return net


def blocked(net, n, access, terminal):
    flag = net.barrier.get(n)
    if flag in (None, "gate"):
        return False
    # A private terminus is reachable from its own private street.
    # Keep the restriction at the node so permit() never crosses it.
    t = net.tags.get(n, {})
    return not (
        terminal
        and flag == "restricted"
        and access == "private"
        and t.get("access") == "private"
        and (t.get("highway") == "turning_circle" or t.get("noexit") == "yes")
        and all(t.get(k, "no") in OFF for k in ("barrier", "ford", "locked"))
        and not any(k.startswith(("vehicle", "motor_vehicle", "motorcar", "access:")) for k in t)
    )


def note_port(net, way, n, i, last, dirs):
    incoming = (i > 0 and dirs & 1) or (i < last and dirs & 2)
    outgoing = (i < last and dirs & 1) or (i > 0 and dirs & 2)
    mask = (1 if incoming else 0) | (2 if outgoing else 0)
    if mask:
        net.port[n].append((way, mask))
