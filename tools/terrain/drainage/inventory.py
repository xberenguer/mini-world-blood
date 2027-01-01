"""Collect a county geometry edition in a separate, private directory."""

import argparse
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from . import network

BASE = "https://maps.clarkcountynv.gov/arcgis/rest/services/"
LAYERS = {
    "Channels": "OpenData/facilitiesOpenData/MapServer/2",
    "Basins": "OpenData/facilitiesOpenData/MapServer/4",
    "Pipes": "PW/stormdrains/MapServer/0",
}
WATER = (
    "FAC_DESC,WATERSHED,LENGTH_FT,D_H_FT,W_FT,BARRELS,TRIB_AREA,FACNAME,"
    "CONSTYR,SYSTEM,FACTYPE,STATUS_MPU,STATUS,COMP_DATE"
)
FIELDS = {
    "Channels": WATER + ",SLOPE_FTFT",
    "Basins": WATER + ",ACRE_FT",
    "Pipes": "STATUS_BLT,FAC_TYP,FAC_MAT,FAC_DIAME,FAC_WIDTH,FAC_HEIGHT",
}


def page(out, ep, name, **params):
    file = out / (name + ".json")
    if file.is_symlink():
        raise ValueError("expected a plain file")
    if file.exists():
        return json.loads(file.read_bytes())
    url = BASE + ep + "?" + urlencode(dict(f="json", **params))
    with urlopen(url, timeout=60) as response:
        raw = response.read(16 * 1024 * 1024)
    data = json.loads(raw)
    if "error" in data:
        raise ValueError("unavailable county layer " + name)
    with file.open("xb") as sink:
        sink.write(raw)
    time.sleep(0.6)
    return data


def take(out):
    out.mkdir(parents=True, exist_ok=True)
    for name, path in LAYERS.items():
        meta = page(out, path, name)
        oid = next(f["name"] for f in meta["fields"] if f["type"] == "esriFieldTypeOID")
        endpoint = path + "/query"
        count = page(
            out, endpoint, name + "-count", where="1=1", returnCountOnly="true"
        )["count"]
        if count != network.PINS[name][0]:
            raise ValueError(
                f"{name} count changed, review the edition before building"
            )
        for i in range(0, count, 1000):
            page(
                out,
                endpoint,
                f"{name}-{i}",
                where="1=1",
                outFields=oid + "," + FIELDS[name],
                outSR=32611,
                returnGeometry="true",
                geometryPrecision=2,
                resultOffset=i,
                resultRecordCount=1000,
                orderByFields=oid,
            )
        network.validate(out, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    take(parser.parse_args().folder)
