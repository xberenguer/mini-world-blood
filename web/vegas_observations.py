"""Link Vegas to the two shared observation streams already checked in LA."""
from gzip import GzipFile
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

from observations import FIELD, REPORTS
from region_transport import noaa_worker

WASH = ("flamingo-wash.bin", 2540, "ce22b7322c867c010ddec11bfe869d11dd478b90a847b8f2302ccbc79e0ec390")


def grid_module():
    # The same content-addressed module can be imported by a page or
    # started as a dedicated worker. Only the worker installs decoders.
    control = Path(__file__).resolve().parent / "weather" / "control.js"
    return (control.read_text(encoding="utf-8") + "\nexport {weatherGrid};\n"
            "if (typeof document === 'undefined') {\n" + noaa_worker() +
            "\n}\n").encode("utf-8")


def find_layer(folder, page, pin):
    _, size, digest = pin
    pattern = (rf'data-size="{size}" data-archive="([0-9a-f]{{64}})" '
               rf'data-codec="raw" data-digest="{digest}"')
    hits = re.findall(pattern, page)
    if len(hits) != 1:
        raise ValueError("Expected one shared LA observation layer")
    key = hits[0]
    src = folder / (key + ".gz")
    if src.is_symlink() or not src.is_file() or src.stat().st_size > size+65536:
        raise ValueError("Invalid weather layer")
    wire = src.read_bytes()
    if sha256(wire).hexdigest() != key:
        raise ValueError("Unexpected gzip digest")
    with GzipFile(fileobj=BytesIO(wire)) as stream:
        raw = stream.read(size+1)
    if len(raw) != size or sha256(raw).hexdigest() != digest:
        raise ValueError("Unexpected observation data")
    return key


def stage(site, gauge=None):
    root = Path(__file__).resolve().parents[1]
    la = site / "la"
    source = la / "index.html"
    target = site / "index.html"
    if (site.resolve().is_relative_to(root) or site.is_symlink() or la.is_symlink()
            or any(p.is_symlink() or not p.is_file() or p.stat().st_size > 4*1024*1024
                   for p in (source, target))):
        raise ValueError("Use a fresh external site with the two hosted pages")
    city = target.read_text(encoding="utf-8")
    sky = source.read_text(encoding="utf-8")
    tag = '<html lang="en"'
    if (city.count(tag) != 1 or 'data-observations=' in city or 'data-noaa=' in city or
            city.count('id="weather-views"') != 1 or city.count('id="grid-option"') > 1):
        raise ValueError("The Vegas weather menu is missing or already linked")
    pair = ":".join(find_layer(la, sky, pin) for pin in (REPORTS, FIELD))
    attributes = f'data-observations="{pair}"'
    grid = None
    if 'id="grid-option"' in city:
        module = grid_module()
        key = sha256(module).hexdigest()
        grid = site / f"weather-{key}.js"
        if grid.exists() or grid.is_symlink():
            raise FileExistsError(grid.name)
        attributes += f' data-noaa="{key}"'
    if gauge is not None:
        name, size, digest = WASH
        if ('data-wash=' in city or gauge.name != name or gauge.is_symlink() or
                not gauge.is_file() or gauge.stat().st_size != size):
            raise ValueError("Expected a matching USGS gauge file")
        with gauge.open("rb") as source:
            data = source.read(size + 1)
        if len(data) != size or sha256(data).hexdigest() != digest:
            raise ValueError("Unexpected USGS record")
        with (site / f"wash-{digest}.bin").open("xb") as out:
            out.write(data)
        attributes += f' data-wash="{digest}"'
    if grid is not None:
        with grid.open("xb") as out:
            out.write(module)
    new = city.replace(tag, f'{tag} {attributes}')
    with NamedTemporaryFile("w", encoding="utf-8", dir=site, delete=False) as temp:
        temp.write(new)
    staged = Path(temp.name)
    try:
        staged.chmod(0o644)
        staged.replace(target)
    finally:
        staged.unlink(missing_ok=True)
    print("Vegas shares both verified LA observation layers")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage: vegas_observations.py SITE [flamingo-wash.bin]")
    stage(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
