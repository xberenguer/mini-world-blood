"""Make one optional 1 km MWX1 observation over the full Mojave grid."""
import argparse
from datetime import datetime
import gzip
import hashlib
import io
from pathlib import Path
import struct
import sys
import time
import warnings

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile
from rasterio.windows import Window

if __package__:
    from . import noaa_sources as noaa
else:
    import noaa_sources as noaa
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_sphere import crc32c


SIZE = 983172
HEADER = struct.Struct("<4s31I")
SITE = np.dtype([("rain", "<u2"), ("echo", "u1"), ("cloud", "u1"),
                 ("depth", "<u2"), ("top", "u1"), ("flags", "u1")])
MISSING = (65535, 255, 255, 65535, 255)
EAST, NORTH = np.meshgrid(320500+1000*np.arange(384), 4031500-1000*np.arange(320))
LON, LAT = Transformer.from_crs(32611, 4326, always_xy=True).transform(EAST, NORTH)


def radar_codes(slot, value):
    if slot == 0:
        # MRMS missing -1, no coverage -3. Preserve valid zero despite GRIB packing noise.
        valid = np.isfinite(value) & (value > -.001)
        return np.where(valid, np.clip(np.rint(value*100), 0, 65534), 65535).astype("<u2")
    # -99 indicates a missing return within coverage. -999 denotes no coverage.
    covered = np.isclose(value, -99, atol=.001, rtol=0)
    valid = np.isfinite(value) & (value > -90)
    echo = np.where(valid, np.clip(np.rint(value*2)+64, 1, 254), 255)
    return np.where(covered, 0, echo).astype("u1")


def radar(item, data):
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
        raw = stream.read((64 << 20)+1)
    if (len(raw) > 64 << 20 or raw[:4] != b"GRIB" or raw[7:8] != b"\x02"
            or int.from_bytes(raw[8:16], "big") != len(raw) or raw[-4:] != b"7777"):
        raise ValueError("Expected one bounded NOAA GRIB2 message")
    with MemoryFile(raw) as src, src.open() as ds:
        tags = ds.tags(1)
        if (ds.driver != "GRIB" or ds.count != 1 or ds.shape != (3500, 7000)
                or not ds.crs.is_geographic or not np.allclose(ds.bounds, [-130, 20, -60, 55], atol=.00001, rtol=0)
                or ds.transform.a <= 0 or ds.transform.e >= 0 or ds.transform.b or ds.transform.d
                or tags.get("GRIB_VALID_TIME") != str(item.observed)
                or tags.get("GRIB_REF_TIME") != str(item.observed)
                or tags.get("GRIB_FORECAST_SECONDS") != "0"
                or tags.get("GRIB_ELEMENT") != noaa.RADAR[item.slot].split("_")[0]
                or tags.get("GRIB_UNIT") != ("[mm/hr]", "[dBZ]")[item.slot]):
            raise ValueError("Unknown MRMS projection, units, timestamp or message")
        x, y = ~ds.transform * (LON, LAT)
        col, row = np.floor(x).astype(int), np.floor(y).astype(int)
        west, north = col.min(), row.min()
        box = Window(west, north, col.max()+1-west, row.max()+1-north)
        values = ds.read(1, window=box)[row-north, col-west]
        return radar_codes(item.slot, values)


