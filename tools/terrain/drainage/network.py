"""Clark County completed drainage inventory and undirected plan connectivity.

python -B -m tools.terrain.drainage.network WATER_DIRECTORY [--check]
Read only local ArcGIS metadata and numbered pages. The private output is
network.sqlite in the input directory. Query the contract and summary tables
for integration notes. No surface simulation, grade estimation or downloads.

County coordinates are already UTM 11N metres at two decimal places. Preserve
the actual source path vertices, holes and disjoint parts. Exact terminal
incidence is evaluated independently within each inventory. A crossing,
nearby line, catchment label or polygon containment alone cannot join graphs.
"""

import argparse
import hashlib
import itertools
import json
import math
import os
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

PINS = {
    "Basins": (
        172,
        109,
        "4f3913d76f198889bf0ec94d19ba33682291e3bbab523349e1cf6b6b0839d223",
    ),
    "Channels": (
        4923,
        3788,
        "26db9fb0ba900559f59f77b855165264d8b95c93b79f62e26e157c4695db4bc0",
    ),
    "Pipes": (
        32523,
        31733,
        "4845a2c55c8bcbc39643018d3cf5de6da2c8a7bf0b49bf2b1b9ce1e642b50509",
    ),
}
BASE = "https://maps.clarkcountynv.gov/arcgis/rest/services/"
SERVICES = {
    "Channels": "OpenData/facilitiesOpenData/MapServer/2",
    "Basins": "OpenData/facilitiesOpenData/MapServer/4",
    "Pipes": "PW/stormdrains/MapServer/0",
}
MIN_TRACE = 0.1
ROUNDING = 0.015
NEAR = 2.0
BASIN_NEAR = 5.0
OPEN_SCAN = 25.0
FT = 0.3048
OPEN_CODES = {
    1: "natural_wash",
    2: "earth_channel",
    3: "concrete_channel",
    4: "riprap_channel",
    5: "mixed_bank_channel",
    6: "grass_channel",
    7: "bank_stabilized",
    8: "soil_cement",
}
CLOSED_CODES = {
    19: "box_culvert",
    20: "pipe_culvert",
    21: "arch_culvert",
    22: "pipe_culvert",
    23: "pipe",
    26: "pipe",
    27: "box",
    28: "arch",
    29: "outlet_conduit",
    43: "arch_culvert",
}
STRUCTURES = {
    10: "spillway",
    24: "bridge",
    25: "energy_dissipator",
    30: "drop_or_inlet",
    33: "junction",
    40: "transition",
    41: "transition",
    42: "transition_basin",
}
NON_FLOW = {
    9: "floodway_extent",
    11: "levee",
    13: "levee",
    15: "levee",
    44: "levee",
    45: "weir_bank_work",
}


