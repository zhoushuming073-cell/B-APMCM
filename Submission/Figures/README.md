# English figures for Problem B

The six PDFs are based on the corrected ten-heat study at research revision `df7af6f`. The plotted operating time uses the historical H0 clock. Under the [2026-11-29 fifth-heat closure](../../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md), H0 is retained for historical audit only; time-dependent figures require review and, where applicable, regeneration under H1/H2 before final submission. English labels and layout were prepared with Codex assistance. The plots contain no registration number or author names.

| Figure | Source and interpretation |
| --- | --- |
| [Spectral surfaces 1–5](spectra_1.pdf), [6–10](spectra_2.pdf) | Native-grid full-resolution scenario matrices in `data/processed/scenarios`. At ceiling pixels apply the frozen conditional lower-bound rule. Red marks are ceiling locations. The display samples every tenth time and eighth wavelength node plus endpoints. |
| [Repair example](repair_example.pdf) | Largest absolute log-intensity change among approved repairs in attachment 1. A deliberately visible illustration, with no claim of verified natural abnormality. |
| [Six process curves](process_curves.pdf) | H0 subset of the frozen Q2.1 pipeline. Signals have recorded channel units; integrals become physical volumes under the official volumetric-rate interpretation. |
| [Delay identification](lag_identification.pdf) | Observed flow-bin summaries and the known-delay simulation at signal-to-noise ratio one, in `results/q2/q2_3_final_validation_2026-11-28`. |
| [Out-of-heat forecasts](forecast_folds.pdf) | `results/q3/feedback_ablation/fold_r2.csv`. Both variants have identical detector-time targets. The open-loop variant reselects the model without feedback. |

From the repository root, with the checked-out LFS scenario files and extracted process data present:

```bash
python experiments/q2_finalization/run.py --out results/q2/figure_curve_cache
python Submission/Figures/build_figures.py --curves results/q2/figure_curve_cache/final_curves.csv
```

The online integrated Q3 experiment uses an adaptation of the offline spectral and oxygen routines. Its reported scores, observed gas targets and alternative leads are documented in [the integrated validation report](../../reports/working/Q3_INTEGRATED_VALIDATION_2026-11-28.md).
