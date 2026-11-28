# Independent H1/H2 delivery replay and Q2.3 V2 validation

Source snapshot: `6f50ab16cc0aabd41bb63a34c4fed99ab375a889`. Official Data.zip SHA-256: `cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`.

## Verdict

The existing delivery core driver has now completed from an empty output directory, using the recorded local environment and original data. All 25 checked compact CSV files match the preceding archived validation byte-for-byte, including the Q1 summary, Q2 core/relationship/lag tables, and all five Q3 runs. Q3 has 1,400 fold/model/feedback scores, zero raw target mismatches and zero feedback-clock violations. Maximum independent metric discrepancy 3.55e-15. This is a reproducibility check of the selected core workflow, not a fresh independent virtual environment or replay of every historical candidate.

The available historical Q2.3 V2 scripts E1, E3–E5, final long-window check and direct stage comparison have all completed. E1 profiles/regimes SHA-256 equal original published hashes exactly (the local dependency uses the validated V4 numerical-core transcription, with a minimal archived parameter reference; E1/E345/final-check script blobs match GitHub). The process CSV from the fresh core driver is byte-identical to E1 input. The final-check stage and synthetic summary CSV blobs match their original repository artifacts. E2 and E6 complete original runners are absent; no claim of rerunning those.

## Historical V2 execution

- E3–E5: 13 configurations, 130 model summary rows, 1,210 leave-heat-out rows, 1,200 semisynthetic panels (3,600 model-level results).
- Final long-window and stage checks: 4,200 circular-shift panels and 2,400 semisynthetic panels.
- Nine undisputed heats, primary 180 s long window: CO low/mid/high lag 28/47/38 s, CO2 46/59/39 s.
- Nine-heat common650 free low/high candidate delays: CO 48/24 s, CO2 30/78 s. Leave-heat-out error does not establish a stable flow-delay relation.

## H1/H2 primary sensitivity

Four H2 conditional axes are unchanged from the earlier replay (random 711/740/763 s and short-cluster 740 s). No raw observation is added or modified. Fifth-heat signals are derived by aggregating observed rows into physical 2 s bins, linearly interpolating empty internal bins only, and dropping the incomplete terminal bin. This is an offline conditional signal-processing choice, not a recovered acquisition timeline. The nine other heats retain the original V2 processing. The fifth heat has 18, 22, 24, 42 empty bins respectively on those axes. H1 retains its original binning.

| Scenario | CO low minus high lag (s) | CO2 low minus high lag (s) | Matched heats |
|---|---:|---:|---:|
| H1 | -5.5 | -15 | 10 |
| H2_random_711 | 3 | -15 | 10 |
| H2_random_740 | -5.5 | -17 | 10 |
| H2_random_763 | -1 | -16 | 9 |
| H2_shortcluster_740 | -5.5 | -15 | 10 |

Positive difference would support shorter apparent lag at higher flow. None of the five primary long-window comparisons exhibits a nonincreasing low/mid/high pattern in either gas. The direct-stage CO sign varies; CO2 differences are negative. On common650, free-model CO leave-heat-out RMSE is slightly better than no-input baseline only for H1 (6.083274 vs 6.086839), and worse in all four H2 cases; CO2 free model is worse in all five. These results do not robustly identify a decreasing flow–lag relationship, nor a physical transport delay. The H2 supplement covers primary long-window, direct-stage and common650 only, with 300 circular-shift replicates per gas/scenario/test (6,000 additional panels), not the entire historical grid under each H2 axis.

## Reproduction

From Supporting_Materials, with the recorded dependencies installed and a fresh work directory:

```bash
python Source_Code/experiments/delivery_validation_h1_h2/run_validation.py --archive /path/to/Data.zip --out /path/to/empty_core_workdir --workers 4
```

Then use the original E1, E345 and final-check entries with the regenerated process CSV. The original scripts and CLI flags remain unchanged; see [V2 README](../Source_Code/experiments/q2_regime_delay_v2/README.md) for exact commands. The H2 adapter is [h2_sensitivity.py](../Source_Code/experiments/q2_regime_delay_v2/h2_sensitivity.py).

## Evidence

[Replay comparison](../Results/Delivery_Validation_H1_H2_Replay/clean_replay_comparison.csv) · [Independent Q3 QA](../Results/Delivery_Validation_H1_H2_Replay/independent_qa.csv) · [Manifest](../Results/Delivery_Validation_H1_H2_Replay/manifest.json) · [V2 detailed results](../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/) · [Full simulated/lag-window tables](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/Detailed_Validation_Tables.zip).

Raw-equivalent E1 profiles, raw workbooks, full Q1 scenarios and Q3 predictions are not duplicated; regenerate as needed. The original historical results are unchanged. The selected core replay and available V2 validation are complete; E2/E6 source recovery, any full H1/H2 model-selection/candidate sweep, independent installation/package tests, manuscript and final ZIP reconciliation remain separate. No fabricated H2 observations or physical timestamps.
