# Rebuilding the measurements

## Offline path

Extract the project and enter the directory containing README.md. Use Python 3.11+ with standard library modules enabled. On Windows substitute `py -3` for `python3`. No pip install is needed for the commands below. Do not disable Python assertions when running the optional browser test.

```sh
python3 -m edremit
python3 -m unittest discover -s tests -v
python3 tools/explore.py
```

The CLI verifies [SHA256SUMS](../data/SHA256SUMS), computes the decisions, writes JSON and CSV files in `build/offline/` and compares them with the checked-in results. A checksum checks for changes relative to this snapshot. It cannot prove the authenticity of the original products. The third command builds `build/explore.html`. Open it directly in a browser. No server is required. The included [comparison page](../explore.html) was built the same way.

The offline computation starts with **measured differences and summaries**. It evaluates the whole common frame, finds four-neighbour groups and tests exact membership. For the displayed examples it recomputes annual radar medians, omitted-date sensitivity and window shifts using linear powers. It does not extract satellite pixels. Use the next path to reproduce the inputs.

## Optional satellite replay

This requires network access and about 1 GB of free working space, in addition to the software environment. Use a fresh extraction. The reference runtime was Debian 13 with Python 3.13.5, GDAL 3.10.3, NumPy 2.2.4, Pillow 11.1.0 and Matplotlib 3.10.1. The following Debian packages provide the required modules.

```sh
sudo apt-get install python3-gdal python3-numpy python3-pil python3-matplotlib
/usr/bin/python3 tools/fetch.py --sample
/usr/bin/python3 tools/fetch.py
/usr/bin/python3 tools/check_grid.py
/usr/bin/python3 tools/derive.py
/usr/bin/python3 -m edremit --derived
```

A pinned [Conda specification](../environment.yml) is provided as an alternative. Use `conda env create -f environment.yml`, then `conda activate edremit` and run the same commands with `python`. This alternative was not installed during the reference run.

1. [fetch.py](../tools/fetch.py) uses the unsigned URLs in the [manifest](../data/scenes.json). The sample requests one window from each of four collections. A full run retrieves 195 windows. These comprise 77 radar VV arrays, 40 Landsat bands and QA arrays, 36 Sentinel-2 endpoint assets, 18 C1 cross-check bands and 24 intermediate display assets. Each local array is a bounded, aligned crop of an original COG. Three workers are used. The local cache is `build/windows/`. A partial run can resume with the same command. A provider denial or changed grid should be investigated. Do not use an untrusted cache.
2. [check_grid.py](../tools/check_grid.py) checks overlap weights against GDAL resampling of the eight original red bands. [derive.py](../tools/derive.py) reads the cached arrays. It recomputes the common footprint, the alternative optical mask, mean radar powers and date pairs, and two display assets. The output goes to `build/derived/`. This step uses no network. The fixed site coordinates provide diagnostic windows and have no role in selecting cells.
3. The final command uses the fresh measurements and the same fixed metadata. It compares the resulting metrics, table rows and site histories in `build/replay/` with the reference results. Unexpected membership, coverage or values should trigger review. It intentionally fails on disagreement. Do not regenerate reference tables just to silence a mismatch. Inspect provider processing, metadata and library versions.

If the public endpoints change access requirements, continue with the archived offline path. There is no account creation, automatic purchase or publishing step. Temporary access tokens are requested only for the Microsoft-hosted data and are never saved in the manifest.

## Maps and browser

```sh
/usr/bin/python3 tools/figures.py
/usr/bin/python3 tools/vector.py
```

Figures use the **saved** display assets and result tables so they stay tied to the reviewed release. The two plates are written to `build/figures/`. Image codecs and fonts can change binary output across environments. The vector command writes `build/sites.geojson` and checks each footprint after round-trip projection. Open [sites.geojson](../results/sites.geojson) in QGIS, set the project CRS to EPSG:32635 and label by `site`. Filter on `"priority" = true`. The seven polygons show analytic support. A property or building boundary cannot be read from them.

For optional UI testing in a separate environment with Playwright, use the following commands. If Chromium is already available, set `CHROMIUM` to its executable and skip the browser download.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright==1.62.0
.venv/bin/python -m playwright install chromium
.venv/bin/python tools/browser_test.py
```

## Data dictionary

| File | Rows or layout | Meaning |
|---|---|---|
| [scenes.json](../data/scenes.json) | 97 acquisitions | STAC IDs, UTC timestamps, collections, roles, unsigned asset URLs, sensor-specific metadata. Nested C1 counterparts are checks on existing acquisitions. |
| [cells.csv.gz](../data/cells.csv.gz) | 45,524 | CSV compressed with gzip. First two columns are row and column. The next six are NDVI and NDBI differences for S2 August, L8 August and L8 spring. Each radar track contributes median change (dB) and count of paired dates meeting +1 dB. |
| [timing.csv](../data/timing.csv) | 8 | Spatial means of individual Landsat NDVI dates on the common frame. |
| [radiometry.csv](../data/radiometry.csv) | 18 | Counts by band, paired differences in reflectance and discrepancies in digital numbers. |
| [exclusions.csv](../data/exclusions.csv) | 159 | Changes to the original S2 pair under strict screening. Both blank fields mean the common cell becomes invalid. |
| [sites.csv](../data/sites.csv) | 9 | Fixed showcase locations and descriptive roles. The computed shortlist is checked against this set. |
| [power.csv](../data/power.csv) | 693 | One mean in linear VV intensity per site and radar scene. |
| [offsets.csv](../data/offsets.csv) | 1,620 | Nine sites × 20 endpoint scenes × nine positions. East and north offsets in metres. |
| [panels.png](../data/panels.png) | 264 × 594 pixels | A 66 × 66 pixel window for each site, in CSV order, and year, from left to right 2018, 2021, 2024, 2026. |
| [overview.jpg](../data/overview.jpg) | 987 × 498 pixels | August 2026 display grid, 20 m pixel spacing. |

The result [sites.csv](../results/sites.csv) includes UTM centres, median differences, omitted-date passes out of 25, the smaller extra-year gap, two shift pass counts out of nine and follow-up flags. `priority` requires the main selection, the extra-year test and all shifts. Omitted-date counts are descriptive. [annual.csv](../results/annual.csv) includes the number of observations and both absolute and 2018-relative medians in dB.
