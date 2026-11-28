# Supporting materials · 2026 APMCM Problem B

This is the support-only handoff. Q2.3 uses V2. The selected core replay uses H1 and four conditional H2 axes for the fifth heat. Historical H0/H1 results are indexed for comparison.

| Component | Contents |
| --- | --- |
| [Mathematical_Models](Mathematical_Models/README.md) | Equations, model decisions and evidence |
| [Source_Code](Source_Code/README.md) | Data preparation, run instructions, figure generators and package checks |
| [Processed_Data](Processed_Data/README.md) | Compact audit and provenance |
| [Results](Results/README.md) | Frozen and exploratory tables, H1/H2 core replay and V2 sensitivity |
| [Figures](Figures/README.md) | Current V2 lag figures, [seven H1/H2 research figures](Figures/paper/H1_H2_update_2026-11-29/README.md), and versioned Q1/Q2.1 appendix figures |
| [configs](configs/README.md) | Data and experiment configuration |
| [pyproject.toml](pyproject.toml) · [requirements.lock.txt](requirements.lock.txt) | Package metadata and Windows CPython 3.13 lock |

| Part | Source and method | Results and figures |
| --- | --- | --- |
| Q1 | [Reconstruction](Mathematical_Models/Q1_Spectral_Reconstruction.md) · [core replay](Source_Code/experiments/delivery_validation_h1_h2/README.md) | [Frozen summary](Results/Q1/finalization/q1_full_reconstruction_summary.csv) · [updated appendix](Figures/appendix/H1_H2_update_2026-11-29/README.md) |
| Q2.1/Q2.2 | [Q2 model index](Mathematical_Models/Q2_Model_Archive.md) · [core replay](Source_Code/experiments/delivery_validation_h1_h2/README.md) | [H1/H2 output](Results/Delivery_Validation_H1_H2/) · [Q2.1 diagnostics](Figures/appendix/H1_H2_update_2026-11-29/q2_1_raw_reconstruction_all_heats.pdf) |
| Q2.3 V2 | [Final scope](Mathematical_Models/Q2_3_Final_Delivery.md) · [V2 run instructions](Source_Code/experiments/q2_regime_delay_v2/README.md) | [V2 replay](Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/) · [E2/E6 evidence](Results/E2_E6_Reimplementation/) · [V2 figure](Figures/Q2_3_V2/README.md) |
| Q3 | [Integrated model](Mathematical_Models/Q3_Integrated_Validation.md) · [H1/H2 replay](Source_Code/experiments/delivery_validation_h1_h2/README.md) | [H1/H2 scores](Results/Delivery_Validation_H1_H2/) · [historical H0/H1 scores](Results/Q3/integrated_validation/) |

H2 axes are conditional missing-frame scenarios. The Q2.1 appendix shows H2 by observed row. CO and CO₂ have unresolved measurement semantics. V2 estimates apparent response shifts and finds no robust decreasing flow–lag relationship. E2/E6 replacements are independent implementations. Q3 H2 covers the selected integrated model, and candidate rankings remain exploratory on the same ten heats.

Follow the [handoff instructions](SUPPORT_HANDOFF.md) to install, verify and build. The separately supplied official corrected archive has SHA-256 `cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`. Original inputs and local caches stay outside the support ZIP. The manuscript, AI declaration and signed commitment have separate release checks.
