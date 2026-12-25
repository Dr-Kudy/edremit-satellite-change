# Edremit Gulf · A seasonal test of satellite change

Over the same 45,524 cells on Türkiye’s Aegean coast, Landsat 8 recorded a **mean NDVI change of −0.0223 in August and +0.0224 in spring** from 2018 to 2026. A different season reversed the average sign. Which locations still deserve a closer look?

![August 2026 Sentinel-2 overview of Edremit Gulf, with five groups and a 2018–2026 comparison of site 04b. Its two radar tracks rise in 2022 and remain elevated through 2026.](figures/edremit.jpg)

[Explore the nine sites offline](explore.html) · [Read the methods](docs/METHOD.md) · [Inspect the scene manifest](data/scenes.json) · [Türkçe çalışma rehberi](docs/MULAKAT.md)

**Three locations merit independent review.** No suitable, openly licensed pair of high-resolution reference images was verified for both endpoints. The analysis cannot establish what was built, when it appeared or how much land changed use.

## Reproduce in under a minute

Extract the archive. From this directory, use Python 3.11 or later. The default analysis and tests need no network, account or third-party packages.

```sh
python3 -m edremit
python3 -m unittest discover -s tests -v
```

The first command checks input hashes, recomputes the decisions from the included measurements and compares four files in `build/offline/` with the saved results. For a visual walkthrough, download and open **explore.html** locally. GitHub’s file view shows source code. The [source workflow](docs/REBUILD.md) starts earlier, at the satellite pixels.

## How the list gets shorter

| Cumulative requirement on a common 60 m grid | Cells |
|---|---:|
| All three optical comparisons have valid coverage | 45,524 |
| August NDVI falls by ≥0.15 and NDBI rises by ≥0.10 on both Sentinel-2 and Landsat 8 | 1,387 |
| Landsat 8 also meets both thresholds in spring | 449 |
| Sentinel-1 VV increases persist across dates on two viewing tracks | 7 |
| The radar contrast holds when 2019 and 2025 are included | 4 |
| It also survives every tested 10 m shift of the radar window | **3** |

The last three sites are **02, 03 and 04b**. Thresholds were explored on these data. Holding the optical criteria fixed, radar cutoffs of 2, 3 and 4 dB leave **14, 7 and 5** cells. [All nine combinations](results/sensitivity.csv) show how much the choice matters.

## Check a strong case against two difficult ones

![Four August image composites and annual radar histories for 04b, 05 and K1. The late rise at 04b is visible in both tracks. The measurements disagree at the other two sites.](figures/comparisons.jpg)

At **04b**, both radar tracks stay ≥3 dB above 2018 in each August from 2022 through 2026. At **05**, withholding one date from each endpoint preserves the median criterion in just 6 of 25 combinations. At **K1**, both optical seasons pass, yet both radar returns decrease. These deliberately selected examples show why a vegetation index alone cannot identify new construction.

[Site measurements](results/sites.csv) · [Annual radar series](results/annual.csv) · [Seven GIS footprints](results/sites.geojson) · [Quality checks](docs/TESTS.md)

## Scope and provenance

The analysis uses 77 Sentinel-1, six Sentinel-2 and eight Landsat 8 acquisitions. Six further Sentinel-2 dates supply intermediate views only. This is an **AI-assisted research project**. AI contributed to code, analysis design, checks, figures and writing. No independent expert or field validation has been completed.

Contains modified Copernicus Sentinel data 2018–2026. Sentinel-1 RTC processed by Catalyst and hosted by Microsoft under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Landsat imagery courtesy of the U.S. Geological Survey. See [sources, modifications and reuse decisions](docs/SOURCES.md).
