"""Optional Linux picker action. One private, aggregate Las Vegas snapshot on click.

No renderer input, track history, URLs in the mailbox, account, ambient proxy,
API credential, automatic retry or per-aircraft query. See docs/OBSERVATIONS.md.
"""
import email.utils
import fcntl
import http.client
import json
import math
import os
from pathlib import Path
import ssl
import stat
import struct
import time
import zlib

_HOST = "api.adsb.lol"
_RADIUS_NM = 14
_POINT = f"/v2/point/36.08/-115.15/{_RADIUS_NM}"
_CIRCLE_H = math.sin(_RADIUS_NM * 1852 / 12742000) ** 2
_DAY = 86400000
_GAP = 210000
_CAP = 420
_MAX = 262142  # Smaller native host body limit, after the Linux sink's two spare bytes.
_NAME = "adsblol-budget.v1"
# UTC and CLOCK_BOOTTIME at reservation, block duration, attempts in UTC day.
_RECORD = struct.Struct(">4sQQQI")
_LIMIT = 10**15
_FLAGS = os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
_UNAVAILABLE = ("Check unavailable", 0, 0)


def _state():
    # Releases/<version>/vegas_air.py, including the Current symlink.
    release = Path(__file__).resolve().parent
    if release.parent.name != "Releases":
        raise ValueError
    return release.parent.parent / "State"


def _private(fd, directory=False):
    s = os.fstat(fd)
    if s.st_uid != os.getuid() or s.st_mode & 0o077:
        raise ValueError
    if directory:
        if not stat.S_ISDIR(s.st_mode):
            raise ValueError
    elif not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
        raise ValueError


def _open_budget(directory):
    _private(directory, True)
    marker = os.open("LIVING-VEGAS", _FLAGS | os.O_RDONLY, dir_fd=directory)
    try:
        _private(marker)
        if os.read(marker, 64) != b"personal-strip-v1\n":
            raise ValueError
    finally:
        os.close(marker)
    flags = _FLAGS | os.O_RDWR
    try:
        return os.open(_NAME, flags | os.O_EXCL | os.O_CREAT, 0o600, dir_fd=directory), True
    except FileExistsError:
        return os.open(_NAME, flags, dir_fd=directory), False


def _clocks():
    return time.time_ns() // 1000000, time.clock_gettime_ns(time.CLOCK_BOOTTIME) // 1000000


def _charge(directory, fd, wall, boot, hold, used):
    record = _RECORD.pack(b"VAB1", wall, boot, hold, used)
    raw = record + zlib.crc32(record).to_bytes(4, "big")
    if os.pwrite(fd, raw, 0) != len(raw):
        raise OSError
    os.fsync(fd)
    os.fsync(directory)


