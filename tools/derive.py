"""Recreate the lightweight data release from local COG windows. Never edit the snapshot."""
from collections import defaultdict
import csv
import gzip
from itertools import product
from pathlib import Path
import warnings

import numpy as np
from PIL import Image
from fetch import ROOT, CACHE, SCENES

OUT = ROOT / "build" / "derived"
SHAPE = (166, 329)
with (ROOT / "data/sites.csv").open() as stream:
    SITES = {r["site"]: (int(r["row"]), int(r["col"])) for r in csv.DictReader(stream)}


def read(item, key):
    return np.load(CACHE / f'{item["id"]}_{key}.npy', allow_pickle=False)


def save(name, header, rows):
    with (OUT / name).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def block(a, step):
    h, w = a.shape
    return a.reshape(h//step, step, w//step, step).mean((1, 3), dtype=np.float64)


def ratios(red, nir, swir, good):
    good = good & (nir + red > .02) & (nir + swir > .02)
    with np.errstate(invalid="ignore", divide="ignore"):
        v = (nir - red) / (nir + red)
        b = (swir - nir) / (nir + swir)
    return np.where(good, np.stack((v, b)), np.nan)


def s2():
    water = np.zeros((498, 987), dtype=bool)
    obs, checks = defaultdict(list), []
    exact = defaultdict(list)
    for item in SCENES:
        if item["collection"] != "sentinel-2-l2a":
            continue
        if not item["boa_offset_applied"]:
            raise ValueError("Verify harmonisation before computing indices")
        bands = []
        scl = read(item, "scl")
        matched = np.ones_like(scl, dtype=bool)
        for k in ("red", "nir", "swir16"):
            raw = read(item, k)
            c1 = read(item["same_product_c1"], k)
            both = (raw > 0) & (c1 > 0)
            if both.sum() < raw.size * .95:
                raise ValueError("Insufficient paired radiometry samples")
            diff = np.abs(raw[both]*.0001 - (c1[both]*.0001 - .1))
            p95 = float(np.percentile(diff, 95))
            if p95 > .003:
                raise ValueError("Check scale and offset")
            # Some harmonised DNs bottom out at 1. Keep the tail visible.
            bad = both & (c1.astype(int) - raw != 1000)
            land = np.isin(scl, [4, 5])
            if k != "swir16":
                land = land.repeat(2, 0).repeat(2, 1)
                matched &= block(bad, 2) == 0
            else:
                matched &= ~bad
            if np.any(raw[bad] != 1) or np.any((raw == 0) != (c1 == 0)):
                raise ValueError("Unexpected radiometry discrepancy")
            checks.append([item["id"], k, int(both.sum()), int((raw == 0).sum()),
                           int((c1 == 0).sum()), f"{p95:.9g}", f"{diff.max():.9g}",
                           int(bad.sum()), int((bad & land).sum()), int((diff > .003000001).sum())])
            if k == "swir16":
                bands.append(np.where(raw > 0, raw * .0001, np.nan))
            else:
                bands.append(block(np.where(raw > 0, raw.astype("float32") * .0001, np.nan), 2))
        water |= scl == 6
        good = np.isin(scl, [4, 5]) & np.isfinite(sum(bands))
        indices = ratios(*bands, good).astype("float32")
        obs[item["datetime"][:4]].append(indices)
        exact[item["datetime"][:4]].append(np.where(matched, indices, np.nan))
    save("radiometry.csv", "scene band paired legacy_zero c1_zero p95_abs max_abs "
         "dn_mismatch mismatch_scl45 over_003", checks)

    def composite(data):
        years = []
        for year in ("2018", "2026"):
            dates = np.stack(data[year])
            valid = np.isfinite(dates[:, 0]).sum(0) >= 2
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                years.append(np.where(valid & ~water, np.nanmedian(dates, axis=0), np.nan))
        return np.array([block(a, 3) for a in years[1] - years[0]], dtype="float32")
    return composite(obs), composite(exact)


def landsat_grid(values):
    # The first 60 m footprint starts 105 m east and 85 m south of the cropped OLI origin.
    # Each output overlaps three source rows (5,30,25 m) and columns (15,30,15 m).
    def weighted(a, first, widths, n):
        return sum(a[first+i:first+i+2*n:2] * (w/60) for i, w in enumerate(widths))
    rows = weighted(values, 2, (5, 30, 25), 166)
    return weighted(rows.T, 3, (15, 30, 15), 329).T


def landsat():
    dates = defaultdict(list)
    for item in SCENES:
        if item["collection"] != "landsat-c2-l2":
            continue
        good = ((read(item, "qa_pixel") & 0b10111111) == 0) & (read(item, "qa_radsat") == 0)
        bands = [read(item, key) * .0000275 - .2 for key in ("red", "nir08", "swir16")]
        for band in bands:
            good &= (band >= 0) & (band <= 1)
        indices = np.array([landsat_grid(a) for a in ratios(*bands, good)])
        period = "aug" if item["datetime"][5:7] == "08" else "spring"
        dates[period].append((item["datetime"][:10], indices))
    def difference(period):
        a, b, c, d = (pair[1] for pair in dates[period])
        return ((c+d)/2 - (a+b)/2).astype("float32")
    return difference("aug"), difference("spring"), dates


def radar():
    samples, windows = [], []
    endpoints = defaultdict(list)
    for item in SCENES:
        if item["role"] != "radar":
            continue
        power = read(item, "vv")
        if not (np.isfinite(power) & (power > 0)).all():
            raise ValueError("Expected complete positive RTC support")
        avg = block(power, 6).astype("float32")
        year, orbit = int(item["datetime"][:4]), item["track"]
        endpoint = year in (2018, 2026)
        if endpoint:
            endpoints[year, orbit].append(10 * np.log10(avg.astype(float)))
        for site, (j, i) in SITES.items():
            samples.append([site, item["id"], f"{avg[j,i]:.9g}"])
            if endpoint:
                for east, north in product((-10, 0, 10), repeat=2):
                    y, x = 6*j - north//10, 6*i + east//10
                    v = power[y:y+6, x:x+6].mean(dtype=float)
                    windows.append([site, item["id"], east, north, f"{v:.15g}"])
    save("power.csv", "site scene mean_vv", samples)
    save("offsets.csv", "site scene east_m north_m mean_vv", windows)
    layers = []
    for track in (36, 131):
        early, late = [np.stack(endpoints[y, track]) for y in (2018, 2026)]
        layers.extend([np.median(late, 0) - np.median(early, 0), (late - early >= 1).sum(0)])
    return layers


def frames():
    panels = []
    for year in ("2018", "2021", "2024", "2026"):
        dates = []
        for item in SCENES:
            if not item["datetime"].startswith(year) or not item["collection"].startswith("sentinel-2"):
                continue
            raw = np.stack([read(item, k) for k in ("red", "green", "blue")], -1)
            clear = np.isin(read(item, "scl"), [4, 5, 6]).repeat(2, 0).repeat(2, 1)
            rgb = raw * .0001 - (.1 if item["role"] == "display" else 0)
            dates.append(np.where((clear & (raw > 0).all(-1))[:, :, None], rgb, np.nan))
        if len(dates) != 3:
            raise ValueError("Expected three RGB dates")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            median = np.nanmedian(dates, axis=0)
        img = np.rint(255 * np.nan_to_num(np.clip(median * 2.8, 0, 1) ** .7)).astype("uint8")
        panels.append(np.concatenate([img[6*j-30:6*j+36, 6*i-30:6*i+36] for j, i in SITES.values()]))
        if year == "2026":
            Image.fromarray(img).resize((987, 498), Image.Resampling.BOX).save(
                OUT / "overview.jpg", quality=89, optimize=True)
    Image.fromarray(np.concatenate(panels, axis=1)).save(OUT / "panels.png", optimize=True)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    (sv, sb), (strict_v, strict_b) = s2()
    (av, ab), (pv, pb), dates = landsat()
    good = np.isfinite(sv + sb + av + ab + pv + pb)
    timing = [[season, day, f"{a[0][good].mean():.12g}"]
              for season, pairs in dates.items() for day, a in pairs]
    save("timing.csv", "period date mean_ndvi", timing)
    optical = (sv, sb, av, ab, pv, pb)
    d, nd, a, na = radar()
    affected = good & ((sv != strict_v) | (sb != strict_b))
    save("exclusions.csv", "row col strict_v strict_b",
         [[j, i, f"{strict_v[j,i]:.9g}", f"{strict_b[j,i]:.9g}"] if np.isfinite(strict_v[j,i])
          else [j, i, "", ""] for j, i in np.argwhere(affected)])
    with gzip.GzipFile(OUT / "cells.csv.gz", "wb", mtime=0) as stream:
        stream.write(b"row,col,s2_v,s2_b,aug_v,aug_b,spring_v,spring_b,d36_db,d36_votes,a131_db,a131_votes\n")
        for j, i in np.argwhere(good):
            text = ",".join(f"{band[j,i]:.9g}" for band in optical)
            stream.write(f"{j},{i},{text},{d[j,i]:.12g},{nd[j,i]},{a[j,i]:.12g},{na[j,i]}\n".encode())
    frames()
    print(f"Derived {good.sum():,} complete cells in {OUT}")


if __name__ == "__main__":
    main()
