"""Package an offline regional viewer. No network access or map data in source."""
import argparse
import base64
import gzip
from hashlib import sha256
from pathlib import Path
import os
import tempfile


def pinned(path, size, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Expected a regular {size}-byte file")
    with path.open("rb") as f:
        h = sha256()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != digest:
        raise ValueError("The regional viewer requires matching survey files")


def assemble(engine, output, survey=None, relief=None, network=None):
    base = Path(__file__).resolve().parent
    if output.exists() or output.is_symlink():
        raise FileExistsError("Choose a new output path")
    if engine.stat().st_size > 4 * 1024 * 1024 or engine.read_bytes()[:4] != b'\0asm':
        raise ValueError("Expected the compiled atlas.wasm module")
    if survey is not None:
        if survey.is_symlink() or not survey.is_file() or survey.stat().st_size != 73728068:
            raise ValueError("Expected a regular 73,728,068-byte MJV1 pack")
        with survey.open('rb') as stream:
            if stream.read(4) != b'MJV1':
                raise ValueError("Expected an MJV1 survey")
    if relief is not None or network is not None:
        if survey is None:
            raise ValueError("Use --survey with --relief or --network")
        pinned(survey, 73728068, 'ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a')
    if network is not None:
        pinned(network, 1172868, 'fbc0069a6f34fd7c20b840eff059f6359daa1db7b9551d2340ca613f9763a577')
    if relief is not None and relief.stat().st_size == 47893416:
        pinned(relief, 47893416, '9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511')
    elif relief is not None:
        pinned(relief, 6647616, '9f4d0730661a6664ed0a1d3c359fd167efe0e068b65de47db7a7b837a7727fb4')
    html = (base / 'atlas.html').read_text(encoding='utf-8')
    def script(name):
        text = (base / name).read_text(encoding='utf-8')
        if '</script' in text.lower():
            raise ValueError("Unsafe script terminator")
        return text
    for key, value in [('__ATLAS_UI__', script('view.js')),
                       ('__ATLAS_WORKER__', script('worker.js')),
                       ('__ATLAS_WASM__', base64.b64encode(engine.read_bytes()).decode('ascii'))]:
        if html.count(key) != 1:
            raise ValueError(key)
        html = html.replace(key, value)
    left, tail = html.split('__ATLAS_PACK__')
    middle, tail = tail.split('__ATLAS_RELIEF__')
    after_relief, right = tail.split('__ATLAS_NETWORK__')
    with tempfile.TemporaryDirectory(dir=output.parent) as root:
        page = Path(root) / 'viewer'
        with page.open('wb') as out:
            out.write(left.encode('utf-8'))
            if survey is not None:
                payload = gzip.compress(survey.read_bytes(), compresslevel=5, mtime=0)
                out.write(base64.b64encode(payload))
            out.write(middle.encode('utf-8'))
            if relief is not None:
                payload = gzip.compress(relief.read_bytes(), compresslevel=5, mtime=0)
                out.write(base64.b64encode(payload))
            out.write(after_relief.encode('utf-8'))
            if network is not None:
                payload = gzip.compress(network.read_bytes(), compresslevel=5, mtime=0)
                out.write(base64.b64encode(payload))
            out.write(right.encode('utf-8'))
        os.link(page, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--survey', type=Path, help='Embed a local numerical MJV1 pack for personal use')
    parser.add_argument('--relief', type=Path, help='Add the matching optional MJR1 or MJR2 daytime detail')
    parser.add_argument('--network', type=Path, help='Add the optional MJN1 road network')
    args = parser.parse_args()
    assemble(args.engine, args.output, args.survey, args.relief, args.network)