def _quota(raw, now, boot):
    if len(raw) != _RECORD.size + 4 or zlib.crc32(raw[:-4]) != int.from_bytes(raw[-4:], "big"):
        raise ValueError
    magic, last, previous, hold, used = _RECORD.unpack(raw[:-4])
    if (magic != b"VAB1" or not 0 < last <= _LIMIT or not 0 <= previous <= _LIMIT
            or not _GAP <= hold <= _LIMIT or not 1 <= used <= _CAP):
        raise ValueError
    # No burst on a wall-clock change, a reboot or a UTC day boundary.
    elapsed = boot - previous if boot >= previous else boot
    wait = max(0, last + hold - now, hold - elapsed)
    if now // _DAY > last // _DAY:
        used = 0
    if used == _CAP:
        wait = max(wait, (last // _DAY + 1) * _DAY - now)
    return used, wait


def _wait(code, header, now):
    minimum = _DAY if 400 <= code < 500 else _GAP
    if not header:
        return minimum
    try:
        if header.isascii() and header.isdigit():
            seconds = int(header) if len(header) < 13 else _LIMIT
            delay = seconds * 1000
        else:
            at = email.utils.parsedate_to_datetime(header)
            if at.tzinfo is None:
                raise ValueError
            delay = math.ceil(at.timestamp() * 1000) - now
        return max(minimum, min(_LIMIT, delay))
    except (ValueError, TypeError, OverflowError, OSError):
        return _DAY


def _object(pairs):
    out = dict(pairs)
    if len(pairs) != len(out):
        raise ValueError
    return out


def _reject(_):
    raise ValueError


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _position(row):
    # OpenAPI V2Response_AcItem. Check the required shape without retaining
    # identity. Position fields can legitimately be absent or null.
    if (not isinstance(row, dict) or not isinstance(row.get("hex"), str)
            or not isinstance(row.get("type"), str) or type(row.get("messages")) is not int
            or not _number(row.get("rssi")) or not _number(row.get("seen"))):
        raise ValueError
    for field in ("mlat", "tisb"):
        fields = row.get(field)
        if not isinstance(fields, list) or not all(isinstance(v, str) for v in fields):
            raise ValueError
    lat, lon, age = (row.get(k) for k in ("lat", "lon", "seen_pos"))
    if (any(v is not None and not _number(v) for v in (lat, lon, age))
            or (lat is not None and abs(lat) > 90) or (lon is not None and abs(lon) > 180)
            or (age is not None and age < 0)):
        raise ValueError
    return lat, lon, age


# Match regional_air_civil in src/regionalairreports.blood. These are
# conservative type/category hints, never confirmation of an operator.
_CIVIL_TYPES = {
    code: category for category, codes in (
        ("A1", "C152 C172 C182 C82R SR22 DA40 DA42 P28A PA23 PA44 BE76 C208 PC12 C510 C525 BE20 B350 C25A C25B"),
        ("A2", "C25C C560 C56X C650 C680 C68A C750 E55P CL30 CL35 CL60"),
        ("A3", "A319 A19N A320 A20N A321 A21N B737 B738 B739 B37M B38M B39M"),
        ("A7", "R22 R44 R66"),
    ) for code in codes.split()
}


def _civil_position(row):
    # Same public-address and restriction checks as air_key and air_public.
    # Do not count relayed coordinates or infer a missing civil type.
    address, flags, code = row["hex"], row.get("dbFlags", 0), row.get("t")
    return (row["type"] == "adsb_icao" and type(flags) is int and flags in (0, 2)
            and len(address) == 6 and address.lower() not in ("000000", "ffffff")
            and all(c in "0123456789abcdefABCDEF" for c in address)
            and isinstance(code, str) and code in _CIVIL_TYPES
            and row.get("category") == _CIVIL_TYPES[code]
            and not any(k in ("lat", "lon") for src in ("mlat", "tisb") for k in row[src]))


def _summary(body, now):
    """Count fresh civil candidates only. No identity, history or renderer input."""
    if not 0 < len(body) <= _MAX:
        raise ValueError
    p = json.loads(body.decode("utf-8"), object_pairs_hook=_object, parse_constant=_reject)
    if not isinstance(p, dict) or p.get("msg") != "No error":
        raise ValueError
    stamp, rows = p.get("now"), p.get("ac")
    if (type(p.get("ctime")) is not int or p["ctime"] <= 0
            or type(p.get("ptime")) is not int or p["ptime"] < 0
            or type(stamp) is not int or not now - 11000 <= stamp <= now or not isinstance(rows, list)
            or len(rows) > 1024 or type(p.get("total")) is not int or len(rows) != p["total"]):
        raise ValueError
    count = 0
    for row in rows:
        lat, lon, age = _position(row)
        if lat is None or lon is None or age is None:
            continue
        if not (0 <= age <= 10 and now - stamp + 1000 * age <= 11000
                and 35.5 <= lat <= 36.6 and -115.8 <= lon <= -114.5):
            continue
        a = math.sin(math.radians(lat - 36.08) / 2)
        b = math.sin(math.radians(lon + 115.15) / 2)
        h = a*a + math.cos(math.radians(lat))*math.cos(math.radians(36.08))*b*b
        if h <= _CIRCLE_H and _civil_position(row):
            count += 1
    # None means a valid packet with no usable fix. Only [] means zero.
    return (None if rows and not count else count), stamp


def _payload(reply, start):
    declared = reply.length
    if (reply.headers.get_content_type() != "application/json"
            or reply.getheader("Content-Encoding", "identity") != "identity"
            or (declared is not None and not 0 < declared <= _MAX)):
        raise ValueError
    raw = bytearray()
    while len(raw) <= _MAX:
        chunk = reply.read1(min(16384, _MAX + 1 - len(raw)))
        if time.monotonic() - start > 10:
            raise ValueError
        if not chunk:
            break
        raw.extend(chunk)
    if len(raw) > _MAX or (declared is not None and len(raw) != declared):
        raise ValueError
    return raw


def _one(allowed):
    # Direct, normal TLS verification. No .netrc, cookies, redirects, retries
    # or key logging. Do not contact the provider after losing the live gate.
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_default_certs()
    if not allowed():
        raise ValueError
    conn = http.client.HTTPSConnection(_HOST, timeout=5, context=ctx)
    try:
        start = time.monotonic()
        conn.connect()
        if not allowed() or time.monotonic() - start > 5:
            raise ValueError
        conn.request("GET", _POINT, headers={"Accept": "application/json", "Connection": "close",
                                            "User-Agent": "LivingLasVegas/1.0 (private manual status)"})
        with conn.getresponse() as reply:
            delay = reply.getheader("Retry-After")
            if reply.status != 200:
                return reply.status, delay, b""
            try:
                return 200, delay, _payload(reply, start)
            except (ValueError, OSError, http.client.HTTPException):
                # The existing invalid-body rule will take the longer of
                # the provisional day and any received retry deadline.
                if delay:
                    return 200, delay, b""
                raise
    finally:
        conn.close()


def _attempt(directory, fd, new, allowed):
    _private(fd)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    now, boot = _clocks()
    used, wait = (0, 0) if new else _quota(os.pread(fd, _RECORD.size + 5, 0), now, boot)
    if wait:
        return "Budget paused", now + wait, 0
    # Reserve BEFORE any network I/O. A crash or ambiguous transport failure
    # leaves the conservative hold. Only a completed response can shorten it.
    _charge(directory, fd, now, boot, _DAY, used + 1)
    code, retry, body = _one(allowed)
    end, tick = _clocks()
    if end < now or tick < boot:
        raise ValueError
    delay = _wait(code, retry, end)
    used = used + 1 if end // _DAY == now // _DAY else 1
    if code != 200:
        _charge(directory, fd, end, tick, delay, used)
        return "Provider paused", end + delay, 0
    try:
        count, stamp = _summary(body, end)
    except (ValueError, OverflowError, RecursionError):
        # A malformed response must never shorten either the provisional
        # hold or a longer provider deadline. Do not report it as empty.
        delay = max(_DAY, delay)
        _charge(directory, fd, end, tick, delay, used)
        return "Check unavailable", end + delay, 0
    _charge(directory, fd, end, tick, delay, used)
    if count is None:
        label = "Positions unavailable"
    else:
        label = "1 position" if count == 1 else f"{count} positions"
    return (label, end + delay, stamp) if allowed() else _UNAVAILABLE


def snapshot(allowed):
    """Public labels and clocks only. Never expose a body, exception or path."""
    try:
        if not allowed():
            return _UNAVAILABLE
        directory = os.open(_state(), _FLAGS | os.O_DIRECTORY | os.O_RDONLY)
        try:
            fd, new = _open_budget(directory)
            try:
                return _attempt(directory, fd, new, allowed)
            finally:
                os.close(fd)
        finally:
            os.close(directory)
    except (OSError, http.client.HTTPException, ValueError, OverflowError, RecursionError, struct.error):
        return _UNAVAILABLE
