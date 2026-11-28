# Figures

The `paper/` directory contains the six English PDF figures used by the historical paper snapshot.

| Figure | Description |
|---|---|
| `spectra_1.pdf`, `spectra_2.pdf` | Native-grid spectral surfaces for the ten heats |
| `repair_example.pdf` | Illustrative approved spectral repair |
| `process_curves.pdf` | Six Q2 process/gas curves |
| `lag_identification.pdf` | Flow-bin lag summaries and known-delay simulation |
| `forecast_folds.pdf` | Held-out heat forecast comparison with and without feedback |

> **Release caveat (2026-11-29):** the current process, lag and forecast figures retain the historical H0 clock or H0/H1 results. H0 is no longer a formal fifth-heat scenario; H1/H2 are the current formal hypotheses. These PDFs must be regenerated or explicitly replaced after the timebase-sensitive Q2/Q3 analyses are updated. The Q1 spectral morphology can be retained where unchanged, but any physical-second labels must be reviewed.

## Regeneration of the historical snapshot

From the `Supporting_Materials/` root, after installing dependencies, setting `PYTHONPATH=Source_Code`, and preparing the official input archive:

```powershell
python Source_Code/experiments/q1_spectral_reconstruction/run.py
python Source_Code/experiments/q2_finalization/run.py
python Source_Code/scripts/build_figures.py --curves Results/Q2/final_freeze_2026-11-28/final_curves.csv
```

The builder writes PDFs to `Figures/paper/`. It uses Q1's generated scenario arrays, Q2.1 final curves, frozen Q2.3 validation tables, and the compact Q3 feedback-ablation table. This command reproduces the historical figure workflow; it does not create the missing H2 analyses or certify the current scientific release.

## Q2 historical figures

Q2_Historical/ preserves the available root results/q2 figures by research-line directory. These are historical research figures, not automatically part of the final manuscript and not revised to H1/H2. See [Q2 archive](../Mathematical_Models/Q2_Model_Archive.md).