def limits():
    for var in (
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "BLIS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        os.environ[var] = "1"
    os.umask(0o077)
    if sys.platform == "linux":
        import resource

        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
        os.nice(max(0, 15 - os.nice(0)))
        old, hard = resource.getrlimit(resource.RLIMIT_AS)
        resource.setrlimit(
            resource.RLIMIT_AS, (480000000 if old < 0 else min(old, 480000000), hard)
        )


def peak():
    if sys.platform == "linux":
        return (
            next(
                s.split()[1]
                for s in Path("/proc/self/status").read_text().splitlines()
                if s.startswith("VmHWM:")
            )
            + " KiB"
        )
    return "unmeasured"


def require(value, message):
    if not value:
        raise ValueError(message)


def compact(obj):
    return json.dumps(
        obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False
    )


def validate(root, layer):
    count, _, pin = PINS[layer]
    data = root / (layer + ".json")
    total = root / (layer + "-count.json")
    pages = sorted(root.glob(layer + "-[0-9]*.json"))
    require(
        json.loads(total.read_bytes())["count"] == count, "wrong count for " + layer
    )
    require(
        sorted(int(p.stem.split("-")[1]) for p in pages) == list(range(0, count, 1000)),
        "incomplete page list",
    )
    stamp = hashlib.sha256()
    for f in sorted([data, total, *pages]):
        stamp.update(f.name.encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    require(stamp.hexdigest() == pin, "unrecognized county edition for " + layer)
    meta = json.loads(data.read_bytes())
    return {
        f["name"]: {v["code"]: v["name"] for v in f["domain"]["codedValues"]}
        for f in meta["fields"]
        if (f.get("domain") or {}).get("codedValues")
    }


def records(root, layer):
    count = PINS[layer][0]
    previous = -1
    for offset in range(0, count, 1000):
        data = json.loads((root / f"{layer}-{offset}.json").read_bytes())
        require(
            data["spatialReference"]["wkid"] == 32611
            and data["geometryType"]
            == ("esriGeometryPolygon" if layer == "Basins" else "esriGeometryPolyline"),
            "coordinate reference or geometry mismatch",
        )
        require(len(data["features"]) == min(1000, count - offset), "partial page")
        for f in data["features"]:
            a = f["attributes"]
            require(a["OBJECTID"] > previous, "repeated or unordered OBJECTID")
            previous = a["OBJECTID"]
            yield a, f["geometry"]


def complete(layer, a):
    if layer == "Pipes":
        return a["STATUS_BLT"] == 1
    return a["STATUS"] == "COM" and a["STATUS_MPU"] == "E"


def classify(src, code, desc="", domain=None):
    """Only PW has a domain. Interpret regional types against FAC_DESC.
    Return kind, visibility, graph permission and classification basis.
    """
    text = desc.upper()
    if src == "B":
        kind = (
            "sediment_basin"
            if code == 35
            else "detention_basin"
            if "DETENTION" in text
            else "basin"
        )
        return kind, "basin", False, "mapped_storage_polygon"
    if src == "P":
        kind = (domain or {}).get(code, "unknown").lower().replace(" ", "_")
        if code in (1, 2, 3, 4):
            return kind, "underground", True, "PW_pipe_or_box_domain"
        if code in (6, 7, 8):
            return kind, "open", True, "PW_channel_domain"
        if code in (5, 9, 10):
            return kind, "structure", True, "PW_bridge_or_trench"
        return "unknown", "unknown", False, "undocumented_or_na"
    if code in NON_FLOW:
        return NON_FLOW[code], "context", False, "not_a_conveyance_centerline"
    if code == 24 or (code == 43 and "BRIDGE" in text and "RCAC" not in text):
        return "bridge", "structure", True, "described_bridge"
    if "GRATE INLET" in text:
        return "grate_inlet", "structure", True, "described_inlet"
    if code in OPEN_CODES:
        if "TRANSITION" in text and ("RCB" in text or "CHNL" not in text):
            return "transition", "structure", True, "mixed_or_unspecified_transition"
        return OPEN_CODES[code], "open", True, "regional_type_and_description"
    if code in CLOSED_CODES:
        return CLOSED_CODES[code], "underground", True, "regional_conduit_description"
    if code == 32:
        if "DIKE" in text:
            return "diversion_dike", "context", False, "not_a_conveyance_centerline"
        if "CHNL" in text:
            return "diversion_channel", "open", True, "described_channel"
        return "diversion_structure", "structure", True, "described_structure"
    if code in STRUCTURES:
        return STRUCTURES[code], "structure", True, "regional_control_or_transition"
    return "unknown", "unknown", False, "unknown_regional_type"


SCHEMA = """
CREATE TABLE contract(topic TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE summary(metric TEXT PRIMARY KEY,value INTEGER);
CREATE TABLE sources(layer TEXT PRIMARY KEY,service TEXT,source_count INTEGER,accepted INTEGER,sha256 TEXT);
CREATE TABLE exclusions(key TEXT PRIMARY KEY,layer TEXT,object_id INTEGER,status TEXT,mpu TEXT,reason TEXT);
CREATE TABLE facilities(
 key TEXT PRIMARY KEY,layer TEXT,object_id INTEGER,code INTEGER,kind TEXT,visibility TEXT,
 network_type INTEGER,basis TEXT,name TEXT,description TEXT,watershed TEXT,system TEXT,
 width_ft REAL,depth_ft REAL,barrels REAL,slope_ftft REAL,acre_ft REAL,material TEXT,
 raw_json TEXT,UNIQUE(layer,object_id));
CREATE TABLE basins(bid INTEGER PRIMARY KEY,facility_key TEXT UNIQUE REFERENCES facilities(key),
 wkt TEXT,area_m2 REAL,ring_count INTEGER);
CREATE VIRTUAL TABLE basin_spatial USING rtree(bid,min_e,max_e,min_n,max_n);
CREATE TABLE parts(pid INTEGER PRIMARY KEY,facility_key TEXT REFERENCES facilities(key),
 part INTEGER,vertex_count INTEGER,length_m REAL,status TEXT,wkt TEXT,
 UNIQUE(facility_key,part));
CREATE VIRTUAL TABLE part_spatial USING rtree(pid,min_e,max_e,min_n,max_n);
CREATE TABLE nodes(id INTEGER PRIMARY KEY,key TEXT UNIQUE,src TEXT,utm_e REAL,utm_n REAL,
 degree INTEGER,tip_count INTEGER,kind TEXT,component INTEGER);
CREATE VIRTUAL TABLE node_spatial USING rtree(id,min_e,max_e,min_n,max_n);
CREATE TABLE edges(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parts(pid),a INTEGER REFERENCES nodes(id),
 b INTEGER REFERENCES nodes(id),first_vertex INTEGER,last_vertex INTEGER,length_m REAL,
 component INTEGER,CHECK(a<>b AND first_vertex<last_vertex AND length_m>0));
CREATE TABLE components(id INTEGER PRIMARY KEY,src TEXT,nodes INTEGER,edges INTEGER,
 terminals INTEGER,branches INTEGER,length_m REAL);
CREATE TABLE gaps(id INTEGER PRIMARY KEY,facility_key TEXT REFERENCES facilities(key),
 pid INTEGER REFERENCES parts(pid),node INTEGER REFERENCES nodes(id),reason TEXT,detail TEXT);
CREATE TABLE overlaps(pid INTEGER REFERENCES parts(pid),other_pid INTEGER REFERENCES parts(pid),
 basis TEXT,shared_m REAL,aligned_m REAL,PRIMARY KEY(pid,other_pid)) WITHOUT ROWID;
CREATE TABLE contacts(node INTEGER REFERENCES nodes(id),pid INTEGER REFERENCES parts(pid),
 target_pid INTEGER REFERENCES parts(pid),distance_m REAL,target_chainage_m REAL,geometry TEXT,
 state TEXT,alignment_risk INTEGER,PRIMARY KEY(node,pid,target_pid)) WITHOUT ROWID;
CREATE TABLE basin_links(bid INTEGER REFERENCES basins(bid),pid INTEGER REFERENCES parts(pid),
 tip INTEGER,node INTEGER REFERENCES nodes(id),state TEXT,role TEXT,context TEXT,
 distance_m REAL,boundary_m REAL,inside_m REAL,
 PRIMARY KEY(bid,pid,tip)) WITHOUT ROWID;
CREATE TABLE crossings(pid INTEGER REFERENCES parts(pid),other_pid INTEGER REFERENCES parts(pid),
 utm_e REAL,utm_n REAL,reason TEXT);
CREATE TABLE portals(drain_pid INTEGER REFERENCES parts(pid),drain_node INTEGER REFERENCES nodes(id),
 regional_pid INTEGER REFERENCES parts(pid),regional_node INTEGER REFERENCES nodes(id),
 open_pid INTEGER REFERENCES parts(pid),shared_m REAL,basis TEXT,
 PRIMARY KEY(drain_pid,drain_node,regional_pid,open_pid)) WITHOUT ROWID;
"""

VIEWS = """
CREATE INDEX fac_class ON facilities(layer,visibility,code);
CREATE INDEX fac_system ON facilities(system,watershed);
CREATE INDEX parts_status ON parts(status);
CREATE INDEX node_component ON nodes(component);
CREATE INDEX edge_a ON edges(a);
CREATE INDEX edge_b ON edges(b);
CREATE INDEX edge_part ON edges(pid);
CREATE INDEX edge_component ON edges(component);
CREATE INDEX gap_node ON gaps(node);
CREATE INDEX gap_part ON gaps(pid);
CREATE INDEX contact_target ON contacts(target_pid);
CREATE INDEX basin_part ON basin_links(pid);
CREATE INDEX basin_node ON basin_links(node);
CREATE INDEX overlap_right ON overlaps(other_pid);
CREATE INDEX crossing_source ON crossings(pid);
CREATE VIEW lines AS SELECT p.*,f.layer,f.object_id,f.kind,f.visibility,f.name,f.description,
 f.code,f.watershed,f.system,f.width_ft,f.depth_ft,f.slope_ftft
 FROM parts p JOIN facilities f ON f.key=p.facility_key;
CREATE VIEW adjacency AS
 SELECT a AS node,b AS other,id AS edge,pid,1 AS step FROM edges
 UNION ALL SELECT b,a,id,pid,-1 FROM edges;
CREATE VIEW junctions AS SELECT * FROM nodes WHERE degree>=2;
CREATE VIEW open_channels AS SELECT * FROM lines WHERE visibility='open' AND status='graph';
CREATE VIEW underground AS SELECT * FROM lines WHERE visibility='underground' AND status='graph';
CREATE VIEW open_links AS
 SELECT DISTINCT i.node,i.pid AS enclosed_pid,o.pid AS open_pid,n.src,n.component
 FROM adjacency i JOIN adjacency o ON i.node=o.node
 JOIN nodes n ON n.id=i.node JOIN underground e ON e.pid=i.pid JOIN open_channels c ON c.pid=o.pid;
CREATE VIEW drain_to_open AS
 SELECT c.*,p.facility_key AS drain_key,t.facility_key AS open_key
 FROM contacts c JOIN underground p ON p.pid=c.pid JOIN open_channels t ON t.pid=c.target_pid
 WHERE p.layer='Pipes' AND t.layer='Channels';
CREATE VIEW drain_to_basin AS
 SELECT l.*,t.facility_key AS drain_key,b.facility_key AS basin_key
 FROM basin_links l JOIN underground t USING(pid) JOIN basins b USING(bid) WHERE t.layer='Pipes';
CREATE VIEW precision_contacts AS
 SELECT c.*,s.facility_key AS source_key,t.facility_key AS target_key
 FROM contacts c JOIN parts s ON s.pid=c.pid JOIN parts t ON t.pid=c.target_pid
 WHERE c.state IN ('plan_contact','rounding_review')
 AND NOT EXISTS(SELECT 1 FROM contacts u WHERE u.node=c.node
  AND u.target_pid<>c.target_pid AND u.distance_m<=0.015);
CREATE VIEW named_controls AS SELECT b.facility_key AS basin,p.facility_key AS control,l.*
 FROM basin_links l JOIN basins b USING(bid) JOIN parts p USING(pid)
 WHERE l.state='named_control';
CREATE VIEW component_access AS
 SELECT n.component, count(DISTINCT l.bid) AS basin_contacts,
        count(DISTINCT l.bid) FILTER(WHERE l.state='named_control') AS named_basins
 FROM nodes n JOIN basin_links l ON l.node=n.id
 WHERE l.state IN ('named_control','terminal_contact') GROUP BY n.component;
CREATE VIEW component_open AS
 SELECT e.component,count(DISTINCT e.pid) AS open_parts,sum(e.length_m) AS open_m
 FROM edges e JOIN open_channels o ON o.pid=e.pid GROUP BY e.component;
"""


@dataclass(slots=True)
class Trace:
    pid: int
    key: str
    group: str
    code: int
    visibility: str
    geom: object
    status: str
    system: str = ""
    watershed: str = ""
    width: float = 0.0
    desc: str = ""


def part_id(src, oid, index):
    require(
        src in ("C", "P") and 0 < oid < 100000 and 0 <= index < 10000, "part ID range"
    )
    return (1000000000 if src == "P" else 0) + oid * 10000 + index


def cm(p):
    return round(p[0] * 100), round(p[1] * 100)


def bounds(g):
    x, y, u, v = g.bounds
    return x, u, y, v


def polygon(rings):
    import shapely as sh

    require(all(len(r) > 3 and r[0] == r[-1] for r in rings), "unclosed basin")
    lines = sh.MultiLineString(rings)
    area = sh.build_area(lines)
    require(
        area.is_valid and not area.is_empty and area.boundary.covers(lines),
        "incomplete basin rings",
    )
    return area


def status_for(g, allowed):
    if not allowed:
        return "context"
    if g.length < MIN_TRACE:
        return "tiny"
    if g.is_closed or not g.is_simple or not g.is_valid:
        return "non_simple"
    return "graph"


def gap(db, trace, reason, detail="", node=None):
    db.execute(
        "INSERT INTO gaps(facility_key,pid,node,reason,detail) VALUES(?,?,?,?,?)",
        (trace.key, trace.pid, node, reason, detail),
    )


def load(root, db):
    import shapely as sh

    traces, basins = [], {}
    for layer, (total, expected, digest) in PINS.items():
        domains = validate(root, layer)
        db.execute(
            "INSERT INTO sources VALUES(?,?,?,?,?)",
            (layer, BASE + SERVICES[layer], total, expected, digest),
        )
        src, accepted = layer[0], 0
        for a, g in records(root, layer):
            oid = a["OBJECTID"]
            key = f"{src}:{oid}"
            if not complete(layer, a):
                status = str(a.get("STATUS_BLT", a.get("STATUS")))
                reason = domains.get("STATUS_BLT", {}).get(
                    a.get("STATUS_BLT"), "not_confirmed_existing"
                )
                db.execute(
                    "INSERT INTO exclusions VALUES(?,?,?,?,?,?)",
                    (key, layer, oid, status, a.get("STATUS_MPU"), reason),
                )
                continue
            accepted += 1
            code = int(a.get("FAC_TYP", a.get("FACTYPE")))
            desc = (a.get("FAC_DESC") or "").strip()
            kind, visibility, allowed, basis = classify(
                src, code, desc, domains.get("FAC_TYP")
            )
            system = (a.get("SYSTEM") or "").strip()
            watershed = (a.get("WATERSHED") or "").strip()
            material = domains.get("FAC_MAT", {}).get(a.get("FAC_MAT"))
            db.execute(
                "INSERT INTO facilities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    key,
                    layer,
                    oid,
                    code,
                    kind,
                    visibility,
                    int(allowed),
                    basis,
                    a.get("FACNAME"),
                    desc,
                    watershed,
                    system,
                    a.get("W_FT"),
                    a.get("D_H_FT"),
                    a.get("BARRELS"),
                    a.get("SLOPE_FTFT"),
                    a.get("ACRE_FT"),
                    material,
                    compact(a),
                ),
            )
            if src == "B":
                area = polygon(g["rings"])
                basins[oid] = (area, system, watershed)
                db.execute(
                    "INSERT INTO basins VALUES(?,?,?,?,?)",
                    (
                        oid,
                        key,
                        sh.to_wkt(area, rounding_precision=2),
                        area.area,
                        len(g["rings"]),
                    ),
                )
                db.execute(
                    "INSERT INTO basin_spatial VALUES(?,?,?,?,?)", (oid, *bounds(area))
                )
                continue
            if not g.get("paths"):
                db.execute(
                    "INSERT INTO gaps(facility_key,reason,detail) VALUES (?,?,?)",
                    (key, "missing_geometry", "empty source paths"),
                )
            for j, path in enumerate(g.get("paths", ())):
                require(
                    len(path) >= 2
                    and all(
                        abs(v * 100 - round(v * 100)) < 1e-5 for xy in path for v in xy
                    ),
                    "unexpected coordinate precision",
                )
                geom = sh.LineString(path)
                pid = part_id(src, oid, j)
                state = status_for(geom, allowed)
                t = Trace(
                    pid,
                    key,
                    src,
                    code,
                    visibility,
                    geom,
                    state,
                    system,
                    watershed,
                    (a.get("W_FT") or 0) * FT,
                    desc,
                )
                traces.append(t)
                db.execute(
                    "INSERT INTO parts VALUES (?,?,?,?,?,?,?)",
                    (
                        pid,
                        key,
                        j,
                        len(path),
                        geom.length,
                        state,
                        sh.to_wkt(geom, rounding_precision=2),
                    ),
                )
                db.execute(
                    "INSERT INTO part_spatial VALUES(?,?,?,?,?)", (pid, *bounds(geom))
                )
                if state not in ("graph", "context") or visibility == "unknown":
                    gap(db, t, "untyped" if visibility == "unknown" else state, basis)
        require(accepted == expected, "completed count mismatch " + layer)
    return traces, basins


def pair_state(a, b, intersection):
    """Conservative overlap flag. A nearby alignment cannot prove identity."""
    shared = intersection.length
    if shared > 1e-7:
        return "shared_line", shared, shared
    if a.group == b.group:
        return None
    short, long = sorted((a.geom, b.geom), key=lambda g: g.length)
    if short.length < 2:
        return None
    aligned = long.buffer(0.25, quad_segs=3).intersection(short).length
    if aligned >= 12 or (aligned >= 2 and aligned >= short.length * 0.7):
        return "alignment_review", 0.0, aligned
    return None


def overlaps(db, traces):
    """Separate co-registered inventories. Suppress duplicate same-source
    paths and hold partial overlaps. Do not split at raw X crossings."""
    import shapely as sh

    lines = [t for t in traces if t.status == "graph"]
    tree = sh.STRtree([t.geom for t in lines])
    flagged = set()
    for i, t in enumerate(lines):
        geom = t.geom
        for j in sorted(tree.query(geom, predicate="dwithin", distance=0.25)):
            if j <= i:
                continue
            other = lines[j]
            inter = geom.intersection(other.geom)
            match = pair_state(t, other, inter)
            if match:
                basis, shared, aligned = match
                if t.group != other.group:
                    flagged.add((t.pid, other.pid))
                elif t.visibility == other.visibility and geom.equals(other.geom):
                    other.status = "duplicate"
                    basis = "duplicate_trace"
                elif t.visibility == other.visibility and geom.covers(other.geom):
                    other.status = "covered"
                    basis = "contained_trace"
                elif t.visibility == other.visibility and other.geom.covers(geom):
                    t.status = "covered"
                    basis = "contained_trace"
                else:
                    t.status = other.status = "shared_review"
                    basis = "partial_shared_trace"
                db.execute(
                    "INSERT INTO overlaps VALUES(?,?,?,?,?)",
                    (t.pid, other.pid, basis, shared, aligned),
                )
            if inter.is_empty or inter.geom_type not in (
                "Point",
                "MultiPoint",
                "GeometryCollection",
            ):
                continue
            # A point in the interior of both traces supplies no terminal.
            for pt in sh.get_parts(inter):
                if pt.geom_type != "Point":
                    continue
                p = pt.coords[0]
                if p not in (
                    geom.coords[0],
                    geom.coords[-1],
                    other.geom.coords[0],
                    other.geom.coords[-1],
                ):
                    db.execute(
                        "INSERT INTO crossings VALUES (?,?,?,?,?)",
                        (t.pid, other.pid, *p, "interior_crossing_no_terminal"),
                    )
    for t in lines:
        if t.status != "graph":
            db.execute("UPDATE parts SET status=? WHERE pid=?", (t.status, t.pid))
            gap(db, t, t.status, "see overlaps")
    return flagged


def tips(t):
    return (t.geom.coords[0], t.geom.coords[-1])


def ref(t, point):
    return (t.group, *cm(point))


def segments(t, lookup):
    """Return inclusive index ranges into the original, unsimplified WKT."""
    points = t.geom.coords
    start, first, length = lookup[ref(t, points[0])], 0, 0.0
    prev = points[0]
    for i, p in enumerate(points[1:], 1):
        length += math.dist(prev, p)
        prev = p
        end = lookup.get(ref(t, p))
        if end is None or end == start:
            continue
        yield start, end, first, i, length
        start, first, length = end, i, 0.0
    require(length < 1e-6, "unconsumed tail")


class Sets:
    """Canonical component ID is the smallest member node ID."""

    def __init__(self, n):
        self.parent = list(range(n + 1))

    def root(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def connect(self, a, b):
        x, y = self.root(a), self.root(b)
        self.parent[max(x, y)] = min(x, y)


def graph(db, traces):
    ends = Counter(ref(t, p) for t in traces if t.status == "graph" for p in tips(t))
    index = {p: k for k, p in enumerate(sorted(ends), 1)}
    degree = Counter()
    groups = Sets(len(index))
    edges = []
    for t in traces:
        if t.status != "graph":
            continue
        for a, b, s, e, length in segments(t, index):
            degree.update((a, b))
            edges.append((t.pid, a, b, s, e, length))
            groups.connect(a, b)
    components = {}
    for (group, x, y), n in index.items():
        root = groups.root(n)
        d = degree[n]
        require(d >= ends[group, x, y] and d > 0, "bad terminal incidence")
        kind = "terminal" if d == 1 else "continuation" if d == 2 else "branch"
        db.execute(
            "INSERT INTO nodes VALUES(?,?,?,?,?,?,?,?,?)",
            (
                n,
                f"{group}:{x}:{y}",
                group,
                x / 100,
                y / 100,
                d,
                ends[group, x, y],
                kind,
                root,
            ),
        )
        db.execute(
            "INSERT INTO node_spatial VALUES(?,?,?,?,?)",
            (n, x / 100, x / 100, y / 100, y / 100),
        )
        stat = components.setdefault(root, [group, 0, 0, 0, 0, 0.0])
        stat[1] += 1
        stat[3] += d == 1
        stat[4] += d > 2
    for i, (pid, a, b, s, e, length) in enumerate(edges, 1):
        root = groups.root(a)
        db.execute(
            "INSERT INTO edges VALUES(?,?,?,?,?,?,?,?)",
            (i, pid, a, b, s, e, length, root),
        )
        stat = components[root]
        stat[2] += 1
        stat[5] += length
    db.executemany(
        "INSERT INTO components VALUES(?,?,?,?,?,?,?)",
        ((root, *arr) for root, arr in components.items()),
    )
    return index, degree


def basin_role(t):
    if t.group == "C" and t.code == 29 and "OUTLET" in t.desc.upper():
        return "outlet"
    if t.group == "C" and t.code == 10 and "SPILLWAY" in t.desc.upper():
        return "spillway"
    return "undirected"


def context(t, system, watershed):
    if t.group != "C":
        return "independent_inventory"
    if t.watershed and watershed and t.watershed != watershed:
        return "watershed_conflict"
    if (
        t.system
        and system
        and t.system == system
        and t.watershed == watershed
        and watershed
    ):
        return "same_system"
    if t.watershed and watershed and t.watershed == watershed:
        return "same_watershed_only"
    return "unknown"


def basin_contacts(db, traces, basins, index, degree, flagged):
    """Associate basin polygons to source endpoints. Containment does not
    imply a pipe opens there. Keep through traces and control works distinct.
    """
    import shapely as sh

    ids = sorted(basins)
    tree = sh.STRtree([basins[k][0] for k in ids])
    for t in traces:
        if t.status != "graph":
            continue
        p, q = (sh.Point(v) for v in tips(t))
        candidates = sorted(
            tree.query(t.geom, predicate="dwithin", distance=BASIN_NEAR)
        )
        if not candidates:
            continue
        hits = Counter(
            i
            for j in candidates
            for i, v in enumerate((p, q))
            if basins[ids[j]][0].covers(v)
        )
        for j in candidates:
            bid = ids[j]
            polygon, system, watershed = basins[bid]
            evidence = context(t, system, watershed)
            role = basin_role(t)
            inside = t.geom.intersection(polygon).length
            touches = [polygon.covers(point) for point in (p, q)]
            for tip, point in enumerate((p, q)):
                dist = polygon.distance(point)
                if dist > BASIN_NEAR:
                    continue
                n = index[ref(t, point.coords[0])]
                if not touches[tip]:
                    state = "rounding_review" if dist <= ROUNDING else "offset_review"
                elif hits[tip] > 1:
                    state = "multiple_basins"
                elif evidence == "watershed_conflict":
                    state = "context_review"
                elif role in ("outlet", "spillway") and evidence == "same_system":
                    state = "named_control"
                elif all(touches) or degree[n] > 1:
                    state = "interior_review"
                elif t.pid in flagged:
                    state = "alignment_review"
                else:
                    state = "terminal_contact"
                db.execute(
                    "INSERT INTO basin_links VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (
                        bid,
                        t.pid,
                        tip,
                        n,
                        state,
                        role,
                        evidence,
                        dist,
                        polygon.boundary.distance(point),
                        inside,
                    ),
                )
            if not any(touches) and t.geom.intersects(polygon):
                db.execute(
                    "INSERT INTO basin_links VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (
                        bid,
                        t.pid,
                        -1,
                        None,
                        "crossing_review",
                        role,
                        evidence,
                        0.0,
                        0.0,
                        inside,
                    ),
                )


