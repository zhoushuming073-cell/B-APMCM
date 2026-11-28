# Processed Data

Only compact, non-raw metadata is included here.

- `metadata/audit.csv`: workbook-level structure and quality audit.
- `metadata/distributions.csv`: compact field distribution summaries.
- `metadata/manifest.csv`: attachment-to-heat mapping and workbook fingerprints.
- `metadata/checksums.sha256`: input and metadata checksums.
- `metadata/q2_source_workbooks.csv`: Q2 workbook provenance.
- `metadata/problem_source.txt`: extracted problem-statement text for reference.
- `metadata/SOURCE_MANIFEST_original.tsv`: historical pre-reorganization source inventory. Its `source_path` column intentionally records the original directory layout, not the new paths.

The official `Data.zip`, XLSB workbooks, extracted spectra, process-level raw-equivalent CSVs, and NPZ caches are excluded. They must be supplied locally to the preparation script and must remain outside the final submission ZIP.
