# Detailed Changelog: Grand-Prize Optimization vs. 22-Page Gemini Baseline

- **Team Number**: `apmcm26314736` (2026 APMCM Problem B)
- **Baseline Manuscript**: `Submission/Archive/Bapmcm26314736_gemini_22p_baseline.pdf` (22-page reading body + source listings, commit `a17afb1` on `Gemini-paper`)
- **Optimized Manuscript**: `Submission/Manuscript_Source/GrandPrize_Workspace/main.tex` $\to$ `Submission/Reading_copy_optimized.pdf` (26 pages) & assembled `Submission/Bapmcm26314736.pdf` (178 pages)

---

## 1. High-Level Structural & Page-Budget Upgrade

| Component | 22-Page Gemini Baseline | Optimized Grand-Prize Edition | Rationale |
| --- | --- | --- | --- |
| **Main Body + References** | 20 pages (pp. 1–20) | **23 pages (`pp. 1–23`, strictly within $\le 25$-page official limit)**: Summary = p. 1, Contents = p. 2, Main Body + References = pp. 3–23 | Fully utilizes the 2026 APMCM 25-page main-body allowance without artificial compression |
| **Overall Framework Diagram** | Absent (only Q3 boundary diagram in Sec. 7) | **Added `fig01_overall_framework.pdf` in Sec. 1 (p. 3)** while retaining & refining Q3 boundary diagram (`fig09_q3_information_boundary.pdf`, p. 14) | Establishes end-to-end multimodal flow and strict offline-vs-online information firewall upfront |
| **Q3 Visual Centerpiece** | 4 small summary plots (Figs. 10–13); **zero** heat-level trajectory plots, parity plots, residual plots, or 2D lead–feedback maps | **7 publication-grade Q3 figures (Figs. 9–15, pp. 14–21)**, including **two full-page $5\times 2$ 10-heat LOHO trajectory plates** (`CO` p. 17 & `CO2` p. 18), separated model matrix, parity density, stage/shock residuals, and $42$-cell H1 fixed-lead 2D lead $\times$ feedback grid | Makes Question 3 the unmistakable visual and empirical centerpiece of the paper |
| **Appendices** | 2 text pages (pp. 21–22) + raw listings | **4 structured Appendices (A–D, pp. 24–26 + 152 source pages = pp. 27–178)**: separate `CO` & `CO2` fold tables (`Tables A.1–A.2`), Q1 audit chart (`Fig. A.1`), H0 exploration record, shift-aliasing/OVB proofs & replay ledger, compliant AI disclosure, and complete anonymized Python listings | Unlimited appendix under 2026 APMCM rules used to maximize auditability and transparency |

---

## 2. Item-by-Item Resolution of All 13 Audited Issues

1. **Summary Sheet omission of $\mathrm{CO}_2$ Initial Spectrum Prior superiority**:
   - *Baseline (p. 1)*: Reported only Full Fusion (`0.975` CO, `0.911` $\mathrm{CO}_2$ at 5 s; `0.869` / `0.678` open-loop).
   - *Fix*: Summary Sheet now prominently reports that **Initial Spectrum Prior** (`prior_fpcr`) achieves $\mathbf{0.6966}$ open-loop and $\mathbf{0.9313}$ (`H2: [0.9280, 0.9364]`, RMSE $0.973$) at $5\,\mathrm{s}$ feedback, **outperforming Full Fusion (`0.9115`, `H2: [0.9107, 0.9177]`) across all five clock scenarios and all 42 cells of the 2D lead $\times$ feedback grid**, and reports the zero-peeking **Nested Inner-CV Selector** ($\mathbf{0.9750}$ CO, $\mathbf{0.9313}$ $\mathrm{CO}_2$).
2. **`max(template, 65535)` terminology**:
   - *Baseline (pp. 1, 5, 7)*: Called $Z=\max(\text{template}, 65{,}535)$ the *"hard-clipping lower bound"*.
   - *Fix*: Explicitly distinguishes the observation bound $I^{\mathrm{true}}_{i,j}\ge 65{,}535$ under hard clipping from $Z_{i,j}=\max(\widehat{I}^{\mathrm{tmpl}}_{i,j}, 65{,}535)$, which is defined everywhere as a **conditional reconstruction satisfying the hard-clipping constraint** (never a guaranteed lower bound on true physical intensity).
3. **Page 6 Figure 2 misreference**:
   - *Baseline (p. 6)*: Wrote *"About one screened point in ten passes the gate (Figure 2)"*, whereas Figure 2 showed a single-pixel spike in `6B03205`.
   - *Fix*: Links the $9.90\%$ ($5{,}074 / 51{,}236$) approval rate directly to **Table 2** and **Appendix Figure A1 (`figA1_q1_audit_counts.pdf`)**, while `fig03_q1_spectral_diagnostics.pdf` Panel C properly cites the `6B03205` single-frame spike repair.
