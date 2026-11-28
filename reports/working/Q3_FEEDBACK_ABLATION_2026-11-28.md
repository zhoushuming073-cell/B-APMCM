# Q3 feedback ablation (2026-11-28)

Scope: integrated_90, official H0, Q2 90 s lag-window results, all ten outer held-out heats. The 5 s feedback model is the engineering candidate. Three variants use identical raw detector-time targets and fold-specific forecast leads (12–14 s), scoring from detector time 60 s.

| Variant | CO macro R² | CO2 macro R² |
|---|---:|---:|
| Fixed 5 s feedback | 0.964902 | 0.894178 |
| Same model, feedback disabled | 0.856103 | 0.638057 |
| No feedback, inner model selection repeated | 0.846859 | 0.696064 |

The fixed-model ablation sets the gain to zero without changing the chosen base model. The retuned variant is the previously archived no-feedback candidate selected in inner folds. The CO retuned outer score is slightly lower than the fixed-model ablation, illustrating finite-sample selection variability. These are retrospective out-of-fold scores, not independent new-heat evidence.

The archived script checks reconstructed predictions against the original integrated run before calculating ablation metrics. The byte-identical script and aggregate summary are stored here; the per-fold R² table is a column subset transcribed from the complete original fold table. The full 74,334-row prediction archive and complete fold table are retained in Q3_Feedback_Ablation.zip. Reproduction requires the integrated validation package's run.py, model_core.py, cache and integrated_90 outputs: place the script beside those two modules and execute with the original integrated configuration. The script alone is not standalone. No production model is changed. No Q1/Q2 frozen file is changed.

For paper reporting, distinguish feedback-assisted forecasts from the no-feedback forecast, and retain the fifth heat. The contribution of ongoing spectrum is modest relative to process and feedback information.
