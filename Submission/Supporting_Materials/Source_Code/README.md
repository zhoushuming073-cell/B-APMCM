# Source Code

This folder groups the reusable package, selected experiment entry points, preparation/verification utilities, and tests.

- `src/apmcm/`: shared data handling and Q1–Q3 model components.
- `experiments/`: selected Q1/Q2 experiments, Q3 component studies and the original integrated Q3 runner.
- `scripts/`: input preparation and packaging checks.
- `tests/`: lightweight package/data-loader tests.

Run commands from the `Supporting_Materials/` root and set `PYTHONPATH=Source_Code/src`. The editable package configuration points to `Source_Code/src`.

## Integrated Q3 reproduction

The [integrated experiment](experiments/q3_integrated_validation/) includes all seven original scripts: `extract.py`, `prepare.py`, `prepare_h1.py`, `prepare_raw_baseline.py`, `run.py`, `model_core.py` and `verify.py`. See its [archive note](experiments/q3_integrated_validation/ARCHIVE_NOTE.md) for source provenance and the original Linux environment.

Generated caches and full prediction records are not all tracked. The scripts are the route to reconstruct the historical H0/H1 experiment from official Data.zip; their presence does not establish a fresh successful end-to-end rerun. H1/H2 reconciliation is still required under the 2026-11-29 research decision. Do not overwrite frozen evidence with an unverified rerun.
