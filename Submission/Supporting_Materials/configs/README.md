# Configuration

- `data.yaml`: official input archive fingerprint, expected workbook count/record count, and local cache paths.
- `q1.yaml`: Q1 reconstruction settings.
- `q3/spectral_gas_prediction.yaml` and `q3/v5_causal_spectral.yaml`: Q3 component/candidate settings.
- `q2/timebase_scenarios.yaml`: retained historical Q2 timebase-audit configuration. Its source archive and `run_all.py` are not part of this submission snapshot; it is kept as provenance, not advertised as a standalone reproduction entry point.

All relative paths are interpreted from the `Supporting_Materials/` root unless the individual legacy experiment explicitly documents otherwise.
