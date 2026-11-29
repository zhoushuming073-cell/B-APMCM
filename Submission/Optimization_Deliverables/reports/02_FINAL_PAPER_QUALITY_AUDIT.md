# Final Paper Quality Audit Report (2026 APMCM Problem B)

- **Team Number**: `apmcm26314736`
- **Audit Scope**: Experimental authenticity, mathematical & code consistency, zero future-information leakage, bibliographic verification, prompt completeness, and 2026 APMCM submission compliance.

---

## 1. Experimental Credibility & Zero-Fabrication Audit

- **100% Real Data Provenance**: Every figure (`fig01`–`fig15`, `figA1`) and LaTeX table (`Tables 1–8`, `Tables A1–A2`) is generated deterministically from the official archive `data/raw/official/Data.zip` (SHA-256 `cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`), verified scenario caches `data/processed/scenarios/*.npz`, and re-executed outer-LOHO prediction logs (`results/h1_h2_replay_q3/integrated_90_*/predictions.csv.gz`).
- **Complete 10-Heat Inclusion (No Cherry-Picking)**: All ten heats (`6B03205` through `6C02108`)—explicitly including the disputed, lowest-scoring fifth heat `6C02057`—are displayed in full in the 3D spectral plates (`Figs. 4–5`), six process curves (`Fig. 6`), continuous dose curves (`Fig. 7`), paired lag contrasts (`Fig. 8D`), full-page LOHO forecast plates (`Figs. 10–11`), parity scatter overlays (`Fig. 13`), residual diagnostics (`Fig. 14E`), and Appendix fold tables (`Tables A1–A2`).
- **Strict Target-Time Alignment**: All LOHO trajectories (`Figs. 10–11` and `Fig. 14F`) plot observed `G_{h,g}(tau_det)` and forecast `\widehat{G}_{h,g}(tau_det)` at the exact target detector timestamp `tau_det` without any post-hoc horizontal shifting.

---

## 2. Zero Information Leakage & Non-Anticipativity Audit

- **Deterministic Cross-Check (`results/h1_h2_replay_q3/independent_qa.csv`)**:
  - **1,400 fold metric rows** across `H1`, `H2_random_711`, `H2_random_740`, `H2_random_763`, and `H2_shortcluster_740`: **0 clock violations**, **0 target mismatches**, max metric discrepancy `3.552714e-15` vs. archived ledgers.
  - **1,742,412 pointwise predictions**: sequential event-driven analyzer state-machine replay matches vectorized feedback updates with **`0.0` maximum absolute error**, confirming `s_h(tau_det) <= t_pub = tau_det - d_g` at every point.
  - **300 truncated-prefix re-executions**: slicing raw test-heat arrays at early, mid, and late cutoffs and re-running feature extraction + prediction yields maximum difference `3.552714e-14`, confirming zero future leakage from Q1/Q2 offline smoothers into Q3.
- **Zero-Peeking Model Selection**: Both within-family hyperparameter selection and the cross-family `Nested Inner-CV Selector` maximize 9-heat inner-LOHO `R^2` exclusively inside the training set, never consulting the held-out heat.

---

## 3. Mathematical Formulation vs. Code Consistency Audit

| Equation / Model | Verified Source File | Audit Result |
| --- | --- | --- |
| Q1 multiscale residual screen & bilateral shoulder gate (`Eqs. 1–2`) | `src/apmcm/q1/reconstruct.py` | Exact match (`0.65`/`0.35` weights, `99.9th` percentile on first `55%`, margins `15` frames / `40` channels, `D > 0.12`, `D > 2|p_- - p_+|`). |
| Q1 ceiling reconstruction (`Eq. 3`) & bilinear surface (`Eq. 4`) | `src/apmcm/q1/reconstruct.py` | Exact match; `Z = max(template, 65535)` described strictly as conditional clipping-consistent reconstruction. |
| Q2 nonnegative integral cubic B-spline & Huber IRLS (`Eqs. 5–6`) | `validate_q2_core.py`, `v4/run.py` | Exact match (`1.345 * max(1.4826*MAD, 0.1)`, 2 IRLS passes, `c >= 0` NNLS, analytic antiderivative exact to `<= 1.82e-12 m^3`). |
| Q2(b) equal-dose stage mean & marginal yield (`Eq. 7`) | `validate_q2_core.py` | Exact match (`Q* = 3,164.6 m^3` on H1; linear crossing interpolation on distinct dose nodes). |
| Q2(c) shift-aliasing proof (`Eq. 8`), V2 CCF (`Eq. 9`) & OVB (`Eq. 10`) | `q2_regime_delay_v2/final_check/run.py` | Exact match (`2 s` grid, `60 s` centered rolling mean, `180 s` window, `90 s` stride, `k in {0,2,...,90} s`). |
| Q3 extrapolated dose `u_h`, equal-heat ridge & experts, and causal feedback (`Eqs. 11–13`) | `model_core.py`, `model_core_h2.py`, `run.py`, `run_h2.py` | Exact match (`max(t, 1)` zero-safe denominator, `[-5, 5]` feature clip, `R = diag(1e-8, 1, ..., 1)`, `1 row/s` training subsampling, `alpha in {0.03, 0.3, 3.0}`, `s in {0.25, 0.5, 1.0}`, `gamma in {0.0, ..., 1.5}`, nonnegative output clipping). |

