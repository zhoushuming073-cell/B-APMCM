# Supporting Materials | 2026 APMCM Problem B

This directory contains the paper-aligned model descriptions, source code, compact processed-data metadata, archived results, figures, configuration, and Python environment specification.

> **Release status (2026-11-29): NOT READY FOR FINAL UPLOAD.** The fifth-heat timebase decision was superseded on 2026-11-29. H0 is now historical only; H1 and H2 are the formal analysis hypotheses. The Q2/Q3 numerical tables and figures currently stored here still reflect the earlier H0/H1 workflow and have not been recomputed under the new H1/H2 policy. The current Q3 integrated runner supports H0/H1 only; H2 is not implemented. Do not treat the existing paper or ZIP as final until the timebase-dependent analyses and manuscript are updated.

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

## Current timebase policy and superseded results

The current decision is documented in [FIFTH_HEAT_TIMEBASE_CLOSURE.md](../../reports/final/FIFTH_HEAT_TIMEBASE_CLOSURE.md):

- **H0:** 0.5 s/row with a continuous fifth-heat record. Historical only; no longer a formal analysis scenario.
- **H1:** approximately 1 s/row for the fifth heat. A formal, directly computable reference hypothesis.
- **H2:** approximately 0.5 s sampling with irregular missing records. A formal hypothesis and the preferred mechanism interpretation, but not an observed or recovered timestamp sequence.

The existing Q2.1, Q2.2, Q2.3 and Q3 reports, result tables and figures retain historical H0/H1 results. Q1's native frame/wavelength morphology can be retained where unaffected, but physical-second labels and time derivatives require review. Time-dependent results must be recomputed or explicitly bounded under H1/H2 before being used as final paper evidence. Do not relabel H0 as H2 or fabricate a single corrected time axis.

## Data provenance and exclusion

The official corrected ten-workbook archive is supplied separately by the competition. Its SHA-256 is:

```text
cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727
```

The uploaded `Data.zip` was checked against this digest; it contains ten XLSB workbooks and passes ZIP integrity testing. The archive, the ten XLSB workbooks, extracted spectral arrays, process-level raw-equivalent CSVs, and NPZ caches are deliberately **not included** in this submission package. `Processed_Data/metadata/` contains compact audit and provenance tables only.

## Q1 and Q2.1 appendix figures (2026-11-29)

The first appendix figure batch is stored in [`Figures/appendix/`](Figures/appendix/):

- `q1_anomaly_saturation_summary.pdf` / `.svg`: ten-heat frozen anomaly-screening and saturation-disposition counts.
- `q2_1_raw_reconstruction_all_heats.pdf`: ten-page process-channel diagnostic appendix, with one per-heat SVG alongside it.
- `Source_Code/scripts/build_q1_q2_1_figures.py`: regeneration script.
- `Figures/appendix/figure_manifest.md`: exact source files, provenance and interpretation limits.

Q2.1 uses sample row rather than seconds on the x-axis. The K2 overlay is shown only for the nine non-fifth heats; heat `6C02057` is raw-only pending H1/H2 downstream recomputation. CO/CO2 are plotted in native recorded units because the source-header and problem-statement semantics conflict; no absolute flow/emission interpretation is asserted. These figures are diagnostic appendix assets, not a substitute for the pending H1/H2 release analyses.

## Environment

