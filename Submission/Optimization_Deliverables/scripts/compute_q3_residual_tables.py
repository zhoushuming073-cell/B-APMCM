"""Compute comprehensive Q3 out-of-sample parity and residual diagnostics tables.

Uses strictly outer-LOHO predictions from results/h1_h2_replay_q3/integrated_90_*/predictions.csv.gz.
Analyzes residuals (e = prediction - observed) across:
1. Blowing stages: Startup [60, 180) s, Main Blow [180, T_end - 60) s, End-of-Blow Tail [T_end - 60, T_end] s.
2. Cumulative oxygen dose deciles / stages on H1.
3. True gas reading regimes (Low / Lower-Mid / Upper-Mid / High quartiles).
4. Rapid signal transitions (top 5% |Delta G| over 14 s, including 6C02059 & 6C02057 collapses).
5. Fifth-heat (6C02057) across all five H1/H2 clock hypotheses.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
REPLAY = REPO / "results" / "h1_h2_replay_q3"
OUT = REPO / "results" / "q3" / "residual_diagnostics"

SCENARIOS = (
    "H1",
    "H2_random_711",
    "H2_random_740",
    "H2_random_763",
    "H2_shortcluster_740",
)


def summarize_group(df: pd.DataFrame) -> pd.Series:
    err = df["prediction"].to_numpy(float) - df["observed"].to_numpy(float)
    obs = df["observed"].to_numpy(float)
    pred = df["prediction"].to_numpy(float)
    denom = float(np.sum((obs - obs.mean()) ** 2))
    r2_pooled = 1.0 - float(np.sum(err ** 2)) / denom if denom > 1e-12 else np.nan
    return pd.Series(dict(
        n_points=len(df),
        obs_mean=float(np.mean(obs)),
        pred_mean=float(np.mean(pred)),
        bias_mean=float(np.mean(err)),
        bias_median=float(np.median(err)),
        rmse=float(np.sqrt(np.mean(err ** 2))),
        mae=float(np.mean(np.abs(err))),
        p90_abs_err=float(np.quantile(np.abs(err), 0.90)),
        p95_abs_err=float(np.quantile(np.abs(err), 0.95)),
        pooled_r2=r2_pooled,
    ))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    p_h1 = pd.read_csv(REPLAY / "integrated_90_H1" / "predictions.csv.gz")

    # Add inner_cv_selected predictions on H1 using fold_metrics inner_r2
    f_h1 = pd.read_csv(REPLAY / "integrated_90_H1" / "fold_metrics.csv")
    cand_fams = f_h1[f_h1.family.isin(["fusion", "prior", "process", "spectral"])]
    best_rows = cand_fams.loc[cand_fams.groupby(["heat", "gas", "interval_s"])["inner_r2"].idxmax()]
    sel_chunks = []
    for r in best_rows.itertuples():
        sub = p_h1[(p_h1.heat == r.heat) & (p_h1.gas == r.gas) & (p_h1.family == r.family) & (p_h1.interval_s == r.interval_s)].copy()
        sub["selected_source_family"] = r.family
        sub["family"] = "inner_cv_selected"
        sel_chunks.append(sub)
    p_sel = pd.concat(sel_chunks, ignore_index=True)
    p_all = pd.concat([p_h1, p_sel], ignore_index=True)

    # Map cumulative oxygen dose at detector_s for each heat under H1
    dose_maps = {}
    t_end_map = {}
    for h in sorted(p_h1["heat"].unique()):
        dt = 1.0 if h == "6C02057" else 0.5
        b = np.load((REPLAY / "cache_h1" if dt == 1.0 else REPLAY / "cache") / f"{h}.npz")
        t = np.arange(len(b["O"])) * dt
        dose = np.maximum.accumulate(np.maximum(b["O_fit"] - b["O_fit"][0], 0.0))
        dose_maps[h] = (t, dose, float(dose[-1]))
        t_end_map[h] = float(t[-1])

    # Annotate stage, normalized dose progress, and 14 s transition rate on core models
    focus = p_all[p_all.family.isin(["fusion", "prior", "inner_cv_selected"]) & p_all.interval_s.isin([0.0, 5.0, 15.0])].copy()
    doses = np.empty(len(focus))
    dose_fracs = np.empty(len(focus))
    t_rem = np.empty(len(focus))
    delta_14s = np.empty(len(focus))

    # Precompute 14s change in raw gas per heat & gas
    raw_change_lookup = {}
    for h in sorted(p_h1["heat"].unique()):
        dt = 1.0 if h == "6C02057" else 0.5
        b = np.load((REPLAY / "cache_h1" if dt == 1.0 else REPLAY / "cache") / f"{h}.npz")
        t = np.arange(len(b["O"])) * dt
        lag_steps = int(round(14.0 / dt))
        for gi, gname in enumerate(("CO2", "CO")):
            y = b["gas"][:, gi]
            prev = y[np.maximum(0, np.arange(len(y)) - lag_steps)]
            raw_change_lookup[(h, gname)] = (t, y - prev)

    for h, grp in focus.groupby("heat"):
        idx_mask = (focus["heat"] == h).to_numpy()
        t_det = grp["detector_s"].to_numpy(float)
        t_grid, d_grid, d_max = dose_maps[h]
        d_interp = np.interp(t_det, t_grid, d_grid)
        doses[idx_mask] = d_interp
        dose_fracs[idx_mask] = d_interp / max(d_max, 1e-9)
        t_rem[idx_mask] = t_end_map[h] - t_det

    for (h, gname), grp in focus.groupby(["heat", "gas"]):
        idx_mask = ((focus["heat"] == h) & (focus["gas"] == gname)).to_numpy()
        t_det = grp["detector_s"].to_numpy(float)
        tg, chg = raw_change_lookup[(h, gname)]
        delta_14s[idx_mask] = np.interp(t_det, tg, chg)

    focus["dose_m3"] = doses
    focus["dose_progress"] = dose_fracs
    focus["time_to_end_s"] = t_rem
    focus["delta_14s"] = delta_14s
    focus["residual"] = focus["prediction"] - focus["observed"]

    stages = np.where(
        focus["detector_s"] < 180.0,
        "1_Startup_60_180s",
        np.where(focus["time_to_end_s"] <= 60.0, "3_EndOfBlow_Final60s", "2_MainBlow_Mid"),
    )
    focus["blow_stage"] = stages

    # 1. Stage-wise residual summary
    stage_summary = (
        focus.groupby(["gas", "family", "interval_s", "blow_stage"])
        .apply(summarize_group, include_groups=False)
        .reset_index()
    )
    stage_summary.to_csv(OUT / "q3_residuals_by_stage_h1.csv", index=False)

    # 2. Concentration quartile residual summary
    q_rows = []
    for (gname, fam, step), grp in focus.groupby(["gas", "family", "interval_s"]):
        qs = np.quantile(grp["observed"], [0.0, 0.25, 0.50, 0.75, 1.0])
        labels = [
            f"Q1_Low [{qs[0]:.1f},{qs[1]:.1f}]",
            f"Q2_MidLow ({qs[1]:.1f},{qs[2]:.1f}]",
            f"Q3_MidHigh ({qs[2]:.1f},{qs[3]:.1f}]",
            f"Q4_High ({qs[3]:.1f},{qs[4]:.1f}]",
        ]
        bins = pd.qcut(grp["observed"], q=4, labels=labels, duplicates="drop")
        for b_label, sub in grp.groupby(bins, observed=False):
            s = summarize_group(sub)
            q_rows.append(dict(gas=gname, family=fam, interval_s=step, level_quartile=str(b_label), **s.to_dict()))
    pd.DataFrame(q_rows).to_csv(OUT / "q3_residuals_by_concentration_quartile_h1.csv", index=False)

    # 3. Sudden transition vs steady regime (top 5% |delta_14s| vs rest)
    tr_rows = []
    for (gname, fam, step), grp in focus.groupby(["gas", "family", "interval_s"]):
        thr = float(np.quantile(np.abs(grp["delta_14s"]), 0.95))
        is_jump = np.abs(grp["delta_14s"]) >= thr
        for reg_name, mask in [("Steady_95pct", ~is_jump), (f"RapidChange_Top5pct(|dG|>={thr:.2f})", is_jump)]:
            s = summarize_group(grp[mask])
            tr_rows.append(dict(gas=gname, family=fam, interval_s=step, transition_regime=reg_name, threshold_14s=thr, **s.to_dict()))
    pd.DataFrame(tr_rows).to_csv(OUT / "q3_residuals_by_transition_regime_h1.csv", index=False)

    # 4. Normalized oxygen-dose decile profile (10 bins across [0, 1]) for plotting smooth curves
    focus["dose_decile"] = np.clip((focus["dose_progress"] * 10).astype(int), 0, 9)
    decile_summary = (
        focus.groupby(["gas", "family", "interval_s", "dose_decile"])
        .apply(summarize_group, include_groups=False)
        .reset_index()
    )
    decile_summary.to_csv(OUT / "q3_residuals_by_dose_decile_h1.csv", index=False)

    # 5. Fifth-heat (6C02057) clock-scenario residual comparison across all 5 clocks
    fifth_rows = []
    for scen in SCENARIOS:
        ps = pd.read_csv(REPLAY / f"integrated_90_{scen}" / "predictions.csv.gz")
        p5 = ps[(ps.heat == "6C02057") & ps.family.isin(["fusion", "prior"]) & ps.interval_s.isin([0.0, 5.0, 15.0])].copy()
        tmax = float(p5["detector_s"].max())
        p5["blow_stage"] = np.where(
            p5["detector_s"] < 180.0,
            "1_Startup_60_180s",
            np.where(tmax - p5["detector_s"] <= 60.0, "3_EndOfBlow_Final60s", "2_MainBlow_Mid"),
        )
        for (gname, fam, step), grp in p5.groupby(["gas", "family", "interval_s"]):
            s_all = summarize_group(grp)
            fifth_rows.append(dict(scenario=scen, gas=gname, family=fam, interval_s=step, stage="All_Scored", **s_all.to_dict()))
            for stg, sgrp in grp.groupby("blow_stage"):
                s_st = summarize_group(sgrp)
                fifth_rows.append(dict(scenario=scen, gas=gname, family=fam, interval_s=step, stage=stg, **s_st.to_dict()))
    pd.DataFrame(fifth_rows).to_csv(OUT / "q3_fifth_heat_clock_residuals.csv", index=False)

    # Print key highlights
    print("=== STAGE-WISE RESIDUAL SUMMARY (H1, FUSION & PRIOR) ===")
    print(stage_summary[stage_summary.interval_s.isin([0.0, 5.0])].round(3).to_string(index=False))
    print("\n=== RAPID TRANSITION RESIDUAL SUMMARY (H1) ===")
    print(pd.DataFrame(tr_rows).query("interval_s in [0.0, 5.0]").round(3).to_string(index=False))


if __name__ == "__main__":
    main()
