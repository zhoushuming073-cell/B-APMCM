# Final release checklist

**Current verdict: NOT READY FOR FINAL UPLOAD.**

This checklist distinguishes files that exist from work that has actually been completed. The current release blocker is the 2026-11-29 fifth-heat timebase decision, not merely ZIP packaging.

## 1. Scientific validity and manuscript consistency

- [ ] Define the H2 candidate-axis construction and sensitivity range before fitting; do not fabricate a single exact timestamp sequence.
- [ ] Recompute or explicitly bound timebase-sensitive Q2.1 oxygen-flow/gas curves, integrals and derived quantities under H1/H2.
- [ ] Recompute Q2.2 oxygen-dose relationships and Q2.3 lag analyses under H1/H2; preserve the effective-lag interpretation and identifiability limits.
- [ ] Recompute Q3 time-dependent features, fold-specific leads, predictions and scores under H1/H2 using comparable information sets and scoring domains.
- [ ] Review Q1 physical-second labels and any time derivatives; retain native-grid morphology only where unaffected.
- [ ] Preserve the measurement/unit caveats: do not describe CO/CO2 channels as verified absolute flow/emissions without resolving the data-dictionary/oxygen-balance conflict.
- [ ] Update model reports, compact result tables, QA summaries and all affected figures.
- [ ] Update the LaTeX source, reading copy and main paper PDF from the same final research snapshot.
- [ ] Check every table/figure number and every numerical claim against the final archived results.

## 2. Source code, data and reproducibility

- [x] Official `Data.zip` uploaded for this workspace matches SHA-256 `cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727`.
- [x] Ten XLSB workbooks are present in the archive; ZIP integrity test passes.
- [x] Q1/Q2 source, data-preparation utilities, package tests and packaging scripts are present.
- [x] Seven Q3 integrated H0/H1 source scripts are present, together with the source README and archive note.
- [ ] Implement or explicitly specify the H2 analysis path; the current integrated Q3 runner only accepts H0/H1.
- [ ] Record a reproducible environment for Q3. The global lock file is Windows-resolved; the archived Q3 run records Linux/fork and different NumPy/pandas/SciPy/scikit-learn versions.
- [ ] Run the selected final H1/H2 experiments from a clean environment and preserve configs, logs, QA and result manifests.
- [ ] Run `python -m pytest Source_Code/tests -q`.
- [ ] Run `python Source_Code/scripts/verify_submission.py`.
- [ ] Run the Q3 integrated verifier after generating all required run outputs; this validates the historical H0/H1 runner only until H2 is implemented.

## 3. Supporting-material ZIP

- [x] Required directory structure exists.
- [x] Builder excludes the official raw archive, XLSB workbooks, NPZ caches and local `data/` working directories.
- [x] Builder now checks ZIP member integrity and the 200 MB limit.
- [ ] Rebuild `Bapmcm26314736fj.zip` only after the scientific materials and documentation are updated.
- [ ] Inspect the ZIP member list; confirm no raw data, raw-equivalent process CSV, local cache, virtual environment or Git LFS pointer is included.
- [ ] Re-run ZIP integrity testing and record the final byte size and SHA-256.
- [ ] Confirm the ZIP contains the exact final model descriptions, source code, compact results, figures and reproduction instructions.

## 4. Competition upload files

| Item | Current state | Required action |
|---|---|---|
| `Bapmcm26314736.pdf` | Exists, but based on an earlier research snapshot | Regenerate after H1/H2 results and final manuscript review |
| `Reading_copy.pdf` | Exists, same earlier snapshot | Regenerate with the final paper |
| `Paper_source.zip` | Exists, same earlier snapshot | Regenerate with the final LaTeX source |
| `Bapmcm26314736ai.pdf` | Not present under the required name; `AI工具使用详情.pdf` exists | Verify actual AI usage and human review record; save/upload under the required name |
| `Bapmcm26314736cns.pdf` | Not stored in the repository | Print and obtain all handwritten signatures; upload separately |
| `Bapmcm26314736fj.zip` | Exists as an old package snapshot | Rebuild and inspect after all release blockers are cleared |

## 5. Final manual checks

- [ ] Confirm the official team number and exact upload filenames in the competition portal.
- [ ] Confirm anonymity and remove author/team identifiers where the rules require it.
- [ ] Open every PDF and check page order, fonts, equations, figure readability and embedded pages.
- [ ] Check file-size limits: paper 50 MB, commitment 20 MB, AI statement 20 MB, supporting materials 200 MB (confirm against the live portal).
- [ ] Upload all required files and retain the portal's final submission confirmation.

**Do not mark the submission ready solely because the structural verifier or ZIP builder passes.** Those tools validate packaging, not the scientific correctness or consistency of the final paper.

## Replay evidence update (2026-11-29)
- [x] Selected H1/H2 core workflow replayed from empty output in recorded local environment; 25 compact CSVs byte-identical; independent Q3 score/clock checks pass.
- [x] Available Q2.3 V2 historical E1/E345/final-check/stage rerun; primary H1/H2 long-window, direct-stage and common650 sensitivity completed.
- [ ] E2/E6 full historical runners absent; cannot claim all V2 experiments rerun.
- [ ] Independent clean installation, full release checks, manuscript and rebuilt ZIP reconciliation.
See [replay report](Supporting_Materials/Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md). Earlier pending core-driver replay statements are superseded; scientific and packaging release remains separate.

## E2/E6 and isolated core replay update (2026-11-29)
- [x] Independently reconstructed E2 and E6 runners, executed them, validated deterministic historical comparisons and preserved new results separately.
- [ ] Recover exact original E2/E6 runners/complete historical archives, if available; independent reconstruction is not original code.
- [x] Install pinned core dependencies into an isolated Linux venv offline, run pip check, replay the core H1/H2 driver and verify 25/25 compact CSV hashes.
- [ ] Verify normal upstream online dependency installation on a clean machine and full supporting-materials package test/ZIP release checks. Offline repacked wheels are not original upstream artifacts.
See [report](Supporting_Materials/Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md).

## Support-only handoff (current priority)
Paper and AI declaration are deferred by team direction; signed commitment is a manual team item. The selected H1/H2 core workflow and E2/E6 independent reimplementations have been executed and isolated core replay passed (see [SUPPORT_HANDOFF.md](Supporting_Materials/SUPPORT_HANDOFF.md)). Earlier statements that no H2 code or replay exists are superseded. H0 and earlier experiments remain historical, not current paper evidence. The ZIP must be rebuilt and independently verified from the complete tracked support tree; only a verified receipt certifies packaging. This does not approve the deferred paper or AI declaration.


## Q2.3 V2-only curation
- [x] Select V2 as sole formal framework; consolidate V1 into one historical Markdown note; remove standalone V1-specific delivery assets.
- [x] Update source/result/model indexes and V2 figure entry point.
- [ ] Execute updated verifier and V2 plot entry point, reconcile paper, rebuild and verify support ZIP. This curation is not a new scientific replay.
