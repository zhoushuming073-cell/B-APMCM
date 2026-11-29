"""Generate Question 3 Centerpiece Figures (Figures 9-15) inside Submission/Manuscript_Source."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.colors import LogNorm

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SUBMISSION = WORKSPACE.parents[1]
SUPP = SUBMISSION / "Supporting_Materials"
OPT_RES = SUBMISSION / "Optimization_Deliverables" / "results"
if (WORKSPACE.parent / "Results").is_dir():
    SUPP = WORKSPACE.parents[1]
    OPT_RES = WORKSPACE.parent / "Results"
PREDICTIONS = OPT_RES / "predictions_H1.csv.gz"
FIG_DIR = WORKSPACE / "Figures"
DATA_DIR = WORKSPACE / "figures_data"

sys.path.insert(0, str(HERE))
from style import PALETTE, apply_style, clean_ax, panel_label, save_dual  # noqa: E402

HEATS = (
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
)
H2_SCENS = (
    "H2_random_711",
    "H2_random_740",
    "H2_random_763",
    "H2_shortcluster_740",
)
Q3_FROZEN = SUPP / "Results" / "Delivery_Validation_H1_H2" / "Q3"


def get_unified_summary() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Assemble unified H1 & H2 model summaries directly from verified Submission ledgers."""
    base_fold = pd.read_csv(Q3_FROZEN / "integrated_90_H1" / "fold_metrics.csv")
    sub = base_fold[base_fold.family.isin(["fusion", "prior", "process", "spectral"])]
    sel = sub.loc[sub.groupby(["heat", "gas", "interval_s"])["inner_r2"].idxmax()].copy()
    sel["family"] = "inner_cv_selected"

    raw_fold = pd.read_csv(OPT_RES / "raw_90_H1" / "fold_metrics.csv")
    raw_fus = raw_fold[raw_fold.family == "fusion"].copy()
    raw_fus["family"] = "raw_fusion_baseline"

    comb_h1 = pd.concat([base_fold, sel, raw_fus], ignore_index=True)
    sum_h1 = (
        comb_h1.groupby(["gas", "family", "interval_s"])
        .agg(macro_r2=("r2", "mean"), macro_rmse=("rmse", "mean"), macro_mae=("mae", "mean"), worst_r2=("r2", "min"))
        .reset_index()
    )

    h2_recs = []
    for s in H2_SCENS:
        fm = pd.read_csv(Q3_FROZEN / f"integrated_90_{s}" / "fold_metrics.csv")
        sb = fm[fm.family.isin(["fusion", "prior", "process", "spectral"])]
        sl = sb.loc[sb.groupby(["heat", "gas", "interval_s"])["inner_r2"].idxmax()].copy()
        sl["family"] = "inner_cv_selected"
        fa = pd.concat([fm, sl], ignore_index=True)
        agg = fa.groupby(["gas", "family", "interval_s"]).agg(macro_r2=("r2", "mean"), macro_rmse=("rmse", "mean")).reset_index()
        agg["scenario"] = s
        h2_recs.append(agg)
    return sum_h1, pd.concat(h2_recs, ignore_index=True)


