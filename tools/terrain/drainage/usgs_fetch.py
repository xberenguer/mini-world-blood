"""Optional USGS OGC v1 and NLDI capture. Nothing is fetched on import.

Capture only publicly offered USGS data. Keep content-addressed responses
and timestamps so an earlier edition can be verified and replayed offline.
"""

import datetime as dt
import gzip
import hashlib
import io
import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

OGC = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/"
NLDI = "https://api.water.usgs.gov/nldi/linked-data/nwissite/"
ZONE = ZoneInfo("America/Los_Angeles")
HUC = "15010015"
BOX = "-115.65,35.80,-114.80,36.50"
OUTLET = "USGS-09419800"
CODES = {"00060": "ft^3/s", "00065": "ft"}
VERSION = 1
MAX_PAGE = 18000000


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def iso(ms):
    return (
        dt.datetime.fromtimestamp(ms / 1000, dt.UTC)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )


def stamp(text):
    value = dt.datetime.fromisoformat(text)
    require(value.utcoffset() is not None, "USGS time without offset")
    return round(value.timestamp() * 1000)


def midnight(day):
    return round(
        dt.datetime.combine(dt.date.fromisoformat(day), dt.time(), ZONE).timestamp()
        * 1000
    )


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(data):
    return (
        json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        + "\n"
    ).encode()


def location(folder, sha):
    require(
        len(sha) == 64 and all(c in "0123456789abcdef" for c in sha),
        "invalid content digest",
    )
    return folder / "raw" / (sha + ".json.gz")


def read_page(folder, entry):
    with gzip.open(location(folder, entry["sha256"]), "rb") as f:
        data = f.read(MAX_PAGE + 1)
    require(
        len(data) <= MAX_PAGE and digest(data) == entry["sha256"],
        "response hash mismatch",
    )
    result = json.loads(data)
    require(
        result.get("type") == "FeatureCollection"
        and len(result["features"]) == entry["rows"],
        "collection mismatch",
    )
    return result


def rows(folder, edition, group):
    for entry in edition["pages"]:
        if entry["group"] == group:
            for feature in read_page(folder, entry)["features"]:
                yield entry, feature


def safe_url(url, prefix):
    p = urlsplit(url)
    return (
        p.scheme == "https"
        and p.netloc in ("api.waterdata.usgs.gov", "api.water.usgs.gov")
        and not p.fragment
        and url.partition("?")[0] == prefix
    )


def get(url):
    request = Request(
        url,
        headers={
            "User-Agent": "LasVegasWashObservationSurvey/1.0",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
        },
    )
    for attempt in range(3):
        try:
            with urlopen(request, timeout=40) as response:
                require(
                    safe_url(response.url, url.partition("?")[0]),
                    "unexpected USGS redirect",
                )
                data = response.read(MAX_PAGE + 1)
                if data[:2] == b"\x1f\x8b":
                    with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
                        data = stream.read(MAX_PAGE + 1)
                require(len(data) <= MAX_PAGE, "oversized USGS page")
                return data, round(time.time() * 1000)
        except (URLError, TimeoutError) as exc:
            if (
                attempt == 2
                or isinstance(exc, HTTPError)
                and exc.code not in (429, 500, 502, 503, 504)
            ):
                raise
            wait = (
                exc.headers.get("Retry-After", "") if isinstance(exc, HTTPError) else ""
            )
            if wait.isdigit() and int(wait) > 45:
                raise
            time.sleep(max(2**attempt, int(wait) if wait.isdigit() else 0))


def capture(folder, edition, group, prefix, **params):
    url = prefix + "?" + urlencode(params, safe=":,/")
    visited = set()
    while url:
        require(
            safe_url(url, prefix) and url not in visited and len(visited) < 64,
            "bad continuation",
        )
        visited.add(url)
        raw, ms = get(url)
        d = json.loads(raw)
        require(
            d.get("type") == "FeatureCollection" and type(d.get("features")) is list,
            "not a USGS feature collection",
        )
        n = len(d["features"])
        require(d.get("numberReturned", n) == n, "truncated response")
        name = digest(raw)
        path = location(folder, name)
        if not path.exists():
            part = path.with_suffix(".part")
            try:
                part.write_bytes(gzip.compress(raw, compresslevel=3, mtime=0))
                os.replace(part, path)
            finally:
                part.unlink(missing_ok=True)
        entry = {
            "group": group,
            "url": url,
            "sha256": name,
            "rows": n,
            "retrieved_ms": ms,
            "published_time": d.get("timeStamp"),
            "uncompressed_bytes": len(raw),
        }
        edition["pages"].append(entry)
        print(group, n, "records", iso(ms), flush=True)
        links = [k["href"] for k in d.get("links", []) if k.get("rel") == "next"]
        require(len(links) <= 1, "ambiguous pagination")
        url = links[0] if links else None
        del raw, d
        time.sleep(0.2)


