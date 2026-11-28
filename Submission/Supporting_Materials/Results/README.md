# Results

Only compact archived paper-snapshot results and QA summaries are included. Full raw observations and large raw-equivalent caches are excluded.

- `Q1/`: reconstruction summaries, diagnostics, and peak/saturation audits.
- `Q2/`: historical Q2.1, relationship, response-lag, robustness, and identifiability tables.
- `Q3/integrated_validation/`: compact integrated-validation summaries and independent QA.
- `Q3/spectral_gas_prediction/`: compact earlier candidate-model metrics.
- `Q3/feedback_ablation/`: compact feedback-ablation results used by the paper figure.
- `Q3/physical_chemistry_v2/`: measurement-semantics and tail-composition audit.

## Timebase status

The Q2/Q3 numerical tables currently stored here reflect the earlier H0/H1 workflow. The 2026-11-29 closure makes H1/H2 the formal fifth-heat hypotheses and retains H0 only as historical evidence. **No H2 result set is currently included.** The compact Q3 integrated-validation tables are archived results, not a fresh H1/H2 run. Do not cite historical H0 figures as final paper results until the affected analyses are recomputed or their sensitivity bounds are explicitly reported.

Large prediction-level records and local caches are intentionally omitted where the reproduction scripts can regenerate them from the official archive. Their absence should be stated; compact summaries are not a substitute for the executable workflow.

## Q3 six-model archive

[Historical ranking CSV](Q3/model_ranking_historical.csv) and [method/reproduction index](../Mathematical_Models/Q3_Model_Ranking.md). Additional compact results are in Q3/curve_transfer, Q3/boosted_curve, Q3/stage_aware_v1 and Q3/v5_causal_spectral. All are historical results, not new computations.

## Q2 expanded archive

[Q2 index](../Mathematical_Models/Q2_Model_Archive.md) links the expanded historical tables, V2 final-check summaries and fifth-heat experiments. See [excluded large/point-level tables](Q2/ARCHIVE_EXCLUSIONS.md). Historical figures are in ../Figures/Q2_Historical/. No new H1/H2 result set.

## H1/H2 executed validation results

[Delivery_Validation_H1_H2](Delivery_Validation_H1_H2/) contains actual Q1 native-grid, Q2 core, and five Q3 nested-LOHO runs, including 1400 fold-score records, logs, QA, environment and a per-file integrity manifest. H2 candidates are conditional axes, not reconstructed timestamps. Earlier H0/H1 snapshots remain historical.

## Independent replay
[Delivery_Validation_H1_H2_Replay](Delivery_Validation_H1_H2_Replay/) contains exact CSV comparison, independent QA, manifest, full available V2 replay and primary H1/H2 sensitivities. See [replay report](../Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md).


## Q2.3 selected result scope
Formal [V2 replay](Delivery_Validation_H1_H2_Replay/Q2_3_V2/) and [E2/E6 new evidence](E2_E6_Reimplementation/) are indexed by [V2 delivery](../Mathematical_Models/Q2_3_Final_Delivery.md). Standalone V1 results are removed; shared Q2.1/Q2.2 and core replay diagnostics remain as provenance, not a parallel formal model.
