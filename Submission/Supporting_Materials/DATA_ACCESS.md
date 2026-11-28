# Official data access

Obtain the corrected Problem B `Data.zip` from the [competition page](https://www.saikr.com/vse/apmcm26), using its B-problem correction notice. In the research checkout Git LFS also stores `data/raw/official/Data.zip`. The corrected archive in this checkout passed SHA-256 and ZIP member validation. [Workbook map](Processed_Data/metadata/manifest.csv) · [Audit table](Processed_Data/metadata/audit.csv)

- SHA-256 `cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`.
- 117,196,772 bytes, ten XLSB workbooks, 13,589 observed rows and 2,047 spectral channels per frame.
- Keep original files read-only. Prepare inputs in an extracted working copy with the commands in [Reproducibility](REPRODUCIBILITY.md). The official observations and raw-equivalent caches are outside the support ZIP. Redistribution permission has not been verified for a new release.
- The timebase is scenario-dependent for 6C02057. Both gas channels remain in recorded instrument units pending independent confirmation of concentration versus absolute flow.
