"""Prepare the LA regional ground. Source data stays outside the checkout."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import tempfile

import numpy as np
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.windows import Window
from scipy.ndimage import map_coordinates, distance_transform_edt

from pack_sphere import crc32c
from la_basin_sources import WORLD, verify_all

W, H = 4000, 3000
WEST, NORTH = 320000, 3808000
CLASS = (10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100)
REGION = W * H * 4
FOOT = 640 * 480 * 24
SIZE = 64 + REGION + REGION // 16 + FOOT + 4


def input_dem(folder):
    out = np.zeros((7200, 7200), "float32")
    for y, lat in enumerate((34, 33)):
        for x, west in enumerate((119, 118)):
            file = folder / f"Copernicus_DSM_COG_10_N{lat}_00_W{west}_00_DEM.tif"
            with rasterio.open(file) as ds:
                if ds.width != 3600 or ds.height != 3600 or ds.crs.to_epsg() != 4326:
                    raise ValueError(f"DEM grid {file.name}")
                out[3600*y:3600*(y+1), 3600*x:3600*(x+1)] = ds.read(1)
    return out


def classes(ds, trans, east, north):
    # The map spans ~6 to 14 WorldCover pixels per 32 m post.
    # Vote on a regular 8 m grid and break ties in favour of the lower
    # ESA code. Reproject the sampling grid, never a clipped map corner.
    xx, yy = np.meshgrid(east + 8*(.5+np.arange(2000)), north - 8*(.5+np.arange(2000)))
    lon, lat = trans.transform(xx, yy)
    x = np.floor((lon+120)*12000).astype("int32")
    y = np.floor((36-lat)*12000).astype("int32")
    a, b, c, d = x.min(), y.min(), x.max(), y.max()
    if min(a, b) < 0 or max(c, d) >= 36000:
        raise ValueError("Outside land cover tile")
    view = ds.read(1, window=Window(int(a), int(b), int(c-a+1), int(d-b+1)))
    kind = view[y-b, x-a].reshape(500, 4, 500, 4)
    votes = np.zeros((500,500,11),"uint8")
    for i, code in enumerate(CLASS):
        votes[:,:,i] = (kind == code).sum((1,3))
    label = votes.argmax(axis=2).astype("uint8")+1
    missing = votes.max(axis=2) == 0
    if np.any(missing):
        label[missing] = 0
    return label


def material(path):
    # The output records one aggregated ground colour per 32 m site.
    # Withhold incomplete observations until after the vote at the coast.
    out = np.zeros((500,500,3), "uint8")
    if path.is_file():
        with Image.open(path) as pic:
            if pic.size != (2000,2000) or pic.mode != "RGB":
                raise ValueError("Unexpected NAIP window")
            a = np.asarray(pic)
        a = a.reshape(500,4,500,4,3).transpose(0,2,1,3,4).reshape(500,500,16,3)
        good = (~np.all(a==253, axis=3)).sum(axis=2)
        # Remove the lightest and darkest two samples from each channel.
        rgb = np.sort(a,axis=2)[:,:,2:14,:].sum(axis=2,dtype="uint16")
        out[:] = ((rgb+6)//12).astype("uint8")
        out[good < 14] = 0
    return out


def gather(folder, terrain):
    elevation = input_dem(folder / "elevation")
    trans = Transformer.from_crs(32611,4326,always_xy=True)
    z = np.zeros((H,W), "<i2")
    kind = np.zeros((H,W), "uint8")
    rgb = np.zeros((H,W,3), "uint8")
    with rasterio.open(terrain / WORLD) as ds:
        if ds.crs.to_epsg() != 4326 or ds.width != 36000 or ds.height != 36000:
            raise ValueError("Wrong WorldCover grid")
        for i in range(0,H,500):
            for j in range(0,W,500):
                east = WEST + j*32
                north = NORTH - i*32
                view = np.s_[i:i+500,j:j+500]
                xx, yy = np.meshgrid(east + 32*(.5+np.arange(500)), north - 32*(.5+np.arange(500)))
                lon, lat = trans.transform(xx, yy)
                if lon.min() < -119 or lat.min() < 33 or lon.max() >= -117 or lat.max() >= 35:
                    raise ValueError("Invalid EPSG:32611 extent")
                v = map_coordinates(elevation,[(35-lat)*3600,(lon+119)*3600],
                                    order=1, mode="nearest",prefilter=False)
                if not np.isfinite(v).all() or v.min() < -64 or v.max() > 4000:
                    raise ValueError("Invalid Copernicus heights")
                z[view] = np.rint(v)
                kind[view] = classes(ds,trans,east,north)
                path = folder / "samples" / f"T-{east}-{north-16000}-16000-8.png"
                rgb[view] = material(path)
                print("sample", east,north, int(v.min()),int(v.max()),
                      int((kind[view]==0).sum()),int(((kind[view]!=8)&~rgb[view].any(axis=2)).sum()),flush=True)
    # The far offshore nodata edge of WorldCover must coincide with
    # zero terrain and no NAIP coverage, never a missing land tile.
    void = kind==0
    if np.any(z[void] != 0) or np.any(rgb[void]):
        raise ValueError("Land class missing over possible land")
    kind[void] = 8
    # Use a coastal distance field for calm water, dropping the bright
    # edge of the photography and any mismatch in offshore coverage.
    water = kind==8
    missing = ~rgb.any(axis=2) & ~water
    print("land fallback",missing.sum(),"water",water.sum(),flush=True)
    if missing.sum() > 34000:
        raise ValueError("Too much unobserved land")
    colors = np.array([[85,99,60],[140,123,87],[174,151,110],[134,137,69],
                       [154,146,137],[181,154,125],[221,225,236],[37,70,90],
                       [96,116,86],[71,106,77],[151,143,108]], "uint8")
    rgb[missing] = colors[kind[missing]-1]
    dist = distance_transform_edt(water)[water]
    k = (1/(1+dist/29.0))[:,None]
    rgb[water] = np.rint(np.array([26,57,81]) + k*np.array([27,39,26]))
    z[water & (z<4)] = 0
    return z, kind, rgb


def ground(z,kind,rgb):
    # RGB565, height+64 in the low 12 bits, class 1..11 in the high 4.
    color = np.zeros(z.shape, "<u2")
    for i,bits,shift in ((0,31,11),(1,63,5),(2,31,0)):
        color |= (((rgb[:,:,i].astype("uint16")*bits+127)//255)<<shift)
    surface = (z+64).astype("<u2") | (kind.astype("<u2") << 12)
    return surface.tobytes()+color.tobytes()


def coarse(z,kind,rgb):
    # One mip for the far overview. Rows always run north to south.
    def mean(a):
        return np.rint(a.reshape(H//4,4,W//4,4,*a.shape[2:]).mean((1,3))).astype(a.dtype)
    wide = kind.reshape(H//4,4,W//4,4)
    counts = np.stack([(wide==k).sum((1,3),dtype="uint8") for k in range(1,12)],axis=2)
    return mean(z), counts.argmax(axis=2).astype("uint8")+1, mean(rgb)


def seasons(path):
    if path.stat().st_size!=73728068:
        raise ValueError("Wrong MJV1 size")
    file = np.memmap(path, mode="r", offset=64, dtype="uint8", shape=(25,30,64,64,24))
    # Only retain the 640 x 480 200 m climate cells inside this sheet.
    rows = file[17:25,:10].transpose(0,2,1,3,4).reshape(512,640,24)[32:]
    return rows.tobytes()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("survey","world","mojave","output"):
        ap.add_argument(name,type=Path)
    q = ap.parse_args()
    if q.output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Keep survey files outside the repository")
    verify_all(q.survey,q.world,q.mojave)
    head = struct.pack("<16I",int.from_bytes(b"LAG1","little"),SIZE,32611,WEST,NORTH,W,H,
                       32,128,640,480,200,2021,2024,2025,1)
    with rasterio.Env(GDAL_CACHEMAX=120000000,GDAL_NUM_THREADS="1"):
        fields = gather(q.survey, q.world)
    data = bytearray(head)
    data.extend(ground(*fields))
    data.extend(ground(*coarse(*fields)))
    data.extend(seasons(q.mojave))
    data.extend(struct.pack("<I",crc32c(data)))
    if hashlib.sha256(data).hexdigest() != "6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa":
        raise ValueError("LAG1 output differs from this edition")
    if len(data)!=SIZE:
        raise ValueError("Wrong regional size")
    with tempfile.NamedTemporaryFile(dir=q.output.parent) as f:
        f.write(data)
        f.flush()
        os.link(f.name,q.output)
    print("LAG1",len(data),hashlib.sha256(data).hexdigest(),data[-4:].hex(),flush=True)


if __name__=="__main__":
    main()
