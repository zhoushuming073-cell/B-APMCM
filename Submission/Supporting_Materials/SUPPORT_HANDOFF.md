# Supporting-materials handoff

[Model and evidence map](README.md) · [Release checklist](https://github.com/zhoushuming073-cell/B-APMCM/blob/main/Submission/RELEASE_CHECKLIST.md).

## Standalone acceptance

Extract the ZIP to a fresh workspace and enter `Supporting_Materials/`. Use Windows CPython 3.13 and the separately supplied corrected official archive.

```powershell
python -m venv ../acceptance-venv
$Python = "../acceptance-venv/Scripts/python.exe"
& $Python -m pip install -r requirements.lock.txt
& $Python -m pip check
$env:PYTHONPATH = (Resolve-Path Source_Code/src).Path
& $Python -B Source_Code/scripts/verify_submission.py
& $Python -B Source_Code/scripts/prepare_data.py C:/path/to/Data.zip
& $Python -B Source_Code/scripts/verify_data.py
& $Python -B -m pytest Source_Code/tests -q -p no:cacheprovider
& $Python -B Source_Code/scripts/build_figures.py --v2-lags-only --output-dir ../verified_figures
& $Python -B Figures/appendix/H1_H2_update_2026-11-29/build_q1_q2_1_figures.py --data-zip C:/path/to/Data.zip
```

Preparation and appendix regeneration write to the extracted workspace. Start with a fresh extraction for file-identity checks. The [Linux core replay](Source_Code/experiments/delivery_validation_h1_h2/README.md) is a separate run and matched all 25 compact CSVs byte for byte.

## Build from Git and verify the receipt

From a clean Git checkout, enter `Submission/Supporting_Materials/`:

```powershell
python -B Source_Code/scripts/verify_submission.py
python -B Source_Code/scripts/build_submission_zip.py
python -B Source_Code/scripts/build_submission_zip.py --verify-only ../Bapmcm26314736fj.zip --receipt ../SUPPORT_PACKAGE_RECEIPT.json
Get-FileHash ../Bapmcm26314736fj.zip -Algorithm SHA256
```

The builder packages committed bytes and records the source commit. The receipt reconciles the archive name, size, whole-ZIP SHA-256 and file counts. The embedded manifest verifies each included file. The builder checks nested archives and verifies the known Phase B feature array and synthetic masks by hash.
