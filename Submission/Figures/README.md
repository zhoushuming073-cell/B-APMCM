# Figures

This directory contains the six English PDF figures used by the historical paper snapshot. The PDFs exist, but they are not yet the final H1/H2 figure set.

| Figure | Description |
|---|---|
| `spectra_1.pdf`, `spectra_2.pdf` | Native-grid spectral surfaces for the ten heats |
| `repair_example.pdf` | Illustrative approved spectral repair |
| `process_curves.pdf` | Six Q2 process/gas curves |
| `lag_identification.pdf` | Flow-bin lag summaries and known-delay simulation |
| `forecast_folds.pdf` | Held-out heat forecast comparison with and without feedback |

> **Release caveat (2026-11-29):** the current process, lag and forecast figures use the historical H0 clock or H0/H1 results. The latest fifth-heat closure retains H1/H2 as formal hypotheses and H0 only as historical evidence. Rebuild the affected figures after Q2/Q3 timebase-sensitive analyses have been recalculated. Do not relabel H0 plots as H2.

The current paper figure builder uses archived Q2/Q3 tables. It reproduces the historical snapshot only; it does not generate H2 results or certify scientific release readiness. See [../RELEASE_CHECKLIST.md](../RELEASE_CHECKLIST.md).


Q2.3 formal delivery uses V2 only. The existing `lag_identification.pdf` is an asset of the historical paper snapshot, not a final lag result. Replace it with V2 output using `python Supporting_Materials/Source_Code/scripts/build_figures.py --v2-lags-only` during manuscript rebuild.
