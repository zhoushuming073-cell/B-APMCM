# Configuration

- `data.yaml`: official input archive fingerprint, expected workbook count/record count, local cache paths, and a legacy 0.5 s row-spacing value used by existing extraction/Q1 code.
- `q1.yaml`: historical Q1 reconstruction settings.
- `q3/spectral_gas_prediction.yaml` and `q3/v5_causal_spectral.yaml`: historical Q3 component/candidate settings.
- `q2/timebase_scenarios.yaml`: retained historical Q2 timebase-audit configuration. Its source archive and `run_all.py` are not part of this submission snapshot; it is kept as provenance, not advertised as a standalone reproduction entry point.

**Important:** the 0.5 s value and H0/H1 scenario labels in these files predate the 2026-11-29 fifth-heat closure. H0 is historical only; H1/H2 are the current formal hypotheses. There is no H2 integrated Q3 configuration in this directory. Do not treat the scalar `sample_interval_s` as a universal official timebase or use these legacy configurations as proof that the H1/H2 analysis is complete.

All relative paths are interpreted from the `Supporting_Materials/` root unless the individual legacy experiment explicitly documents otherwise.
