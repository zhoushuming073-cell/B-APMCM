# Figures

The `paper/` directory contains the six English PDF figures used by the archived paper snapshot. Figures using the historical H0 timebase must be reviewed against the [2026-11-29 fifth-heat closure](../../../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md) before final submission.

| Figure | Description |
|---|---|
| `spectra_1.pdf`, `spectra_2.pdf` | Native-grid spectral surfaces for the ten heats |
| `repair_example.pdf` | Illustrative approved spectral repair |
| `process_curves.pdf` | Six Q2 process/gas curves |
| `lag_identification.pdf` | Flow-bin lag summaries and known-delay simulation |
| `forecast_folds.pdf` | Held-out heat forecast comparison with and without feedback |

## Regeneration

From the `Supporting_Materials/` root, after installing dependencies, setting `PYTHONPATH=Source_Code/src`, and preparing the official input archive:

```powershell
python Source_Code/experiments/q1_spectral_reconstruction/run.py
python Source_Code/experiments/q2_finalization/run.py
python Source_Code/scripts/build_figures.py --curves Results/Q2/final_freeze_2026-11-28/final_curves.csv
```

The builder writes PDFs to `Figures/paper/`. It uses Q1's generated scenario arrays, the Q2.1 final curves, frozen Q2.3 validation tables, and the compact Q3 feedback-ablation table. The Q3 feedback figure is based on the archived ablation table; it does not imply that the archived integrated Q3 runner has been independently rerun.
