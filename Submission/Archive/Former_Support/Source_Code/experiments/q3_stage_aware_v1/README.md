# Stage-conditioned lag and Ridge experts (historical H0)

From Supporting_Materials after installing the editable package:

```bash
python -m apmcm.q3.stage_aware --data-zip /path/to/Data.zip --output-dir data/reruns/q3_stage_aware
```

The original launcher and gzip source bundle are already archived in Source_Code/src/apmcm/q3/ and are unchanged. To inspect the source, decompress stage_aware_source.py.gz using Python gzip. The historical run used four retrospective gas-defined diagnostic stages; held-out routing uses training-only time or oxygen thresholds. This does not establish an online spectral state classifier. See [method](../../../Mathematical_Models/Q3_Stage_Aware_Prediction_V1.md) and [archived metrics](../../../Results/Q3/stage_aware_v1/). No new numerical run in this archival change.