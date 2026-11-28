# Supporting Materials | 2026 APMCM Problem B

This directory follows the submission layout specified in `Submission/README.md`. It contains the mathematical descriptions, source code, compact processed-data metadata, frozen results, paper figures, configuration, and Python environment specification.

> **Packaging status:** Q1 and Q2 historical frozen materials, supplementary audits, and Q3 integrated-validation evidence are organized. All seven original Q3 integrated-validation Python scripts are present in `Source_Code/experiments/q3_integrated_validation/`. Generated caches and full pointwise predictions are not all retained; the original scripts provide a regeneration route from the official archive, but no fresh end-to-end numerical rerun is claimed. This is a pending-release snapshot, not a verified final submission.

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
$env:PYTHONPATH = "$PWD\Source_Code\src"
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

Except for the standalone integrated Q3 scripts, run from this directory with the editable package installed or `PYTHONPATH=Source_Code/src` set.

| Part | Entry point | Frozen evidence |
|---|---|---|
| Q1 | `Source_Code/experiments/q1_spectral_reconstruction/run.py` | `Results/Q1/`, `Mathematical_Models/Q1_Spectral_Reconstruction.md` |
| Q2.1 | `Source_Code/experiments/q2_finalization/run.py` | `Results/Q2/final_freeze_2026-11-28/` |
| Q2.2 | `Source_Code/experiments/q2_relationship_study/run.py` | `Results/Q2/relationship_study_final/` |
| Q2.3 | `Source_Code/experiments/q2_lag_robustness/run.py`; `Source_Code/experiments/q2_stage_matched_lag/` | `Results/Q2/q2_3_final_validation_2026-11-28/`, `Results/Q2/round4_identifiability_2026-11-28/` |
| Q2.3 archive | Restore with `Source_Code/experiments/q2_final_validation/restore_package.py`, then run the restored package's `run_q23_final_validation.py` | `Source_Code/experiments/q2_final_validation/` |
| Q3 component models | `Source_Code/experiments/q3_spectral_gas_prediction/run.py`; `Source_Code/experiments/q3_curve_transfer/run.py` | `Results/Q3/spectral_gas_prediction/` and component reports |
| Q3 integrated validation (historical H0/H1) | [`Source_Code/experiments/q3_integrated_validation/`](Source_Code/experiments/q3_integrated_validation/) — run the documented extraction, preparation, model and verification scripts on Linux | `Results/Q3/integrated_validation/` and `Mathematical_Models/Q3_Integrated_Validation.md` |

The commands above are entry points, not a claim that every run was freshly executed during packaging. Consult each experiment README for required arguments, expected runtime, and output paths. Run experiments in a disposable working copy; several historical scripts write to their frozen output names.

## Interpretation guardrails

- Q2's detected response lag is an *apparent/effective response shift*, not a verified physical gas-transport delay.
- Q2.3 does not establish a monotonic decrease in response lag with increasing oxygen flow.
- Q3's integrated evaluation is retrospective nested leave-one-heat-out validation on the same ten heats, not independent external confirmation or hardware validation.
- The integrated Q3 model forecasts a future analyzer reading at an effective lead. It does not establish an exactly known delay to current bath chemistry.
- H0/H1 labels in the archived experiments describe the historical protocol. Under the 2026-11-29 fifth-heat closure, H0 is historical only; H1 and H2 are the formal hypotheses, with H2 an unconfirmed irregular-missing-frame explanation. Time-dependent downstream results require reconciliation and recomputation before final paper use. See the [closure decision](../../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md).
- The [Q2.3 V2 closure](../../reports/final/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) supersedes the earlier lag research decision. Verify the inclusion of its relevant evidence in the final package.
- The gas-channel volume-rate interpretation remains conditional; absolute emissions are not independently confirmed.

## Checks and ZIP creation

```powershell
python -m pytest Source_Code/tests -q
python Source_Code/scripts/verify_submission.py
python Source_Code/scripts/build_submission_zip.py
```

The ZIP builder writes `Bapmcm26314736fj.zip` to the parent `Submission/` directory. It excludes local `data/` inputs/caches, virtual environments, Git metadata, bytecode, XLSB workbooks, and NPZ caches. Inspect the generated archive and its size before uploading.

## Remaining release blockers

- Reconcile the paper and supporting evidence with the latest Q2.3 V2 and fifth-heat H1/H2 decisions. Do not relabel historical H0 outputs as H2 or invent missing timestamps.
- Check the original Q3 integrated runtime: its archived environment is Linux, Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and scikit-learn 1.8.0 (see the experiment `ARCHIVE_NOTE.md`). The Windows lock file above is not the exact original Q3 environment. Run in a disposable working copy and independently compare regenerated results against archived evidence.
- The historical source inventory `Processed_Data/metadata/SOURCE_MANIFEST_original.tsv` describes an earlier layout and is not an exhaustive inventory of this snapshot.
- Rebuild the supporting ZIP only after the final evidence and paper have been reconciled. The existing ZIP is an older artifact and is not certified by this README update.