def mask_codes(mask, quality):
    """Fraction of usable neighbours with ACM 2 or 3. Preserve the central class."""
    valid = (quality == 0) & (mask <= 3)
    total = np.zeros_like(mask[1:-1, 1:-1], np.uint16)
    overcast = np.zeros_like(total)
    for y in range(3):
        for x in range(3):
            ix = np.s_[y:y+total.shape[0], x:x+total.shape[1]]
            total += valid[ix]
            overcast += valid[ix] & (mask[ix] >= 2)
    valid = valid[1:-1, 1:-1]
    fraction = (100*overcast+total//2)//np.maximum(1, total)
    return (np.where(valid, fraction, 255).astype("u1"),
            np.where(valid, mask[1:-1, 1:-1], 0).astype("u1"))


def solar_altitude(stamp):
    """Geometric sun elevation in degrees, matching src/time.blood's USNO approximation."""
    lon, lat = LON, np.radians(LAT)
    days = stamp/86400-10957.5
    g = np.radians(357.529+.98560028*days)
    q = 280.459+.98564736*days
    obliquity = np.radians(23.439-.00000036*days)
    arc = np.radians(q+1.915*np.sin(g)+.020*np.sin(2*g))
    ra = np.degrees(np.arctan2(np.cos(obliquity)*np.sin(arc), np.cos(arc)))
    dec = np.arcsin(np.sin(obliquity)*np.sin(arc))
    hour = np.radians((stamp % 86400)/240-180+lon+q-ra)
    return np.degrees(np.arcsin(np.sin(lat)*np.sin(dec)+np.cos(lat)*np.cos(dec)*np.cos(hour)))


def cod_codes(sample, quality, scale, center, elevation):
    value = sample.astype(float)*scale
    # Byte format day/night=0/1. Newer uint16 day/night=2/1. Reject degraded bits.
    day = quality == (2 if quality.dtype.itemsize == 2 else 0)
    night = quality == 1
    present = (sample <= 65530) & (center >= 2)
    good = present & (day | night)
    # NOAA quality guidance excludes solar zenith 65..90 degrees. Leave 1 deg
    # extra at both cutoffs for scan duration and navigation uncertainty.
    lit = (day & (elevation > 26)) | (night & (elevation < -1))
    low = value < np.where(day, .5, 1.)
    high = value > np.where(day, 50., 8.)
    accepted = good & lit & ~low & ~high
    # Count the repeated daytime 158.489 and nighttime 16.000 plateaus
    # independently of the quantitative filter. Neither passes that filter.
    ceiling = np.where(elevation > 8, 158.48864, 16.)
    plateau = present & (np.abs(value-ceiling) < .0001)
    print("COD candidates", int(present.sum()), "quality_reject", int((present & ~good).sum()),
          "sun_reject", int((good & ~lit).sum()), "low", int((good & lit & low).sum()),
          "high", int((good & lit & high).sum()), "accepted", int(accepted.sum()),
          "of_high_at_least_80", int((good & lit & high & (value >= 80)).sum()),
          "plateau_all", int(plateau.sum()), "of_high_at_plateau", int((good & lit & high & plateau).sum()))
    return np.where(accepted, np.rint(100*value), 65535).astype("<u2")


def height_codes(sample, quality, scale, center):
    value = sample.astype(float)*scale
    valid = ((sample <= 65530) & (center >= 2) & (quality == 0)
             & (value >= 0) & (value <= 20001))
    return np.where(valid, np.rint(value/100), 255).astype("u1")


def quality_layout(field, dtype, nodata, tags):
    """Fail closed when ABI changes the COD day/night convention or quality bits."""
    meanings = tags.get("flag_meanings", "").split()
    if tags.get("NETCDF_VARNAME") != "DQF" or tags.get("units") != "1":
        raise ValueError("Expected GOES data-quality flags")
    if field in ("ACM", "HT"):
        if (dtype == "uint8" and nodata == 255 and meanings[:1] == ["good_quality_qf"]
                and tags.get("flag_values", "").startswith("{0,") and "flag_masks" not in tags):
            return
    elif field == "COD":
        if (dtype == "uint8" and nodata == 255
                and tags.get("flag_masks", "").startswith("{1,1,30,")
                and tags.get("flag_values", "").startswith("{0,1,0,")
                and meanings[:3] == ["day_algorithm_pixel_qf", "night_algorithm_pixel_qf",
                                      "good_quality_qf"]):
            return
        if (dtype == "uint16" and nodata == 65535
                and tags.get("flag_masks", "").startswith("{1,1,2,2,4,4,")
                and tags.get("flag_values", "").startswith("{0,1,0,2,0,4,")
                and meanings[:6] == ["day_algorithm_pixel_qf", "not_day_algorithm_pixel_qf",
                                      "night_algorithm_pixel_qf", "not_night_algorithm_pixel_qf",
                                      "good_quality_qf", "degraded_quality_qf"]):
            return
    raise ValueError("Unknown GOES data-quality layout")


def satellite(item, data, center):
    field = ("ACM", "COD", "HT")[item.slot-2]
    with MemoryFile(data, ext=".nc") as file, file.open() as root:
        meta = root.tags()
        if (root.driver != "netCDF" or meta.get("NC_GLOBAL#dataset_name") != item.name
                or meta.get("NC_GLOBAL#platform_ID") != "G18"
                or meta.get("NC_GLOBAL#scene_id") != "CONUS"):
            raise ValueError("Expected GOES-18 CONUS scene")
        for tag, expected in zip(("start", "end"), item.scan.split("-")):
            stamp = meta["NC_GLOBAL#time_coverage_"+tag]
            parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if parsed.tzinfo != noaa.UTC or parsed.strftime("%Y%j%H%M%S%f")[:14] != expected:
                raise ValueError("Inconsistent scan interval")
        layers = {key.rsplit(":", 1)[1]: key for key in root.subdatasets}
        with rasterio.open(layers[field]) as ds, rasterio.open(layers["DQF"]) as flags:
            transform = ds.transform
            quality_layout(field, flags.dtypes[0], flags.nodata, flags.tags(1))
            projection = ds.crs.to_dict()
            if (ds.shape != (1500, 2500) or flags.shape != ds.shape
                    or transform != flags.transform or flags.crs != ds.crs
                    or ds.nodata != (255 if field == "ACM" else 65535)
                    or ds.dtypes[0] != ("uint8" if field == "ACM" else "uint16")
                    or ds.tags(1).get("NETCDF_VARNAME") != field
                    or not np.allclose(tuple(transform)[:6],
                                       [2004.0173, 0, -2505021.65, 0, -2004.0173, 4589199.76],
                                       atol=.1, rtol=0)
                    or projection.get("proj") != "geos" or projection.get("lon_0") != -137
                    or projection.get("h") != 35786023 or "+sweep=x" not in ds.crs.to_wkt()):
                raise ValueError("Unexpected GOES fixed grid or fill values")
            px, py = Transformer.from_crs(32611, ds.crs, always_xy=True).transform(EAST, NORTH)
            u, v = ~transform * (px, py)
            col, row = np.floor(u).astype(int), np.floor(v).astype(int)
            if col.min() < 1 or col.max() >= 2499 or row.min() < 1 or row.max() >= 1499:
                raise ValueError("Incomplete Mojave satellite coverage")
            left, top = col.min(), row.min()
            window = Window(left-1, top-1, col.max()-left+3, row.max()-top+3)
            sample = ds.read(1, window=window)
            quality = flags.read(1, window=window)
            ix = row-top, col-left
            if field == "ACM":
                if (ds.tags(1).get("flag_values") != "{0,1,2,3}"
                        or ds.tags(1).get("flag_meanings") != "clear probably_clear probably_cloudy cloudy"):
                    raise ValueError("Unknown GOES mask classes")
                fraction, ordinal = mask_codes(sample, quality)
                return fraction[ix], ordinal[ix]
            unit = "1" if field == "COD" else "m"
            if (ds.tags(1).get("units") != unit or not 0 < ds.scales[0] < 1 or ds.offsets[0] != 0
                    or ds.tags(1).get("valid_range") != "{0,65530}"
                    or ds.tags(1).get("standard_name") != ("atmosphere_optical_thickness_due_to_cloud"
                                                            if field == "COD"
                                                            else "geopotential_height_at_cloud_top")):
                raise ValueError("Unrecognized GOES units")
            site = row+1-top, col+1-left
            if field == "COD":
                return cod_codes(sample[site], quality[site], ds.scales[0], center,
                                 solar_altitude(item.observed)), center
            return height_codes(sample[site], quality[site], ds.scales[0], center), center


def encode(when, published, sources, cells):
    mask = 0
    times, arrivals, counts = [0]*5, [0]*5, [0]*5
    for i, name in enumerate(SITE.names[:5]):
        valid = cells[name] != MISSING[i]
        if not valid.any():
            continue
        item = sources[i]
        if not item.available(when, published):
            raise ValueError("Ineligible observation time")
        mask |= 1 << i
        times[i], arrivals[i], counts[i] = item.observed, item.arrival, int(valid.sum())
        cells["flags"][valid] |= 1 << i
    if not mask:
        raise ValueError("No usable NOAA coverage at the requested time")
    header = HEADER.pack(b"MWX1", SIZE, 32611, 320000, 4032000, 384, 320, 1000, 8,
                         when, mask, int(published), noaa.RADAR_TTL, noaa.CLOUD_TTL, 18, 0,
                         *times, *arrivals, *counts, 0)
    payload = header+cells.tobytes()
    if len(payload) != SIZE-4:
        raise ValueError("Unexpected weather tile size")
    print("available", mask, "observed", times, "arrivals", arrivals, "valid", counts)
    return payload+struct.pack("<I", crc32c(payload))


def prepare(when, published, cache, offline):
    if not 0 < when < 2**32:
        raise ValueError("Expected UTC epoch seconds")
    known = noaa.pinned(when, published)
    if offline and cache is None:
        raise ValueError("Offline replay requires --cache")
    if offline and not known:
        raise ValueError("Offline replay needs a pinned event time")
    chosen = noaa.select(known or noaa.catalogue(when), when, published)
    cells = np.empty((320, 384), dtype=SITE)
    for i, name in enumerate(SITE.names[:5]):
        cells[name] = MISSING[i]
    cells["flags"] = 0
    center = None
    with rasterio.Env(GDAL_PAM_ENABLED="NO", GDAL_CACHEMAX=16 << 20), warnings.catch_warnings():
        warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
        for slot, item in chosen.items():
            raw = noaa.obtain(item, cache, offline)
            if slot < 2:
                result = radar(item, raw)
            else:
                result, center = satellite(item, raw, center)
                if slot == 2:
                    cells["flags"] = center << 5
            cells[SITE.names[slot]] = result
    return encode(when, published, chosen, cells)


def replay(cache, offline):
    """Reconstruct the published regional shots, excluding the live-mode test."""
    if __package__:
        from .pack_archive import REGIONAL_PINS
    else:
        from pack_archive import REGIONAL_PINS
    _, size, digest = next(pin for pin in REGIONAL_PINS if pin[0] == "regional-skies.bin")
    times = noaa.replay_times()
    if not times or len(times)*SIZE != size:
        raise ValueError("Incomplete observation inventory")
    data = bytearray()
    for stamp in times:
        # The five February/March 2023 scenes predate the 2 km CONUS
        # height files in this archive. A different scan would mix times.
        # Leave just that slot empty. Other incomplete inputs fail closed.
        optional_top = stamp in (1676451600, 1677044760, 1677056400, 1677070800, 1678266000)
        items = noaa.pinned(stamp)
        expected = list(range(4 if optional_top else 5))
        if len(items) != len(expected) or list(noaa.select(items, stamp, False)) != expected:
            raise ValueError("Missing source for a regional observation")
        data.extend(prepare(stamp, False, cache, offline))
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Regional replay differs from the checked edition")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    select = parser.add_mutually_exclusive_group(required=True)
    select.add_argument("--at", type=int, help="Historical UTC epoch seconds")
    select.add_argument("--replay", action="store_true", help="Rebuild all dated regional snapshots")
    select.add_argument("--now", action="store_true", help="Snapshot the latest published data once")
    parser.add_argument("--as-published", action="store_true", help="Require arrival before the cutoff")
    parser.add_argument("--cache", type=Path, help="Optional external directory for original NOAA inputs")
    parser.add_argument("--offline", action="store_true", help="Use only cached inputs for a pinned scene")
    args = parser.parse_args()
    noaa.outside(args.output)
    if args.output.exists():
        parser.error("Choose a fresh output file")
    if args.cache:
        noaa.outside(args.cache)
    if args.replay:
        if args.as_published:
            parser.error("Use the measurement clock for the regional replay")
        data = replay(args.cache, args.offline)
        with args.output.open("xb") as file:
            file.write(data)
        print(args.output.name, len(data)//SIZE, len(data), hashlib.sha256(data).hexdigest())
        return
    stamp = int(time.time()) if args.now else args.at
    data = prepare(stamp, args.now or args.as_published, args.cache, args.offline)
    with args.output.open("xb") as file:
        file.write(data)
    print(args.output.name, stamp, len(data), hashlib.sha256(data).hexdigest(),
          f"{int.from_bytes(data[-4:], 'little'):08x}")


if __name__ == "__main__":
    main()
