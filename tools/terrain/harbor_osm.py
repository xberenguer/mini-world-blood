"""Validate the dated San Pedro Bay survey shared by the harbor builders.

OpenStreetMap contributors, ODbL 1.0. Fetch the public Overpass JSON
separately with tools/terrain/harbor.osmql. Never commit the response.
"""
import hashlib
import json
from pathlib import Path


STAMP = "2026-12-30T02:14:05Z"
ELEMENTS_SHA256 = "4c74a3fccc8421b2df551cc7ee43eba0335ed9157da5af5089c005a86d3b09d1"


def elements(path):
    """Pin the surveyed elements, not the Overpass server's current clock."""
    document = json.loads(Path(path).read_bytes())
    if "remark" in document:
        raise ValueError("Overpass returned incomplete harbor data")
    rows = sorted(document["elements"], key=lambda e: (e["type"], e["id"]))
    raw = json.dumps(rows, separators=(",", ":"), sort_keys=True).encode()
    if hashlib.sha256(raw).hexdigest() != ELEMENTS_SHA256:
        raise ValueError("Different harbor survey edition. Check harbor.osmql and review new data.")
    return rows
