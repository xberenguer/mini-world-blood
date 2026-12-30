"""Validate the dated LAX aeroway survey shared by the local airport builders.

OpenStreetMap contributors, ODbL 1.0. Fetch the public Overpass JSON
separately with tools/terrain/lax.osmql. Never commit the response.
"""
import hashlib
import json
from pathlib import Path


STAMP = "2026-12-30T01:50:36Z"
ELEMENTS_SHA256 = "17bf248d62b86c55b3ae196e25a7ade9f51a04d065580f9818af3ab6d0502925"


def elements(path):
    """Pin the surveyed elements, not the Overpass server's current clock."""
    document = json.loads(Path(path).read_bytes())
    if "remark" in document:
        raise ValueError("Overpass returned incomplete LAX data")
    rows = sorted(document["elements"], key=lambda e: (e["type"], e["id"]))
    raw = json.dumps(rows, separators=(",", ":"), sort_keys=True).encode()
    if hashlib.sha256(raw).hexdigest() != ELEMENTS_SHA256:
        raise ValueError("Different LAX survey edition. Check lax.osmql and review new data.")
    return rows