def incident(target, point, d):
    if d > 1e-7:
        return "rounding" if d <= ROUNDING else "offset"
    p = point.coords[0]
    if p in tips(target):
        return "shared_endpoint"
    if p in target.geom.coords:
        return "shared_vertex"
    return "on_trace"


def contact_state(hit, ambiguous, risk, terminal, within_width):
    if risk:
        return "alignment_review"
    if not terminal:
        return "continuing_node"
    if hit == "offset":
        return "width_context" if within_width else "offset_review"
    if hit == "rounding":
        return "rounding_review"
    return "multiple_targets" if ambiguous else "plan_contact"


def contacts(db, traces, index, degree, flagged):
    """Measure gaps, never alter a trace. Only test offsets where a line
    actually ends. Wider scans against open reaches are bank context only.
    """
    import shapely as sh

    active = [t for t in traces if t.status == "graph"]
    tree = sh.STRtree([t.geom for t in active])
    for t in active:
        for p in tips(t):
            n = index[ref(t, p)]
            terminal = degree[n] == 1
            pt = sh.Point(p)
            candidates = []
            radius = (
                OPEN_SCAN
                if terminal and t.group == "P"
                else NEAR
                if terminal
                else 0.000001
            )
            for j in sorted(tree.query(pt, predicate="dwithin", distance=radius)):
                target = active[j]
                if t.pid == target.pid or (t.group == target.group and not terminal):
                    continue
                dist = target.geom.distance(pt)
                width_context = (
                    t.group == "P"
                    and target.group == "C"
                    and target.visibility == "open"
                    and 0 < dist <= min(OPEN_SCAN, target.width / 2)
                )
                if dist > NEAR and not width_context:
                    continue
                hit = incident(target, pt, dist)
                risk = t.pid in flagged or target.pid in flagged
                candidates.append((target, dist, hit, risk, width_context))
            exact = sum(d <= 1e-7 for target, d, *_ in candidates)
            for target, d, hit, risk, within_width in candidates:
                state = contact_state(hit, exact > 1, risk, terminal, within_width)
                db.execute(
                    "INSERT INTO contacts VALUES(?,?,?,?,?,?,?,?)",
                    (
                        n,
                        t.pid,
                        target.pid,
                        d,
                        target.geom.project(pt),
                        hit,
                        state,
                        int(risk),
                    ),
                )


