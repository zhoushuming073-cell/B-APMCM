# Reproducibility

Use a disposable checkout or extracted working copy. The [environment notes](Environment/README.md) separate the Windows validation run and the Linux numerical replay. From `Supporting_Materials/` on Windows:

```powershell
python -m venv ../review-venv
$Python = "../review-venv/Scripts/python.exe"
& $Python -m pip install -r requirements.lock.txt
& $Python -m pip check
& $Python -B Source_Code/scripts/verify_submission.py
& $Python -B Source_Code/scripts/audit_results.py
& $Python -B Source_Code/scripts/build_h1_h2_remaining_figures.py --output-dir ../review-figures
$env:PYTHONPATH = (Resolve-Path Source_Code/src).Path
& $Python -B Source_Code/scripts/prepare_data.py C:/path/to/corrected/Data.zip
& $Python -B Source_Code/scripts/verify_data.py
& $Python -B -m pytest Source_Code/tests -q -p no:cacheprovider
```

## Numerical replay

- `run_validation.py --part q2` extracts input workbooks into a fresh output directory and reproduces the selected Q2.1 and Q2.2 core. Provide `--archive` and `--out`. The source resolves the adjacent worker modules in its new working copy.
- Full Q1/Q2/Q3 replay uses the original Linux/fork runtime. See the [core replay commands](Source_Code/experiments/delivery_validation_h1_h2/README.md) and [V2-only commands](Source_Code/experiments/q2_regime_delay_v2/README.md). E2 and E6 copies are explicitly independent implementations.
- The historical H0/H1 Q3 runner is used as an implementation dependency. Use the separate H2 adapter for the current conditional cases. Predictions are scored at actual archived observations. Scenario clocks change the physical mapping for the fifth heat.
- Run the [paper figure command](Figures/paper/H1_H2_update_2026-11-29/figure_manifest.md) to regenerate the seven current H1/H2 figures. The [Q1/Q2.1 appendix generator](Figures/appendix/H1_H2_update_2026-11-29/README.md) requires corrected observations. Use `--data-zip` in an extracted workspace to rebuild the outputs separately from the repository.
- See [Q3 pointwise forecasts, Figures 9–15, and Figure 15's fixed-lead grid](Supplementary_Experiments/README.md#reproduce-q3-figures-and-the-h1-lead-grid-from-the-zip) for the commands that start with the corrected official archive and the extracted ZIP.

From the Git repository root, use `python Submission/build_supporting_materials.py` to build the supporting ZIP. Verify the copy in the official directory with `python Submission/validate_delivery.py --zip Submission/Final_Release/Bapmcm26314736fj.zip`. The validator reads the receipt in `Submission/`. From a standalone extract use the inner verifier with `--verify-only` and `--receipt` on the separately supplied ZIP and receipt.
