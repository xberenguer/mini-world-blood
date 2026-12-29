"""Select a single age-bounded MRMS and GOES-West observation from public NOAA S3."""
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).with_name("mojave_events.txt")
DIGEST = "63497a8da47cbe8f51c21ab61e7d8ba74ad64bc27e96491698c1a9f12d0ef3a2"
RADAR = ("PrecipRate_00.00", "MergedReflectivityQCComposite_00.50")
CLOUD = ("ACMC", "CODC", "ACHA2KMC")
SERVERS = ("https://noaa-mrms-pds.s3.amazonaws.com/", "https://noaa-goes18.s3.amazonaws.com/")
RADAR_TTL, CLOUD_TTL = 600, 1200
UTC = timezone.utc


@dataclass(frozen=True)
class Source:
    slot: int
    key: str
    size: int
    observed: int          # Whole UNIX seconds, using scan end for GOES
    arrival: int           # Archive Last-Modified, never the local download time
    scan: str = ""         # Exact tenths-of-second scan interval
    sha: str = ""

    def __post_init__(self):
        if not 0 < self.observed <= self.arrival < 2**32:
            raise ValueError("Impossible NOAA observation or publication time")

    @property
    def name(self):
        return self.key.rsplit("/", 1)[-1]

    def available(self, when, published):
        age = when-self.observed
        limit = RADAR_TTL if self.slot < 2 else CLOUD_TTL
        future = self.scan and age == 0 and self.scan[-1] != "0"
        return 0 <= age <= limit and not future and (not published or self.arrival <= when)


def parse(key, size, arrival, sha=""):
    if not 0 < size <= 16 << 20 or (sha and not re.fullmatch("[0-9a-f]{64}", sha)):
        raise ValueError("Unexpected NOAA object size or digest")
    for i, product in enumerate(RADAR):
        pattern = rf"CONUS/{re.escape(product)}/(\d{{8}})/MRMS_{re.escape(product)}_\1-(\d{{6}})\.grib2\.gz"
        match = re.fullmatch(pattern, key)
        if match:
            when = datetime.strptime("".join(match.groups()), "%Y%m%d%H%M%S").replace(tzinfo=UTC)
            return Source(i, key, size, int(when.timestamp()), arrival, sha=sha)
    match = re.fullmatch(r"ABI-L2-(ACMC|CODC|ACHA2KMC)/(\d{4}/\d{3}/\d{2})/"
                         r"OR_ABI-L2-\1-M6_G18_s(\d{14})_e(\d{14})_c(\d{14})\.nc", key)
    if not match:
        raise ValueError("Unknown satellite, product or key")
    product, prefix, start, end, created = match.groups()
    if not start.startswith(prefix.replace("/", "")) or not start < end <= created:
        raise ValueError("Incorrect GOES scan interval")
    stamps = (start, end, created)
    parsed = [datetime.strptime(stamp[:-1], "%Y%j%H%M%S").replace(tzinfo=UTC) for stamp in stamps]
    if any(t.strftime("%Y%j%H%M%S") != stamp[:-1] for t, stamp in zip(parsed, stamps)):
        raise ValueError("Invalid GOES date")
    first, when, _ = parsed
    if (when-first).total_seconds() > 300:
        raise ValueError("Unexpected GOES scan duration")
    return Source(2+CLOUD.index(product), key, size, int(when.timestamp()),
                  arrival, start+"-"+end, sha)


def inventory():
    data = FIXTURES.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected weather inventory")
    return data.decode("ascii").splitlines()


def replay_times():
    return sorted({int(row.split()[1]) for row in inventory() if row.startswith("observed ")})


def pinned(when, published=False):
    found = []
    for line in inventory():
        if line.startswith("#") or not line:
            continue
        mode, stamp, arrival, size, digest, key = line.split()
        if int(stamp) == when and mode == ("published" if published else "observed"):
            found.append(parse(key, int(size), int(arrival), digest))
    return found