---

## 4. Bibliographic & Citation Authenticity Audit

All 12 references in `Submission/Manuscript_Source/GrandPrize_Workspace/main.tex` were verified against publisher records (Taylor & Francis / Sage, MDPI, SIAM, Springer, Elsevier, Wiley) and official competition notices:
- **[1]** 2026 APMCM Problem B official prompt & corrected Attachments 1–10 (`saikr.com/vse/apmcm26`).
- **[2]** **Corrected from erroneous baseline citation** to verified article: X. Wu, H. Zhao, Y. Xiao, J. Zhang, K. Wang, Y. Han, A. Yang, *An improved flue gas analysis model based on the correction of the converter mouth flame spectrum*[J], *Ironmaking & Steelmaking*, 2026, `doi:10.1177/03019233251382772`.
- **[3]** J. An, Y. Tan, Y. Zhao, X. Wu, Y. Han, A. Yang, *Applied Sciences*, 2026, 16(6): 3059, `doi:10.3390/app16063059`.
- **[4]** F. N. Fritsch, R. E. Carlson, *SIAM J. Numer. Anal.*, 1980, 17(2): 238–246, `doi:10.1137/0717021`.
- **[5]** C. Kattenbelt, B. Roffel, *Metall. Mater. Trans. B*, 2008, 39(5): 764–769, `doi:10.1007/s11663-008-9184-0`.
- **[6]** D. Dering, C. L. E. Swartz, N. Dogan, *Processes*, 2020, 8(4): 483, `doi:10.3390/pr8040483`.
- **[7]** X. Y. Cai et al., *J. Iron Steel Res. Int.*, 2024, 31(3): 595–607, `doi:10.1007/s42243-023-01072-7`.
- **[8]** S. Li, X. L. Wei, L. X. Yu, *Fuel*, 2011, 90(4): 1350–1360, `doi:10.1016/j.fuel.2011.01.022`.
- **[9]** S. Sandlöbes, D. Senk, L. Sancho, A. Diaz, *Steel Res. Int.*, 2011, 82(6): 632–637, `doi:10.1002/srin.201000223`.
- **[10]** B. Mitas, J. Schenk, *Metall. Mater. Trans. B*, 2024, 55(3): 1680–1689, `doi:10.1007/s11663-024-03058-6`.
- **[11, 12]** Compliant AI tool citations (`OpenAI Codex`, 2026-11-26 to 2026-11-29; `Google Antigravity / Gemini`, 2026-11-28 to 2026-11-29) per 2026 APMCM AI Notice 50212.

---

## 5. 2026 APMCM Format & Anonymity Compliance Audit

- **Main Body Page Limit ($\le 25$ pages)**: Verified — Page 1 = Summary Sheet, Page 2 = Contents, Main Body + References = Pages 3–23 (**23 pages total**, strictly $\le 25$); Appendices A–D = Pages 24–26, and Anonymized Python Source Supplement = Pages 27–178 (**178 total pages** in `Submission/Bapmcm26314736.pdf`; **26 pages** in `Submission/Reading_copy_optimized.pdf`).
- **Language & Font**: 11 pt Times (`newtxtext`/`newtxmath`), English only; **zero Chinese characters** (`Pages with CJK characters: []`) appear anywhere in `Bapmcm26314736.pdf`, `Reading_copy_optimized.pdf`, or any figure PDF/SVG.
- **Anonymity**: Header contains only `Team # apmcm26314736` and `Page X`; PDF metadata author/creator fields are blank; repository owner identifiers (including partial substrings) and local workstation paths are dynamically scrubbed from both prose and all Appendix D Python source listings (`Pages with anonymity leaks: []`).
