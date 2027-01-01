"""Offline site and way reader. © OpenStreetMap contributors, ODbL 1.0.

The two PBFs are independent snapshots. Select the entire registered
Vegas ridge or the LA survey rectangle. Never move a point to a road.
"""
from array import array
from bisect import bisect_left
import csv
import hashlib
import os
import sys

VEGAS = (124670407, "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25",
         "2026-12-26T21:21:21Z")
LA = (675382072, "451d2e4211704b0dfb1c96f32ff5644d058a50e24e2f447eec11bd0c3de0dd8f",
      "2026-12-28T21:21:02Z")
PINS = {"vegas": VEGAS, "la": LA}
REGISTER = {"fuel.csv": "55b0e3742ad831b4f9e72c9165e3c8d29fbe682be717581be8c14ce45024dc51",
            "fuel_raw.csv": "9fa287a9ffe6163b7ec5fc886e945a2a6a788f4f7d532cce90dfdb6717371f0a"}
LIFE = ("disused", "abandoned", "demolished", "removed", "razed", "destroyed",
        "construction", "proposed", "closed", "historic", "vacant", "was", "former")
KINDS = ("fuel", "charging_station", "charging_point", "charge_point", "fuel_pump",
         "gas_pump", "bicycle_charging_station", "vehicle_charging_station")
SOCKETS = ("type1", "type1_combo", "type2", "type2_combo", "type2_cable", "chademo",
           "ccs", "ccs1", "ccs2", "j1772", "tesla_supercharger", "tesla_destination",
           "tesla", "nacs", "schuko", "nema_5_15", "nema_14_50", "type1_cable", "pantograph",
           "tesla_standard", "tesla_roadster", "nema_5_20")
FUELS = ("diesel", "octane_87", "octane_89", "octane_91", "unleaded", "gasoline", "lpg",
         "cng", "lng", "hydrogen", "electricity", "adblue", "def", "e85", "biodiesel")
KEYS = ("amenity", "man_made", "parking_space", "charging_station", "charge_point", "socket",
        "fuel", "fuel_pump", "charging_station:output", "charging_station:capacity", "site",
        "adblue", "def", "fuel:DEF", "fuel:AdBlue", "fuel:diesel_exhaust_fluid",
        *("socket:"+s for s in SOCKETS), *("fuel:"+s for s in FUELS),
        *(s+":amenity" for s in LIFE), *(s+":man_made" for s in LIFE))
SERVICE = (("highway", "service"), ("service", "parking_aisle"), ("service", "driveway"),
           ("service", "drive-through"), ("service", "drive_through"), ("service", "driveway_link"))


def limit():
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                "BLIS_NUM_THREADS", "OMP_NUM_THREADS", "OSMIUM_POOL_THREADS"):
        os.environ[key] = "1"
    os.environ["OSMIUM_USE_POOL_THREADS_FOR_PBF_PARSING"] = "false"
    for name in ("INPUT", "OSMDATA", "WORK"):
        os.environ["OSMIUM_MAX_"+name+"_QUEUE_SIZE"] = "2"
    os.environ["PROJ_NETWORK"] = "OFF"
    os.umask(0o077)
    if sys.platform.startswith("linux"):
        import resource
        if os.environ.get("MALLOC_ARENA_MAX") != "1":
            os.environ["MALLOC_ARENA_MAX"] = "1"
            os.execv(sys.executable, sys.orig_argv)
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
        os.nice(max(0, 15-os.nice(0)))
        old, hard = resource.getrlimit(resource.RLIMIT_AS)
        cap = 584_000_000
        resource.setrlimit(resource.RLIMIT_AS, (cap if old == -1 else min(old, cap), hard))


def memory_check():
    if sys.platform == "linux":
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    peak = int(line.split()[1])
                    if peak*1024 >= 580_000_000:
                        raise MemoryError("approaching resident memory limit")
                    return peak
    return None


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify(city, path):
    import osmium as o
    size, sha, stamp = PINS[city]
    if path.stat().st_size != size or digest(path) != sha:
        raise ValueError("Wrong PBF for "+city)
    pool = o.io.ThreadPool(1)
    with o.io.Reader(path, o.osm.NOTHING, thread_pool=pool) as r:
        if r.header().get("osmosis_replication_timestamp") != stamp:
            raise ValueError("Mismatched timestamp")
    return pool


def registry(root):
    tables = []
    for file, sha in REGISTER.items():
        path = root/file
        if digest(path) != sha:
            raise ValueError("Wrong registered inventory "+file)
        with path.open(encoding="utf-8") as src:
            tables.append({r["osm"]: r for r in csv.DictReader(src)})
    normal, raw = tables
    if len(raw) != 624 or len(normal) != 606 or not normal.keys() <= raw.keys():
        raise ValueError("Incomplete Nevada fuel inventory")
    return normal, raw


