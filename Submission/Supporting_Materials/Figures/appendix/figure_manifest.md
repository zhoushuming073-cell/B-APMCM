# Q1 and Q2.1 Appendix Figure Manifest

Generated assets are vector-first (PDF for paper assembly; SVG for inspection and reuse).

## Q1 anomaly and saturation audit

- Figure: `q1_anomaly_saturation_summary.pdf` / `.svg`.
- Source: `Submission/Supporting_Materials/Results/Q1/finalization/q1_full_reconstruction_summary.csv`.
- Cross-check: `Submission/Supporting_Materials/Results/Q1/finalization/q1_saturation_structure.csv`.
- Frozen source table Git blob SHA: `a07b1b6e60cf6341e6ef3194c23a7050bbb9c84e`.
- Saturation structure Git blob SHA: `348159d028713d74fbcbd23abd72724f60d2569b`.
- Aggregate counts: 51,236 screened candidates; 5,074 approved anomaly repairs; 14,805 saturated observations; 14,373 template-repaired; 432 unresolved.
- Candidate counts are screening flags, not confirmed sensor faults.

## Q2.1 raw and smoothed process-channel appendix

- Figure: `q2_1_raw_reconstruction_all_heats.pdf` (10 pages) plus one SVG per heat.
- Source: `data/interim/extracted/process.csv` (Git blob SHA: `25a8f164274ff96e868ff447d28a4d1c80353b50`; 13,589 rows across 10 heats).
- Horizontal axis is sample row, not elapsed seconds.
- Oxygen is displayed as the recorded cumulative counter and its row-wise increment; no second-based flow is inferred.
- CO and CO2 are displayed in native recorded units because source headers and problem wording have a concentration-versus-flow ambiguity. No absolute gas-flow or emission claim is made.
- The K2 overlay (2-second local means, 2-second knot spacing, PCHIP) is shown only for the nine non-fifth heats, where the 0.5-s/row mapping is not affected by the fifth-heat timebase decision.
- Heat `6C02057` is raw-only. Its H1/H2 downstream reconstruction is pending; no legacy H0/H1 fit is presented as current.

## Reproduction

From the repository root:

```bash
python Submission/Supporting_Materials/Source_Code/scripts/build_q1_q2_1_figures.py
```

The script reads committed processed data and frozen Q1 summaries. It does not modify raw data or run new model fitting beyond the documented K2 plotting smoother.

## Output paths

- `Submission/Supporting_Materials/Figures/appendix/`
- `Submission/Supporting_Materials/Source_Code/scripts/build_q1_q2_1_figures.py`