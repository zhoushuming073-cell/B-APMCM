# Source Code

This folder groups the reusable package, selected experiment entry points, preparation/verification utilities, and tests.

- `src/apmcm/`: shared data handling and Q1–Q3 model components.
- `experiments/`: selected Q1/Q2 experiments and available Q3 component studies.
- `scripts/`: input preparation and packaging checks.
- `tests/`: lightweight package/data-loader tests.

Run commands from the `Supporting_Materials/` root and set `PYTHONPATH=Source_Code`. The editable package configuration points to `Source_Code/src`.

**Important Q3 gap:** the exact integrated-validation runner described in `Mathematical_Models/Q3_Integrated_Validation.md` is not in this source tree. The present Q3 modules and candidate experiment scripts are not a substitute for that missing runner and its original cache/configuration bundle.
