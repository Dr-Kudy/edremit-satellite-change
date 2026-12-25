# Source, access and redistribution record

First capture on **24 December 2026 UTC**. All 195 asset windows in [scenes.json](../data/scenes.json) were read again on **25 December 2026 UTC**. The code uses bounded reads of unsigned public locations. External service availability can change. Access terms and licences serve different purposes.

## Included sources

| Data | Source and terms | Project use |
|---|---|---|
| Sentinel-2 MSI Level-2A | [Earth Search](https://element84.com/earth-search), [AWS Open Data](https://registry.opendata.aws/sentinel-2-l2a-cogs/), [European Commission legal notice](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice) | Reproduction, distribution and adaptation permitted under the notice. Six legacy optical observations, six C1 visual observations, plus same-product C1 checks for the endpoint scenes. Project derivatives include RGB composites, masks, indices and aggregated differences. |
| Sentinel-1 RTC | [Planetary Computer STAC collection](https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-1-rtc), [Catalyst](https://catalyst.earth/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | The STAC record names Catalyst as processor and Microsoft as host and licensor. Reuse with credit, licence link and notice of changes. VV power means, shifts, time series and charts are derived here. |
| Landsat 8 Collection 2 Level-2 | [USGS DOI](https://doi.org/10.5066/P9C7I13B), [USGS public-domain statement](https://www.usgs.gov/faqs/are-landsat-data-cloud-still-considered-be-within-public-domain), [citation guidance](https://www.usgs.gov/centers/eros/data-citation/) | Eight USGS observations. Surface reflectance scaling, masking, area-weighted aggregation and date differences. Retain USGS credit. |

**Attribution to keep with shared derivatives**

Contains modified Copernicus Sentinel data 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025 and 2026. [Sentinel-1 RTC](https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc), processed by Catalyst and hosted by Microsoft, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Landsat imagery courtesy of the U.S. Geological Survey. Imagery was cropped, composited and resampled. Numerical measures were aggregated, differenced and screened. Interpretation belongs to this project. No endorsement or warranty from the providers is implied.

The [Planetary Computer access guide](https://planetarycomputer.microsoft.com/docs/concepts/sas/) describes temporary read tokens. The RTC description mentions accounts. Standard token requests succeeded without signing in during both captures. The code keeps temporary access strings in memory only. If service policy changes, use the local snapshot or obtain authorised access separately.

## Visual provenance

All displayed land imagery comes from measured Sentinel-2 B04/B03/B02 pixels. The four August panels use days 6/16/21 in 2018, 5/15/25 in 2021, 9/14/24 in 2024 and 6/14/24 in 2026. Keep SCL 4/5/6 for display and mask zero raw channels. Compute per-channel medians, then clip(2.8 × reflectance, 0, 1)^0.7. Water remains for orientation. Missing values appear black. The overview is a downsampled 2026 display. Each detailed square spans 660 m and the marked analysis unit spans 60 m. Nothing is inferred from JPEG colours. No synthetic satellite image, unlicensed background tile or provider screenshot is included.

## Excluded material and decisions

- Raw scenes, large raster windows, full service responses, signed URLs, reference keys, individual labels, private property data and earlier archives stay outside the repository. The snapshot includes small tabular derivatives and two display assets. The [manifest](../data/scenes.json) points to the inputs for authorised reprocessing.
- The earlier [CLMS 2018–21](https://doi.org/10.2909/3641fdef-fb65-42a6-b6ec-92d168a4191b) and [2021–24](https://doi.org/10.2909/a47db5d1-16f9-4576-9889-64c37493189c) checks used Sentinel-2-derived context ending in 2024. This package excludes the service maps and relies on neither product for selection or validation.
- The [HGM distribution route](https://www.harita.gov.tr/urun/ortofoto-goruntulerin-wms-uzerinden-sunulmasi/20) and [TKGM information system](https://www.tkgm.gov.tr/harita-dairesi-baskanligi/projeler/ortofoto-bilgi-sistemi) did not establish an openly reusable, dated, sufficiently detailed Edremit pair for both endpoints. No imagery from those services is redistributed. This finding describes the scope of the search.
- The project owner authorised publication of this portfolio on 25 December 2026. No software licence has been selected; no blanket open-source licence or exclusive personal authorship is claimed. Third-party data retain their own terms. Refer to the source notices above for data reuse. AI helped implement the pipeline, propose and test rules, write documentation and draw the figures from data. Independent review remains outstanding.