def terminal_gaps(db):
    # Every degree-one node gets an explicit unresolved endpoint row,
    # including mapped basin contacts and other-source alignments.
    db.execute("""
      INSERT INTO gaps(facility_key,pid,node,reason,detail)
      SELECT p.facility_key,p.pid,n.id,'terminal',
        CASE WHEN EXISTS(SELECT 1 FROM basin_links l WHERE l.node=n.id AND l.state='named_control')
                 THEN 'basin_control'
             WHEN EXISTS(SELECT 1 FROM basin_links l WHERE l.node=n.id AND l.distance_m=0)
                 THEN 'basin_contact'
             WHEN EXISTS(SELECT 1 FROM contacts c WHERE c.node=n.id AND c.state='plan_contact')
                 THEN 'unjoined_plan_contact'
             WHEN EXISTS(SELECT 1 FROM contacts c WHERE c.node=n.id AND c.alignment_risk=1)
                 THEN 'alignment_review'
             WHEN EXISTS(SELECT 1 FROM contacts c WHERE c.node=n.id AND c.geometry='rounding')
                 THEN 'rounding_review'
             WHEN EXISTS(SELECT 1 FROM contacts c WHERE c.node=n.id)
                 THEN 'other_nearby_trace'
             WHEN EXISTS(SELECT 1 FROM basin_links l WHERE l.node=n.id) THEN 'near_basin'
             ELSE 'unmatched' END
      FROM nodes n JOIN adjacency a ON n.id=a.node JOIN parts p ON p.pid=a.pid
      WHERE n.degree=1 ORDER BY n.id
    """)


