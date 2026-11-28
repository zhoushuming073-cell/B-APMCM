# Source Code

This folder groups the reusable package, selected experiment entry points, input preparation/verification utilities, and tests.

- `src/apmcm/`: shared data handling and Q1–Q3 model components.
- `experiments/`: selected Q1/Q2 experiments and Q3 component/integrated studies.
- `scripts/`: input preparation, figure generation, and packaging checks.
- `tests/`: lightweight package/data-loader tests.

Run general package commands from the `Supporting_Materials/` root and set `PYTHONPATH=Source_Code/src`. The editable package configuration points to `Source_Code/src`.

## Q3 integrated validation source

The integrated Q3 source is present under `experiments/q3_integrated_validation/`:

- `extract.py`
- `prepare.py`
- `prepare_h1.py`
- `prepare_raw_baseline.py`
- `run.py`
- `model_core.py`
- `verify.py`

The source README and `ARCHIVE_NOTE.md` describe the archived experiment and its reproduction commands. Large raw-derived caches, full prediction records and run directories are not committed; they can be regenerated from the official `Data.zip`.

**Important limitation:** the integrated runner currently exposes H0/H1 only. The 2026-11-29 fifth-heat closure makes H1/H2 the formal analysis hypotheses and retains H0 only as historical evidence. No H2 integrated runner or H2 result set is included here. The current Q3 source therefore establishes the archived H0/H1 workflow, not the final H1/H2 submission model.

The global `requirements.lock.txt` is a Windows-resolved environment; the archived integrated Q3 run records a Linux/fork environment with different NumPy, pandas, SciPy and scikit-learn versions. See `Supporting_Materials/README.md` before claiming exact numerical reproduction.

## Q3 selected models

[Six-model index](../Mathematical_Models/Q3_Model_Ranking.md). Additional run instructions: [V5](experiments/q3_v5_causal_spectral/), [stage experts](experiments/q3_stage_aware_v1/), [gradient boosting](experiments/q3_boosted_curve/). Existing core models remain unchanged. V5 cache reconstruction and the path-adapted boosting runner have not been numerically rerun.

## Q2 complete available source archive

[Q2 index](../Mathematical_Models/Q2_Model_Archive.md) covers selected Q2 experiment directories, shared modules and configs, including [V2 regime delay](experiments/q2_regime_delay_v2/) and [joint A/B/C](experiments/q2_q3_joint_reconstruction/). Original historical scripts may require explicit paths or prior derived inputs. Original E2/E6 full runners remain absent; tested independent reimplementations and selected V2 replay are available.

## H1/H2 validation replay

[delivery_validation_h1_h2](experiments/delivery_validation_h1_h2/) preserves executed source, adds a portable replay driver (syntax/CLI checked only), and includes the independently executed score/clock audit. The H2 adapter is conditional and limited to the integrated Q3 model. Original historical runners remain unchanged.


Q2.3 uses only [V2 source](experiments/q2_regime_delay_v2/); standalone V1 experiment sources are not delivered. See [formal scope](../Mathematical_Models/Q2_3_Final_Delivery.md).