4. **Numerical integral consistency vs. metallurgical mass conservation**:
   - *Baseline (pp. 1, 9, 19)*: Claimed the oxygen spline *"conserves mass to $\le 0.078\text{ m}^3$"* / *"mass-consistent"*.
   - *Fix*: Replaced throughout with **exact analytic antiderivative consistency** ($\le 1.82\times 10^{-12}\,\mathrm{m^3}$) vs. **coarse observed-grid trapezoidal quadrature discrepancy** ($\le 0.0773\,\mathrm{m^3}$ on H1; $0.503$--$1.371\,\mathrm{m^3}$ on H2; $<9.5\times 10^{-6}\,\mathrm{m^3}$ on a $0.01\,\mathrm{s}$ grid), explicitly stating that counter integral consistency does not prove physical converter mass conservation or sub-second instantaneous flow accuracy.
5. **Overstated monotone correlation claim**:
   - *Baseline (p. 10)*: Claimed *"Two cumulative curves that both increase will always correlate strongly"*.
   - *Fix*: Replaced with the exact mathematical statement: two strictly increasing curves always have unit rank correlation (Spearman $\rho = 1$), whereas their Pearson linear correlation $r$ depends on relative curvature and need not equal $1$, though shared monotone accumulation still inflates level correlations and obscures local stage rates.
6. **Analyzer read cadence vs. physical probe wear/lifetime**:
   - *Baseline (pp. 3, 18)*: Framed sparse feedback as *"Reduced probe duty / allows the analyzer probe to be sampled less often"*.
   - *Fix*: States strictly that sparse feedback reduces **analyzer data-read reliance in the forecasting loop**, whereas reducing physical suction duty or extending hardware probe life would require intermittent valve/purging hardware and plant durability trials not present in this dataset.
7. **Exact Question 3 mathematical formulas vs. executable Python code (`model_core.py`, `run.py`, `run_h2.py`)**:
   - *Baseline (pp. 15–16)*: Omitted $\max(t,1)$ zero-protection in $u_h$, omitted feature standardization/clipping $[-5,5]$, intercept penalty $10^{-8}$ in $\bm{R}=\operatorname{diag}(10^{-8},1,\dots,1)$, $1\,\text{row/s}$ subsampling, and inner cross-fitted residual targets, and mixed publication-time and target-time arguments in $b_h(\cdot)$.
   - *Fix*: Section 7.1 equations (`Eqs. 10–12`) now match `model_core.py` and `run.py`/`run_h2.py` symbol-for-symbol, indexed consistently by detector target time $\tau_{\mathrm{det}}=t_{\mathrm{pub}}+d_g\ge 60\,\mathrm{s}$.
8. **H1/H2 leads, seeds, sample sizes, and table cross-checks**:
   - *Baseline (p. 15)*: Claimed leads were *"14 s (one $\mathrm{CO}_2$ fold uses 13 s) under H1 and every H2 axis"*.
   - *Fix*: Corrected from `fold_metrics.csv`: under H1, $d_{\mathrm{CO}}=14\,\mathrm{s}$ ($10/10$ folds) and $d_{\mathrm{CO}_2}\in\{13,14\}\,\mathrm{s}$, whereas across the four H2 axes training-fold leads span **$12$--$15\,\mathrm{s}$** when `6C02057` enters the training set. Verified RNG seeds `20261128`–`20261131` and $N=12{,}449$ H1 targets/gas everywhere.
9. **Fifth-heat (`6C02057`) 3D spectral surface frame-index axis**:
   - *Baseline (p. 7, Fig. 3)*: Plotted `6C02057` ($775$ frames) on a `[0, 1600]` axis, leaving more than half the 3D box blank.
   - *Fix*: `fig04_q1_surfaces_plate1.pdf` plots `6C02057` cleanly across its exact `[1, 775]` observed frame index (`xticks = [1, 250, 500, 775]`).
10. **Reference `[2]` hallucinated citation & full bibliography verification**:
    - *Baseline (p. 19)*: Cited non-existent `X. Gao, B. Dong, Y. Wu, Y. Han ... doi:10.1177/03019233241273473`.
    - *Fix*: Replaced with the verified real publication **X. Wu, H. Zhao, Y. Xiao, J. Zhang, K. Wang, Y. Han, A. Yang**, *"An improved flue gas analysis model based on the correction of the converter mouth flame spectrum"*, *Ironmaking & Steelmaking*, 2026, `doi:10.1177/03019233251382772`, verified volume/issue/page/DOI metadata for all `[1]–[10]`, and added compliant AI tool entries `[11]–[12]`.
11. **2026 APMCM AI-Tool Use Disclosure compliance**:
    - *Baseline (p. 22)*: Mentioned only editing/typesetting in Appendix B without in-text markers or Reference entries.
    - *Fix*: Added section-level markers, Reference entries `[11, 12]`, transparent Appendix C covering modeling exploration, coding, validation diagnostics, figures, and LaTeX drafting, and updated `Submission/AI工具使用详情.pdf`.