def count(db, selection):
    return db.execute("SELECT count(*) FROM " + selection).fetchone()[0]


def summarize(db):
    result = {
        item: count(db, item)
        for item in (
            "facilities",
            "exclusions",
            "basins",
            "parts",
            "nodes",
            "edges",
            "junctions",
            "components",
            "open_channels",
            "underground",
            "open_links",
            "crossings",
            "overlaps",
            "contacts",
            "basin_links",
            "gaps",
            "portals",
            "precision_contacts",
        )
    }
    for name, table, field in (
        ("gap", "gaps", "detail"),
        ("contact", "contacts", "state"),
        ("basin", "basin_links", "state"),
        ("node", "nodes", "kind"),
        ("part", "parts", "status"),
        ("overlap", "overlaps", "basis"),
    ):
        clause = "WHERE reason='terminal'" if table == "gaps" else ""
        for category, n in db.execute(
            f"SELECT {field},count(*) FROM {table} {clause} GROUP BY {field}"
        ):
            result[name + "_" + category] = n
    result["named_control_pairs"] = count(
        db, "(SELECT DISTINCT bid,pid FROM named_controls)"
    )
    result["drain_open_exact"] = count(db, "drain_to_open WHERE distance_m<=1e-7")
    result["drain_open_unambiguous"] = count(
        db, "drain_to_open WHERE state='plan_contact'"
    )
    result["portal_common_run"] = count(db, "portals WHERE shared_m>=1")
    result["pw_basin_terminals"] = count(
        db, "drain_to_basin WHERE state='terminal_contact'"
    )
    return result


