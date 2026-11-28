# Q2.3 — V2 sole formal delivery

**V2 is the sole selected Q2.3 framework.** V1 is a [historical note only](Q2_3_V1_Historical_Note.md). The estimates are apparent response shifts, not identified physical transport times.

## Primary evidence
Nine undisputed heats, positive Pearson main setting (180 s window, 60 s detrending, 0–90 s search): CO low/mid/high 28/47/38 s; CO2 46/59/39 s. Representative tertile flows 4.745/4.872/5.147 m³/s are not actual low/high regimes. Direct-stage 60 s window/60 s detrending, approximate regimes 2.41 and 4.84 m³/s: CO low/high 42/43 s, CO2 42/58 s; heat-paired low-minus-high medians −1 and −16 s, not necessarily differences of marginal medians.

H1, H2 random 711/740/763 s and short-cluster 740 s: direct-stage paired low-minus-high CO −5.5/+3/−5.5/−1/−5.5 s, CO2 −15/−15/−17/−16/−15 s. None of the five primary long-window comparisons exhibits a nonincreasing low/mid/high pattern in either gas. No robust decreasing flow–lag relation or unique physical delay is identified; the conditional mechanism is not falsified. Historical 14/48/24/72 s are not physical truth; Q3 leads selected independently in training folds.

## Formal materials
- [V2 lag figure and source tables](../Figures/Q2_3_V2/README.md)
- [V2 final freeze](Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md)
- [Actual V2 replay and primary H1/H2 sensitivity](H1_H2_Delivery_Replay_and_Q2_3_V2.md)
- [E2/E6 independent reimplementations and isolated validation](E2_E6_Reimplementation_and_Isolated_Validation.md)
- [V2 source and reproduction instructions](../Source_Code/experiments/q2_regime_delay_v2/)
- [Original V2 compact results](https://github.com/zhoushuming073-cell/B-APMCM/tree/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Results/Q2/regime_delay_v2)
- [Replayed V2 results](../Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/)
- [E2/E6 new evidence](../Results/E2_E6_Reimplementation/)
- [Physical mechanism and references](Q2_3_Mechanism_Literature.md)

Available E1/E345/final-check/stage scripts replayed. E2/E6 original full runners remain absent; tested independent reimplementations are not original code. H2 axes are conditional, not recovered timestamps; the entire historical grid was not rerun on each H2 axis. Selected core replay and isolated offline installation completed. Package verification is described in the [handoff](../SUPPORT_HANDOFF.md). The manuscript is pending.
