"""Validate source identity, signed coverage and the reviewed ledger edition."""
from collections import Counter
from contextlib import closing, contextmanager
import csv
from hashlib import sha256
import json
import re
import sqlite3

from . import verify
from .census import validate
from .owner_geometry import MIN_METRES, delta
from .owner_replay import TARGET, city, net, track

HEADER = ("way_id", "seq", "mask", "held", "notes")
APPROVED_ACCESS = ("open", "permissive", "destination")
EXPECTED = "5f31b943e33cbfc5828e4349505fc81fe78af419df0e616742d406f6b22ff823"
ENTRY = re.compile(r"([+-])F(\d+):(\d+)-(\d+)(/edgefit)?@([0-9.,]+)(/visits)?")


@contextmanager
def database(path):
    """One transaction binds source verification and all subsequent reads."""
    source = path.resolve(strict=True)
    if any(source.with_name(source.name + s).exists() for s in ("-wal", "-journal")):
        raise ValueError("use a finalized census without a journal or WAL")
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        for setting in ("query_only=ON", "cache_size=-12288", "threads=0", "mmap_size=0",
                        "temp_store=MEMORY"):
            db.execute("PRAGMA " + setting)
        db.execute("BEGIN")
        validate(db)
        if verify.fingerprint(db) != verify.EXPECTED:
            raise ValueError("unexpected census contents")
        yield db


def targets(db):
    sql = """SELECT id,highway,rank,tags,access,dirs,node_count
             FROM ways NOT INDEXED WHERE highway IN (?,?,?) ORDER BY id"""
    for wid, highway, rank, raw, access, dirs, size in db.execute(sql, TARGET):
        if rank != 1:
            raise ValueError("target outside rank 1")
        tags = json.loads(raw)
        reserved = net.keys(tags)[1] in city.OWNED or wid in city.TURN_EXIT
        yield wid, highway, tags, access, dirs, size, reserved


def missing_side(tags, dirs, mask):
    """Reason for a strictly partial direction mask. Never an allocation."""
    if mask & ~dirs or not 0 <= mask <= 3 or not 0 <= dirs <= 3:
        raise ValueError("owner direction outside census scope")
    if not mask or mask == dirs:
        return None
    sign = 1 if (dirs & ~mask) == 1 else -1
    side = "forward" if sign > 0 else "backward"
    arrows = tags.get("turn:lanes:" + side, "")
    lanes, _ = net.lanes(tags, sign, False, 1)
    if arrows and not lanes and all(a in ("left", "right") for a in arrows.split("|")):
        return sign, "turn-only"
    return sign, "unresolved"


def valid_spans(text):
    spans = [tuple(map(float, item.split(".."))) for item in text.split(",")]
    if not all(0 <= a < b <= 1 for a, b in spans):
        raise ValueError("incorrect link fraction")
    if not all(left[1] < right[0] for left, right in zip(spans, spans[1:])):
        raise ValueError("overlapping fractions")
    return spans


def verify_bits(pack, inactive, mask, held, notes, a, b, bridge):
    direction = delta(a, b)
    seen = 0
    for text in notes.split("|"):
        hit = ENTRY.fullmatch(text)
        if not hit:
            if not held or text.startswith(("+F", "-F")):
                raise ValueError("unheld exception or malformed proof")
            continue
        bit = 1 if hit[1] == "+" else 2
        rid, lo, hi = map(int, hit.group(2, 3, 4))
        points = pack.path(rid)
        spans = valid_spans(hit[6])
        if not 0 <= lo < hi < len(points) or (not held and spans != [(0., 1.)]):
            raise ValueError("broken route span")
        distance = abs(direction) * sum(v-u for u, v in spans)
        if not mask & bit:
            if not held or (distance > MIN_METRES + 1e-6 and rid not in inactive):
                raise ValueError("missing active bit")
            continue
        if seen & bit or rid in inactive or distance <= MIN_METRES or not pack.scheduled(rid):
            raise ValueError("invalid active bit")
        seen |= bit
        if any(p[4] & 1 or bool(p[4] & 2) != bridge for p in points[lo:hi]):
            raise ValueError("reserved or conflicting grade")
        p, q = (points[lo], points[hi]) if bit == 1 else (points[hi], points[lo])
        if (delta(p, q)*direction.conjugate()).real <= 0:
            raise ValueError("opposed geometry")
        if max(abs(delta(a, p)), abs(delta(b, q))) > 1.55:
            raise ValueError("outside curve fit and grid tolerance")
    if seen != mask:
        raise ValueError("unproved owner bit")


def verify_table(db, pack, inactive, path):
    """Check independently in source sequence order, including required holds."""
    count = Counter()
    partial_ways, nodes = set(), set()
    partial_length = 0.
    with path.open("r", encoding="ascii", newline="") as f:
        rows = csv.reader(f, delimiter="\t")
        if tuple(next(rows, ())) != HEADER:
            raise ValueError("incorrect header")
        row = next(rows, None)
        for wid, _, tags, access, dirs, n, reserved in targets(db):
            count["ways"] += 1
            count["chords"] += n - 1
            if not row or int(row[0]) != wid:
                if reserved:
                    raise ValueError("omitted reservation")
                continue
            points = track(db, wid)
            seen, last = 0, -1
            bridge = tags.get("bridge", "no") not in ("no", "false", "0")
            while row and int(row[0]) == wid:
                _, seq, bits, stop, notes = row
                i, mask, held = int(seq), int(bits), int(stop)
                if not (last < i < n-1 and held in (0, 1) and (mask or held)):
                    raise ValueError("invalid, empty or repeated edge")
                if reserved and (not held or "city-reserved" not in notes.split("|")):
                    raise ValueError("missing city reservation")
                if mask and access not in APPROVED_ACCESS:
                    raise ValueError("invalid access")
                count["held_without_mask"] += bool(held and not mask)
                count["held_scope_difference"] += bool(held and mask != dirs)
                if missing_side(tags, dirs, mask) and not held:
                    count["partial_directions"] += 1
                    partial_ways.add(wid)
                    nodes.update((points[i][0], points[i+1][0]))
                    partial_length += abs(delta(points[i][1:], points[i+1][1:]))
                verify_bits(pack, inactive, mask, held, notes,
                            points[i][1:], points[i+1][1:], bridge)
                last = i
                seen += 1
                count["written"] += 1
                count["active_bits"] += mask.bit_count()
                count["held"] += held
                row = next(rows, None)
            if reserved and seen != n - 1:
                raise ValueError("incomplete city reservation")
        if row:
            raise ValueError("unmatched records")
    # Count relation references, not applicable prohibitions. A via-way
    # restriction needs the entire incoming and outgoing route to decide.
    count["partial_ways"] = len(partial_ways)
    count["partial_metres"] = round(partial_length, 3)
    count["partial_passages"] = sum(
        db.execute("SELECT 1 FROM passage WHERE node_id=?", (n,)).fetchone() is not None
        for n in nodes)
    count["partial_turn_relations"] = sum(
        any(kind == "w" and wid in partial_ways for _, kind, wid in json.loads(raw))
        for raw, in db.execute("SELECT members FROM turns"))
    digest = sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(262144), b""):
            digest.update(data)
    if digest.hexdigest() != EXPECTED:
        raise ValueError("ledger differs from reviewed edition")
    return dict(count)