def build_fig09_q3_information_boundary() -> None:
    """Figure 9: Q3 Causal Information Flow & Publication Timeline."""
    fig, ax = plt.subplots(figsize=(13.8, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")

    def card(x, y, w, h, title, lines, fc, ec):
        bg = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.9",
            facecolor=fc, edgecolor=ec, linewidth=1.2, zorder=2,
        )
        ax.add_patch(bg)
        hdr_h = 3.4
        hdr = FancyBboxPatch(
            (x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.18,rounding_size=0.8",
            facecolor=ec, edgecolor=ec, linewidth=0.8, zorder=3,
        )
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - hdr_h / 2, title, ha="center", va="center", fontsize=7.9, fontweight="bold", color="white", zorder=4)
        ax.text(x + 0.95, y + h - hdr_h - 0.8, "\n".join(lines), ha="left", va="top", fontsize=6.95, color="#102A43", linespacing=1.28, zorder=4)

    def arr(x0, y0, x1, y1, col="#334E68", ls="-"):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, lw=1.2, linestyle=ls, color=col, zorder=5))

    ax.text(50, 50.3, "Question 3 Nested-LOHO Training & Non-Anticipative Online Publication Protocol", ha="center", va="center", fontsize=10.5, fontweight="bold", color=PALETTE["navy"])

    card(
        1.2, 29.0, 30.2, 18.5,
        "A. Outer Training Fold (9 Heats H_tr)",
        [
            "- Lead d_g = round(median 90 s lag peak in H_tr)",
            "  (H1: 14 s CO; 13-14 s CO2; zero test peeking)",
            "- Shared dose curve m(u) on G in [0, 5000] m^3",
            "- Startup optical prior: Ridge(alpha=10) from",
            "  first-frame pref -> similarity or 2-mode fPCA",
            "- Inner 8-vs-1 LOHO selects candidate variant,",
            "  ridge alpha, strength s, and feedback gain gamma",
        ],
        "#F0F4F8", PALETTE["navy"],
    )

    card(
        34.2, 29.0, 33.2, 18.5,
        "B. Held-Out Heat h at t_pub = tau_det - d_g",
        [
            "- Latest feature index i_h: t_{h,i_h} <= t_pub",
            "- One-sided spectral repair (offsets 1,3,5 frames)",
            "  -> trailing 3/15/60 s band & contrast features",
            "- Trailing 30 s nonnegative spline -> monotone",
            "  online dose O_tilde_h(t) & extrapolated u_h",
            "- Optional scheduled analyzer read at s_h <= t_pub",
            "  (s_h >= 60 s; disabled in open-loop mode)",
        ],
        "#FFF8EB", PALETTE["amber"],
    )

    card(
        70.2, 29.0, 28.6, 18.5,
        "C. Forecast Publication & Scoring",
        [
            "- Base forecast at target tau_det = t_pub + d_g:",
            "  v_hat(tau_det) = [m(u_h) + s * x_tilde^T beta]_+",
            "- Sparse feedback update (when Delta > 0):",
            "  G_hat(tau_det) = [v_hat(tau_det) +",
            "      gamma * (G(s_h) - v_hat(s_h))]_+",
            "- Scored on raw G(tau_det) for tau_det >= 60 s",
            "  (0 clock violations across 1,742,412 records)",
        ],
        "#F5F0FF", PALETTE["plum"],
    )

    arr(31.4, 38.2, 34.0, 38.2, PALETTE["navy"])
    arr(67.4, 38.2, 70.0, 38.2, PALETTE["plum"])

    tbox = FancyBboxPatch((1.2, 2.2), 97.6, 23.5, boxstyle="round,pad=0.3,rounding_size=0.9", facecolor="#FFFFFF", edgecolor="#CBD5E0", lw=1.0)
    ax.add_patch(tbox)
    ax.text(3.0, 23.6, "D. Strict Temporal Causality Axis on Held-Out Heat h (Example: 5 s Feedback, Lead d_g = 14 s)", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

    y_line = 12.8
    ax.annotate("", xy=(95.5, y_line), xytext=(4.5, y_line), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#102A43"))
    ax.text(96.0, y_line, "Time", va="center", ha="left", fontsize=8.0, fontweight="bold")

    ax.add_patch(FancyBboxPatch((5.0, 7.2), 55.0, 11.2, boxstyle="square,pad=0", facecolor="#E6FFFA", edgecolor="none", alpha=0.75, zorder=1))
    ax.add_patch(FancyBboxPatch((60.0, 7.2), 26.0, 11.2, boxstyle="square,pad=0", facecolor="#FFF5F5", edgecolor="none", alpha=0.85, zorder=1))
    ax.text(32.5, 19.3, "ELIGIBLE ONLINE PREFIX I_h(t_pub): Spectra & Oxygen <= t_pub", ha="center", fontsize=7.6, fontweight="bold", color=PALETTE["teal"])
    ax.text(73.0, 19.3, "FORBIDDEN AT ISSUE (t_pub, tau_det]", ha="center", fontsize=7.6, fontweight="bold", color=PALETTE["red"])

    ticks = [
        (7.0, "t = 0 s\nStartup pref\n(1st spectrum)", PALETTE["navy"]),
        (24.0, "t = 60 s\nFirst scored\ndetector tick", PALETTE["slate"]),
        (46.0, "s_h <= t_pub\nLatest scheduled\nanalyzer reading", PALETTE["teal"]),
        (60.0, "t_pub = tau_det - d_g\nFORECAST ISSUED\n(causal cutoff)", PALETTE["coral"]),
        (86.0, "tau_det = t_pub + d_g\nRAW TARGET G(tau_det)\n(scored retrospectively)", PALETTE["plum"]),
    ]
    for tx, lbl, col in ticks:
        ax.plot([tx, tx], [y_line - 2.2, y_line + 2.2], color=col, lw=2.2, zorder=4)
        ax.scatter([tx], [y_line], color=col, s=36, zorder=5)
        ax.text(tx, y_line - 3.2, lbl, ha="center", va="top", fontsize=7.2, fontweight="bold", color=col)

    ax.annotate("", xy=(86.0, 15.8), xytext=(60.0, 15.8), arrowprops=dict(arrowstyle="<->", lw=1.2, color=PALETTE["red"]))
    ax.text(73.0, 16.3, "Forecast lead d_g (13-14 s on H1)", ha="center", va="bottom", fontsize=7.3, fontweight="bold", color=PALETTE["red"])

    save_dual(fig, FIG_DIR, "fig09_q3_information_boundary")


def build_fig10_loho_trajectories_co() -> None:
    """Figure 10: Full-page 5x2 grid of ALL 10 held-out heats for CO (Open-Loop & 5 s Feedback)."""
    pred = pd.read_csv(PREDICTIONS)
    folds = pd.read_csv(Q3_FROZEN / "integrated_90_H1" / "fold_metrics.csv")

    h2_co_r2 = []
    for s in H2_SCENS:
        fm = pd.read_csv(Q3_FROZEN / f"integrated_90_{s}" / "fold_metrics.csv")
        r = fm[(fm.heat == "6C02057") & (fm.gas == "CO") & (fm.family == "fusion") & (fm.interval_s == 5.0)].iloc[0]
        h2_co_r2.append(float(r.r2))

    fig, axes = plt.subplots(5, 2, figsize=(10.6, 12.2), layout="constrained")
    summary_rows = []

    for idx, h in enumerate(HEATS):
        ax = axes.flat[idx]
        p_off = pred[(pred.heat == h) & (pred.gas == "CO") & (pred.family == "fusion") & (pred.interval_s == 0.0)].sort_values("detector_s")
        p_5s = pred[(pred.heat == h) & (pred.gas == "CO") & (pred.family == "fusion") & (pred.interval_s == 5.0)].sort_values("detector_s")
        m_off = folds[(folds.heat == h) & (folds.gas == "CO") & (folds.family == "fusion") & (folds.interval_s == 0.0)].iloc[0]
        m_5s = folds[(folds.heat == h) & (folds.gas == "CO") & (folds.family == "fusion") & (folds.interval_s == 5.0)].iloc[0]

        t_det = p_5s["detector_s"].to_numpy(float)
        y_true = p_5s["observed"].to_numpy(float)
        y_off = p_off["prediction"].to_numpy(float)
        y_5s = p_5s["prediction"].to_numpy(float)

        ax.plot(t_det, y_true, color="#102A43", lw=1.35, alpha=0.90, label="Observed raw CO channel")
        ax.plot(t_det, y_off, color=PALETTE["amber"], lw=1.10, ls="--", alpha=0.92, label="Open-loop LOHO forecast (Feedback Off)")
        ax.plot(t_det, y_5s, color=PALETTE["teal"], lw=1.20, ls="-", alpha=0.92, label="5 s sparse-feedback LOHO forecast (10% reads)")

        is_5 = h == "6C02057"
        lead_val = int(m_5s.lead_s)
        h2_note = f" | H2: [{min(h2_co_r2):.3f},{max(h2_co_r2):.3f}]" if is_5 else ""
        title_col = PALETTE["red"] if is_5 else PALETTE["navy"]
        star = "* (H1 1s)" if is_5 else ""
        ax.set_title(f"Heat {idx+1}: {h}{star} | Lead d = {lead_val} s{h2_note}", fontsize=8.0, fontweight="bold", color=title_col, loc="left")

        badge = (
            f"5 s FB:  R^2={m_5s.r2:.3f} | RMSE={m_5s.rmse:.2f} | MAE={m_5s.mae:.2f}\n"
            f"No FB:   R^2={m_off.r2:.3f} | RMSE={m_off.rmse:.2f} | MAE={m_off.mae:.2f}"
        )
        ax.text(
            0.02, 0.95, badge, transform=ax.transAxes, va="top", ha="left", fontsize=6.55,
            family="monospace",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#CBD5E0", alpha=0.90, lw=0.7),
        )
        ax.set_ylim(-2, 66)
        ax.set_xlim(55, max(785, float(t_det.max()) + 10))
        if idx >= 8:
            ax.set_xlabel("Target detector time tau_det = t_pub + d_CO (s)")
        if idx % 2 == 0:
            ax.set_ylabel("CO (channel units)")
        clean_ax(ax)

        summary_rows.append(dict(
            heat=h, gas="CO", lead_s=lead_val, n_points=int(m_5s.n),
            open_r2=float(m_off.r2), open_rmse=float(m_off.rmse), open_mae=float(m_off.mae),
            fb5_r2=float(m_5s.r2), fb5_rmse=float(m_5s.rmse), fb5_mae=float(m_5s.mae),
        ))

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.suptitle(
        "Out-of-Sample Leave-One-Heat-Out (LOHO) CO Trajectories Across All 10 Converter Heats (H1)",
        fontsize=10.5, fontweight="bold", color=PALETTE["navy"],
    )
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=True, facecolor="white", edgecolor="#CBD5E0", fontsize=8.0)
    pd.DataFrame(summary_rows).to_csv(DATA_DIR / "fig10_q3_loho_co_metrics.csv", index=False)
    save_dual(fig, FIG_DIR, "fig10_q3_loho_trajectories_co")


def build_fig11_loho_trajectories_co2() -> None:
    """Figure 11: Full-page 5x2 grid of ALL 10 held-out heats for CO2 (Open-Loop, 5 s Fusion & 5 s Prior)."""
    pred = pd.read_csv(PREDICTIONS)
    folds = pd.read_csv(Q3_FROZEN / "integrated_90_H1" / "fold_metrics.csv")

    h2_co2_prior = []
    for s in H2_SCENS:
        fm = pd.read_csv(Q3_FROZEN / f"integrated_90_{s}" / "fold_metrics.csv")
        rp = fm[(fm.heat == "6C02057") & (fm.gas == "CO2") & (fm.family == "prior") & (fm.interval_s == 5.0)].iloc[0]
        h2_co2_prior.append(float(rp.r2))

    fig, axes = plt.subplots(5, 2, figsize=(10.6, 12.2), layout="constrained")
    summary_rows = []

    for idx, h in enumerate(HEATS):
        ax = axes.flat[idx]
        p_off = pred[(pred.heat == h) & (pred.gas == "CO2") & (pred.family == "prior") & (pred.interval_s == 0.0)].sort_values("detector_s")
        p_fus5 = pred[(pred.heat == h) & (pred.gas == "CO2") & (pred.family == "fusion") & (pred.interval_s == 5.0)].sort_values("detector_s")
        p_pri5 = pred[(pred.heat == h) & (pred.gas == "CO2") & (pred.family == "prior") & (pred.interval_s == 5.0)].sort_values("detector_s")

        m_off_p = folds[(folds.heat == h) & (folds.gas == "CO2") & (folds.family == "prior") & (folds.interval_s == 0.0)].iloc[0]
        m_fus5 = folds[(folds.heat == h) & (folds.gas == "CO2") & (folds.family == "fusion") & (folds.interval_s == 5.0)].iloc[0]
        m_pri5 = folds[(folds.heat == h) & (folds.gas == "CO2") & (folds.family == "prior") & (folds.interval_s == 5.0)].iloc[0]

        t_det = p_pri5["detector_s"].to_numpy(float)
        y_true = p_pri5["observed"].to_numpy(float)

        ax.plot(t_det, y_true, color="#102A43", lw=1.35, alpha=0.90, label="Observed raw CO2 channel")
        ax.plot(t_det, p_off["prediction"].to_numpy(float), color=PALETTE["amber"], lw=1.05, ls="--", alpha=0.90, label="Open-loop Initial-Spectrum Prior (No FB)")
        ax.plot(t_det, p_fus5["prediction"].to_numpy(float), color=PALETTE["blue"], lw=1.0, ls="-.", alpha=0.82, label="5 s FB Full Fusion")
        ax.plot(t_det, p_pri5["prediction"].to_numpy(float), color=PALETTE["coral"], lw=1.25, ls="-", alpha=0.95, label="5 s FB Initial-Spectrum Prior (Inner-CV Winner)")

        ax.axvspan(float(t_det.max()) - 60.0, float(t_det.max()), color=PALETTE["plum"], alpha=0.07)

        is_5 = h == "6C02057"
        lead_val = int(m_pri5.lead_s)
        h2_note = f" | H2: [{min(h2_co2_prior):.2f},{max(h2_co2_prior):.2f}]" if is_5 else ""
        title_col = PALETTE["red"] if is_5 else PALETTE["navy"]
        star = "* (Hardest)" if is_5 else ""
        ax.set_title(f"Heat {idx+1}: {h}{star} | Lead d = {lead_val} s{h2_note}", fontsize=8.0, fontweight="bold", color=title_col, loc="left")

        badge = (
            f"5s Prior*: R^2={m_pri5.r2:.3f}|RMSE={m_pri5.rmse:.2f}|MAE={m_pri5.mae:.2f}\n"
            f"5s Fusion: R^2={m_fus5.r2:.3f}|RMSE={m_fus5.rmse:.2f}|MAE={m_fus5.mae:.2f}\n"
            f"NoFB Prior:R^2={m_off_p.r2:.3f}|RMSE={m_off_p.rmse:.2f}|MAE={m_off_p.mae:.2f}"
        )
        ax.text(
            0.02, 0.96, badge, transform=ax.transAxes, va="top", ha="left", fontsize=6.15,
            family="monospace",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#CBD5E0", alpha=0.88, lw=0.7),
        )
        ax.set_ylim(-0.5, 27.5)
        ax.set_xlim(55, max(785, float(t_det.max()) + 10))
        if idx >= 8:
            ax.set_xlabel("Detector target time tau_det = t_pub + d_CO2 (s) [Shaded: final 60 s]")
        if idx % 2 == 0:
            ax.set_ylabel("CO2 (channel units)")
        clean_ax(ax)

        summary_rows.append(dict(
            heat=h, gas="CO2", lead_s=lead_val, n_points=int(m_pri5.n),
            open_prior_r2=float(m_off_p.r2), open_prior_rmse=float(m_off_p.rmse), open_prior_mae=float(m_off_p.mae),
            fb5_fusion_r2=float(m_fus5.r2), fb5_fusion_rmse=float(m_fus5.rmse), fb5_fusion_mae=float(m_fus5.mae),
            fb5_prior_r2=float(m_pri5.r2), fb5_prior_rmse=float(m_pri5.rmse), fb5_prior_mae=float(m_pri5.mae),
        ))

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.suptitle(
        "Out-of-Sample Leave-One-Heat-Out (LOHO) CO2 Trajectories Across All 10 Converter Heats (H1)",
        fontsize=10.5, fontweight="bold", color=PALETTE["navy"],
    )
    fig.legend(handles, labels, loc="outside lower center", ncol=2, frameon=True, facecolor="white", edgecolor="#CBD5E0", fontsize=7.8)
    pd.DataFrame(summary_rows).to_csv(DATA_DIR / "fig11_q3_loho_co2_metrics.csv", index=False)
    save_dual(fig, FIG_DIR, "fig11_q3_loho_trajectories_co2")


def build_fig12_model_comparison_matrix() -> None:
    """Figure 12: Reconstructed Model Comparison & Marginal Gain Matrix (strictly separated by feedback)."""
    uni_sum, h2_df = get_unified_summary()

    open_order = [
        ("spectral", "Ongoing spectra only", PALETTE["gray"]),
        ("process", "Process (oxygen) only", PALETTE["sky"]),
        ("raw_fusion_baseline", "Unrepaired raw-feature fusion", "#805AD5"),
        ("prior", "Initial spectrum prior", PALETTE["coral"]),
        ("fusion", "Full ridge fusion", PALETTE["blue"]),
        ("inner_cv_selected", "Nested Inner-CV Selector", PALETTE["navy"]),
    ]

    fb5_order = [
        ("persistence", "Persistence (last analyzer read)", PALETTE["gray"]),
        ("spectral", "Ongoing spectra + 5 s FB", "#94A3B8"),
        ("process", "Process (oxygen) + 5 s FB", PALETTE["sky"]),
        ("raw_fusion_baseline", "Unrepaired raw fusion + 5 s FB", "#805AD5"),
        ("fusion", "Full ridge fusion + 5 s FB", PALETTE["blue"]),
        ("prior", "Initial spectrum prior + 5 s FB", PALETTE["coral"]),
        ("inner_cv_selected", "Nested Inner-CV Selector + 5 s FB", PALETTE["navy"]),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(11.8, 7.4), layout="constrained")

    for row_idx, (step_val, order_list, proto_title, xlim_co, xlim_co2) in enumerate([
        (0.0, open_order, "Open-Loop (Feedback Off, 0% Reads)", (0.0, 1.12), (0.0, 0.94)),
        (5.0, fb5_order, "5 s Sparse Feedback (10% Reads)", (0.72, 1.055), (0.68, 1.065)),
    ]):
        for col_idx, (gas_name, xlim) in enumerate([("CO", xlim_co), ("CO2", xlim_co2)]):
            ax = axes[row_idx, col_idx]
            y_pos = np.arange(len(order_list))
            r2_vals, rmse_vals, cols, labels = [], [], [], []
            err_lo, err_hi = [], []

            for fam_key, fam_lbl, col in order_list:
                row_m = uni_sum[(uni_sum.gas == gas_name) & (uni_sum.family == fam_key) & (np.isclose(uni_sum.interval_s, step_val))].iloc[0]
                v_r2 = float(row_m.macro_r2)
                v_rmse = float(row_m.macro_rmse)
                r2_vals.append(v_r2)
                rmse_vals.append(v_rmse)
                cols.append(col)
                labels.append(fam_lbl)

                h2_sub = h2_df[(h2_df.gas == gas_name) & (h2_df.family == fam_key) & (np.isclose(h2_df.interval_s, step_val))]
                if len(h2_sub):
                    err_lo.append(max(0.0, v_r2 - float(h2_sub.macro_r2.min())))
                    err_hi.append(max(0.0, float(h2_sub.macro_r2.max()) - v_r2))
                else:
                    err_lo.append(0.0)
                    err_hi.append(0.0)

            ax.barh(y_pos, r2_vals, height=0.62, color=cols, alpha=0.90, edgecolor="white", lw=0.6)
            has_h2 = np.array(err_lo) + np.array(err_hi) > 0
            if np.any(has_h2):
                ax.errorbar(
                    np.array(r2_vals)[has_h2], y_pos[has_h2],
                    xerr=np.vstack([np.array(err_lo)[has_h2], np.array(err_hi)[has_h2]]),
                    fmt="none", ecolor="#102A43", elinewidth=1.2, capsize=2.8, zorder=5,
                )

            span_x = xlim[1] - xlim[0]
            for yi, (vr2, vrmse) in enumerate(zip(r2_vals, rmse_vals)):
                txt_x = max(xlim[0] + 0.01 * span_x, vr2 + (err_hi[yi] if err_hi[yi] > 0 else 0.0) + 0.008 * span_x)
                ax.text(txt_x, yi, f"{vr2:.3f} (RMSE {vrmse:.2f})", va="center", ha="left", fontsize=6.8, fontweight=("bold" if yi >= len(order_list) - 3 else "normal"), color="#102A43")

            if col_idx == 0:
                ax.set_yticks(y_pos, labels)
            else:
                ax.set_yticks(y_pos, [""] * len(labels))
            ax.set_xlim(*xlim)
            ax.set_xlabel("10-Heat Outer-LOHO Macro R^2 (Whiskers: H2 min-max)")
            clean_ax(ax, "x")
            let = chr(ord("A") + row_idx * 2 + col_idx)
            panel_label(ax, let, f"{gas_name}  |  {proto_title}")

    axes[0, 1].annotate(
        "Initial Prior (0.697) > Full fusion (0.678)\n+0.134 marginal gain over oxygen alone!",
        xy=(0.6966, 3), xytext=(0.14, 0.35),
        arrowprops=dict(arrowstyle="->", color=PALETTE["red"], lw=1.0),
        fontsize=6.8, fontweight="bold", color=PALETTE["red"],
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF5F5", edgecolor=PALETTE["red"], lw=0.7),
    )
    axes[1, 1].annotate(
        "Prior (0.931, RMSE 0.97) beats\nFull fusion (0.911) in 5/5 clocks;\nInner-CV selects Prior in 10/10 folds!",
        xy=(0.9313, 5), xytext=(0.842, 0.08),
        arrowprops=dict(arrowstyle="->", color=PALETTE["red"], lw=1.0),
        fontsize=6.4, fontweight="bold", color=PALETTE["red"],
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFF5F5", edgecolor=PALETTE["red"], lw=0.7),
    )

    uni_sum.to_csv(DATA_DIR / "fig12_q3_unified_model_comparison.csv", index=False)
    save_dual(fig, FIG_DIR, "fig12_q3_model_comparison_matrix")


def build_fig13_parity_scatter() -> None:
    """Figure 13: Out-of-Sample Observed vs Predicted Parity Density Plots (N = 12,449 per gas)."""
    pred = pd.read_csv(PREDICTIONS)
    folds = pd.read_csv(Q3_FROZEN / "integrated_90_H1" / "fold_metrics.csv")

    fig, axes = plt.subplots(2, 2, figsize=(9.8, 8.2), layout="constrained")
    specs = [
        (axes[0, 0], "A", "CO", "fusion", 0.0, "CO  |  Open-Loop (Full Fusion, Feedback Off)", (0, 66)),
        (axes[0, 1], "B", "CO", "fusion", 5.0, "CO  |  5 s Sparse Feedback (Full Fusion)", (0, 66)),
        (axes[1, 0], "C", "CO2", "prior", 0.0, "CO2  |  Open-Loop (Initial Spectrum Prior)", (0, 26.5)),
        (axes[1, 1], "D", "CO2", "prior", 5.0, "CO2  |  5 s Sparse Feedback (Initial Spectrum Prior)", (0, 26.5)),
    ]

    parity_stats = []
    for ax, let, gas_name, fam, step, title, lim in specs:
        sub = pred[(pred.gas == gas_name) & (pred.family == fam) & (np.isclose(pred.interval_s, step))]
        fm = folds[(folds.gas == gas_name) & (folds.family == fam) & (np.isclose(folds.interval_s, step))]
        macro_r2 = float(fm["r2"].mean())
        macro_rmse = float(fm["rmse"].mean())
        macro_mae = float(fm["mae"].mean())

        reg9 = sub[sub.heat != "6C02057"]
        fifth = sub[sub.heat == "6C02057"]

        hb = ax.hexbin(
            reg9["observed"], reg9["prediction"],
            gridsize=48, extent=(lim[0], lim[1], lim[0], lim[1]),
            cmap="YlGnBu", mincnt=1, norm=LogNorm(vmin=1, vmax=350), linewidths=0.1,
        )
        cb = fig.colorbar(hb, ax=ax, pad=0.015, fraction=0.045)
        cb.set_label("9-heat point count", fontsize=7.2)

        ax.scatter(
            fifth["observed"], fifth["prediction"],
            s=7, color=PALETTE["coral"], alpha=0.55, edgecolors="none",
            label="5th heat 6C02057 (n = 715)",
        )

        grid_x = np.linspace(lim[0], lim[1], 100)
        ax.plot(grid_x, grid_x, color="#102A43", lw=1.35, ls="-", label="Exact parity y = x")
        ax.plot(grid_x, grid_x + macro_rmse, color=PALETTE["slate"], lw=0.85, ls="--", label=f"+-1 Macro RMSE ({macro_rmse:.2f})")
        ax.plot(grid_x, grid_x - macro_rmse, color=PALETTE["slate"], lw=0.85, ls="--")

        err = sub["prediction"] - sub["observed"]
        pooled_r2 = 1.0 - float((err ** 2).sum() / ((sub["observed"] - sub["observed"].mean()) ** 2).sum())
        info = (
            f"N = {len(sub):,} outer-LOHO points\n"
            f"Macro R^2   = {macro_r2:.4f} (Pooled {pooled_r2:.4f})\n"
            f"Macro RMSE  = {macro_rmse:.3f}  |  MAE = {macro_mae:.3f}\n"
            f"Mean bias   = {err.mean():+.3f} units"
        )
        ax.text(
            0.03, 0.96, info, transform=ax.transAxes, va="top", ha="left", fontsize=6.9,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#CBD5E0", alpha=0.92),
        )
        ax.set_xlim(*lim)
        ax.set_ylim(*lim)
        ax.set_xlabel(f"Observed raw {gas_name} (channel units)")
        ax.set_ylabel(f"Outer-LOHO predicted {gas_name}")
        clean_ax(ax)
        ax.legend(loc="lower right", frameon=True, facecolor="white", fontsize=6.6)
        panel_label(ax, let, title)

        parity_stats.append(dict(
            gas=gas_name, family=fam, interval_s=step, n_points=len(sub),
            macro_r2=macro_r2, pooled_r2=pooled_r2, macro_rmse=macro_rmse, macro_mae=macro_mae,
            mean_bias=float(err.mean()),
        ))

    pd.DataFrame(parity_stats).to_csv(DATA_DIR / "fig13_q3_parity_summary.csv", index=False)
    save_dual(fig, FIG_DIR, "fig13_q3_parity_scatter")


def build_fig14_residual_diagnostics() -> None:
    """Figure 14: Comprehensive Out-of-Sample Residual & Failure-Mode Analysis."""
    dec_df = pd.read_csv(OPT_RES / "residual_diagnostics" / "q3_residuals_by_dose_decile_h1.csv")
    stg_df = pd.read_csv(OPT_RES / "residual_diagnostics" / "q3_residuals_by_stage_h1.csv")
    trn_df = pd.read_csv(OPT_RES / "residual_diagnostics" / "q3_residuals_by_transition_regime_h1.csv")
    f5_df = pd.read_csv(OPT_RES / "residual_diagnostics" / "q3_fifth_heat_clock_residuals.csv")
    pred = pd.read_csv(PREDICTIONS)

    fig, axes = plt.subplots(3, 2, figsize=(10.4, 8.8), layout="constrained")
    axA, axB, axC, axD, axE, axF = axes.flat

    dec_centers = np.arange(5, 100, 10)
    for ax, let, gas_name, fam_main in [
        (axA, "A", "CO", "fusion"),
        (axB, "B", "CO2", "prior"),
    ]:
        d_off = dec_df[(dec_df.gas == gas_name) & (dec_df.family == fam_main) & (dec_df.interval_s == 0.0)].sort_values("dose_decile")
        d_5s = dec_df[(dec_df.gas == gas_name) & (dec_df.family == fam_main) & (dec_df.interval_s == 5.0)].sort_values("dose_decile")
        ax.axhline(0, color="#102A43", lw=0.9, ls=":")
        ax.plot(dec_centers, d_off["rmse"], color=PALETTE["amber"], marker="o", lw=1.5, ls="--", ms=4.5, label="Open-loop RMSE")
        ax.plot(dec_centers, d_5s["rmse"], color=PALETTE["teal"], marker="s", lw=1.6, ms=4.5, label="5 s Feedback RMSE")
        ax.plot(dec_centers, d_off["bias_mean"], color=PALETTE["coral"], marker="^", lw=1.1, ls="-.", ms=4.0, label="Open-loop mean bias (pred - obs)")
        ax.plot(dec_centers, d_5s["bias_mean"], color=PALETTE["navy"], marker="d", lw=1.1, ms=4.0, label="5 s Feedback mean bias")
        ax.axvspan(85, 100, color=PALETTE["plum"], alpha=0.10, label="End-of-blow reversal (>89% dose)")
        ax.set_xlabel("Within-heat cumulative oxygen progress (%)")
        ax.set_ylabel(f"{gas_name} error / bias (channel units)")
        clean_ax(ax)
        ax.legend(loc="upper left", frameon=True, facecolor="white", fontsize=6.4, ncol=2)
        panel_label(ax, let, f"{gas_name} residual RMSE & bias vs oxygen progress ({fam_main})")

    cat_labels = ["Startup\n[60,180)s", "Main blow\nplateau", "End-of-blow\nfinal 60s", "Steady\n95% pts", "Rapid jump\ntop 5% |dG|"]
    x_c = np.arange(len(cat_labels))
    for ax, let, gas_name in [(axC, "C", "CO"), (axD, "D", "CO2")]:
        configs = (
            [("fusion", 0.0, "Open-loop Fusion", PALETTE["amber"]), ("fusion", 5.0, "5 s FB Fusion", PALETTE["blue"]), ("prior", 5.0, "5 s FB Prior", PALETTE["teal"])]
            if gas_name == "CO"
            else [("prior", 0.0, "Open-loop Prior", PALETTE["amber"]), ("fusion", 5.0, "5 s FB Fusion", PALETTE["blue"]), ("prior", 5.0, "5 s FB Prior*", PALETTE["coral"])]
        )
        for ci, (fam, step, lbl, col) in enumerate(configs):
            st = stg_df[(stg_df.gas == gas_name) & (stg_df.family == fam) & (np.isclose(stg_df.interval_s, step))].set_index("blow_stage")
            tr = trn_df[(trn_df.gas == gas_name) & (trn_df.family == fam) & (np.isclose(trn_df.interval_s, step))]
            tr_steady = float(tr[tr.transition_regime == "Steady_95pct"]["rmse"].iloc[0])
            tr_rapid = float(tr[tr.transition_regime != "Steady_95pct"]["rmse"].iloc[0])
            vals = [
                float(st.loc["1_Startup_60_180s", "rmse"]),
                float(st.loc["2_MainBlow_Mid", "rmse"]),
                float(st.loc["3_EndOfBlow_Final60s", "rmse"]),
                tr_steady,
                tr_rapid,
            ]
            bars = ax.bar(x_c + (ci - 1) * 0.25, vals, width=0.24, color=col, label=lbl)
            for b_rect, v in zip(bars, vals):
                ax.text(b_rect.get_x() + b_rect.get_width() / 2, v + 0.02 * max(vals), f"{v:.2f}", ha="center", va="bottom", fontsize=6.0)
        ax.set_xticks(x_c, cat_labels)
        ax.set_ylabel(f"{gas_name} RMSE (channel units)")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.18)
        clean_ax(ax, "y")
        ax.legend(loc="upper left", frameon=True, facecolor="white", fontsize=6.6)
        panel_label(ax, let, f"{gas_name} RMSE by process stage & transition speed")

    scens = ["H1", "H2_random_711", "H2_random_740", "H2_random_763", "H2_shortcluster_740"]
    s_lbls = ["H1", "R711", "R740", "R763", "C740"]
    xs = np.arange(len(scens))
    f5_sub = f5_df[(f5_df.gas == "CO2") & (f5_df.stage == "All_Scored") & (f5_df.interval_s == 5.0)]
    r2_fus = [float(f5_sub[(f5_sub.scenario == s) & (f5_sub.family == "fusion")]["pooled_r2"].iloc[0]) for s in scens]
    r2_pri = [float(f5_sub[(f5_sub.scenario == s) & (f5_sub.family == "prior")]["pooled_r2"].iloc[0]) for s in scens]
    axE.bar(xs - 0.16, r2_fus, width=0.30, color=PALETTE["blue"], label="6C02057 CO2: 5 s Full Fusion")
    axE.bar(xs + 0.16, r2_pri, width=0.30, color=PALETTE["coral"], label="6C02057 CO2: 5 s Initial Prior")
    for xi, (vf, vp) in enumerate(zip(r2_fus, r2_pri)):
        axE.text(xi - 0.16, vf + 0.015, f"{vf:.2f}", ha="center", va="bottom", fontsize=6.4)
        axE.text(xi + 0.16, vp + 0.015, f"{vp:.2f}", ha="center", va="bottom", fontsize=6.4, fontweight="bold")
    axE.set_xticks(xs, s_lbls)
    axE.set_ylim(0.40, 0.92)
    axE.set_xlabel("Fifth-heat conditional clock scenario")
    axE.set_ylabel("6C02057 held-out CO2 R^2")
    clean_ax(axE, "y")
    axE.legend(loc="upper left", frameon=True, facecolor="white", fontsize=6.6)
    panel_label(axE, "E", "Hardest heat (6C02057) CO2 across all 5 clocks")

    p59_co_5 = pred[(pred.heat == "6C02059") & (pred.gas == "CO") & (pred.family == "fusion") & (pred.interval_s == 5.0) & (pred.detector_s >= 670)].sort_values("detector_s")
    p59_co_0 = pred[(pred.heat == "6C02059") & (pred.gas == "CO") & (pred.family == "fusion") & (pred.interval_s == 0.0) & (pred.detector_s >= 670)].sort_values("detector_s")
    p59_c2_5 = pred[(pred.heat == "6C02059") & (pred.gas == "CO2") & (pred.family == "prior") & (pred.interval_s == 5.0) & (pred.detector_s >= 670)].sort_values("detector_s")
    p59_c2_0 = pred[(pred.heat == "6C02059") & (pred.gas == "CO2") & (pred.family == "prior") & (pred.interval_s == 0.0) & (pred.detector_s >= 670)].sort_values("detector_s")

    axF.plot(p59_co_5.detector_s, p59_co_5.observed, color="#102A43", lw=1.5, label="CO observed")
    axF.plot(p59_co_0.detector_s, p59_co_0.prediction, color=PALETTE["amber"], lw=1.1, ls="--", label="CO open-loop")
    axF.plot(p59_co_5.detector_s, p59_co_5.prediction, color=PALETTE["teal"], lw=1.25, label="CO 5 s FB")
    axF.plot(p59_c2_5.detector_s, p59_c2_5.observed, color=PALETTE["plum"], lw=1.4, label="CO2 observed")
    axF.plot(p59_c2_0.detector_s, p59_c2_0.prediction, color=PALETTE["gray"], lw=1.0, ls=":", label="CO2 open-loop")
    axF.plot(p59_c2_5.detector_s, p59_c2_5.prediction, color=PALETTE["coral"], lw=1.25, label="CO2 5 s FB")
    axF.axvline(717.5, color=PALETTE["red"], ls=":", lw=1.0)
    axF.annotate(
        "Row 1436 abrupt CO drop:\npost-publication shock lags\nuntil next 5 s reading arrives",
        xy=(718.0, 22.0), xytext=(672.0, 17.0),
        arrowprops=dict(arrowstyle="->", color=PALETTE["red"], lw=0.85),
        fontsize=6.3, color=PALETTE["red"],
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=PALETTE["red"], lw=0.6),
    )
    axF.set_xlabel("Detector target time tau_det in 6C02059 (s)")
    axF.set_ylabel("Channel units")
    clean_ax(axF)
    axF.legend(loc="upper right", frameon=True, facecolor="white", fontsize=5.9, ncol=2)
    panel_label(axF, "F", "Failure-mode zoom: abrupt collapse & CO2 tail (6C02059)")

    stg_df.to_csv(DATA_DIR / "fig14_q3_stage_residuals.csv", index=False)
    save_dual(fig, FIG_DIR, "fig14_q3_residual_diagnostics")


