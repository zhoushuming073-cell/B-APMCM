"""Supplemental Quantitative Diagnostics for Q1, Q2.1, Q2.2, and Q2.3.

Exports real, fully reproducible CSV tables for:
1. Q1 synthetic anomaly detection/repair benchmarks (Precision, Recall, F1, FPR, Repair MAE,
   and preservation of recurring narrow physical emission lines vs 2D median filter).
2. Q2.1 instantaneous oxygen flow comparison (raw finite difference, Savitzky-Golay derivative,
   direct PCHIP derivative, linear counter interpolation, and nonnegative integral B-spline
   with 1-SE sensitivity band).
3. Q2.2 continuous net-oxygen-dose trajectories for all 10 heats (H1 + 6C02057 H2 envelope)
   and shared-support cross-heat summary bands.
4. Q2.3 per-heat paired regime lag differences under H1 and H2, 10,000-replicate heat-level
   Bootstrap 95% confidence intervals, and representative window cross-correlation r(k) curves.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import maximum_filter1d, median_filter
from scipy.signal import find_peaks, savgol_filter

REPO = Path(__file__).resolve().parents[2]
REPLAY = REPO / "results" / "h1_h2_replay_q3"
SCENARIOS_Q1 = REPO / "data" / "processed" / "scenarios"
OUT = REPO / "results" / "supplemental_diagnostics"

HEATS = (
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
)
SEED_Q1 = 17291


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def median2d_repair(patch: np.ndarray):
    """Exact 2D separable median filter detector/repair from src/apmcm/q1/baseline.py."""
    x = patch.astype(float).copy()
    time_m = median_filter(x, size=(5, 1), mode="nearest")
    wave_m = median_filter(x, size=(1, 5), mode="nearest")
    rt = x - time_m
    rw = x - wave_m
    scales = []
    for resid in (rt, rw):
        local = median_filter(np.abs(resid), size=(3, 5), mode="nearest")
        floor = np.maximum(1.0, np.median(np.abs(resid), axis=0))
        scales.append(1.4826 * np.maximum(local, floor))
    bad = (np.abs(rt) > 8.0 * scales[0]) & (np.abs(rw) > 8.0 * scales[1]) & (rt * rw > 0)
    rep = x.copy()
    rep[bad] = 0.5 * (time_m[bad] + wave_m[bad])
    return rep, bad


def run_q1_benchmarks():
    """Compare anomaly detectors on balanced positive/negative synthetic controls + recurring lines."""
    sys.path.insert(0, str(REPO / "src"))
    from apmcm.q1.reconstruct import fit_scales, options, score as ms_score

    q1_ledger = pd.read_csv(
        REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q1/q1_full_reconstruction_summary.csv"
    ).set_index("heat")
    rows_patch = []
    recurring_preservation = []

    for idx, h in enumerate(HEATS):
        raw_npz = np.load(REPLAY / "raw" / f"{h}.npz")
        scen_npz = np.load(SCENARIOS_Q1 / f"{h}_scenario.npz")
        x = raw_npz["x"].astype(np.float32)
        w = raw_npz["wl"].astype(float)
        approved_full = scen_npz["approved"].astype(bool)
        screen_full = scen_npz["screen"].astype(bool)

        # Fit multiscale threshold on first 55% frames (exact frozen Q1 rule)
        train = x[: int(0.55 * len(x))]
        scales = fit_scales(train)
        threshold = float(q1_ledger.loc[h, "threshold"])

        # Check recurring narrow emission peaks (true physical atomic lines across i-1, i, i+1)
        rep_med2d, bad_med2d = median2d_repair(x)
        peak_mask = np.zeros(x.shape, dtype=bool)
        for i in range(len(x)):
            y = x[i]
            pos, props = find_peaks(y, prominence=250, width=(None, None), wlen=31)
            widths = np.interp(props["right_ips"], np.arange(len(w)), w) - np.interp(props["left_ips"], np.arange(len(w)), w)
            keep = pos[(widths <= 1.5) & (props["prominences"] >= np.maximum(250, 0.065 * y[pos])) & (y[pos] < 65535)]
            peak_mask[i, keep] = True
        near = maximum_filter1d(peak_mask.astype("uint8"), 3, axis=1).astype(bool)
        recurring = np.zeros_like(peak_mask)
        recurring[1:-1] = peak_mask[1:-1] & near[:-2] & near[2:]

        n_rec = int(recurring.sum())
        rec_flagged_med2d = int((recurring & bad_med2d).sum())
        rec_flagged_screen = int((recurring & screen_full).sum())
        rec_flagged_approved = int((recurring & approved_full).sum())
        recurring_preservation.append(dict(
            heat=h,
            recurring_narrow_peaks=n_rec,
            median2d_false_peak_clips=rec_flagged_med2d,
            median2d_preservation_rate=1.0 - rec_flagged_med2d / max(n_rec, 1),
            multiscale_screen_hits=rec_flagged_screen,
            bilateral_gate_false_repairs=rec_flagged_approved,
            bilateral_gate_preservation_rate=1.0 - rec_flagged_approved / max(n_rec, 1),
        ))

        # Balanced positive/untouched-negative control patches (same seed & sampling as peak_study.py)
        rng = np.random.default_rng(SEED_Q1 + idx)
        for level in (0.12, 0.40):
            for _ in range(160):
                i = int(rng.integers(15, len(x) - 15))
                j = int(rng.integers(45, x.shape[1] - 45))
                win_t = slice(i - 6, i + 7)  # 13 frames centered at 6
                win_w = slice(j - 45, j + 46)  # 91 channels centered at 45
                sub_orig = x[win_t, win_w].copy()
                if sub_orig.max() > 50000:
                    continue
                add = float(level * max(2500.0, float(sub_orig[6, 45])))
                sub_scales = {k: v[win_w] for k, v in scales.items()}

                for injected in (0, 1):
                    sub = sub_orig.copy()
                    true_val = float(sub_orig[6, 45])
                    if injected:
                        sub[6, 45] += add

                    # Method 1: 2D separable median filter
                    rep_m, bad_m = median2d_repair(sub)
                    flag_m = int(bad_m[6, 45])
                    err_m = abs(float(rep_m[6, 45]) - true_val)

                    # Method 2: Multiscale screen + bilateral shoulder gate
                    sc_map = ms_score(sub, sub_scales)
                    scr = sc_map > threshold
                    val, diff, agree, gap = options(sub, scr)
                    app = scr & agree & (diff > 0.12) & (diff > 2.0 * gap) & np.isfinite(val)
                    flag_scr = int(scr[6, 45])
                    flag_app = int(app[6, 45])
                    pred_app = float(np.expm1(val[6, 45])) if flag_app else float(sub[6, 45])
                    err_app = abs(pred_app - true_val)
                    err_raw = abs(float(sub[6, 45]) - true_val)

                    for mname, flg, mae_pt in [
                        ("unrepaired_raw", 0, err_raw),
                        ("separable_median2d", flag_m, err_m),
                        ("multiscale_screen_only", flag_scr, err_app if flag_app else err_raw),
                        ("proposed_bilateral_gate", flag_app, err_app),
                    ]:
                        rows_patch.append(dict(
                            heat=h, amplitude=level, method=mname,
                            injected=injected, flag=flg, abs_err=mae_pt,
                        ))

    df_patch = pd.DataFrame(rows_patch)
    # Also incorporate the archived peak_study injection results (shape vs joint)
    arch_inj = pd.read_csv(REPO / "results" / "q1" / "tables" / "q1_peak_injection.csv")
    summary_rows = []
    for (amp, mname), g in df_patch.groupby(["amplitude", "method"]):
        pos = g[g.injected == 1]
        neg = g[g.injected == 0]
        tp = int((pos.flag == 1).sum())
        fn = int((pos.flag == 0).sum())
        fp = int((neg.flag == 1).sum())
        tn = int((neg.flag == 0).sum())
        prec = tp / (tp + fp) if (tp + fp) > 0 else np.nan
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (tp > 0) else 0.0
        fpr = fp / (fp + tn)
        summary_rows.append(dict(
            amplitude=amp, method=mname,
            n_positive=len(pos), n_negative=len(neg),
            tp=tp, fp=fp, fn=fn, tn=tn,
            precision=prec, recall=rec, f1_score=f1, fpr=fpr,
            injected_mae=float(pos.abs_err.mean()),
            untouched_mae=float(neg.abs_err.mean()),
        ))
    for (amp, mname), g in arch_inj.groupby(["amplitude", "model"]):
        pos = g[g.injected == 1]
        neg = g[g.injected == 0]
        tp = int((pos.flag == 1).sum())
        fn = int((pos.flag == 0).sum())
        fp = int((neg.flag == 1).sum())
        tn = int((neg.flag == 0).sum())
        prec = tp / (tp + fp) if (tp + fp) > 0 else np.nan
        rec = tp / (tp + fn)
        f1 = 2 * prec * rec / (prec + rec) if tp > 0 else 0.0
        fpr = fp / (fp + tn)
        summary_rows.append(dict(
            amplitude=amp, method=f"archived_{mname}",
            n_positive=len(pos), n_negative=len(neg),
            tp=tp, fp=fp, fn=fn, tn=tn,
            precision=prec, recall=rec, f1_score=f1, fpr=fpr,
            injected_mae=np.nan, untouched_mae=np.nan,
        ))

    pd.DataFrame(summary_rows).to_csv(OUT / "q1_synthetic_benchmark_metrics.csv", index=False)
    pd.DataFrame(recurring_preservation).to_csv(OUT / "q1_recurring_peak_preservation.csv", index=False)
    print("Saved Q1 benchmark & peak preservation tables.", flush=True)


def run_q2_diagnostics():
    """Export Q2.1 local flow comparisons, Q2.2 continuous dose curves, and Q2.3 paired/CCF tables."""
    q2_core = load_module(
        "q2_core",
        REPO / "Submission/Supporting_Materials/Source_Code/experiments/delivery_validation_h1_h2/validate_q2_core.py",
    )
    proc = pd.read_csv(REPO / "data" / "interim" / "extracted" / "process.csv").sort_values(["attachment", "row"])

    # 1. Q2.1 Local flow comparison + Savitzky-Golay / PCHIP / Raw finite diff / Integral B-spline (with 1-SE band)
    v4_run = load_module(
        "v4_run",
        REPO / "Submission/Supporting_Materials/Source_Code/experiments/q2_instantaneous_flow/v4/run.py",
    )
    grid = [(s, lam) for s in (5.0, 10.0, 20.0) for lam in (0.1, 1.0, 10.0, 100.0)]

    flow_comp_rows = []
    flow_method_stats = []
    h1_fits = {}

    for heat in HEATS:
        d = proc[proc.heat == heat].sort_values("row")
        O = d["O"].to_numpy(float)
        dt = 1.0 if heat == "6C02057" else 0.5
        t = np.arange(len(O)) * dt
        n = len(O)
        blocks = v4_run.make_blocks(n)
        full_mask = np.ones(n, dtype=bool)
        cv_folds = [blocks[k] for k in (0, 2, 3, 5)]
        full_cv = v4_run.cv_grid(O, t, full_mask, cv_folds, grid)
        best = full_cv.iloc[0]
        cutoff = float(best.cv_MAE_m3 + best.cv_MAE_se_m3)
        near = full_cv[full_cv["cv_MAE_m3"] <= cutoff]

        q_best, O_best, _ = q2_core.fit_integral_bspline(O, t, float(best.spacing_s), float(best.penalty), full_mask)
        q_near = np.asarray([
            q2_core.fit_integral_bspline(O, t, float(r.spacing_s), float(r.penalty), full_mask)[0]
            for _, r in near.iterrows()
        ])
        q_lo, q_hi = np.min(q_near, axis=0), np.max(q_near, axis=0)

        # Raw finite difference (backward diff, 0 at start)
        q_fd = np.r_[0.0, np.diff(O) / np.diff(t)]
        # Direct PCHIP derivative on cumulative counter
        pchip_O = PchipInterpolator(t, O)
        q_pchip = pchip_O.derivative()(t)
        # Savitzky-Golay derivative (~10 s window: 21 rows at 0.5 s, 11 rows at 1.0 s)
        win_sg = 11 if dt == 1.0 else 21
        O_sg = savgol_filter(O, window_length=win_sg, polyorder=3, mode="interp")
        q_sg = savgol_filter(O, window_length=win_sg, polyorder=3, deriv=1, delta=dt, mode="interp")

        # Blocked CV MAE for SG smoothing vs Linear vs PCHIP vs Integral B-spline
        sg_cv_errs = []
        for held in cv_folds:
            tr_m = full_mask.copy()
            tr_m[held] = False
            O_interp = np.interp(t, t[tr_m], O[tr_m])
            O_sg_cv = savgol_filter(O_interp, window_length=win_sg, polyorder=3, mode="interp")
            sg_cv_errs.append(float(np.mean(np.abs(O_sg_cv[held] - O[held]))))

        flow_method_stats.append(dict(
            heat=heat, dt_s=dt,
            fd_zero_share=float((q_fd == 0).mean()),
            fd_max_m3_s=float(q_fd.max()),
            pchip_zero_share=float((np.abs(q_pchip) < 1e-6).mean()),
            pchip_max_m3_s=float(q_pchip.max()),
            sg_min_m3_s=float(q_sg.min()),
            sg_negative_points=int((q_sg < -1e-9).sum()),
            sg_monotone_violations=int((np.diff(O_sg) < -1e-9).sum()),
            sg_cv_mae_m3=float(np.mean(sg_cv_errs)),
            bspline_min_m3_s=float(q_best.min()),
            bspline_cv_mae_m3=float(best.cv_MAE_m3),
        ))

        if heat in ("6B03206", "6C02057", "6C02058"):
            for k in range(n):
                flow_comp_rows.append(dict(
                    heat=heat, row=k + 1, time_s=float(t[k]),
                    O_raw_m3=float(O[k]), O_bspline_m3=float(O_best[k]),
                    q_raw_fd=float(q_fd[k]), q_pchip=float(q_pchip[k]),
                    q_savgol=float(q_sg[k]), q_bspline=float(q_best[k]),
                    q_bspline_1se_low=float(q_lo[k]), q_bspline_1se_high=float(q_hi[k]),
                ))

        _, fit_df = q2_core.fit_one(heat, d, t, "H1")
        h1_fits[heat] = fit_df

    pd.DataFrame(flow_comp_rows).to_csv(OUT / "q2_1_local_flow_comparison.csv", index=False)
    pd.DataFrame(flow_method_stats).to_csv(OUT / "q2_1_method_properties.csv", index=False)

    # 2. Q2.2 Continuous oxygen-dose trajectories on dense grid [0, 3600] step 10 m^3
    dose_grid = np.arange(0.0, 3601.0, 10.0)
    q_star_h1 = min(
        float(f.oxygen_cumulative_fit_m3.iloc[-1] - f.oxygen_cumulative_fit_m3.iloc[0])
        for f in h1_fits.values()
    )
    dose_rows = []
    for heat, f in h1_fits.items():
        x = (f.oxygen_cumulative_fit_m3 - f.oxygen_cumulative_fit_m3.iloc[0]).to_numpy(float)
        keep = np.r_[True, np.diff(x) > 1e-10]
        xk = x[keep]
        valid = dose_grid <= xk[-1]
        dg = dose_grid[valid]
        for col, name in [
            ("CO_flow_k2_m3_s", "CO_channel"),
            ("CO2_flow_k2_m3_s", "CO2_channel"),
            ("CO_cumulative_k2_m3", "CO_integral"),
            ("CO2_cumulative_k2_m3", "CO2_integral"),
        ]:
            vals = np.interp(dg, xk, f[col].to_numpy(float)[keep])
            for xv, yv in zip(dg, vals):
                dose_rows.append(dict(scenario="H1", heat=heat, dose_m3=float(xv), variable=name, value=float(yv), in_shared_support=bool(xv <= q_star_h1)))

    # Add 6C02057 H2 trajectories for dose sensitivity check
    d5 = proc[proc.heat == "6C02057"].sort_values("row")
    for scen, span, seed, mode in q2_core.SPECS:
        t_h2 = q2_core.axis(len(d5), span, seed, mode)
        _, f_h2 = q2_core.fit_one("6C02057", d5, t_h2, scen)
        x = (f_h2.oxygen_cumulative_fit_m3 - f_h2.oxygen_cumulative_fit_m3.iloc[0]).to_numpy(float)
        keep = np.r_[True, np.diff(x) > 1e-10]
        xk = x[keep]
        dg = dose_grid[dose_grid <= xk[-1]]
        for col, name in [
            ("CO_flow_k2_m3_s", "CO_channel"),
            ("CO2_flow_k2_m3_s", "CO2_channel"),
            ("CO_cumulative_k2_m3", "CO_integral"),
            ("CO2_cumulative_k2_m3", "CO2_integral"),
        ]:
            vals = np.interp(dg, xk, f_h2[col].to_numpy(float)[keep])
            for xv, yv in zip(dg, vals):
                dose_rows.append(dict(scenario=scen, heat="6C02057", dose_m3=float(xv), variable=name, value=float(yv), in_shared_support=bool(xv <= q_star_h1)))

    pd.DataFrame(dose_rows).to_csv(OUT / "q2_2_continuous_dose_curves.csv.gz", index=False)

    # 3. Q2.3 Per-heat paired differences + 10,000-rep heat-bootstrap CIs + local CCF curves r(k)
    v2_dir = REPO / "Submission/Supporting_Materials/Source_Code/experiments/q2_regime_delay_v2"
    sys.path.insert(0, str(v2_dir.parents[1]))
    e1 = load_module("e1", v2_dir / "e1.py")
    fmod = load_module("final_v2", v2_dir / "final_check/run.py")
    regimes_arch = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/e1/regimes.csv")

    # Reconstruct exact native profiles for H0/H1 from proc + q2_core (matching E1 profiles.csv schema)
    prof_list = []
    for att_idx, heat in enumerate(HEATS, 1):
        d = proc[proc.heat == heat].sort_values("row")
        O = d.O.to_numpy(float)
        for scen in ("H0", "H1"):
            if scen == "H1" and heat != "6C02057":
                continue
            dt = 1.0 if scen == "H1" and heat == "6C02057" else 0.5
            t = np.arange(len(O)) * dt
            sp, pen = (5.0, 1.0) if (scen == "H0" and heat == "6C02057") else q2_core.PARAMS[heat][:2]
            q, oh, _ = q2_core.fit_integral_bspline(O, t, sp, pen, np.ones(len(t), bool), irls_iter=2)
            prof_list.append(pd.DataFrame(dict(
                attachment=att_idx, heat=heat, scenario=scen,
                time_s=t, flow=q, O=O, CO=d.CO.to_numpy(float), CO2=d.CO2.to_numpy(float),
            )))
    profiles = pd.concat(prof_list, ignore_index=True)
    base = profiles[(profiles.attachment != 5) & (profiles.scenario == "H0")].copy()
    base_reg = regimes_arch[(regimes_arch.attachment != 5) & (regimes_arch.scenario == "H0")].copy()
    nine = fmod.prepare(base, "nine", "spline", 60)

    paired_heat_rows = []
    boot_rows = []
    ccf_curve_rows = []
    rng_boot = np.random.default_rng(20261130)

    d5 = proc[proc.heat == "6C02057"].sort_values("row")
    O5 = d5.O.to_numpy(float)
    cases = [("H1", None, None, None)] + list(q2_core.SPECS)

    for scenario, span, seed, mode in cases:
        if scenario == "H1":
            fifth = profiles[(profiles.attachment == 5) & (profiles.scenario == "H1")].copy()
            fr = regimes_arch[(regimes_arch.attachment == 5) & (regimes_arch.scenario == "H1")].copy()
            heats_data = fmod.prepare(pd.concat([base, fifth]), "H1", "spline", 60)
        else:
            t = q2_core.axis(len(d5), span, seed, mode)
            sp, pen, _ = q2_core.PARAMS["6C02057"]
            q, _, _ = q2_core.fit_integral_bspline(O5, t, sp, pen, np.ones(len(t), bool))
            n_b = int(t[-1] // 2)
            bins = pd.DataFrame(dict(
                bin=(t // 2).astype(int), flow=q,
                CO=d5.CO.to_numpy(float), CO2=d5.CO2.to_numpy(float),
            )).groupby("bin").mean().reindex(np.arange(n_b)).interpolate(method="linear", limit_area="inside")
            qr = bins.flow.to_numpy()
            rs = []
            for pen_seg in (4, 8, 16):
                for i0, j0 in e1.segment(qr, pen_seg):
                    z = qr[i0:j0]
                    rs.append(dict(
                        attachment=5, heat="6C02057", scenario=scenario, penalty=pen_seg,
                        start_s=2 * i0, end_s=2 * j0, duration_s=2 * (j0 - i0),
                        flow_mean=z.mean(), flow_median=np.median(z), flow_sd=z.std(),
                    ))
            fr = pd.DataFrame(rs)
            heats_data = sorted(
                nine + [(5, qr, fmod.detr(qr, 2, 60), {g: fmod.detr(bins[g].to_numpy(), 2, 60) for g in ("CO", "CO2")})],
                key=lambda item: item[0],
            )
        rr = pd.concat([base_reg, fr], ignore_index=True)

        # Direct-stage matched windows (60 s window, 60 s detrend)
        rows_w, lab = [], []
        W = 60
        w_bins = W // 2
        for att_h, q_arr, x_arr, ys_dict in heats_data:
            r_sub = rr[(rr.attachment == att_h) & (rr.penalty == 8)]
            low = r_sub[(r_sub.flow_mean < 3.5) & (r_sub.duration_s >= W)].sort_values("start_s")
            high = r_sub[(r_sub.flow_mean >= 3.5) & (r_sub.duration_s >= W)].sort_values("duration_s", ascending=False)
            if low.empty or high.empty:
                continue
            for label_str, seg_row in [("low", low.iloc[0]), ("high", high.iloc[0])]:
                lo_i = int(seg_row.start_s) // 2
                hi_i = int(seg_row.end_s) // 2
                for idx_start in range(lo_i, min(hi_i, len(q_arr) - 45) - w_bins + 1, w_bins):
                    if np.std(x_arr[idx_start : idx_start + w_bins]) < 1e-6:
                        continue
                    u_vec = fmod.unit(x_arr[idx_start : idx_start + w_bins])
                    rows_w.append((att_h, idx_start, w_bins, float(np.median(q_arr[idx_start : idx_start + w_bins])), u_vec, 45))
                    lab.append(label_str)

                    # Save full CCF curve r(k) for H1 representative heats (attachments 1, 2, 5, 6)
                    if scenario == "H1" and att_h in (1, 2, 5, 6):
                        for gas_name in ("CO", "CO2"):
                            y_series = ys_dict[gas_name]
                            for k_step in range(46):
                                seg_y = fmod.unit(y_series[idx_start + k_step : idx_start + k_step + w_bins])
                                ccf_val = float(u_vec @ seg_y)
                                ccf_curve_rows.append(dict(
                                    attachment=att_h, heat=HEATS[att_h - 1],
                                    regime=label_str, start_s=2 * idx_start,
                                    flow_median_m3_s=float(np.median(q_arr[idx_start : idx_start + w_bins])),
                                    gas=gas_name, lag_s=2 * k_step, corr=ccf_val,
                                ))

        hh = np.array([v[0] for v in rows_w])
        lab_arr = np.array(lab)
        for gas_name in ("CO", "CO2"):
            ys = {att_h: y_d[gas_name] for att_h, _, _, y_d in heats_data}
            z_est = fmod.estimate(rows_w, ys)
            per_h = []
            for att_h in np.unique(hh):
                lo_vals = z_est[(hh == att_h) & (lab_arr == "low"), 0]
                hi_vals = z_est[(hh == att_h) & (lab_arr == "high"), 0]
                if len(lo_vals) and len(hi_vals):
                    lo_med, hi_med = float(np.median(lo_vals)), float(np.median(hi_vals))
                    diff_val = lo_med - hi_med
                    per_h.append(diff_val)
                    paired_heat_rows.append(dict(
                        scenario=scenario, gas=gas_name, attachment=int(att_h),
                        heat=HEATS[int(att_h) - 1],
                        tau_low_s=lo_med, tau_high_s=hi_med, diff_low_minus_high_s=diff_val,
                    ))
            deltas = np.asarray(per_h, float)
            # 10,000-replicate heat-level bootstrap for median and mean paired diff
            idx_b = rng_boot.integers(0, len(deltas), size=(10000, len(deltas)))
            med_b = np.median(deltas[idx_b], axis=1)
            mean_b = np.mean(deltas[idx_b], axis=1)
            boot_rows.append(dict(
                scenario=scenario, gas=gas_name, n_matched_heats=len(deltas),
                median_diff_s=float(np.median(deltas)),
                boot_median_ci95_low_s=float(np.quantile(med_b, 0.025)),
                boot_median_ci95_high_s=float(np.quantile(med_b, 0.975)),
                mean_diff_s=float(np.mean(deltas)),
                boot_mean_ci95_low_s=float(np.quantile(mean_b, 0.025)),
                boot_mean_ci95_high_s=float(np.quantile(mean_b, 0.975)),
                positive_heats=int((deltas > 0).sum()),
            ))

    pd.DataFrame(paired_heat_rows).to_csv(OUT / "q2_3_paired_heat_differences.csv", index=False)
    pd.DataFrame(boot_rows).to_csv(OUT / "q2_3_heat_bootstrap_summary.csv", index=False)
    pd.DataFrame(ccf_curve_rows).to_csv(OUT / "q2_3_representative_ccf_curves.csv", index=False)
    print("Saved Q2.1, Q2.2, and Q2.3 supplemental diagnostic tables.", flush=True)
    print(pd.DataFrame(boot_rows).to_string(index=False))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if "--force" in sys.argv or not (OUT / "q1_synthetic_benchmark_metrics.csv").exists() or not (OUT / "q1_recurring_peak_preservation.csv").exists():
        run_q1_benchmarks()
    else:
        print("Q1 benchmark tables already exist; skipping to Q2 diagnostics.", flush=True)
    run_q2_diagnostics()


if __name__ == "__main__":
    main()