def common_run(a, b, point):
    """Exact common line starting at this endpoint, without any buffer."""
    import shapely as sh

    hit = a.intersection(b)
    if hit.length == 0:
        return 0.0
    return max(
        (
            part.length
            for part in sh.get_parts(sh.line_merge(hit))
            if part.covers(sh.Point(point))
        ),
        default=0.0,
    )


def portals(db, traces):
    """Physical plan coincidences. Never install a second conduit on a
    common alignment or turn a width overlap into an outfall.
    """
    by_id = {t.pid: t for t in traces}
    for pid, pn, regional, cn, opened, e, n in db.execute("""
        SELECT h.pid,h.node,l.enclosed_pid,l.node,l.open_pid,p.utm_e,p.utm_n
        FROM drain_to_open h JOIN nodes p ON p.id=h.node
        JOIN nodes c ON c.src='C' AND c.utm_e=p.utm_e AND c.utm_n=p.utm_n
        JOIN open_links l ON l.node=c.id AND l.open_pid=h.target_pid
        WHERE h.geometry='shared_endpoint' AND p.degree=1
    """):
        a, b = by_id[pid].geom, by_id[regional].geom
        run = common_run(a, b, (e, n))
        basis = (
            "same_trace"
            if a.equals(b)
            else "shared_run"
            if run >= 1
            else "shared_point_only"
        )
        db.execute(
            "INSERT INTO portals VALUES(?,?,?,?,?,?,?)",
            (pid, pn, regional, cn, opened, run, basis),
        )


