# How to audit the screen

## 1. Make the footprints comparable

The analysis rectangle lies near Edremit, Akçay and Güre, Türkiye. WGS 84 / UTM zone 35N (EPSG:32635) provides metre units. The upper left corner is E 485400, N 4387820. The 329 × 166 grid covers 19.74 × 9.96 km. Grid north is up. Rows and columns are zero-based. For cell (r, c), centre = (485430 + 60c, 4387790 − 60r). The common mask retains 45,524 of 54,614 cells. The sampling unit is a 60 m square. It has no cadastral significance.

| Sensor | 2018 dates | 2026 dates | Purpose |
|---|---|---|---|
| Sentinel-2 L2A, tile 35SMD | Aug 6, 16, 21 | Aug 6, 14, 24 | Red, NIR, SWIR1 and scene classification |
| Landsat 8 OLI C2 L2 Tier 1, 181/033 | Aug 4, 20 | Aug 10, 26 | Second optical instrument |
| Landsat 8 OLI, same path and row | Apr 14, 30 | Apr 20, May 6 | Seasonal check |
| Sentinel-1 IW RTC VV, each orbit | Aug 6, 12, 18, 24, 30 | Aug 7, 13, 19, 25, 31 | Date pairs, median differences |

Compute NDVI = (NIR − red)/(NIR + red) and NDBI = (SWIR1 − NIR)/(SWIR1 + NIR). Both denominators must exceed 0.02. All changes are 2026 minus 2018. The two indices share NIR with opposite signs. A simultaneous NDVI drop and NDBI rise can occur with a bare or harvested field.

**Sentinel-2.** Drop zero DN. For these six harmonised legacy scenes only, use scale 0.0001 without a second offset. Average 2 × 2 B04 and B08 samples before computing ratios on the 20 m B11 grid. Use SCL classes 4 or 5. Exclude any cell marked as water (6) on any date. Each year needs two or more valid dates. Take each index’s annual median, subtract and average complete 3 × 3 blocks. The water rule can remove genuine coastal transitions.

**Landsat.** Use bands 4, 5 and 6 with multiplier 0.0000275 and offset −0.2, retaining reflectance in [0,1]. Exclude QA_PIXEL bits 0–5 or 7 and all nonzero QA_RADSAT. No aerosol-confidence filter was added. Compute indices at 30 m before aggregation. The source window begins 105 m west and 85 m north of the target. Each 60 m cell overlaps 15/30/15 m of three columns and 5/30/25 m of three rows. Their outer product divided by 3600 gives area weights. Require every overlapping pixel and both scenes for each period. Average each date pair before differencing. The common frame intersects all optical checks.

**Seasonal timing.** The later-year dates fall six days later in the calendar. Separate early/late pairs give +0.0040/+0.0408 in spring and −0.0240/−0.0206 in August. Linear interpolation to April 25 or August 15 gives +0.0314 and −0.0190. The two signs persist under this simple timing adjustment. Harvest can violate linearity. Of 1,387 joint August matches, 135 have spring ΔNDVI ≥ +0.15.

## 2. Test the radiometry assumption

The legacy Earth Search items declare that the BOA offset has already been applied. Compare red, NIR and B11 against Collection 1 assets of the same ESA products using 0.0001 × DN − 0.1 for C1. Across 26,542,006 valid band-pixel pairs, every band passes the 0.003 reflectance tolerance at the 95th percentile. **The tails still matter.** There are 118,336 departures from the expected 1,000 DN separation, all at legacy DN 1. Of those, 1,053 are in SCL 4/5. The maximum absolute discrepancy reaches 0.046. The distributions are consistent with a lower-end floor in the harmonised products. B11 has no DN mismatches.

An alternative calculation discards any affected 20 m observation before recomputing both annual medians. This changes or removes 159 common cells. Valid support decreases to 45,465. August matches decrease to 1,383. The 449 repeats and seven final candidates remain. See [band checks](../data/radiometry.csv) and the [changed cells](../data/exclusions.csv). Both distributions represent the same underlying observations, so this comparison tests conversion and sensitivity only.

## 3. Look for a second physical signal

Average 36 positive Sentinel-1 VV terrain-corrected gamma nought intensity samples **in linear power** before converting to dB with 10 log₁₀(power). Sample spacing is 10 m. The nominal 20 × 22 m radar resolution means neighbouring samples are correlated. Keep descending orbit 36 and ascending orbit 131 separate. For each track require a median increase of at least 3 dB (approximately double power) and an increase of at least 1 dB for four of five chronologically paired dates. Require both tracks. Among all 45,524 cells, 291 pass this radar rule. Only seven also meet the optical rule in both seasons. Four-neighbour connectivity gives group sizes 1, 1, 1, 3 and 1.

- **Dates.** Remove one observation from each endpoint in all 25 combinations, using the same omissions across tracks. Recheck the median condition alone. These subsets overlap. Their pass counts do not measure probability.
- **Extra years.** Use annual August medians in dB, with 2–6 dates per track and year. Require min(2025, 2026) − max(2018, 2019) ≥ 3 dB separately on both tracks. Sites 01, 02, 03 and 04b pass. This rule allows intermediate reversals.
- **Footprints.** Hold optical support fixed. Recompute both radar criteria at all combinations of east and north offsets −10, 0, +10 m. Shift both years together, then shift only 2026. Each set includes the centre. Site 01 passes 5/9 and 7/9. Sites 02, 03 and 04b pass 9/9 in both. This checks sensitivity to plausible placement changes without estimating actual registration error.

## 4. Separate interpretation from validation

Dry soil, irrigation, surface roughness, viewing direction, shadow, layover and residual cloud can affect the result. Sentinel-1 changed from A/B in 2018 to C ⁄ D in 2026 and from RESORB to PREORB orbit sources here. Small roofs, structures on already bare ground and weak radar returns may be missed. The reported 3–54 cell sensitivity range depends on rule choices. There is no sampling-based confidence interval.

K1 and K2 are selected optical contrasts from an earlier study, with a repeating or reversing spring response. Neither these examples nor the seven candidates form an unbiased validation sample. The earlier 500 unlabelled 20 m footprints were reserved for a different optical target and are excluded here.

For an independent evaluation, first define the target, for example a transition to ≥50% permanent roofs or paved surfaces within a 60 m unit. Secure dated independent imagery for both endpoints, preferably ≤1 m and near the target dates, with documented interpretation and derived-label rights. Audit registration against independent control and record residuals. Check every flagged cell and use stratified probability sampling among the other 45,517 cells to estimate omissions. Use blinded double reading, adjudication, inclusion weights and uncertainty by stratum. Withhold area estimates when reference coverage is insufficient. For any learned classifier reserve geographically separated training and test blocks with buffers before tuning.

See [Olofsson et al. (2014)](https://doi.org/10.1016/j.rse.2014.02.015) on land-change area estimation and [Roberts et al. (2017)](https://doi.org/10.1111/ecog.02881) on spatial validation.
