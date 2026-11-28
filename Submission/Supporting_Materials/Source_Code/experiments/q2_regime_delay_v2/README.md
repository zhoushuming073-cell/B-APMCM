# Q2.3 V2 regime-dependent lag — archived source

Run from Supporting_Materials after installing the editable package and preparing official data. The main Q2.1 reconstruction and its archived V4 summary are the inputs. Use an independent work copy.

```bash
python Source_Code/scripts/prepare_data.py /path/to/Data.zip
python Source_Code/experiments/q2_regime_delay_v2/e1.py --out data/reruns/q2_v2/e1
python Source_Code/experiments/q2_regime_delay_v2/e345.py --input-dir data/reruns/q2_v2/e1 --out data/reruns/q2_v2/e345 --simulations 100
python Source_Code/experiments/q2_regime_delay_v2/final_check/run.py --input data/reruns/q2_v2/e1/profiles.csv --out data/reruns/q2_v2/final_check --rep 300
python Source_Code/experiments/q2_regime_delay_v2/final_check/stage.py --input-dir data/reruns/q2_v2/e1 --out data/reruns/q2_v2/final_check --rep 300
```

E1 path/import adjusted for standalone layout; E3–E5 and final-check scripts copied byte-for-byte. E2 and E6 full runners are not present in root GitHub at the source snapshot; their reports and available compact results are archived, not invented. E1 generates profiles/regimes; original full local final-check ZIP is not present in root Git. See the executed replay below for the scope and output. The final script's --rep flag is the historical default; see report for separate simulation counts. This command block recreates the original V2 setting. The H1/H2 sensitivity is a separate command below.

[Q2.3 V2 final report](../../../Mathematical_Models/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) · [compact results](https://github.com/zhoushuming073-cell/B-APMCM/tree/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Results/Q2/regime_delay_v2) · [Q2 archive index](https://github.com/zhoushuming073-cell/B-APMCM/blob/f8403ec3e3a2c454f19c179cfa21656ba0948bd3/Submission/Supporting_Materials/Mathematical_Models/Q2_Model_Archive.md).

## Independent replay and H1/H2 supplement (2026-11-29)
All available E1/E345/final-check/stage scripts replayed successfully; E2/E6 original full runners absent. See [replay report](../../../Mathematical_Models/H1_H2_Delivery_Replay_and_Q2_3_V2.md). To reproduce from Supporting_Materials with the core driver's regenerated input, choose a fresh working directory (POSIX shell):

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
V2=Source_Code/experiments/q2_regime_delay_v2
CORE=/path/to/core_workdir
OUT=/path/to/empty_v2_workdir
python "$V2/e1.py" --input "$CORE/q2/process.csv" --summary Results/Q2/instantaneous_flow/v4/flow_summary.csv --out "$OUT/e1"
python "$V2/e345.py" --input-dir "$OUT/e1" --out "$OUT/e345" --simulations 100
python "$V2/final_check/run.py" --input "$OUT/e1/profiles.csv" --out "$OUT/final_check" --rep 300
python "$V2/final_check/stage.py" --input-dir "$OUT/e1" --out "$OUT/final_check" --rep 300
python "$V2/h2_sensitivity.py" --source "$V2" --core Source_Code/experiments/delivery_validation_h1_h2/validate_q2_core.py --input "$CORE/q2/process.csv" --e1 "$OUT/e1" --out "$OUT/h1_h2" --rep 300
```

The H2 supplement uses the existing four candidate axes and conditional offline derived 2 s bin interpolation only. Historical nine-heat results are not changed; the H2 supplement does not replay every historical setting per axis.

## E2/E6 source-gap supplement (2026-11-29)
The original full runners remain unrecovered. Independent executable reconstructions are now present and actually tested: e2_reimplemented.py and e6_reimplemented.py. Run with the regenerated E1 directory and core raw cache, using --rep 399 and --rep 100 respectively. See [report and exact commands](../../../Mathematical_Models/E2_E6_Reimplementation_and_Isolated_Validation.md). Deterministic historical comparisons match; bootstrap, spectral proxies and simulation draws are new evidence, not original output. Historical H0 is not a formal scenario.
