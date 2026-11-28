# Q1 / Q2.1 Appendix Figures — H1/H2 Update (2026-11-29)

This is an append-only update. Earlier appendix figures are intentionally retained; this directory contains the new version only.

## Files

- `q1_anomaly_saturation_summary.pdf` / `.svg`: Q1 native-grid anomaly and saturation audit summary.
- `q2_1_raw_reconstruction_all_heats.pdf`: 11-page Q2.1 process-channel diagnostic pack (nine non-fifth heats, plus fifth-heat H1 and H2 scenarios).
- `q2_1_raw_reconstruction_<HEAT>.svg`: individual pages for the nine non-fifth heats.
- `q2_1_raw_reconstruction_6C02057_H1.svg` and `_H2.svg`: fifth-heat scenario pages.
- `q1_audit_counts.csv`: frozen Q1 native-grid count table used by the Q1 figure.
- `build_q1_q2_1_figures.py`: regeneration script.
- `figure_manifest.md`: file inventory and interpretation rules.

## Timebase policy

- Non-fifth heats: 0.5 seconds per recorded row.
- Fifth heat H1: approximately 1 second per recorded row.
- Fifth heat H2: approximately 0.5-second latent sampling with irregular missing records. Since the missing-record locations are not uniquely identified, no second-based smoother is imposed under H2.

## Measurement semantics

CO and CO2 are plotted in native recorded units. Their concentration-versus-flow semantics are not established here, so the figures do not interpret these channels as absolute gas flow or emissions.

## Reproduction

From the repository root, install `pandas`, `matplotlib`, `scipy`, and `pyxlsb`, then run:

```bash
python Submission/Supporting_Materials/Figures/appendix/H1_H2_update_2026-11-29/build_q1_q2_1_figures.py
```

If the official archive is stored elsewhere, pass `--data-zip PATH`. The script reads the original XLSB workbooks without modifying them. Q1 counts are loaded from `q1_audit_counts.csv`; they are frozen audit results and are not recalculated by this figure script.
