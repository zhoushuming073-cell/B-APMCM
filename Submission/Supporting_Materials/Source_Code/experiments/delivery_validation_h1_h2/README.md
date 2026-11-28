# H1/H2 delivery-code validation, 2026-11-29

This is a **partial core replay**, not a final submission release or a complete rerun of every historical model. The original tested repository snapshot is `bd75e80c437254c247ddf02f3169479dccb24986`. See [validation report](../../../Mathematical_Models/H1_H2_Delivery_Validation.md) and [results](../../../Results/Delivery_Validation_H1_H2/).

Original executed Q2 transcription, Q3 adapter builder, irregular-grid preprocessing and generated Q3 runners are preserved byte-for-byte. The original path-specific scripts are preserved in the research archive. The current driver passes the source archive and resolves the adjacent Q2 worker directory without rewriting source in the output workspace. The unchanged Q1 reconstruction and Q3 H1 source are loaded from the adjacent submission source tree and checked against original Git blob hashes. The portable driver was later executed from an empty output directory, including in a clean Linux environment. Use Linux/fork and the recorded Python 3.13.5 environment.

From Supporting_Materials, install the replay requirements in a fresh environment and run:

```bash
python -m pip install -r Source_Code/experiments/delivery_validation_h1_h2/requirements.txt
python Source_Code/experiments/delivery_validation_h1_h2/run_validation.py --archive /path/to/Data.zip --out /path/to/empty_validation_workdir
```

Use `--part q1`, `q2`, or `q3` to limit the run. The driver regenerates raw local caches, input CSVs, full predictions and audits outside the archive. The Q3 H2 runner is for **integrated** only; its inherited `--variant raw` argument is not a supported raw baseline in H2. The Q1 native-grid summary is valid as an observation-order analysis; its historical nominal second labels must not be used as H1/H2 physical timestamps. Q2 H1 and H2 use fixed archived H1 hyperparameters (not a full model-selection grid); H2 axes are four predeclared shared-mask sensitivity cases, not recovered timings. For the V2 final lag procedure and the package checks, use the [support index](../../../README.md). The replay is limited to the fixed-parameter Q2 core, native-grid Q1, and selected Q3 model.

The Q3 `verify_runs.py` independently rechecked the actual five saved runs, including exact raw target indices, feedback schedule, metrics, prefix and event replay QA. The full pointwise predictions and raw-derived arrays are intentionally excluded from Git. The per-fold metrics, summaries, QA and logs are included. Do not use the archived original `verify.py` for H2 (it expects four older H0/H1 runs).

## Replay status update (2026-11-29)
The driver has now completed from an empty output directory in the recorded local environment. All 25 compact archived CSV files match byte-for-byte. The earlier note about the wrapper not yet being executed is superseded. The available historical V2 experiments and a primary H1/H2 supplement have also completed; see [replay report](../../../Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md). Original E2/E6 full runners remain absent.

## Isolated installation and replay update (2026-11-29)
The driver completed in a freshly created venv with no system site packages after offline pip installation of 11 pinned dependencies from repacked installed distributions. See requirements.linux-core.lock.txt and repack_local_wheels.py, the latter an offline experiment only, not official PyPI wheels. pip check passed. 25/25 archived CSVs byte-identical, 5 independent QA rows with no target or clock violations. Online install failed because the package index was unavailable for the pinned distribution. [Report](../../../Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md). See the [Windows package checks](../../../SUPPORT_HANDOFF.md).