def build_fig15_lead_feedback_sensitivity_2d() -> None:
    """Figure 15: 2D Forecast Lead x Feedback Interval Heatmaps & Analyzer Read-Rate Trade-off."""
    h1_sum = pd.read_csv(OPT_RES / "lead_feedback_sensitivity" / "h1_lead_feedback_summary.csv")
    _, h2_frozen = get_unified_summary()

    leads = [5, 10, 14, 20, 30, 45, 60]
    intervals = [0.0, 60.0, 30.0, 15.0, 10.0, 5.0]
    int_labels = ["Off\n(0%)", "60 s\n(0.8%)", "30 s\n(1.7%)", "15 s\n(3.3%)", "10 s\n(5.0%)", "5 s\n(10%)"]

    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.0), layout="constrained")
    axA, axB, axC, axD = axes.flat

    for ax, let, gas_name, fam_name, fam_title, vmin_c in [
        (axA, "A", "CO", "fusion", "CO Macro R^2 (RMSE) | Full Fusion", 0.78),
        (axB, "B", "CO2", "prior", "CO2 Macro R^2 (RMSE) | Initial Spectrum Prior", 0.58),
    ]:
        sub = h1_sum[(h1_sum.gas == gas_name) & (h1_sum.family == fam_name)]
        piv_r2 = sub.pivot(index="lead_s", columns="interval_s", values="macro_r2").reindex(index=leads, columns=intervals)
        piv_rmse = sub.pivot(index="lead_s", columns="interval_s", values="macro_rmse").reindex(index=leads, columns=intervals)

        mat = piv_r2.to_numpy(float)
        im = ax.imshow(mat, cmap="YlGnBu", aspect="auto", vmin=vmin_c, vmax=0.995)
        cb = fig.colorbar(im, ax=ax, pad=0.015, fraction=0.045)
        cb.set_label("10-Heat Macro R^2", fontsize=7.4)

        for ri, ld in enumerate(leads):
            for ci, iv in enumerate(intervals):
                vr2 = mat[ri, ci]
                vrmse = float(piv_rmse.iloc[ri, ci])
                txt_col = "white" if vr2 > (vmin_c + 0.62 * (0.995 - vmin_c)) else "#102A43"
                ax.text(ci, ri, f"{vr2:.3f}\n({vrmse:.2f})", ha="center", va="center", fontsize=6.2, fontweight=("bold" if ld == 14 and iv in (0.0, 5.0) else "normal"), color=txt_col)

        ax.set_xticks(np.arange(len(intervals)), int_labels)
        ax.set_yticks(np.arange(len(leads)), [f"{ld} s" + (" *" if ld == 14 else "") for ld in leads])
        ax.set_xlabel("Scheduled analyzer feedback interval Delta (% of 2 Hz reads)")
        ax.set_ylabel("Fixed forecast lead d (s)  [* reference lead]")
        ax.grid(False)
        panel_label(ax, let, fam_title)

    read_pcts = [0.0 if iv == 0.0 else 100.0 * (0.5 / iv) for iv in intervals]
    lead_styles = [
        (5, PALETTE["teal"], "o", "-"),
        (14, PALETTE["navy"], "s", "-"),
        (30, PALETTE["amber"], "^", "--"),
        (60, PALETTE["coral"], "D", "-."),
    ]
    for ax, let, gas_name, fam_name in [
        (axC, "C", "CO", "fusion"),
        (axD, "D", "CO2", "prior"),
    ]:
        for ld, col, mk, ls in lead_styles:
            sub = h1_sum[(h1_sum.gas == gas_name) & (h1_sum.family == fam_name) & (h1_sum.lead_s == ld)].set_index("interval_s").reindex(intervals)
            y_r2 = sub["macro_r2"].to_numpy(float)
            ax.plot(read_pcts, y_r2, color=col, marker=mk, ls=ls, lw=1.6, ms=5.0, label=f"Lead d = {ld} s (H1)")

            if ld == 14:
                # No H2 whiskers here: the archived H2 runs used training-fold-selected leads,
                # whereas every curve in this panel uses a fixed lead d. Mixing the two
                # protocols on one error bar would not be a like-for-like comparison.
                p_sub = h1_sum[(h1_sum.gas == gas_name) & (h1_sum.family == "persistence") & (h1_sum.lead_s == 14)].set_index("interval_s").reindex(intervals[1:])
                ax.plot(read_pcts[1:], p_sub["macro_r2"].to_numpy(float), color=PALETTE["gray"], marker="x", ls=":", lw=1.2, ms=5.0, label="Persistence baseline (d = 14 s)")

        ax.axvline(3.333, color="#CBD5E0", ls="--", lw=0.8)
        ax.axvline(10.0, color="#CBD5E0", ls="--", lw=0.8)
        ax.set_xlabel("Analyzer data-read frequency (% of native 2 Hz sampling; 0% = Open-Loop)")
        ax.set_ylabel(f"{gas_name} 10-Heat Macro R^2")
        clean_ax(ax)
        ax.legend(loc="lower right", frameon=True, facecolor="white", fontsize=6.6)
        panel_label(ax, let, f"{gas_name} accuracy vs analyzer read-rate trade-off")

    h1_sum.to_csv(DATA_DIR / "fig15_q3_lead_feedback_2d_h1.csv", index=False)
    save_dual(fig, FIG_DIR, "fig15_q3_lead_feedback_sensitivity_2d")


