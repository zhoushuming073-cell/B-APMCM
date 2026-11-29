# Grand-Prize Manuscript, Figures & Sensitivity Experiments

This directory packages all newly added sensitivity experiments, supplemental diagnostics, vector figures (`PDF` + `SVG`), companion plot-data CSVs, LaTeX manuscript sources, and audit reports for the final 2026 APMCM Problem B submission (`Team # apmcm26314736`), complementing the core H1/H2 archive in [Supporting_Materials](../README.md). Raw official workbooks remain excluded per [DATA_ACCESS.md](../DATA_ACCESS.md).

## Contents Map

| Component | Entry Points |
| --- | --- |
| Compact reading PDF & AI disclosure | [Reading_copy_optimized.pdf](Manuscript_and_Figures/Reading_copy_optimized.pdf) · [AI工具使用详情.pdf](../AI工具使用详情.pdf), the team's disclosure as supplied in the final release |
| Editable LaTeX manuscript & generated tables | [main.tex](Manuscript_and_Figures/main.tex) · [Q3 unified models table](Manuscript_and_Figures/tables/table_q3_unified_models.tex) · [CO folds](Manuscript_and_Figures/tables/appendix_folds_co.tex) · [CO2 folds](Manuscript_and_Figures/tables/appendix_folds_co2.tex) |
| All 16 vector figures (`fig01`--`fig15`, `figA1`) & companion CSVs | [Figures directory](Manuscript_and_Figures/Figures) · [Companion plot CSVs](Manuscript_and_Figures/figures_data) |
| Figure & compilation scripts | [generate_all_figures.py](Manuscript_and_Figures/scripts/generate_all_figures.py) · [make_framework_and_q1_q2_figures.py](Manuscript_and_Figures/scripts/make_framework_and_q1_q2_figures.py) · [make_q3_figures.py](Manuscript_and_Figures/scripts/make_q3_figures.py) · [compile_and_verify.py](Manuscript_and_Figures/scripts/compile_and_verify.py) |
| Q3 42-cell 2D forecast-lead x feedback-interval grid (H1 fixed leads) | [run_q3_lead_feedback_grid.py](Experiments/run_q3_lead_feedback_grid.py) · [Summary CSV](Results/lead_feedback_sensitivity/h1_lead_feedback_summary.csv) · [Fold CSV](Results/lead_feedback_sensitivity/h1_lead_feedback_folds.csv) |
| Q3 unified raw-feature comparator & stage/transition residual tables | [run_q3_unified_comparators.py](Experiments/run_q3_unified_comparators.py) · [compute_q3_residual_tables.py](Experiments/compute_q3_residual_tables.py) · [Raw-90 H1 summary](Results/raw_90_H1/summary.csv) · [Stage residuals](Results/residual_diagnostics/q3_residuals_by_stage_h1.csv) |
| Q1 separated synthetic spike controls & Q2 local flow / heat-bootstrap CIs | [run_q1_q2_supplemental_diagnostics.py](Experiments/run_q1_q2_supplemental_diagnostics.py) · [Q1 benchmark CSV](Results/supplemental_diagnostics/q1_synthetic_benchmark_metrics.csv) · [Q2.1 local flow CSV](Results/supplemental_diagnostics/q2_1_local_flow_comparison.csv) · [Q2.3 bootstrap CSV](Results/supplemental_diagnostics/q2_3_heat_bootstrap_summary.csv) |
| Changelog, quality audit & unresolved identifiability boundaries | [Changelog](Audit_Reports/01_CHANGELOG_VS_GEMINI_22P.md) · [Quality audit](Audit_Reports/02_FINAL_PAPER_QUALITY_AUDIT.md) · [Unresolved issues](Audit_Reports/03_UNRESOLVED_AND_UNVERIFIABLE_ISSUES.md) |

## Verification & Reproduction Notes

1. **Separated Q1 synthetic benchmarks**: [q1_synthetic_benchmark_metrics.csv](Results/supplemental_diagnostics/q1_synthetic_benchmark_metrics.csv) and [fig03_q1_benchmark_metrics.csv](Manuscript_and_Figures/figures_data/fig03_q1_benchmark_metrics.csv) explicitly distinguish `proposed_bilateral_gate` ($n_\pm = 1{,}507 / 1{,}500$, precision `0.998 / 1.000`, recall `0.386 / 0.193`) from the historical `archived_joint` temporal peak screen ($n_\pm = 1{,}575 / 1{,}561$, precision `1.000 / 1.000`, recall `0.822 / 0.979`).
2. **Protocol-consistent 2D lead--feedback sensitivity**: [fig15_q3_lead_feedback_sensitivity_2d.pdf](Manuscript_and_Figures/Figures/fig15_q3_lead_feedback_sensitivity_2d.pdf) plots fixed-lead H1 curves (`d in {5, 10, 14, 20, 30, 45, 60} s`) without mixing fold-calibrated H2 whiskers; `Initial Spectrum Prior` exceeds `Full Fusion` on CO2 in all `42/42` cells of [h1_lead_feedback_summary.csv](Results/lead_feedback_sensitivity/h1_lead_feedback_summary.csv).
3. **Compiling the manuscript from packaged assets**: Running `pdflatex main.tex` (three passes) inside `Manuscript_and_Figures/` reproduces the 26-page reading copy directly from the packaged vector PDFs and `.tex` tables without requiring raw observations. Re-running raw-data replay scripts follows [REPRODUCIBILITY.md](../REPRODUCIBILITY.md) after staging official `Data.zip`.

## Reproduce Q3 figures and the H1 lead grid from the ZIP

Use the replay dependencies in [requirements.txt](../Source_Code/experiments/delivery_validation_h1_h2/requirements.txt). Run these commands from the directory containing the extracted `Supporting_Materials/` directory. Replace the archive path with the corrected organizer-supplied file. Start with a fresh `q3_replay` directory. The replay checks the archive SHA-256 and generates the observed-row predictions for H1 and the four conditional H2 clocks.

```sh
python -B Supporting_Materials/Source_Code/experiments/delivery_validation_h1_h2/run_validation.py --part q3 --archive "/path/to/Data.zip" --out q3_replay --workers 2
python -B Supporting_Materials/Grand_Prize_Optimization/Manuscript_and_Figures/scripts/make_q3_figures.py --replay-dir q3_replay --output-dir q3_figures --force
python -B Supporting_Materials/Grand_Prize_Optimization/Experiments/run_q3_lead_feedback_grid.py --replay-dir q3_replay --output-dir q3_grid --h1-only --workers 2 --force
```

`q3_replay/independent_qa.csv` records the target and clock checks. The figure command regenerates Figures 9–15, with PDF, SVG and companion tables saved under `q3_figures/`. It uses the regenerated H1 pointwise forecasts together with the compact tables shipped in the ZIP. The grid command independently recomputes all 42 H1 lead and feedback combinations used in Figure 15. Compare its two CSVs against [the archived H1 grid](Results/lead_feedback_sensitivity). The official workbooks, replay caches and pointwise predictions are generated locally from the corrected original archive.
