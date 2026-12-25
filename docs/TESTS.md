# Reproduction and release checks

Local checks on 25 December 2026 UTC, Debian 13, x86-64. The tests assess implementation and consistency with the captured measurements. They cannot measure land-cover accuracy.

| Check | Observed result |
|---|---|
| Previous releases | All 150 v1 manifest entries and 218 v2 entries verified before importing scene metadata. The earlier archives were retained separately. |
| Public source access | Read 195 crop windows from 97 distinct acquisitions and their same-product comparison assets. No original scenes, access tokens or previous project archives are in this package. |
| Raster computation | All 77 full-grid Float32 linear radar averages agree exactly with v2. The common 45,524 cell coordinates agree. Largest absolute S2 index difference under 6.1 × 10⁻⁸ after changing the order of spatial averaging. The Landsat layers agree at Float32 precision. All nine rule counts, seven candidates and nine example diagnostics agree with v2. |
| Landsat support | Independent GDAL area-average check on eight red bands at all 54,614 footprints per date. Maximum absolute discrepancy 1.84 × 10⁻¹² in reflectance. The test precedes masking and index calculation. |
| Same-product comparison | 18 band checks over 26,542,006 valid pairs. The p95 criterion passed throughout. 51,260 pairs exceeded 0.003. A strict mask removed all DN discrepancies, including smaller differences. The shortlist was unchanged. |
| Clean extraction | Ran the standard-library CLI and **11 tests** under Python 3.12.16 and 3.13.5. The latter run used a Python audit hook rejecting socket events. All four exports matched byte for byte. |
| Pixel replay | After the fresh online reads, supplied the cached 195 windows to a clean extraction. Rebuilt six tabular products and two display assets. All eight matched byte for byte. The source-based CLI reproduced all four result files. |
| Presentation | Local GFM rendering via Pandoc loaded both plates. The two figure files and self-contained comparison HTML were rebuilt identically. |
| Browser | Playwright 1.62.0 and Chromium 143.0.7499.0, offline, 1440 × 940 and touch-emulated 390 × 844. All nine sites, four date pair choices per site, nine rule combinations, default reset, keyboard divider extremes, data tables, two embedded image sizes, layout width and page errors checked. |
| GIS | Seven GeoJSON footprints read with OGR. All projected areas within 0.01 m² of 3,600 m² and centroids within 1 mm of the intended grid coordinates. These are numerical round-trip tolerances, with no implication for field accuracy. |
| Packaging | Explicit file selection, ZIP integrity and fresh extraction, local Markdown links, YAML parsing, asset host and query string checks, and review for signed links, local workspace paths and unexpected cache files. |

## Run the checks

```sh
python3 -m unittest discover -s tests -v
python3 -m edremit
```

See [source and interface checks](REBUILD.md) for the optional GIS, pixel and browser stages. The [CI workflow](../.github/workflows/checks.yml) uses read-only repository permissions. Its test commands use only the local snapshot and the standard library. GitHub itself requires network access to provision a runner and check out a repository.

**Unverified environments.** No repository was published and hosted GitHub Actions was not run. No physical phone, Safari, Firefox, QGIS desktop, Windows, macOS, Python 3.11 or fresh Conda installation was tested. A future service can change its products, access or processing. Source replay will flag changes to the reference results.

**Open scientific question.** No high-resolution reference pair was verified for both years. No independent labels were filled in, and no accuracy or construction-area result was estimated. A documented sampling and interpretation design is outlined in [the methods](METHOD.md).
