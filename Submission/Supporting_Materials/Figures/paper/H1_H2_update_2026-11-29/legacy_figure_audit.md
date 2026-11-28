# Legacy paper figure audit

The earlier [paper asset directory](../../../../Figures/) belongs to research snapshot `7eb12ef`. The table records the source and disposition of each PDF. Files stay with the snapshot for provenance.

| Old figure | Clock, data and units | Disposition |
| --- | --- | --- |
| [spectra_1.pdf](../../../../Figures/spectra_1.pdf) | Repair scenario and measured ceilings are on the native frame/wavelength grid. The plot applies 0.5 s per row to all five panels, including 6C02057. The display unit is recorded intensity divided by 1,000. | Historical seconds for the fifth panel. Recompute its display on a frame-index axis or label explicit conditional clocks before reuse. |
| [spectra_2.pdf](../../../../Figures/spectra_2.pdf) | Contains attachments 6–10. Their 0.5 s row spacing agrees with H1/H2. The optics are recorded intensity and a repair scenario, with ceiling points marked. | Verify captions and lower-bound interpretation before reusing the clock-invariant panels. |
| [repair_example.pdf](../../../../Figures/repair_example.pdf) | An approved offline repair from 6B03205, with a wavelength section and a 0.5 s frame spacing. Signal axis uses recorded intensity. | The clock is unaffected. Describe it as an offline diagnostic, with the separate one-sided method for real-time Q3. |
| [process_curves.pdf](../../../../Figures/process_curves.pdf) | Six historical H0 curves, including the wrong formal clock for 6C02057. Gas axes already use channel units and channel units × seconds. | Use the [new Q2.1 diagnostic appendix](../../appendix/H1_H2_update_2026-11-29/README.md) for the available clock-specific views. A fully reconciled, six-curve H1/H2 replacement would require scenario-specific pointwise outputs and a decision about physical seconds on H2. |
| [lag_identification.pdf](../../../../Figures/lag_identification.pdf) | Historical pre-V2 flow-bin summaries and recovery within ±2 s. The copied asset was already removed from the V2-only support tree before this update. | Use [V2 lag sensitivity](q2_3_v2_lag_sensitivity.pdf) and the [V2 semisynthetic diagnostic](../../Q2_3_V2/lag_identification_v2.pdf). These estimate apparent lags. |
| [forecast_folds.pdf](../../../../Figures/forecast_folds.pdf) | Uses historical ablation scores from the older paper, including H0. R² is dimensionless. | Use [current held-out scores](q3_heldout_performance.pdf), [matched family comparison](q3_component_comparison.pdf), and [feedback schedules](q3_feedback_sensitivity.pdf). Use saved pointwise predictions only after a verified replay regenerates them. |

[Historical builder](../../../../Figures/build_figures.py) · [Fifth-heat clock decision](../../../Mathematical_Models/FIFTH_HEAT_TIMEBASE_CLOSURE.md)
