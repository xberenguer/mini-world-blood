"""Bound the network endpoints and worker sources of hosted regional views."""
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REGION_CONNECT = ("'self' https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
                  " https://noaa-mrms-pds.s3.amazonaws.com https://noaa-goes18.s3.amazonaws.com")
NOAA_WORKER = ("region-grid.js", "goes.js", "mrms.js", "archive.js", "worker.js")


def noaa_worker():
    parts = []
    for name in NOAA_WORKER:
        source = (ROOT / "weather" / name).read_text(encoding="utf-8")
        if "</script" in source.lower():
            raise ValueError("Unexpected weather worker terminator")
        parts.append(source)
    return "\n".join(parts)


def regional_worker(online):
    if not online:
        return ""
    return f'<script type="text/plain" id="regional-worker">{noaa_worker()}</script>'


def regional_view(online, script):
    files = ["../regional.js", "view.js"]
    if online:
        files.insert(0, "../weather/control.js")
    return "\n".join(script(name) for name in files)