NOTES = {
    "scope": "Clark County. Local numbered ArcGIS pages only. R-tree and geometry coordinates are EPSG 32611 metres. Geometry exported to two decimal places. Precision is not survey accuracy. No collection date is inferred from completion dates.",
    "identity": "B, C and P followed by a colon and source OBJECTID identify basins, regional lines and public works drains respectively. IDs are edition-specific. Pid is OBJECTID times 10000 plus zero-based part, plus 1000000000 for P. Node key is inventory letter and integer easting and northing in centimetres. Numeric node, edge and component IDs are snapshot-local.",
    "screen": "Only COM with existing MPU code E, or PW STATUS_BLT 1 Existing. All other records are listed in exclusions. Missing paths have an explicit gap. Preserve each part independently.",
    "classification": "PW codes come from county domains. Regional FACTYPE has no coded domain in these exports. Classes use the recorded descriptions and type families. Visibility open means a potential exposed channel. Underground means enclosed conveyance including boxes and culverts. Actual cover and invert depths are unknown. Structures have no automatic surface. Context, levees, floodway outlines, bank work and untyped traces cannot conduct in the graph.",
    "units": "Raw facility JSON retains the survey attributes. W_FT, D_H_FT, LENGTH_FT, SLOPE_FTFT and ACRE_FT keep original units. Zeros can mean unspecified. No unit conversion for PW diameter, height or width without a documented unit. Never use these as measured water level, discharge, surface width or direction.",
    "topology": "Undirected within each source. Join exact original endpoints to endpoints or to original interior vertices. An interior-interior crossing does not connect. No cross-source graph joins or nearest snaps. Adjacency gives both directions. Step +1 follows original vertex order. Edges reference inclusive first_vertex through last_vertex of parts.wkt. Original order and positive slope do not establish downstream direction.",
    "parts": "Only status graph supplies edges. Hold traces shorter than 0.1 m, loops, nonsimple paths, same-source duplicates, contained overlaps and conflicting partial overlaps. Retain full geometry. A nonlinear or overlapping source line is a review item. Node degree counts incident edges. Branches have degree above two.",
    "gaps": "Every terminal has one terminal gap, even a named basin control. Other gaps record unusable evidence. An unmatched end can be a real inlet, outlet, incomplete mapping or the edge of coverage. No invented link, dam, loss or boundary discharge.",
    "contacts": "Contacts have no edges. Plan contact is an unambiguous coincident point only. Continuing nodes, alignment and multiple targets need review. Rounding candidates within 0.015 m and other offsets up to 2 m are held. PW terminal scans also retain open-channel width context within half W_FT capped at 25 m. Width alone never confirms a bank connection. Chainage is along the target source part from vertex zero.",
    "overlaps": "Same-source exact duplicate and contained traces retain only one alignment. Partial shared traces are held. Cross-inventory shared lines or alignment reviews remain in separate networks. Alignment flags use 0.25 m around a line over 12 m or at least 70 percent of the shorter line and at least 2 m. Never add capacities across inventories. Crossings has unjoined interior point intersections.",
    "portals": "Open_links are same-source exact node transitions. Drain_to_open is cross-source evidence. Portals trace a PW terminal to a coincident regional open and enclosed pair. Shared_m measures only the exact common run at that point. Shared_point_only is held. Even identical alignments may disagree in shape or barrel count. Never treat duplicate inventory descriptions as two discharges.",
    "storage": "Basins keep all polygon components and holes. Basin_links tip 0 is the first vertex, 1 the last, -1 an interior crossing only. Boundary_m is distance to the ring, distance_m to the polygon. Interior endpoints require review when a line continues. Exterior offsets up to 5 m are review only. Terminal_contact is endpoint containment, never proof of discharge or direction.",
    "controls": "Named_controls requires explicit OUTLET or SPILLWAY text, matching regional system and watershed, and an endpoint on or inside one basin. Group by bid and pid before counting controls because both ends can lie inside. No capacities or graph edges are manufactured at basins.",
    "use": "Use lines with part_spatial, basins with basin_spatial and nodes with node_spatial. Bounds are conservative. Verify actual intersection. Component_open and component_access summarize possible undirected connectivity. A connected component is not a hydraulic catchment. Read summary for exact counts.",
}


