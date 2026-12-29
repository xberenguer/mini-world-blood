"""Validate and reproduce three incident samples, without editing the regional archive."""
import argparse
from pathlib import Path
import warnings

import numpy as np

if __package__:
    from . import mojave_observation as wx, noaa_sources as noaa
else:
    import mojave_observation as wx
    import noaa_sources as noaa

# UTC replay starts, MWX1 columns/rows and independently pinned NOAA source metadata.
# Two products per start, MRMS PrecipRate and ABI-L2-ACMC. See docs/world/INCIDENTSKY.md.
CASES = (
    (1707254100, 179, 171, (
        (462034, 1707254084, "74882bc82a18d006dd947a54ce4014b20b839ae0ff3a38b76f1d2832e56d8fe6",
         "CONUS/PrecipRate_00.00/20240206/MRMS_PrecipRate_00.00_20240206-211200.grib2.gz"),
        (3132243, 1707253807, "5a7aeab625d5e9c0fc9c2c9f0799fc768e625ce8c12bfe7ef61ff192845925e2",
         "ABI-L2-ACMC/2024/037/21/OR_ABI-L2-ACMC-M6_G18_s20240372106172_e20240372108545_c20240372109436.nc"),
    )),
    (1707397200, 289, 113, (
        (533742, 1707397125, "e5e5181d92ae90136a3d9d9b07af61804f38811980460cca3a99b96fa7a50ff9",
         "CONUS/PrecipRate_00.00/20240208/MRMS_PrecipRate_00.00_20240208-125600.grib2.gz"),
        (2706347, 1707396899, "6160c2225e41a6fad241587f1e2ab5883f1caa3759e9d7c271b4cdd836319b01",
         "ABI-L2-ACMC/2024/039/12/OR_ABI-L2-ACMC-M6_G18_s20240391251174_e20240391253547_c20240391254468.nc"),
    )),
    (1707406050, 289, 113, (
        (557719, 1707406001, "515c2c2ccf0b06261d8d76614d030a2427fc22f28555d1ffc8aa01fc620e583a",
         "CONUS/PrecipRate_00.00/20240208/MRMS_PrecipRate_00.00_20240208-152400.grib2.gz"),
        (2837623, 1707405898, "c5a9e3bfaacfb4253b343ce6153076b2977c9f34407945bd06965bc2b8b0e1fc",
         "ABI-L2-ACMC/2024/039/15/OR_ABI-L2-ACMC-M6_G18_s20240391521175_e20240391523547_c20240391524423.nc"),
    )),
)


def reproduce(case, cache, fetch=False):
    at, col, row, pins = case
    radar, mask = (noaa.parse(key, size, arrival, digest) for size, arrival, digest, key in pins)
    if noaa.select([radar, mask], at, published=True) != {0: radar, 2: mask}:
        raise ValueError("Both observations must be fresh and published by replay start")
    raw = noaa.obtain(radar, cache, offline=not fetch)
    window = np.s_[row-2:row+3, col-2:col+3]
    rates = wx.radar(radar, raw)[window]
    raw = noaa.obtain(mask, cache, offline=not fetch)
    cover, center = wx.satellite(mask, raw, None)
    state = int(center[row, col])
    if state not in (0, 3) or not np.all(center[window] == state) or not np.all(cover[window] == 100*(state == 3)):
        raise ValueError("The ACM classes and nearby fractions do not fit a uniform window")
    if rates.shape != (5, 5) or np.any(rates == 65535) or np.any(rates % 10) or np.any(rates > 2550):
        raise ValueError("Missing or unrepresentable rate")
    if col == 289 and np.any(rates):
        raise ValueError("Nonzero Halloran rate")
    tenths = (rates//10).ravel()
    cloud_ms = mask.observed*1000+int(mask.scan[-1])*100
    print(f"at:{at*1000},rain_at:{radar.observed*1000},cloud_at:{cloud_ms} ACM {state}")
    print(f"first index {(row-2)*384+col-2}, PrecipRate in tenths [{','.join(map(str, tenths))}]")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="NOAA cache outside the checkout")
    parser.add_argument("--fetch", action="store_true", help="Allow fetching six pinned files on cache miss")
    args = parser.parse_args()
    noaa.outside(args.cache)
    with wx.rasterio.Env(GDAL_PAM_ENABLED="NO", GDAL_CACHEMAX=16 << 20), warnings.catch_warnings():
        warnings.simplefilter("ignore", wx.rasterio.errors.NotGeoreferencedWarning)
        for case in CASES:
            reproduce(case, args.cache, args.fetch)


if __name__ == "__main__":
    main()
