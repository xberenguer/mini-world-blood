"""Package an offline regional viewer. No network access or map data in source."""
import argparse
import base64
import gzip
from pathlib import Path
import os
import tempfile


def assemble(engine, output, survey=None):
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
    left, right = html.split('__ATLAS_PACK__')
    with tempfile.TemporaryDirectory(dir=output.parent) as root:
        page = Path(root) / 'viewer'
        with page.open('wb') as out:
            out.write(left.encode('utf-8'))
            if survey is not None:
                payload = gzip.compress(survey.read_bytes(), compresslevel=5, mtime=0)
                out.write(base64.b64encode(payload))
            out.write(right.encode('utf-8'))
        os.link(page, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--survey', type=Path, help='Embed a local numerical MJV1 pack for personal use')
    args = parser.parse_args()
    assemble(args.engine, args.output, args.survey)
