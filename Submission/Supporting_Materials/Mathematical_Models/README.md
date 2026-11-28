# Mathematical Models

> **Timebase supersession (2026-11-29):** The numerical reports below were assembled under the earlier H0/H1 workflow. The current fifth-heat policy is H1/H2; H0 is historical only. H2 is a mechanism hypothesis, not a recovered exact timestamp sequence. Timebase-sensitive Q2/Q3 results have not yet been recalculated under H1/H2. Treat old H0/H1 tables as archived evidence, not as the final paper result. See [the current closure decision](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md).

This folder contains the paper-aligned model descriptions, historical final-validation records, supplementary identification audits, and references. The word “frozen” below refers to the historical model version and does not override the 2026-11-29 timebase decision.

| File | Coverage | Current release status |
|---|---|---|
| `Q1_Spectral_Reconstruction.md` | Multiscale screening, conservative repair, saturation lower bounds, continuous spectral reconstruction | Native-grid morphology archived; physical-time labels require review |
| `Q2_1_Gas_Curve_Reconstruction.md` | Oxygen-flow reconstruction, nonnegative integral spline, gas-curve smoothing and anomaly disposition | Historical H0/H1 freeze; H1/H2 timebase-sensitive outputs pending review/recalculation |
| `Q2_2_Oxygen_Dose_Relationships.md` | Oxygen-dose relationships and stage-dependent marginal emissions | Historical H0/H1 relationships; H1/H2 recalculation pending |
| `Q2_3_Mechanism_Literature.md` | Mechanism discussion and literature closure | Literature record; timebase interpretation superseded where stated |
| `q2_3_mechanism_references.bib` | Bibliography supporting the Q2.3 mechanism discussion | Reference record |
| `Q3_Integrated_Validation.md` | Integrated online Q1–Q2–Q3 forecast protocol and independent audit | H0/H1 source included; H2 runner and H1/H2 results absent |
| `Q3_Spectral_Gas_Model_Candidate.md` | Earlier ten-heat spectral/process candidate comparison | Exploratory historical candidate |
| `Q3_Physical_Chemistry_Audit_V2.md` | Measurement semantics and physical-chemistry limitations | Exploratory audit; unit interpretation remains qualified |
| `Q3_V5_Causal_Spectral_Report.md` | Earlier real-time spectral/feedback candidate and nested ten-heat validation | Exploratory historical candidate |

The Q2 supplementary audits do not replace the archived main conclusions. The Q3 documents describe different information sets, leads and scoring domains; do not combine their scores as if they were directly comparable. Before release, update the affected documents with the H1/H2 recalculation results and preserve these historical versions for audit.

## Q3 six-model archive

[Q3_Model_Ranking.md](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q3_Model_Ranking.md) indexes the six selected model families, their original methods and archived results; it preserves baseline and ablation evidence. Additional reports: [curve transfer](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q3_Curve_Transfer_Extra_Trees.md), [gradient boosting](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q3_HistGradientBoosting.md), [stage experts](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q3_Stage_Aware_Prediction_V1.md). A local copy of the [timebase closure](FIFTH_HEAT_TIMEBASE_CLOSURE.md) is included for standalone reading.

## Q2 comprehensive archive

[Q2_Model_Archive.md](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q2_Model_Archive.md) is the main Q2 index. The [latest V2 final freeze](Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) supersedes earlier delay conclusions. Original reports/literature are in Q2_Archive/; the [fifth-heat closure](FIFTH_HEAT_TIMEBASE_CLOSURE.md) supersedes historical timebase labels.

## H1/H2 partial validation

[H1_H2_Delivery_Validation.md](H1_H2_Delivery_Validation.md) records actual core replay and four conditional H2 scenarios. Historical freeze documents remain unchanged; this is not an identified H2 clock or final scientific release.

- [H1/H2 independent replay and Q2.3 V2](H1_H2_Delivery_Replay_and_Q2_3_V2.md): successful core driver replay from empty output, 25 exact CSV comparisons, complete available V2 replay and conditional H1/H2 primary sensitivity. E2/E6 full runners absent.


## Q2.3 formal delivery
[V2 sole formal framework](Q2_3_Final_Delivery.md); [V1 historical note only](Q2_3_V1_Historical_Note.md). Latest V2 replay, H1/H2 sensitivity and E2/E6 independent reconstructions supersede pending statements.