12. **Appendix source-code attachment consistency**:
    - *Fix*: Implemented `\ifwithlistings` in `paper/main.tex` so `Reading_copy_optimized.pdf` accurately notes that raw multi-hundred-page listings are omitted from the compact reading copy and attached in full in `Bapmcm26314736.pdf`, while `Bapmcm26314736.pdf` attaches the exact indexed `source-listings.pdf` pages consecutively.
13. **Precision of `preregistered`, `independent`, and `causal` terminology**:
    - *Fix*: Replaced `preregistered` with *pre-specified prior to score comparison*; replaced `independent verifier/audit` for internal project scripts with *separate cross-check routine / deterministic replay*; and defined *causal* explicitly on first use as *one-sided temporal non-anticipativity*.

---

## 3. Summary of Newly Added Figures & Underlying Real-Data Experiments

| Figure File (`Submission/Manuscript_Source/GrandPrize_Workspace/Figures/`) | Companion CSV (`.../figures_data/`) | Content Added / Upgraded |
| --- | --- | --- |
| `fig01_overall_framework.pdf` | -- (architectural diagram) | End-to-end Q1–Q3 workflow & strict offline-vs-online firewall |
| `fig02_fifth_heat_clock_audit.pdf` | `fig02_fifth_heat_h2_axes.csv` | H0 vs. H1 implied flow across 10 heats, $31.3\%$ zero-step audit, 4 H2 axes & native-row gases |
| `fig03_q1_spectral_diagnostics.pdf` | `fig03_q1_benchmark_metrics.csv` | 2D $(t,\lambda)$ heatmap, $\Delta I$ repair heatmap, spike repair vs. preserved narrow peak, ceiling zoom & Precision/Recall/F1/FPR bars |
| `fig04_q1_surfaces_plate1.pdf`, `fig05_q1_surfaces_plate2.pdf` | `figA1_q1_audit_counts.csv` | All 10 native-grid 3D continuous surfaces with `6C02057` fixed to `[1, 775]` |
| `fig06_q2_1_flow_and_six_curves.pdf` | `fig06_q2_1_method_properties.csv` | Local counter stall-and-jump comparison (`Raw FD`, `PCHIP`, `Savitzky–Golay`, `Integral B-Spline` $\pm 1\,\mathrm{SE}$) + 6 process curves |
| `fig07_q2_2_continuous_dose_and_stages.pdf` | `fig07_q2_2_stage_summary.csv` | Continuous 10-heat trajectories vs. net oxygen dose $x$ + 4-stage means & marginal yields |
| `fig08_q2_3_lag_identifiability.pdf` | `fig08_q2_3_bootstrap_summary.csv` | Local $60\,\mathrm{s}$ CCF curves $r_W(k)$, window/clock tertile lags, per-heat $\Delta_h$ + $10{,}000$-rep heat-bootstrap $95\%$ CIs, SNR recovery |
| `fig09_q3_information_boundary.pdf` | -- (protocol diagram) | Refined nested-LOHO training, causal cutoff $t_{\mathrm{pub}}=\tau_{\mathrm{det}}-d_g$, and scheduled feedback timeline |
| `fig10_q3_loho_trajectories_co.pdf` | `fig10_q3_loho_co_metrics.csv` | **Full-page $5\times 2$ LOHO trajectories for $\mathrm{CO}$ across all 10 heats** (Open-Loop & $5\,\mathrm{s}$ FB) |
| `fig11_q3_loho_trajectories_co2.pdf` | `fig11_q3_loho_co2_metrics.csv` | **Full-page $5\times 2$ LOHO trajectories for $\mathrm{CO}_2$ across all 10 heats** (Open-Loop, $5\,\mathrm{s}$ Fusion & $5\,\mathrm{s}$ Prior) |
| `fig12_q3_model_comparison_matrix.pdf` | `fig12_q3_unified_model_comparison.csv` | Separated Open-Loop vs. $5\,\mathrm{s}$ FB horizontal comparison across ablations, unrepaired raw-feature baseline, Persistence & Nested Inner-CV Selector |
| `fig13_q3_parity_scatter.pdf` | `fig13_q3_parity_summary.csv` | $N=12{,}449$ outer-LOHO parity hexbin density plots + `6C02057` overlay |
| `fig14_q3_residual_diagnostics.pdf` | `fig14_q3_stage_residuals.csv` | Dose-decile RMSE/bias, Startup/Main/Tail & Steady/Rapid-$5\%$ breakdown, `6C02057` 5-clock bars & `6C02059` shock zoom |
| `fig15_q3_lead_feedback_sensitivity_2d.pdf` | `fig15_q3_lead_feedback_2d_h1.csv` | $42$-cell 2D Lead ($5$–$60\,\mathrm{s}$) $\times$ Feedback ($\mathrm{Off}$–$60\,\mathrm{s}$) heatmaps + analyzer read-rate trade-off curves |
