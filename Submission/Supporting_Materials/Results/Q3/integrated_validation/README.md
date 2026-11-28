# Q3 Integrated Validation Results

This directory contains compact, paper-aligned summaries from the archived integrated Q1–Q2–Q3 validation.

## Files

- `summary_all.csv`: macro/pooled R², macro RMSE, worst-heat R² and heat counts for the archived runs.
- `independent_qa.csv`: archived independent score/clock/prefix audit summary for the four runs.
- `fusion_5s_all_folds.csv`: per-heat/gas fold metrics for the historical 5 s feedback fusion candidate.

The full prediction records, full run-level fold tables, raw-derived arrays and caches are not duplicated here. The Q3 integrated source scripts under `Source_Code/experiments/q3_integrated_validation/` can regenerate them from the official `Data.zip`; see that directory's README.

## Timebase and evidence status

These files are historical H0/H1 results. The 2026-11-29 fifth-heat closure makes H1/H2 the formal analysis hypotheses and retains H0 only for historical reproduction. The current Q3 integrated runner supports H0/H1 only; no H2 result set is present.

The archived main H0/90 s/5 s-feedback candidate reports macro R² of 0.964902 for CO and 0.894178 for CO2. These are retrospective nested leave-one-heat-out scores on the same ten heats, not independent external validation. They must not be presented as the final H1/H2 paper scores.

The QA table records archived prediction/clock checks; it does not prove external validity, recover the fifth-heat true timestamps, or replace a fresh H1/H2 run.
