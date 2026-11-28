# Supporting Materials | 2026 APMCM Problem B

This directory follows the submission layout specified in `Submission/README.md`. It contains the mathematical descriptions, source code, compact processed-data metadata, frozen results, paper figures, configuration, and Python environment specification.

> **Packaging status:** Q1 and Q2 frozen materials are organized. The Q2 supplementary lag-robustness, stage-matched round-3, and round-4 power-audit reports and their mechanism bibliography are also retained. Q3 integrated-validation reports and compact QA/results are included, together with the Q3 component source currently present in the repository. However, the executable package used for the 2026-11-28 integrated Q1–Q2–Q3 run (`run.py`, `model_core.py`, preprocessing scripts, caches and the `integrated_90` run directory) is not present in the tracked repository snapshot. Therefore Q3's reported integrated results are archived, but that exact integrated run is **not yet independently reproducible from this directory**. Do not describe the package as fully reproducible until those missing files are restored.

## Directory map

```text
Supporting_Materials/
├── README.md
├── Mathematical_Models/
├── Source_Code/
├── Processed_Data/
├── Results/
├── Figures/
├── configs/
├── pyproject.toml
└── requirements.lock.txt
```

## Data provenance and exclusion

The official corrected ten-workbook archive is supplied separately by the competition. Its SHA-256 is:

```text
cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727
```

The uploaded `Data.zip` was checked against this digest and its ZIP members passed integrity testing. The archive, the ten XLSB workbooks, extracted spectral arrays, and raw-equivalent caches are deliberately **not included** in this submission package. Keep them outside the final ZIP. `Processed_Data/metadata/` contains compact audit and provenance tables only.

## Environment

The lock file is resolved for CPython 3.13 on Windows. From this directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
$env:PYTHONPATH = "$PWD\Source_Code"
```

Do not commit or package the virtual environment.

## Prepare local inputs

Use the official archive supplied separately:

```powershell
python Source_Code/scripts/prepare_data.py C:\path\to\Data.zip
python Source_Code/scripts/verify_data.py
```

These commands create local working directories under `data/raw/` and `data/interim/`, and refresh compact metadata under `Processed_Data/metadata/`. The local `data/` working directory is excluded by the ZIP builder and must not be copied into the submission archive.

## Reproduction entry points

Run from this directory with `PYTHONPATH=Source_Code` set.

| Part | Entry point | Frozen evidence |
|---|---|---|
| Q1 | `Source_Code/experiments/q1_spectral_reconstruction/run.py` | `Results/Q1/`, `Mathematical_Models/Q1_Spectral_Reconstruction.md` |
| Q2.1 | `Source_Code/experiments/q2_finalization/run.py` | `Results/Q2/final_freeze_2026-11-28/` |
| Q2.2 | `Source_Code/experiments/q2_relationship_study/run.py` | `Results/Q2/relationship_study_final/` |
| Q2.3 | `Source_Code/experiments/q2_lag_robustness/run.py`; `Source_Code/experiments/q2_stage_matched_lag/` | `Results/Q2/q2_3_final_validation_2026-11-28/`, `Results/Q2/round4_identifiability_2026-11-28/` |
| Q2.3 archive | Restore with `Source_Code/experiments/q2_final_validation/restore_package.py`, then run the restored package's `run_q23_final_validation.py` | `Source_Code/experiments/q2_final_validation/` |
| Q3 component models | `Source_Code/experiments/q3_spectral_gas_prediction/run.py`; `Source_Code/experiments/q3_curve_transfer/run.py` | `Results/Q3/spectral_gas_prediction/` and component reports |
| Q3 integrated validation | **Runner package missing from tracked source** | `Results/Q3/integrated_validation/` and `Mathematical_Models/Q3_Integrated_Validation.md` |

The commands above are entry points, not a claim that every run was freshly executed during packaging. Consult each experiment README for required arguments, expected runtime, and output paths. Run experiments in a disposable working copy; several historical scripts write to their frozen output names.

## Interpretation guardrails

- Q2's detected response lag is an *apparent/effective response shift*, not a verified physical gas-transport delay.
- Q2.3 does not establish a monotonic decrease in response lag with increasing oxygen flow.
- Q3's integrated evaluation is retrospective nested leave-one-heat-out validation on the same ten heats, not independent external confirmation or hardware validation.
- The integrated Q3 model forecasts a future analyzer reading at an effective lead. It does not establish an exactly known delay to current bath chemistry.
- H0 is the primary 0.5 s timebase. H1 is a sensitivity scenario only.

## Checks and ZIP creation

```powershell
python -m pytest Source_Code/tests -q
python Source_Code/scripts/verify_submission.py
python Source_Code/scripts/build_submission_zip.py
```

The ZIP builder writes `Bapmcm26314736fj.zip` to the parent `Submission/` directory. It excludes local `data/` inputs/caches, virtual environments, Git metadata, bytecode, XLSB workbooks, and NPZ caches. Inspect the generated archive and its size before uploading.

## Remaining release blocker

Restore the exact Q3 integrated-validation source bundle and its configuration/cache manifest. The report names the missing core files and run outputs; compact summary tables alone are not a substitute for the executable model. The historical source inventory is preserved at `Processed_Data/metadata/SOURCE_MANIFEST_original.tsv`; its paths describe the pre-reorganization layout. After restoring the Q3 bundle, update `Source_Code/`, this README, and the source inventory, then regenerate the ZIP. Do not reverse-engineer or fabricate a replacement runner merely to make the directory appear complete.
