"""Classify exposed ground in the original north view using the pinned 2024 USDA windows."""
import argparse
import os
from pathlib import Path
import struct

import numpy as np
import scipy.ndimage as ndi
import shapely as sh

from . import strip_roofs as survey
from .check_roof_colors import crc32c

X0, X1, Y0 = -53, 1221, -569
Y, X = np.mgrid[Y0:0, X0:X1+1]


def aerial(folder):
    """Spatial statistics only. Use the most interior observation at overlaps."""
    q = survey.metric(np.column_stack([X.ravel(), Y.ravel()]))
    out = np.zeros((X.size, 4), dtype="u1")
    best = np.zeros(X.size)
    for key, pins in survey.WINDOWS.items():
        raw = survey.east_naip.observation(folder, key, pins)
        _, left, base, w, h = key
        u = (q[:, 0]-left)/survey.STEP-.5
        v = h-(q[:, 1]-base)/survey.STEP-.5
        edge = np.minimum.reduce([u, w-1-u, v, h-1-v])
        keep = edge > best
        best[keep] = edge[keep]
        for c in range(4):
            smooth = ndi.gaussian_filter(raw[:, :, c], 1.17)
            out[keep, c] = ndi.map_coordinates(smooth, [v[keep], u[keep]], order=1)
    return out.reshape(*X.shape, 4)


def masks(pbf):
    """Protect Wynn, register the event lot and keep real green and sand boundaries."""
    import osmium as osm
    survey.lots.checked(pbf, *survey.east_mask.PBF[1:])
    ways = osm.FileProcessor(str(pbf), osm.osm.NODE | osm.osm.WAY,
                             thread_pool=osm.io.ThreadPool(1))
    ways.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    ways.with_filter(osm.filter.KeyFilter("leisure", "golf", "amenity", "landuse"))
    layers = {k: np.zeros(X.shape, bool) for k in ("Wynn", "Festival", "sand", "green")}
    for w in ways:
        key = {27910587: "Wynn", 117684178: "Festival"}.get(w.id)
        if key is None:
            key = {"bunker": "sand", "green": "green", "tee": "green"}.get(w.tags.get("golf"))
        if key is None or not w.is_closed() or len(w.nodes) < 4:
            continue
        p = w.nodes[0]
        if not (36.09 < p.lat < 36.19 and -115.23 < p.lon < -115.10):
            continue
        shape = sh.Polygon([survey.native(pt.lon, pt.lat) for pt in w.nodes])
        if not shape.is_valid or not shape.intersects(survey.FRAME):
            continue
        if key == "Wynn":
            shape = shape.buffer(3)
        layers[key] |= sh.contains_xy(shape, X, Y)
    if not layers["Wynn"].any() or layers["Festival"].sum() < 14000:
        raise ValueError("Unregistered course or festival lot")
    return layers


