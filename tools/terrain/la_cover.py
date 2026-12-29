"""Build LAC1 ground materials from verified LA district inputs without network access."""
import argparse
from pathlib import Path
import struct

import numpy as np
from scipy import ndimage as ndi

if __package__:
    from . import la_buildings, la_cover_sources as source
else:
    import la_buildings
    import la_cover_sources as source


def classify(bands, roof, relative, water, ground):
    """Label material classes with roof, water and vegetation precedence.

    A fifth of centers do not participate in canopy or water votes. All
    centers retain their own spectrum and local ground estimate.
    """
    r, g, blue, n = bands.astype(np.int16).transpose(2, 0, 1)
    valid = n > 0
    ndvi = (n - r) * 100 // np.maximum(1, n + r)
    brightness = (r + 2*g + blue) // 4
    exposed = (brightness >= 102) & (n >= 90)
    out = np.full(valid.shape, 15, np.uint8)
    out[exposed] = 3
    out[exposed & (brightness < 120)] = 2
    out[exposed & (brightness >= 149)] = 4
    out[exposed & (brightness >= 190)] = 5
    warm = (r >= g + 4) & (r >= blue + 15) & exposed
    out[warm] = 6
    out[warm & (r >= g + 21) & (r >= blue + 26)] = 7
    dormant = (ndvi >= 7) & (n >= 123) & (g >= r - 8) & (g > blue + 3)
    out[dormant] = 8
    plant = (ndvi >= 16) & (n >= 95) & (g >= r - 5) & (g > blue - 7)
    out[plant] = 11

    # Direct ground or an observed first return close to it is weak
    # evidence of low cover. A roof can never become a tree or lawn.
    y, x = np.ogrid[:valid.shape[0], :valid.shape[1]]
    hold = ((x*137 ^ y*53) % 5) == 0
    floor = (ground & (relative < 100)) | ((relative > -50) & (relative < 90))
    top = (relative >= 250) & (relative <= 2750)

    def votes(mask):
        weights = np.array([[1, 2, 1], [2, 6, 2], [1, 2, 1]], dtype=np.int16)
        return ndi.convolve((mask & plant & ~hold).astype(np.int16), weights, mode="constant")

    up, down = votes(top), votes(floor)
    green = g.astype(np.float32)
    texture = np.maximum(0, ndi.uniform_filter(green*green, size=5)
                          - ndi.uniform_filter(green, size=5)**2)
    lawn = plant & (((down > up) & (down >= 2)) | ((up == 0) & (texture < 62) & (g >= 88)))
    tree = plant & (up >= 2) & (up > down)
    out[lawn] = 9
    out[lawn & (ndvi >= 30)] = 10
    out[tree] = 12
    out[tree & (ndvi >= 32)] = 13

    # Reject unconfirmed blue roofs, reflective parking and isolated
    # shadows. Confirm a component with at least three water cells.
    spectral = (n < 92) & (r >= n + 5) & (blue >= r + 5) & (g >= r + 3) & valid
    labels, count = ndi.label(ndi.binary_closing(spectral, iterations=2))
    evidence = np.bincount(labels[water & ~hold], minlength=count + 1)
    evidence[0] = 0
    out[(evidence[labels] >= 3) & (n < 113) & (ndvi < 1)] = 14
    out[roof] = 1
    out[~valid] = 0
    return out


def pack(grid):
    if (grid.shape != (source.HEIGHT, source.WIDTH) or grid.dtype != np.uint8
            or grid[:1125, :750].any() or grid[2000:, 2000:].any() or grid.max() > 15):
        raise ValueError("Unexpected cover grid or exterior material")
    cells = np.concatenate((grid[:1125, 750:].flatten(), grid[1125:2000].flatten(),
                            grid[2000:, :2000].flatten()))
    if len(cells) != 6906250 or not cells.all():
        raise ValueError("Interior gap in cover grid")
    payload = (cells[::2] | (cells[1::2] << 4)).tobytes()
    header = struct.pack("<4s15I", b"LAC1", 64 + len(payload), 32611, 385288, 3768814,
                         source.WEST, source.SOUTH, 2, source.WIDTH, source.HEIGHT,
                         750, 1125, 2000, len(cells), 20240506, 16)
    return header + payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("packs", type=Path, help="Both verified LAB1 building packs")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    grid = classify(source.bands(args.sources), source.roofs(args.packs),
                    *source.terrain(args.sources))
    print("Samples by material, 1 to 15", np.bincount(grid.ravel(), minlength=16)[1:].tolist())
    data = pack(grid)
    args.output.mkdir(parents=True, exist_ok=True)
    la_buildings.write_pack(args.output / "la-cover.bin", data)


if __name__ == "__main__":
    main()
