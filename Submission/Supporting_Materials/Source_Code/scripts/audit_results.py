"""Recompute the result and figure registers from compact archived evidence."""

import argparse
from collections import defaultdict
import csv
import hashlib
from io import StringIO
from math import isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
CORE = "Results/Delivery_Validation_H1_H2"
V2 = "Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2"
REPLAY = "Source_Code/experiments/delivery_validation_h1_h2"
BASE = "f8403ec3e3a2c454f19c179cfa21656ba0948bd3"
SCENARIOS = ("H1","H2_random_711","H2_random_740","H2_random_763","H2_shortcluster_740")
GASES = ("CO","CO2")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with (ROOT/path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def result_rows():
    rows = []
    def record(q, tag, claim, metric, value, unit, agg, scope, scenario, validation,
               source, code, figure, limit):
        rows.append(dict(result_id=f"{q}:{tag}", question=q, claim=claim, metric=metric,
                         value=format(value,".15g"), unit=unit, aggregation=agg, heat_scope=scope,
                         timebase="native frame grid" if q=="Q1" else "H1/H2 conditional",
                         scenario=scenario, validation_method=validation, source_result_file=source,
                         source_code=code, source_commit=BASE, figure_id=figure,
                         paper_section=f"{q} proposed", status="CANDIDATE_VERIFIED", limitation=limit))

    path = f"{CORE}/Q1/q1_full_reconstruction_summary.csv"
    q1 = read(path)
    require(len({r["heat"] for r in q1}) == len(q1) == 10
            and {int(r["n_wavelength"]) for r in q1} == {2047}, "Q1 dimensions")
    for f in ("n_time","screen_candidates","approved_anomaly_repairs","saturation_points",
              "saturation_repaired","saturation_unresolved"):
        record("Q1",f,"Native-grid reconstruction inventory",f,sum(int(r[f]) for r in q1),
               "frames" if f=="n_time" else "points","sum","10 heats","native","Full-grid QA",
               path,"Source_Code/src/apmcm/q1/reconstruct.py","Q1-F01","Saturated values are censored")
    path = "Results/Q1/diagnostics/q1_anomaly_allheat.csv"
    q1 = [r for r in read(path) if r["model"]=="multiscale_local"]
    require(len(q1)==10, "Q1 injection heats")
    for f,denom in (("point_recall","injected_points"),("event_recall","events")):
        value = sum(float(r[f])*int(r[denom]) for r in q1)/sum(int(r[denom]) for r in q1)
        record("Q1",f,"Synthetic injection recall",f,value,"fraction",
               f"weighted by {denom}; total {sum(int(r[denom]) for r in q1)}",
               "10 heats","synthetic","Controlled injection",path,
               (f"https://github.com/zhoushuming073-cell/B-APMCM/blob/{BASE}/archive/"
                "original_full_experiment_package/APMCM_Full_Experiments/q1_anomaly_one.py"),
               "","Synthetic perturbations only")

    path = f"{CORE}/Q2/core_validation.csv"
    q2 = read(path)
    require(len(q2)==14 and set(r["scenario"] for r in q2)==set(SCENARIOS), "Q2.1 dimensions")
    for r in q2:
        for metric, agg in (("cv_mae_m3","held-out observed rows over four temporal blocks"),
                            ("observed_grid_mass_error_m3","observed-grid trapezoid vs fitted cumulative endpoint")):
            tag=f"{r['scenario']}:{r['heat']}:{metric}"
            record("Q2.1",tag,"Cumulative oxygen curve verification",metric,float(r[metric]),
                   "m³",agg,r["heat"],r["scenario"],"Fixed fitted-curve protocol",path,
                   f"{REPLAY}/validate_q2_core.py","Q2.1-F01",
                   "Observed-grid quadrature discrepancy differs from analytic integral error")

    path = f"{CORE}/Q2/relationships_summary.csv"
    dose = read(path)
    require({(r["scenario"],r["gas"],int(r["stage"])) for r in dose}
            == {(s,g,k) for s in SCENARIOS for g in GASES for k in range(1,5)}
            and len(dose)==40, "Q2.2 dimensions")
    for r in dose:
        for f, fig, unit in (("channel_time_mean","Q2.2-F01","recorded channel units"),
                             ("integral_per_oxygen","Q2.2-F02","channel units × s / m³ oxygen")):
            tag=f"{r['scenario']}:{r['gas']}:{r['stage']}:{f}"
            record("Q2.2",tag,f"{r['gas']} at common-dose stage {r['stage']}",f,float(r[f]),unit,
                   "equal-heat mean","10 heats",r["scenario"],"Conditional clock sensitivity",
                   path,f"{REPLAY}/validate_q2_core.py",fig,"Channel semantics unresolved; descriptive relation")
    path = f"{V2}/h1_h2/direct_stage.csv"
    pairs = read(path)
    require(len(pairs)==10 and {(r["scenario"],r["gas"]) for r in pairs}
            == {(s,g) for s in SCENARIOS for g in GASES}, "V2 matched stages")
    for r in pairs:
        record("Q2.3",r["scenario"]+":"+r["gas"],f"{r['gas']} low-minus-high matched apparent lag",
               "paired_diff",float(r["paired_diff"]),"s","median of within-heat low minus high",
               r["heats"]+" matched heats",r["scenario"],"60 s direct stage V2",path,
               "Source_Code/experiments/q2_regime_delay_v2/h2_sensitivity.py","Q2.3-F01",
               "Effective response offset; transport time remains unidentified")
    path = f"{V2}/h1_h2/long_window.csv"
    lags = read(path)
    require(len(lags)==10 and {(r["scenario"],r["gas"]) for r in lags}
            == {(s,g) for s in SCENARIOS for g in GASES}, "V2 long windows")
    for r in lags:
        for f in ("low","mid","high"):
            record("Q2.3",r["scenario"]+":"+r["gas"]+":"+f,f"{r['gas']} apparent lag, {f} tertile",
                   "lag",float(r[f]),"s","window median in tertile",r["n"]+" valid windows total",
                   r["scenario"],"180 s positive-peak V2",path,
                   "Source_Code/experiments/q2_regime_delay_v2/h2_sensitivity.py","Q2.3-F01",
                   "Within-scenario flow tertiles; serial windows are dependent")
    q3_rows(record)
    return rows
def q3_rows(record):
    q3 = f"{CORE}/Q3"
    qa = read(f"{q3}/independent_qa.csv")
    require({r["scenario"] for r in qa}==set(SCENARIOS) and len(qa)==5
            and all(int(r["metric_rows"])==280 and int(r["clock_violations"])==0
                    and int(r["target_mismatches"])==0 for r in qa), "Q3 independent audit")
    for scenario in SCENARIOS:
        folder = f"{q3}/integrated_90_{scenario}"
        grouped = defaultdict(list)
        matched = defaultdict(set)
        fold_rows = read(f"{folder}/fold_metrics.csv")
        for r in fold_rows:
            grouped[(r["gas"],r["family"],float(r["interval_s"]))].append(r)
            matched[(r["heat"],r["gas"])].add((r["lead_s"],r["n"]))
        require(len(fold_rows)==280 and len(matched)==20
                and all(len(v)==1 for v in matched.values()), f"{scenario}: score domain")
        path = f"{folder}/summary.csv"
        summaries = read(path)
        require(len(summaries)==28 and len(grouped)==28, f"{scenario}: family summaries")
        for s in summaries:
            key = (s["gas"],s["family"],float(s["interval_s"]))
            folds = grouped.pop(key)
            require(len(folds)==len({r["heat"] for r in folds})==10, f"{scenario} {key}: folds")
            for col, unit in (("r2","dimensionless"),("rmse","recorded channel units"),("mae","recorded channel units")):
                value = mean(float(r[col]) for r in folds)
                if col != "mae":
                    require(isclose(value,float(s[f"macro_{col}"]),rel_tol=0,abs_tol=1e-12),
                            f"{scenario} {key}: inconsistent macro {col}")
                figures = []
                if col=="r2" and key[2]==5:
                    figures.append("Q3-F03")
                    if key[1]=="fusion": figures.append("Q3-F02")
                if col in ("r2","rmse") and key[1]=="fusion": figures.append("Q3-F04")
                record("Q3",f"{scenario}:{key[0]}:{key[1]}:{key[2]:g}:{col}",
                       f"{key[0]} {key[1]} with interval {key[2]:g} s (0=off)",
                       f"macro_{col}",value,unit,"unweighted mean of ten folds",
                       "10 held-out heats",scenario,"Nested LOHO; target detector time ≥60 s",
                       f"{folder}/fold_metrics.csv",
                       f"{REPLAY}/run_h2.py" if scenario.startswith("H2") else
                       "Source_Code/experiments/q3_integrated_validation/run.py",
                       ";".join(figures),"Retrospective; no external validation; gain tuned within train folds")


def figure_rows():
    paper = "Figures/paper/H1_H2_update_2026-11-29"
    app = "Figures/appendix/H1_H2_update_2026-11-29"
    builder = "Source_Code/scripts/build_h1_h2_remaining_figures.py"
    appendix_builder = f"{app}/build_q1_q2_1_figures.py"
    dose = f"{CORE}/Q2/relationships_summary.csv"
    cases = ";".join(SCENARIOS)
    specifications = [
        ("Q1-F01","Native-grid anomaly and saturation",f"{app}/q1_anomaly_saturation_summary",
         "appendix",appendix_builder,f"{app}/q1_audit_counts.csv","native grid",
         "Ten heats; approved repairs and unresolved ceiling readings"),
        ("Q2.1-F01","Process-channel diagnostic appendix",f"{app}/q2_1_raw_reconstruction_all_heats",
         "appendix",appendix_builder,"DATA_ACCESS.md","H1/H2 schematic",
         "Ten heats over eleven pages; fifth-heat H2 shown in observed row index"),
        ("Q2.2-F01","Oxygen-dose channel response",f"{paper}/q2_2_oxygen_dose_response",
         "paper",builder,dose,cases,"Equal-heat weighted means in four common dose stages"),
        ("Q2.2-F02","Channel integral per unit oxygen",f"{paper}/q2_2_stage_integral_per_oxygen",
         "paper",builder,dose,cases,"H2 min–max across scenarios; recorded channel semantics"),
        ("Q2.3-F01","V2 apparent response lag sensitivity",f"{paper}/q2_3_v2_lag_sensitivity",
         "paper",builder,f"{V2}/h1_h2/long_window.csv;{V2}/h1_h2/direct_stage.csv;{V2}/final_check/summary.csv",
         cases,"Within-heat low minus high; positive favors shorter lag under high flow"),
        ("Q2.3-F02","V2 semisynthetic lag check","Figures/Q2_3_V2/lag_identification_v2",
         "appendix","Source_Code/scripts/build_figures.py",
         f"{V2}/final_check/summary.csv;{V2}/final_check/simulation_summary.csv","nine unaffected heats",
         "Recovery within ±6 s in simulated panels"),
        ("Q3-F01","Integrated forecast information boundary",f"{paper}/q3_model_framework",
         "paper",builder,f"{REPLAY}/run_h2.py",cases,"Only eligible readings at or before publication"),
        ("Q3-F02","Held-out forecast performance",f"{paper}/q3_heldout_performance",
         "paper",builder,f"{CORE}/Q3/independent_qa.csv",cases,"Fold R² and macro mean for fusion with 5 s feedback"),
        ("Q3-F03","Model component comparison",f"{paper}/q3_component_comparison",
         "paper",builder,f"{CORE}/Q3/integrated_90_H1/summary.csv",cases,"Matched target domain and 5 s cadence"),
        ("Q3-F04","Feedback schedule sensitivity",f"{paper}/q3_feedback_sensitivity",
         "paper",builder,f"{CORE}/Q3/integrated_90_H1/summary.csv",cases,"Macro R² and RMSE at 0/5/15 s"),
    ]
    for ident,title,path,group,script,source,scenario,caption in specifications:
        formats = [ext for ext in ("pdf","svg","png") if (ROOT/f"{path}.{ext}").is_file()]
        require(formats and "pdf" in formats, f"Missing figure {ident}")
        yield dict(figure_id=ident,question=ident.split("-")[0],title=title,paper_or_appendix=group,
                   lifecycle_status="DRAFT",canonical_path=path+".pdf",formats=";".join(formats),caption=caption,
                   source_script=script,source_result=source,timebase="see scenario",scenario=scenario,
                   paper_reference="Pending updated manuscript",
                   sha256=hashlib.sha256((ROOT/f"{path}.pdf").read_bytes()).hexdigest(),
                   notes="Canonical review asset. SHA-256 refers to PDF.")


def table_bytes(rows):
    fp = StringIO(newline="")
    writer = csv.DictWriter(fp, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return fp.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Refresh derived registers in a review workspace")
    args = parser.parse_args()
    for name, rows in (("FINAL_RESULTS_REGISTER.csv",result_rows()),
                       ("Figures/FIGURE_MANIFEST.csv",list(figure_rows()))):
        target = ROOT/name
        data = table_bytes(rows)
        if args.write:
            target.write_text(data,encoding="utf-8",newline="\n")
        else:
            require(target.read_text(encoding="utf-8")==data,f"Register out of sync: {name}")
        print(f"{name}: {len(rows)} verified records")


if __name__ == "__main__":
    main()
