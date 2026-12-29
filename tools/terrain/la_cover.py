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


def pack(grid, sheet=source.CORE):
    # All LAC1 squares share one header and low-first nibble order.
    # Do not pad an odd-width row. Only the last byte can have a spare.
    if (grid.shape != (sheet.height, sheet.width) or grid.dtype != np.uint8
            or grid[:sheet.full, :sheet.skip].any() or grid[sheet.cut:, sheet.cut:].any()
            or grid.max() > 15):
        raise ValueError("Unexpected cover grid or exterior material")
    cells = np.concatenate((grid[:sheet.full, sheet.skip:].flatten(),
                            grid[sheet.full:sheet.cut].flatten(),
                            grid[sheet.cut:, :sheet.cut].flatten()))
    if len(cells) != sheet.samples or not cells.all():
        raise ValueError("Interior gap in cover grid")
    pairs = cells[::2].copy()
    pairs[:len(cells)//2] |= cells[1::2] << 4
    header = struct.pack("<4s15I", b"LAC1", 64 + len(pairs), 32611, 385288, 3768814,
                         sheet.west, sheet.south, 2, sheet.width, sheet.height,
                         sheet.skip, sheet.full, sheet.cut, len(cells), 20240506, 16)
    return header + pairs.tobytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("packs", type=Path, help="Both verified LAB1 building packs")
    parser.add_argument("output", type=Path)
    parser.add_argument("--south", action="store_true")
    args = parser.parse_args()
    sheet = source.SOUTH if args.south else source.CORE
    grid = classify(source.bands(args.sources, sheet), source.roofs(args.packs, sheet),
                    *source.terrain(args.sources, sheet))
    if sheet == source.SOUTH:
        grid[sheet.cut:, sheet.cut:] = 0
    print("Samples by material, 1 to 15", np.bincount(grid.ravel(), minlength=16)[1:].tolist())
    data = pack(grid, sheet)
    args.output.mkdir(parents=True, exist_ok=True)
    la_buildings.write_pack(args.output / sheet.filename, data)


if __name__ == "__main__":
    main()
