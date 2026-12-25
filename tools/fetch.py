"""Optional public COG reads. Cache aligned numeric windows under build/, never credentials."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
from pathlib import Path
import urllib.request
from urllib.parse import urlsplit

from osgeo import gdal
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "build" / "windows"
SCENES = json.loads((ROOT / "data/scenes.json").read_text())["scenes"]
HOSTS = {
    "sentinel-2-l2a": "sentinel-cogs.s3.us-west-2.amazonaws.com",
    "sentinel-2-c1-l2a": "e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com",
    "landsat-c2-l2": "landsateuwest.blob.core.windows.net",
    "sentinel-1-rtc": "sentinel1euwestrtc.blob.core.windows.net",
}
gdal.UseExceptions()
for name, value in {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "GDAL_HTTP_TIMEOUT": "60",
                    "GDAL_HTTP_MAX_RETRY": "2", "GDAL_CACHEMAX": "256"}.items():
    gdal.SetConfigOption(name, value)


@lru_cache(maxsize=2)
def token(collection):
    url = "https://planetarycomputer.microsoft.com/api/sas/v1/token/" + collection
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.load(response)["token"]


def jobs():
    for item in SCENES:
        for key, url in item["assets"].items():
            yield item["collection"], item["id"], key, url
        check = item.get("same_product_c1")
        if check:
            for key, url in check["assets"].items():
                yield "sentinel-2-c1-l2a", check["id"], key, url


def grab(job):
    collection, name, key, url = job
    path = CACHE / f"{name}_{key}.npy"
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.netloc != HOSTS[collection] or parts.query
            or not name.replace("_", "").isalnum() or not key.replace("_", "").isalnum()):
        raise ValueError("Unexpected asset")
    if path.exists():
        return
    if collection in ("landsat-c2-l2", "sentinel-1-rtc"):
        url += "?" + token(collection)
    if collection == "landsat-c2-l2":
        x, y, width, height, res = 485295, 4387905, 665, 340, 30
    else:
        res = 20 if key in ("scl", "swir16") else 10
        x, y, width, height = 485400, 4387820, 19740 // res, 9960 // res
    gdal.PushErrorHandler("CPLQuietErrorHandler")
    try:
        ds = gdal.Open("/vsicurl/" + url)
        gt = ds.GetGeoTransform()
        if (ds.GetSpatialRef().GetAuthorityCode(None) != "32635" or gt[1:3] != (res, 0)
                or gt[4:] != (0, -res) or (x-gt[0]) % res or (gt[3]-y) % res):
            raise ValueError(f"Unexpected grid for {name} {key}")
        data = ds.ReadAsArray(int((x-gt[0])/res), int((gt[3]-y)/res), width, height)
        if data.shape != (height, width):
            raise ValueError("Incomplete window")
        tmp = path.with_suffix(".partial.npy")
        np.save(tmp, data, allow_pickle=False)
        tmp.replace(path)
        print("Saved", path.name, flush=True)
    except RuntimeError:
        raise RuntimeError(f"Public read failed for {name} {key}. Check access and retry.") from None
    finally:
        gdal.PopErrorHandler()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", help="One window per provider collection")
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = list(jobs())
    if args.sample:
        todo = [next(job for job in todo if job[0] == c) for c in HOSTS]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(grab, todo))
    print("Available windows", len(todo))


if __name__ == "__main__":
    main()