The general lock file is resolved for CPython 3.13 on Windows. From this directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
$env:PYTHONPATH = "$PWD\Source_Code\src"
```

Do not commit or package the virtual environment.

**Q3 exact-runtime caveat:** `Source_Code/experiments/q3_integrated_validation/ARCHIVE_NOTE.md` records the original integrated run as Linux/fork with Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and scikit-learn 1.8.0, plus pyxlsb and threadpoolctl. These versions differ from the current Windows `requirements.lock.txt`; the exact original pyxlsb/threadpoolctl versions are not recorded there. The general lock file is therefore not proof of bitwise reproduction of the archived Q3 run. Record the actual environment used for any fresh run.

## Prepare general local inputs

Use the official archive supplied separately:

```powershell
python Source_Code/scripts/prepare_data.py C:\path\to\Data.zip
python Source_Code/scripts/verify_data.py
```

These commands create local working directories under `data/raw/` and `data/interim/`, and refresh compact metadata under `Processed_Data/metadata/`. The local `data/` working directory is excluded by the ZIP builder and must not be copied into the submission archive.

## Reproduction entry points

Run commands from this directory with `PYTHONPATH=Source_Code/src` set.

| Part | Entry point | Archived evidence | Current limitation |
|---|---|---|---|
| Q1 | `Source_Code/experiments/q1_spectral_reconstruction/run.py` | `Results/Q1/`, `Mathematical_Models/Q1_Spectral_Reconstruction.md` | Native-grid morphology is archived; physical time labels require H1/H2 review |
| Q2.1 | `Source_Code/experiments/q2_finalization/run.py` | `Results/Q2/final_freeze_2026-11-28/` | Existing pipeline produces H0/H1, not the current H1/H2 release set |
| Q2.2 | `Source_Code/experiments/q2_relationship_study/run.py` | `Results/Q2/relationship_study_final/` | Historical H0/H1 relationship results; recalculation pending |
| Q2.3 (V2 only) | `Source_Code/experiments/q2_regime_delay_v2/` | `Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/`, `Results/E2_E6_Reimplementation/` | Available V2 replay and primary H1/H2 sensitivity complete; original E2/E6 runners unrecovered |
| Q3 component models | `Source_Code/experiments/q3_spectral_gas_prediction/run.py`; `Source_Code/experiments/q3_curve_transfer/run.py` | `Results/Q3/spectral_gas_prediction/` and component reports | Exploratory candidates; not the final H1/H2 integrated model |
| Q3 integrated validation | `Source_Code/experiments/q3_integrated_validation/` | `Results/Q3/integrated_validation/` | Seven source scripts are present; runner supports H0/H1 only. H2 is not implemented |

### Q3 integrated validation reproduction (historical H0/H1 code)

The integrated Q3 source is present: `extract.py`, `prepare.py`, `prepare_h1.py`, `prepare_raw_baseline.py`, `run.py`, `model_core.py`, and `verify.py`. The original ZIP archive and large derived caches/prediction records are not duplicated in Git; the scripts regenerate them from the official Data.zip.

From the `Supporting_Materials/` root:

```powershell
$Q3 = "Source_Code/experiments/q3_integrated_validation"
$env:OPENBLAS_NUM_THREADS = "1"
python "$Q3/extract.py" --archive C:\path\to\Data.zip
python "$Q3/prepare.py"
python "$Q3/prepare_h1.py"
python "$Q3/prepare_raw_baseline.py"
python "$Q3/run.py" --variant integrated --window 90
python "$Q3/run.py" --variant raw --window 90
python "$Q3/run.py" --variant integrated --window 180
python "$Q3/run.py" --scenario H1 --window 90
python "$Q3/verify.py"
```

The four runs are historical H0/H1 validation runs. This sequence does **not** produce H2 results and does not satisfy the 2026-11-29 timebase release gate. Do not use H0 scores as final paper evidence under the new policy.

## Interpretation guardrails

- Q2's detected response lag is an *apparent/effective response shift*, not a verified physical gas-transport delay.
- Q2.3 does not establish a monotonic decrease in response lag with increasing oxygen flow.
- Existing Q3 integrated evaluation is retrospective nested leave-one-heat-out validation on the same ten heats, not independent external confirmation or hardware validation.
- The integrated Q3 model forecasts a future analyzer reading at an effective lead. It does not establish an exactly known delay to current bath chemistry.
- The historical Q3 model's ongoing spectra provide only modest incremental benefit over process/feedback features and are not superior to the initial-spectrum prior for CO2.
- Historical H0/H1 numerical results must be labelled as such; they are not substitutes for H1/H2 recalculation.

## Checks and ZIP creation

```powershell
python -m pytest Source_Code/tests -q
python Source_Code/scripts/verify_submission.py
python Source_Code/scripts/build_submission_zip.py
```

The ZIP builder writes `Bapmcm26314736fj.zip` to the parent `Submission/` directory. It excludes local `data/` inputs/caches, virtual environments, Git metadata, bytecode, XLSB workbooks, and NPZ caches. Inspect the generated archive and its size before uploading.

The structural verifier checks directory/file presence and excludes obvious raw/cache files. It does **not** rerun Q1/Q2/Q3, verify H1/H2 scientific validity, or certify that the manuscript matches the results. See `../RELEASE_CHECKLIST.md`.

## Remaining release blockers

1. Define the H2 sensitivity construction before fitting; do not infer a single exact H2 timestamp sequence from the observed rows.
2. Recompute or explicitly bound the timebase-sensitive Q1/Q2/Q3 results under H1/H2, retaining comparable information sets and scoring domains.
3. Update model descriptions, result tables, figures, paper source, reading copy and final paper PDF.
4. Record a reproducible environment for the integrated Q3 run; the current general lock file differs from the archived Q3 runtime.
5. Run the clean reproduction and QA checks, then rebuild and inspect the final support ZIP.

Do not reverse-engineer or fabricate a replacement H2 runner merely to make the directory appear complete.

## Q3 selected model archive

See [six selected Q3 model families and historical ranking](Mathematical_Models/Q3_Model_Ranking.md), including links to methods, source, run entry points, compact results and limitations. V5 cache reconstruction is an unverified adaptation; no H2 results are implied.

## Q2 comprehensive archive

[Q2 model and research archive](Mathematical_Models/Q2_Model_Archive.md) indexes Q2.1–Q2.3, V2 final verification, earlier experiments, and fifth-heat A/B/C. Existing H0/H1 results remain historical; E2/E6 source gaps and unverified replay are documented.

## H1/H2 partial delivery validation (2026-11-29)

The [executed validation report](Mathematical_Models/H1_H2_Delivery_Validation.md) and [source/replay entry point](Source_Code/experiments/delivery_validation_h1_h2/) archive a new H1 and four predeclared conditional H2 runs, Q1 native-grid replay, Q2 fixed-parameter core replay, and Q3 nested-LOHO results. See [all compact results](Results/Delivery_Validation_H1_H2/). This supersedes the earlier statement that no H2 candidate run exists, but **does not** establish final H1/H2 release readiness: full Q2 V2, full Q1 physical-time review, all historical candidate reruns, fresh standalone wrapper execution, manuscript, and final ZIP remain pending.

## Replay update (2026-11-29)
The core H1/H2 driver has completed from an empty output directory, with 25 archived CSVs byte-identical. Available Q2.3 V2 experiments replayed, and primary H1/H2 lag sensitivities archived. See [validation report](Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md). E2/E6 complete runners remain unavailable; manuscript/final ZIP and full release tests are not updated by this replay.

## E2/E6 reimplementation and isolated environment update (2026-11-29)
See [validation report](Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md) and [evidence](Results/E2_E6_Reimplementation/). Two independently reconstructed historical runners now execute; original code remains unavailable. The new Linux core lock pins all 11 dependencies. Offline installation into a clean venv (repacked installed distributions, not upstream wheels) passed pip check and the core H1/H2 driver; 25/25 archived CSVs were byte-identical. Online installation, full package tests, manuscript and final ZIP remain separate.

## Support-only handoff (current priority)
Paper and AI declaration are deferred by team direction; signed commitment is a manual team item. The selected H1/H2 core workflow and E2/E6 independent reimplementations have been executed and isolated core replay passed (see [SUPPORT_HANDOFF.md](SUPPORT_HANDOFF.md)). Earlier statements that no H2 code or replay exists are superseded. H0 and earlier experiments remain historical, not current paper evidence. The ZIP must be rebuilt and independently verified from the complete tracked support tree; only a verified receipt certifies packaging. This does not approve the deferred paper or AI declaration.


## Q2.3 formal delivery selection
[V2 sole formal framework](Mathematical_Models/Q2_3_Final_Delivery.md); [V1 historical note only](Mathematical_Models/Q2_3_V1_Historical_Note.md). Standalone V1 assets removed; shared Q2.1/Q2.2 and core replay diagnostics retained. Historical manuscript/ZIP not updated by this curation.