def station_list(folder, edition):
    ids = set()
    for group in ("watershed", "valley"):
        for _, f in rows(folder, edition, group):
            p = f["properties"]
            if p["data_type"] == "Continuous values" and p["parameter_code"] in CODES:
                ids.add(p["monitoring_location_id"])
    require(OUTLET in ids and 1 < len(ids) <= 200, "unexpected gauge coverage")
    return sorted(ids)


def survey(folder, start, end):
    """Include all reported record types in the catalog. Request observations
    by exact station ID even for apparently inactive historic sites."""
    a, b = midnight(start), midnight(end)
    require(a < b, "end date must be after start")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "raw").mkdir(exist_ok=True)
    edition = {
        "version": VERSION,
        "huc": HUC,
        "bbox": BOX,
        "start_ms": a,
        "end_ms": b,
        "zone": ZONE.key,
        "anchor": OUTLET,
        "distance_km": 100,
        "pages": [],
    }
    params = {"f": "json", "parameter_code": ",".join(CODES), "limit": 1000}
    capture(
        folder,
        edition,
        "watershed",
        OGC + "combined-metadata/items",
        hydrologic_unit_code=HUC,
        **params,
    )
    capture(
        folder, edition, "valley", OGC + "combined-metadata/items", bbox=BOX, **params
    )
    sites = station_list(folder, edition)
    # Bounded batches. Limit raw row counts even on fast 5-minute sites.
    for i in range(0, len(sites), 4):
        capture(
            folder,
            edition,
            "history",
            OGC + "continuous/items",
            f="json",
            parameter_code=",".join(CODES),
            monitoring_location_id=",".join(sites[i : i + 4]),
            datetime=iso(a) + "/" + iso(b - 1000),
            limit=12000,
        )
    for mode, label, kind in (
        ("UM", "main", "flowlines"),
        ("UT", "tributaries", "flowlines"),
        ("UT", "index", "nwissite"),
    ):
        options = {"trimStart": "true"} if kind == "flowlines" else {}
        capture(
            folder,
            edition,
            label,
            NLDI + OUTLET + "/navigation/" + mode + "/" + kind,
            distance=edition["distance_km"],
            **options,
        )
    return refresh(folder, edition)


def refresh(folder, previous):
    edition = dict(
        previous, pages=[p for p in previous["pages"] if p["group"] != "latest"]
    )
    sites = station_list(folder, edition)
    for i in range(0, len(sites), 40):
        capture(
            folder,
            edition,
            "latest",
            OGC + "latest-continuous/items",
            f="json",
            parameter_code=",".join(CODES),
            monitoring_location_id=",".join(sites[i : i + 40]),
            limit=1000,
        )
    edition["as_of_ms"] = max(
        p["retrieved_ms"] for p in edition["pages"] if p["group"] == "latest"
    )
    return edition


def save(folder, edition):
    data = encode(edition)
    sha = digest(data)
    path = folder / "editions" / (sha + ".json")
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        path.write_bytes(data)
    require(digest(path.read_bytes()) == sha, "edition pin mismatch")
    return path


def load(path):
    data = path.read_bytes()
    require(digest(data) == path.stem, "use original pinned edition name")
    edition = json.loads(data)
    require(
        edition["version"] == VERSION
        and edition["huc"] == HUC
        and edition["bbox"] == BOX
        and edition["zone"] == ZONE.key
        and edition["anchor"] == OUTLET,
        "unknown edition",
    )
    require(
        {p["group"] for p in edition["pages"]}
        == {"watershed", "valley", "history", "main", "tributaries", "index", "latest"},
        "incomplete edition",
    )
    return edition