def read(url, maximum):
    request = Request(url, headers={"User-Agent": "Mini World regional weather/1.0",
                                    "Accept-Encoding": "identity"})
    with urlopen(request, timeout=35) as response:
        data = response.read(maximum+1)
        if response.status != 200 or len(data) > maximum:
            raise ValueError("Unexpected or oversized NOAA response")
        return data, response.headers.get("Last-Modified")


def catalogue(when):
    """One bounded list per product and affected UTC day or hour, including rollovers."""
    for slot, name in enumerate(RADAR+CLOUD):
        radar = slot < 2
        start = when-(RADAR_TTL if radar else CLOUD_TTL+300)
        span = 86400 if radar else 3600
        for step in range(start//span, when//span+1):
            date = datetime.fromtimestamp(max(start, step*span), UTC)
            if radar:
                prefix = f"CONUS/{name}/{date:%Y%m%d}/"
                params = {"start-after": prefix+f"MRMS_{name}_{date:%Y%m%d-%H%M%S}"}
            else:
                prefix = f"ABI-L2-{name}/{date:%Y/%j/%H}/"
                params = {}
            params.update({"list-type": 2, "prefix": prefix, "max-keys": 32})
            body, _ = read(SERVERS[0 if radar else 1]+"?"+urlencode(params), 1 << 18)
            doc = ElementTree.fromstring(body)
            for row in doc.findall("{*}Contents"):
                key = row.findtext("{*}Key")
                if not key.startswith(prefix):
                    raise ValueError("Unexpected NOAA catalogue result")
                # An hourly GOES listing can include mode 4 scans, even
                # ones starting later than the requested instant. This
                # decoder only supports mode 6. Ignore the known alternate
                # mode without relaxing parse() for inputs we actually use.
                if not radar and key.startswith(prefix+f"OR_ABI-L2-{name}-M4_G18_s"):
                    continue
                arrival = datetime.fromisoformat(row.findtext("{*}LastModified").replace("Z", "+00:00"))
                yield parse(key, int(row.findtext("{*}Size")), int(arrival.timestamp()))


def select(sources, when, published):
    chosen, scans = {}, {}
    for item in sources:
        if not item.available(when, published):
            continue
        group = chosen if item.slot < 2 else scans.setdefault(item.scan, {})
        prev = group.get(item.slot)
        if prev is None or (item.observed, item.arrival) > (prev.observed, prev.arrival):
            group[item.slot] = item
    # Prefer a complete scene. Never attach optical depth or tops to a different mask.
    scenes = [scene for scene in scans.values() if 2 in scene]
    if scenes:
        chosen.update(max(scenes, key=lambda scene: (len(scene), scene[2].observed)))
    return dict(sorted(chosen.items()))


def outside(path):
    if path.is_symlink() or path.resolve().is_relative_to(ROOT):
        raise ValueError("Keep weather data outside the checkout")


def obtain(item, cache=None, offline=False):
    """Only explicit caches hold raw observations. Downloaded bytes are never replaced."""
    path = cache/item.name if cache else None
    cached = path is not None and (path.exists() or path.is_symlink())
    if cached and (path.is_symlink() or not path.is_file() or path.stat().st_size != item.size):
        raise ValueError(f"Wrong cached file for {item.name}")
    if cached and item.sha:
        data = path.read_bytes()
    else:
        if offline:
            raise ValueError(f"Missing cached file for {item.name}")
        data, modified = read(SERVERS[item.slot >= 2]+item.key, item.size)
        if cached and path.read_bytes() != data:
            raise ValueError(f"Unexpected unpinned cache contents for {item.name}")
        if not modified or int(parsedate_to_datetime(modified).timestamp()) != item.arrival:
            raise ValueError(f"Changed publication time for {item.name}")
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != item.size or (item.sha and item.sha != digest):
        raise ValueError(f"Unexpected NOAA object for {item.name}")
    if path and not path.exists():
        outside(cache)
        cache.mkdir(exist_ok=True, parents=True)
        with tempfile.NamedTemporaryFile(dir=cache) as tmp:
            tmp.write(data)
            tmp.flush()
            os.link(tmp.name, path)
    print(item.observed, item.arrival, item.size, digest, item.key, flush=True)
    return data
