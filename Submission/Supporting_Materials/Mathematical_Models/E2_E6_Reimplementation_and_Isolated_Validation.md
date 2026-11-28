# E2/E6 independent reimplementation and isolated core validation

Date: 2026-11-29 (Beijing). Source snapshot: `e1036978c2135c1640e306d59132fa8f87f3188c`.

## Scope and provenance

The original E2 and E6 full runners and original complete ZIPs were not recovered from accessible repository history or prior files. The two new scripts are independently reconstructed from the historical written procedures and verified E1 input, not falsely labelled original source. Original reports and results remain untouched. The historical H0 branch is included for comparison only; H1/H2 policy and physical-delay identifiability limits are unchanged. This is not a manuscript or final-release update.

## Actual E2/E6 runs

- E2: 20/20 historical event lag point estimates match; all 36 gas/event-type median comparisons across 9 configurations match. The runner implements baseline projection, grid search, block-bootstrap uncertainty/null tests and Holm adjustment. Bootstrap draws cannot be verified as identical to the original absent code.
- E6: 10/10 historical compact comparisons match (delay choices and both gases' LOHO RMSE; largest absolute RMSE difference 7.1943e-14). Eight real-data configurations and nine spectral-proxy configurations, 119 model rows, plus seven simulation scenarios x 100 = 700 panels executed. Spectral-proxy numbers and simulation draws are independent new results, not a byte-exact historical reconstruction. The shared-free main model is worse than the baseline for both gases (CO 6.457660 vs 6.220595, CO2 2.181209 vs 2.124302). Weak case: both delays within 6 s in 25% of panels, direction correct in 71%. These do not establish a physical delay or monotonic flow-delay law.
- All 7 newly generated E2/E6 CSVs matched byte-for-byte after executing the reconstructed runners again using an isolated Python environment. Detailed LOHO and simulation tables are archived in a compact ZIP.

## Isolated environment installation and full core replay

Python 3.13.5 Linux, newly created venv without system site packages. The online pip attempt failed because the package index did not offer the pinned NumPy distribution in this environment. To test a real clean installation rather than using inherited imports, installed distributions from the existing runtime were repacked as local wheels and installed with pip --no-index. All 11 pinned distributions installed; pip check reported no broken requirements. The repacked wheels are not original PyPI artifacts, and upstream online installation, other OS/platforms and the full submission package dependency/test suite remain unverified. No wheels, virtual environments, raw archive or raw-equivalent caches are committed.

The portable core driver was run end-to-end from official Data.zip into an empty output directory with that newly installed venv. It completed; all 25 previously archived compact CSVs were byte-identical. The independent QA covers H1 and four conditional H2 cases, 1400 metric rows, no clock violations, no target mismatches, zero feedback replay error and 300 prefix reexecutions. The largest metric recomputation error was 3.552714e-15; largest prefix error 4.263256e-14. E2/E6 used verified E1 profiles/regimes and the verified regenerated raw cache for their spectral proxy, not independently regenerated E1 inside the venv.

## Reproduction

From Supporting_Materials (Linux; separate work locations):
```bash
python -m venv /path/to/venv
source /path/to/venv/bin/activate
CORE=Source_Code/experiments/delivery_validation_h1_h2
V2=Source_Code/experiments/q2_regime_delay_v2
python -m pip install -r "$CORE/requirements.linux-core.lock.txt"
python -m pip check
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$CORE/run_validation.py" --archive /path/to/Data.zip --out /path/to/empty_core_workdir --workers 4
# E1 input procedure is in the V2 README.
python "$V2/e2_reimplemented.py" --input-dir /path/to/e1 --out /path/to/new_e2 --rep 399
python "$V2/e6_reimplemented.py" --input-dir /path/to/e1 --raw-cache /path/to/empty_core_workdir/raw --out /path/to/new_e6 --rep 100
```
For the offline installation experiment only, run repack_local_wheels.py in the already provisioned, version-matched Linux environment, then install with `pip install --no-index --find-links /path/to/wheelhouse -r requirements.linux-core.lock.txt` in the new venv. This is not a recommendation to distribute repacked wheels or a substitute for official wheel verification.

[Evidence directory](../Results/E2_E6_Reimplementation/) contains historical comparison CSVs, actual logs, independent QA, locked versions, and SHA-256 comparisons. [E2 runner](../Source_Code/experiments/q2_regime_delay_v2/e2_reimplemented.py) · [E6 runner](../Source_Code/experiments/q2_regime_delay_v2/e6_reimplemented.py) · [Linux core lock](../Source_Code/experiments/delivery_validation_h1_h2/requirements.linux-core.lock.txt). Paper, physical-time Q1 figure review, remaining candidate experiments and final ZIP/release checks are separate.