def verify(db, full=True):
    require(db.execute("PRAGMA quick_check").fetchone() == ("ok",), "SQLite check")
    require(
        not db.execute("PRAGMA foreign_key_check").fetchone(), "foreign key failure"
    )
    for table in ("node_spatial", "part_spatial", "basin_spatial"):
        require(
            db.execute("SELECT rtreecheck(?)", (table,)).fetchone() == ("ok",), table
        )
    for layer, (n, k, _) in PINS.items():
        require(
            count(db, "facilities WHERE layer='" + layer + "'") == k,
            "completed " + layer,
        )
        require(
            count(db, "exclusions WHERE layer='" + layer + "'") == n - k,
            "excluded " + layer,
        )
    checks = [
        (
            "SELECT 1 FROM edges e JOIN parts p USING(pid) JOIN nodes x ON e.a=x.id JOIN nodes y ON e.b=y.id "
            "WHERE x.src!=y.src OR x.src!=substr(p.facility_key,1,1) OR p.status!='graph' OR "
            "e.component!=x.component OR e.component!=y.component OR first_vertex<0 OR last_vertex>=vertex_count"
        ),
        "SELECT 1 FROM nodes n WHERE n.degree!=(SELECT count(*) FROM adjacency a WHERE a.node=n.id)",
        "SELECT 1 FROM nodes n WHERE n.degree=1 AND 1!=(SELECT count(*) FROM gaps g WHERE g.node=n.id)",
        (
            "SELECT 1 FROM parts p LEFT JOIN edges e USING(pid) WHERE p.status='graph' GROUP BY p.pid "
            "HAVING count(e.id)=0 OR abs(sum(e.length_m)-p.length_m)>0.00001"
        ),
        (
            "SELECT 1 FROM basin_links WHERE state='named_control' AND "
            "(context!='same_system' OR role='undirected' OR distance_m>0 OR node IS NULL)"
        ),
        "SELECT 1 FROM contacts WHERE state='plan_contact' AND (alignment_risk OR distance_m>1e-7)",
        (
            "SELECT 1 FROM portals h JOIN nodes x ON x.id=h.drain_node JOIN nodes y ON y.id=h.regional_node "
            "WHERE x.src!='P' OR y.src!='C' OR x.utm_e!=y.utm_e OR x.utm_n!=y.utm_n"
        ),
        (
            "SELECT 1 FROM parts WHERE status='graph' AND facility_key IN "
            "(SELECT key FROM facilities WHERE network_type=0)"
        ),
    ]
    for sql in checks:
        require(not db.execute(sql + " LIMIT 1").fetchone(), "integrity failure " + sql)
    if full:
        import shapely as sh

        for wkt, s, e, x, y, u, v, length in db.execute("""
            SELECT p.wkt,first_vertex,last_vertex,j.utm_e,j.utm_n,k.utm_e,k.utm_n,e.length_m
            FROM edges e JOIN nodes j ON j.id=e.a JOIN nodes k ON k.id=e.b JOIN parts p USING(pid)
        """):
            pts = sh.from_wkt(wkt).coords[s : e + 1]
            require(pts[0] == (x, y) and pts[-1] == (u, v), "moved endpoint")
            require(
                abs(sum(math.dist(a, b) for a, b in itertools.pairwise(pts)) - length)
                < 1e-6,
                "incorrect length",
            )
    totals = summarize(db)
    require(dict(db.execute("SELECT * FROM summary")) == totals, "summary mismatch")
    return totals


def reader(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.executescript(
        "PRAGMA query_only=ON; PRAGMA cache_size=-8192; PRAGMA temp_store=MEMORY;"
    )
    require(
        db.execute("PRAGMA user_version").fetchone()[0] == 1,
        "incomplete drainage database",
    )
    return db


def build(root):
    path = root / "network.sqlite"
    for layer in PINS:
        validate(root, layer)
    # Exclusively reserve this new private output. Do not overwrite an
    # existing edition or create an external journal or temporary geometry.
    with path.open("xb"):
        pass
    db = sqlite3.connect(path)
    try:
        db.executescript(
            "PRAGMA journal_mode=OFF; PRAGMA temp_store=MEMORY; PRAGMA mmap_size=0;"
            "PRAGMA cache_size=-12288; PRAGMA foreign_keys=ON; BEGIN;" + SCHEMA
        )
        db.executemany("INSERT INTO contract VALUES(?,?)", sorted(NOTES.items()))
        traces, basins = load(root, db)
        pairs = overlaps(db, traces)
        flagged = {pid for pair in pairs for pid in pair}
        index, degree = graph(db, traces)
        print("Plan graph", len(index), "nodes", peak(), flush=True)
        for statement in VIEWS.split(";"):
            if statement.strip():
                db.execute(statement)
        basin_contacts(db, traces, basins, index, degree, flagged)
        contacts(db, traces, index, degree, flagged)
        portals(db, traces)
        terminal_gaps(db)
        del traces, basins, index, degree
        db.executemany("INSERT INTO summary VALUES(?,?)", sorted(summarize(db).items()))
        result = verify(db)
        db.execute("PRAGMA user_version=1")
        db.commit()
    except BaseException:
        db.close()
        path.unlink(missing_ok=True)
        raise
    db.close()
    print(path.stat().st_size, "bytes", peak())
    return result


def main():
    limits()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        for layer in PINS:
            validate(args.folder, layer)
        db = reader(args.folder / "network.sqlite")
        result = verify(db)
        db.close()
    else:
        result = build(args.folder)
    print(compact(result))


if __name__ == "__main__":
    main()