def kind(t):
    for prefix in ("", *(s+":" for s in LIFE)):
        a = t.get(prefix+"amenity")
        if a in KINDS:
            if a in ("charging_point", "charge_point"):
                return "charge_point"
            if a in ("fuel_pump", "gas_pump"):
                return "fuel_pump"
            if a == "vehicle_charging_station":
                return "charging_station"
            return a
        m = t.get(prefix+"man_made")
        if m in ("charge_point", "charging_point", "charging_station"):
            return "charge_point" if m != "charging_station" else "charging_station"
        if m in ("fuel_pump", "gas_pump"):
            return "fuel_pump"
    if t.get("site") in ("charging_station", "fuel"):
        return t["site"]
    if t.get("parking_space") in ("charging", "charging_station", "electric_vehicle"):
        return "charging_space"
    if any(k.startswith("socket:") for k in t) or t.get("charge_point") == "yes":
        return "socket_evidence"
    if any(k.startswith("fuel:") for k in t) or any(k in t for k in ("adblue", "def")):
        return "fuel_evidence"
    if t.get("charging_station") == "yes" or t.get("charging_station:output"):
        return "charge_evidence"
    return ""


def select(pbf, pool):
    """Gather explicit station features, equipment and relation members."""
    import osmium as o
    features, ways, members = {}, {}, set()
    ids = set()
    for obj in o.FileProcessor(pbf, o.osm.OBJECT, thread_pool=pool).with_filter(o.filter.KeyFilter(*KEYS)):
        tags = dict(obj.tags)
        label = kind(tags)
        if not label:
            continue
        uid = obj.type_str()+str(obj.id)
        row = dict(object_id=uid, version=obj.version, kind=label, tags=tags)
        features[uid] = row
        if obj.is_node():
            row["ll"] = (obj.location.lon, obj.location.lat)
        elif obj.is_way():
            path = [p.ref for p in obj.nodes]
            ways[uid] = path
            ids.update(path)
        else:
            parts = [(m.type+str(m.ref), m.role) for m in obj.members]
            row["members"] = parts
            members.update(k for k, _ in parts if k.startswith("w"))
            ids.update(int(k[1:]) for k, _ in parts if k.startswith("n"))
    needed = {int(k[1:]) for k in members - ways.keys()}
    if needed:
        for w in o.FileProcessor(pbf, o.osm.WAY, thread_pool=pool):
            if w.id in needed:
                path = [n.ref for n in w.nodes]
                ways["w"+str(w.id)] = path
                ids.update(path)
    return features, ways, ids


def services(pbf, pool):
    import osmium as o
    return o.FileProcessor(pbf, o.osm.WAY, thread_pool=pool).with_filter(o.filter.TagFilter(*SERVICE))


def service_ids(pbf, pool):
    ids = array("Q")
    total = 0
    for w in services(pbf, pool):
        if w.tags.get("area") == "yes" or not w.tags.get("highway"):
            continue
        total += 1
        ids.extend(p.ref for p in w.nodes)
    return total, ids


class Controls:
    """Repeated tags such as stop signs use a shared table."""
    def __init__(self):
        self.keys = array("Q")
        self.values = array("I")
        self.tags = []
        self.index = {}

    def add(self, k, tags):
        key = tuple(sorted(tags.items()))
        if key not in self.index:
            self.index[key] = len(self.tags)
            self.tags.append(tags)
        self.keys.append(k)
        self.values.append(self.index[key])

    def get(self, k):
        i = bisect_left(self.keys, k)
        if i < len(self.keys) and self.keys[i] == k:
            return self.tags[self.values[i]]
        return None


def coordinates(pbf, pool, requested, ids):
    """Pack only wanted nodes. Avoid a dense index on billion-scale IDs.

    The sorted PBF visits each node once. Duplicate references share the
    leftmost slot. Numeric arrays scale with service ways, never the full
    statewide OSM ID range. Keep the original signed 1e-7 degree integers.
    """
    import numpy as np
    import osmium as o
    requested.extend(sorted(ids))
    keys = np.frombuffer(requested, dtype=np.uint64)
    keys.sort()
    size = len(requested)
    xy = array("i", [0])*(2*size)
    positions = {}
    controls = Controls()
    index = 0
    target = requested[0]
    for n in o.FileProcessor(pbf, o.osm.NODE, thread_pool=pool):
        k = n.id
        if k < target:
            continue
        while target < k and index+1 < size:
            index += 1
            target = requested[index]
        if k != target:
            continue
        point = n.location
        xy[2*index] = point.x
        xy[2*index+1] = point.y
        if k in ids:
            positions[k] = (point.lon, point.lat)
        if len(n.tags) and (any(a in n.tags for a in ("barrier", "access", "motor_vehicle",
                                                      "vehicle", "traffic_calming")) or
                            n.tags.get("highway") in ("stop", "give_way", "traffic_signals", "crossing")):
            t = {a: b for a, b in n.tags if a.split(":")[0] in (
                "barrier", "access", "motor_vehicle", "vehicle", "traffic_calming", "highway",
                "locked", "maxheight", "maxwidth", "oneway", "restriction", "direction")}
            if t:
                controls.add(k, t)
                if len(controls.keys) % 8192 == 0:
                    memory_check()
        while index < size and requested[index] == k:
            index += 1
        if index >= size:
            break
        target = requested[index]
    memory_check()
    return keys, np.frombuffer(xy, dtype=np.int32).reshape(-1, 2), positions, controls
