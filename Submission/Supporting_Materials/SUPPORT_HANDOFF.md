# Supporting-materials handoff (paper and AI declaration deferred)

Date: 2026-11-29. Scope: the standalone competition support package only. Do not edit or regenerate the manuscript, reading copy, LaTeX source, AI declaration or signed commitment in this stage.

## Current authoritative evidence
- [Selected H1/H2 core validation](Mathematical_Models/H1_H2_Delivery_Validation.md)
- [End-to-end replay and Q2.3 V2](Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md)
- [E2/E6 independent reimplementations and isolated replay](Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md)
- [Fifth heat decision](Mathematical_Models/FIFTH_HEAT_TIMEBASE_CLOSURE.md)
- [Core results](Results/Delivery_Validation_H1_H2/) · [replay](Results/Delivery_Validation_H1_H2_Replay/) · [isolated tests](Results/E2_E6_Reimplementation/)

The selected H1 and four conditional H2 cases were rerun; 25/25 compact CSVs byte-identical, 1,400 Q3 fold/model scores, zero target/clock mismatches. The isolated venv used offline repackaged wheels; normal upstream installation remains unverified. H2 is a set of candidate axes, not true recovered timestamps. E2/E6 replacements are independent implementations rather than exact original code. H0 and other historical candidates are research archives, not final H1/H2 evidence. Do not treat candidate sweep coverage or historical figures as new formal results.

## Build and verify
From a clean checkout of Supporting_Materials, run:

```bash
python -B Source_Code/scripts/verify_submission.py
python -B Source_Code/scripts/build_submission_zip.py
python -B Source_Code/scripts/build_submission_zip.py --verify-only ../Bapmcm26314736fj.zip
```

The builder packages tracked files only in a Git checkout, refuses dirty tracked support files, checks all file hashes against an embedded manifest, checks nested ZIP CRCs and excludes prohibited raw/cache paths. The known Phase B/C feature table and synthetic masks are preserved, with their original hashes checked. It generates a separate SUPPORT_PACKAGE_RECEIPT.json. A complete checkout is required for the exact snapshot; do not build from partial local experiment outputs. A successful packaging test is not final competition upload approval. The official Data.zip is supplied separately and must not be included. Unit tests requiring official data should be executed after local preparation; the full package test suite has not yet been confirmed.

## Deferred or manual
Paper, AI declaration, and team-signed commitment remain separate. Review Q1 physical seconds/plots and the paper's eventual consistency; use current H1/H2 tables for the revised paper. Historical figures are retained with their original labels. The signed commitment must be obtained from the team, not generated or signed by AI. Check the actual competition portal and file requirements before uploading.


Q2.3 V2-only formal delivery: [scope](Mathematical_Models/Q2_3_Final_Delivery.md) and [V1 note](Mathematical_Models/Q2_3_V1_Historical_Note.md). Standalone V1 assets removed, shared replay and Q2.1/Q2.2 dependencies retained. Run updated verifier and rebuild ZIP from the curated tree.
