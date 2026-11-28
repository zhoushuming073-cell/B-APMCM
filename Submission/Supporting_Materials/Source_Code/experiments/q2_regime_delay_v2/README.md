# Q2.3 V2 regime-dependent lag — archived source

Run from Supporting_Materials after installing the editable package and preparing official data. The main Q2.1 reconstruction and its archived V4 summary are the inputs. Use an independent work copy.

```bash
python Source_Code/scripts/prepare_data.py /path/to/Data.zip
python Source_Code/experiments/q2_regime_delay_v2/e1.py --out data/reruns/q2_v2/e1
python Source_Code/experiments/q2_regime_delay_v2/e345.py --input-dir data/reruns/q2_v2/e1 --out data/reruns/q2_v2/e345 --simulations 100
python Source_Code/experiments/q2_regime_delay_v2/final_check/run.py --input data/reruns/q2_v2/e1/profiles.csv --out data/reruns/q2_v2/final_check --rep 300
python Source_Code/experiments/q2_regime_delay_v2/final_check/stage.py --input-dir data/reruns/q2_v2/e1 --out data/reruns/q2_v2/final_check --rep 300
```

E1 path/import adjusted for standalone layout; E3–E5 and final-check scripts copied byte-for-byte. E2 and E6 full runners are not present in root GitHub at the source snapshot; their reports and available compact results are archived, not invented. E1 generates profiles/regimes; original full local final-check ZIP is not present in root Git. Fresh end-to-end reproduction has not been performed. The final script's --rep flag is the historical default; see report for separate simulation counts. The results are historical, not physical-delay truth or final H1/H2 recomputation.

[Q2.3 V2 final report](../../../Mathematical_Models/Q2_3_V2_FINAL_VERIFICATION_AND_FREEZE.md) · [compact results](../../../Results/Q2/regime_delay_v2/) · [Q2 archive index](../../../Mathematical_Models/Q2_Model_Archive.md).
