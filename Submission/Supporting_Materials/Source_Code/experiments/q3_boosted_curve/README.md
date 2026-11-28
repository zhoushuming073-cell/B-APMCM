# Histogram gradient boosting residual benchmark (historical H0)

From Supporting_Materials, after installing the package and preparing official data:

```bash
python Source_Code/scripts/prepare_data.py /path/to/Data.zip
python Source_Code/experiments/q3_boosted_curve/run.py
```

The archived Extra Trees reference folds at Results/Q3/curve_transfer/folds.csv are used only for the comparison audit. The runner is adapted from the root repository runner at 403e068c9a2ef1d32dffeed248942c6808b79f7a (blob bc76b8ca124803378d12ed469d80f5537d65a42b); changes are limited to the experiment import path and case-sensitive Results paths. Core model parameters are unchanged. Fresh numerical execution has not been performed. See [method report](../../../Mathematical_Models/Q3_HistGradientBoosting.md) and [archived metrics](../../../Results/Q3/boosted_curve/).