def palette(old, bands, layers):
    """Select only original ground paints. No reference brightness is a cast shadow."""
    b, g, r, mask = [((old >> k) & 255).astype("i4") for k in (0, 8, 16, 24)]
    result = np.stack([r, g, b], axis=2)
    pair = (r-g)*1000+g-b
    sand = np.isin(pair, (31023, 32022, 32021, 31022, 41031, 40031, 41030))
    plots = np.isin(pair, (27015, 26016, 27016, 26015))
    parking = np.isin(pair, (17008, 17009, 17011, 17010, 18008))
    # The way-only base used a lawn palette and illustrative trees here.
    # Keep vegetation where the near-infrared return supports it at the margin.
    venue = layers["Festival"] & (g-r >= 12) & (g-b > 16)
    valid = ((mask == 0) & ~layers["Wynn"] & (bands[:, :, 3] > 0) &
             ((sand & (r >= 170)) | (plots & (r >= 155)) | (parking & (r >= 135)) | venue))
    red, green, blue, nir = bands.astype("f4").transpose(2, 0, 1)
    luma = (red+2*green+blue)/4
    # Cap the influence of deep shade, temporary equipment and bright vehicles.
    # Derive a warm or neutral surface, a broad grade and one local texture band.
    ndvi = (nir-red)/np.maximum(nir+red, 1)
    vegetation = (ndvi > .31) & (green > red+2)
    clear = (luma > 87) & (luma < 231) & ~vegetation
    weight = ndi.gaussian_filter(clear.astype("f4"), 3)
    level = ndi.gaussian_filter(luma*clear, 3)/np.maximum(weight, .001)
    base = np.where(parking, 145, np.where(plots, 166, 189))
    level = np.where(weight > .35, level, base)
    local = np.where(clear, np.clip(luma-level, -24, 24), 0)
    warm = ndi.gaussian_filter((red-blue)*clear, 3)/np.maximum(weight, .001)
    warm = np.where(weight > .35, warm, np.where(parking, 6, 20))
    chroma = np.clip((warm-3)/25, 0, 1)
    grain = np.clip(r-ndi.gaussian_filter(r.astype("f4"), 3), -5, 5)
    value = .57*level+.43*base+.94*local+grain*.63
    rgb = np.stack([value+5+23*chroma, value-3, value-7-16*chroma], axis=2)
    result[valid] = np.rint(rgb[valid])
    # The festival lot is tarmac. Never interpret temporary stage gear as buildings.
    wear = np.clip((luma-87)*.85, -12, 26)+grain
    pavement = np.array([107, 98, 96])+wear[:, :, None]
    result[venue & valid] = np.rint(pavement[venue & valid])

    # The lakes and paths already exist. Infer turf from near infrared,
    # not from the extent of the residential subdivision.
    club = (X > 566) & (Y < -288) & (X < 1187)
    canopy = vegetation & (nir < 162)
    leaves = ndi.gaussian_filter(vegetation.astype("f4"), .83)
    turf = valid & (((leaves > .43) & club) | ((leaves > .59) & (ndvi > .33)))
    turf |= (venue & valid & (leaves > .64) & (ndvi > .36))
    green_value = np.clip(.63*(green-61)+.15*(nir-180), -23, 23)
    light = green_value+np.where(layers["green"], 14, 0)+grain*.32
    color = np.array([78, 112, 50])+light[:, :, None]
    color[canopy] = np.array([47, 75, 41])+green_value[canopy, None]*.43
    result[turf] = np.rint(color[turf])
    bunkers = club & valid & layers["sand"] & (ndvi < .42)
    result[bunkers] = np.rint(np.array([210, 187, 150])+grain[bunkers, None])
    print("Exposed", valid.sum(), "venue", (valid & venue).sum(), "vegetated", turf.sum(),
          "club", (turf & club).sum(), "bunker", bunkers.sum())
    return valid, np.clip(result, 2, 248).astype("u1")


def prepare(pbf, city, inputs, folder):
    if folder.is_symlink() or not folder.is_dir() or folder.resolve().is_relative_to(survey.east_mask.ROOT):
        raise ValueError("Select a private output folder")
    survey.lots.checked(city/"north.bin", *survey.EDITION["north.bin"])
    old = np.memmap(city/"north.bin", mode="r", dtype="<u4", offset=32, shape=(1664, 4224))
    original = old[1664+Y0:, 867+X0:868+X1]
    keep, rgb = palette(original, aerial(inputs), masks(pbf))
    index = (Y[keep]+1664)*4224+X[keep]+867
    if not len(index) or np.any(np.diff(index) <= 0) or np.any(original[keep] >> 24):
        raise ValueError("Invalid ground sample")
    pairs = np.column_stack([index, rgb[keep] @ [65536, 256, 1]]).astype("<u4")
    raw = struct.pack("<4sIII", b"NLG1", survey.STAMP, survey.NORTH_CRC, len(index))+pairs.tobytes()
    raw += struct.pack("<I", crc32c(raw))
    path = folder/"north-lots.bin"
    if path.is_symlink() or path.exists():
        if path.is_symlink() or not path.is_file() or path.stat().st_size != len(raw) or path.read_bytes() != raw:
            raise ValueError("Refusing to replace a different companion")
        return
    with path.open("xb") as dest:
        dest.write(raw)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pbf", "city", "windows", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.pbf, args.city, args.windows, args.output)
