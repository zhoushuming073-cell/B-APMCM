# H1/H2 delivery-code validation, 2026-11-29

This is a **partial core replay**, not a final submission release or a complete rerun of every historical model. The original tested repository snapshot is `bd75e80c437254c247ddf02f3169479dccb24986`. See [validation report](../../../Mathematical_Models/H1_H2_Delivery_Validation.md) and [results](../../../Results/Delivery_Validation_H1_H2/).

Original executed Q2 transcription, Q3 adapter builder, irregular-grid preprocessing and generated Q3 runners are preserved byte-for-byte. The original local absolute paths in `validate_q2_core.py` and `prepare_h2.py` are intentionally retained for provenance; the new portable driver changes only those paths in a fresh working copy. The unchanged Q1 reconstruction and Q3 H1 source are loaded from the adjacent submission source tree and checked against original Git blob hashes. The portable driver was syntax/CLI checked; the prior actual replay used the original individual scripts, not the new full wrapper. Use Linux/fork and the recorded Python 3.13.5 environment.

From Supporting_Materials, install the replay requirements in a fresh environment and run:

```bash
python -m pip install -r Source_Code/experiments/delivery_validation_h1_h2/requirements.txt
python Source_Code/experiments/delivery_validation_h1_h2/run_validation.py --archive /path/to/Data.zip --out /path/to/empty_validation_workdir
```

Use `--part q1`, `q2`, or `q3` to limit the run. The driver regenerates raw local caches, input CSVs, full predictions and audits outside the archive. The Q3 H2 runner is for **integrated** only; its inherited `--variant raw` argument is not a supported raw baseline in H2. The Q1 native-grid summary is valid as an observation-order analysis; its historical nominal second labels must not be used as H1/H2 physical timestamps. Q2 H1 and H2 use fixed archived H1 hyperparameters (not a full model-selection grid); H2 axes are four predeclared shared-mask sensitivity cases, not recovered timings. The V2 final lag procedure, full Q2 model-selection rerun, all six Q3 candidates, physical-time Q1 figures, full package tests and final ZIP remain pending.

The Q3 `verify_runs.py` independently rechecked the actual five saved runs, including exact raw target indices, feedback schedule, metrics, prefix and event replay QA. The full pointwise predictions and raw-derived arrays are intentionally excluded from Git. The per-fold metrics, summaries, QA and logs are included. Do not use the archived original `verify.py` for H2 (it expects four older H0/H1 runs).

## Replay status update (2026-11-29)
The driver has now completed from an empty output directory in the recorded local environment. All 25 compact archived CSV files match byte-for-byte. The earlier note about the wrapper not yet being executed is superseded. The available historical V2 experiments and a primary H1/H2 supplement have also completed; see [replay report](../../../Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md). E2/E6 full runners remain absent; full independent environment installation and packaging tests remain separate.

## Isolated installation and replay update (2026-11-29)
The driver completed in a freshly created venv with no system site packages after offline pip installation of 11 pinned dependencies from repacked installed distributions. See requirements.linux-core.lock.txt and repack_local_wheels.py, the latter an offline experiment only, not official PyPI wheels. pip check passed. 25/25 archived CSVs byte-identical, 5 independent QA rows with no target or clock violations. Online install failed because the package index was unavailable for the pinned distribution. [Report](../../../Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md). Full package/release checks remain separate.
