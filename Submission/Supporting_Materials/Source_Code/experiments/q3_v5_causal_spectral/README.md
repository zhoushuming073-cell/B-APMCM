# V5 causal spectral LOHO (historical H0)

From Supporting_Materials after installing the editable package:

```bash
python Source_Code/experiments/q3_v5_causal_spectral/run.py --archive /path/to/Data.zip --lag-scheme q2_fixed --output data/reruns/q3_v5_fixed
python Source_Code/experiments/q3_v5_causal_spectral/run.py --archive /path/to/Data.zip --lag-scheme spectral_lag --output data/reruns/q3_v5_spectral
```

The new adapter reconstructs 32 physical-band log means and contrast caches using the archived B-only pilot cache construction (root experiments/q3_b_holdout/run.py, blob 6297ff740e9532a6e7fa956684649ee2863ea4cc). The core V5 module is unchanged. The original research ZIP Q3_V5_Causal_Spectral_LOHO.zip (SHA256 8d96954291cdec7c507336053e8ec0a19cbd378a67b44b88bfb8d298ae2d3010) and exact q3_eda NPZ cache are not included. If the exact cache is available, pass --cache instead of --archive. **The regenerated cache has not been validated against original V5 numerical results; do not claim exact reproduction.** Generated inputs and outputs stay outside the packaged folders by default. See [method](../../../Mathematical_Models/Q3_V5_Causal_Spectral_Report.md) and [scores](../../../Results/Q3/v5_causal_spectral/).