def main(force: bool = False) -> None:
    apply_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    steps = [
        ("Fig 9 (Q3 Information Boundary)", ["fig09_q3_information_boundary.pdf"], build_fig09_q3_information_boundary),
        ("Fig 10 (Q3 CO 10-Heat LOHO Trajectories)", ["fig10_q3_loho_trajectories_co.pdf"], build_fig10_loho_trajectories_co),
        ("Fig 11 (Q3 CO2 10-Heat LOHO Trajectories)", ["fig11_q3_loho_trajectories_co2.pdf"], build_fig11_loho_trajectories_co2),
        ("Fig 12 (Q3 Unified Model Comparison Matrix)", ["fig12_q3_model_comparison_matrix.pdf"], build_fig12_model_comparison_matrix),
        ("Fig 13 (Q3 Parity Density Plots)", ["fig13_q3_parity_scatter.pdf"], build_fig13_parity_scatter),
        ("Fig 14 (Q3 Residual & Failure-Mode Diagnostics)", ["fig14_q3_residual_diagnostics.pdf"], build_fig14_residual_diagnostics),
        ("Fig 15 (Q3 2D Lead x Feedback Sensitivity)", ["fig15_q3_lead_feedback_sensitivity_2d.pdf"], build_fig15_lead_feedback_sensitivity_2d),
    ]
    for label, reqs, fn in steps:
        if not force and all((FIG_DIR / r).exists() for r in reqs):
            print(f"Reusing existing {label}...", flush=True)
            continue
        print(f"Building {label}...", flush=True)
        fn()
    print("Completed Figures 9-15!", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-dir", type=Path, help="Output directory of run_validation.py --part q3.")
    parser.add_argument("--output-dir", type=Path, help="Save rebuilt figures and plot CSVs below this directory.")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.replay_dir:
        PREDICTIONS = args.replay_dir / "integrated_90_H1" / "predictions.csv.gz"
    if args.output_dir:
        FIG_DIR = args.output_dir / "Figures"
        DATA_DIR = args.output_dir / "figures_data"
    if (args.force or args.output_dir) and not PREDICTIONS.is_file():
        parser.error(f"Missing {PREDICTIONS}. Rebuild the Q3 replay and pass --replay-dir.")
    main(force=args.force)
