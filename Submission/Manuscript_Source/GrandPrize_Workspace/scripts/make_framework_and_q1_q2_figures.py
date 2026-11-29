"""Generate Figures 1-8 and Appendix Figures A1-A2 from verified experimental tables and arrays.

Produces vector PDF + SVG files in paper/Figures/ and companion CSV data tables in paper/figures_data/:
- fig01_overall_framework: Overall Modeling Framework & Offline-vs-Online Information Boundary
- fig02_fifth_heat_clock_audit: Fifth-heat (6C02057) clock hypotheses H1 vs H2 & missingness audit
- fig03_q1_spectral_diagnostics: Q1 2D intensity/difference heatmaps, anomaly/saturation maps,
  approved spike repair vs preserved recurring peak, ceiling zoom, and synthetic benchmarks
- fig04_q1_surfaces_plate1: Native-grid continuous 3D spectral surfaces (Heats 1-5, 6C02057 on [1,775])
- fig05_q1_surfaces_plate2: Native-grid continuous 3D spectral surfaces (Heats 6-10)
- fig06_q2_1_flow_and_six_curves: Counter stall-and-jump local flow comparison + 6 process curves
- fig07_q2_2_continuous_dose_and_stages: Continuous trajectories vs net oxygen dose + 4-stage summary
- fig08_q2_3_lag_identifiability: Local CCF curves, V2 lags, heat-bootstrap CIs, semi-synthetic SNR
- figA1_q1_audit_counts: Per-heat Q1 screening, approved repairs, and ceiling disposition
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.colors import Normalize, SymLogNorm
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SUBMISSION = WORKSPACE.parents[1]
REPO = SUBMISSION.parent
SUPP = SUBMISSION / "Supporting_Materials"
OPT_RES = SUBMISSION / "Optimization_Deliverables" / "results"
FIG_DIR = WORKSPACE / "Figures"
DATA_DIR = WORKSPACE / "figures_data"

sys.path.insert(0, str(HERE))
from style import HEAT_COLORS, PALETTE, apply_style, clean_ax, panel_label, save_dual  # noqa: E402

HEATS = (
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def build_fig01_overall_framework() -> None:
    """Figure 1: Overall Modeling Framework & Offline-vs-Online Information Boundary."""
    fig, ax = plt.subplots(figsize=(14.6, 7.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def box(x, y, w, h, title, lines, fc, ec, title_color="#FFFFFF", header_fc=None):
        bg = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.32,rounding_size=0.9",
            facecolor=fc, edgecolor=ec, linewidth=1.2, zorder=2,
        )
        ax.add_patch(bg)
        hdr_h = 3.6
        hdr = FancyBboxPatch(
            (x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.18,rounding_size=0.8",
            facecolor=(header_fc or ec), edgecolor=ec, linewidth=0.9, zorder=3,
        )
        ax.add_patch(hdr)
        ax.text(
            x + w / 2, y + h - hdr_h / 2, title,
            ha="center", va="center", fontsize=8.0, fontweight="bold", color=title_color, zorder=4,
        )
        body = "\n".join(lines)
        ax.text(
            x + 0.95, y + h - hdr_h - 0.85, body,
            ha="left", va="top", fontsize=6.95, color="#102A43", linespacing=1.28, zorder=4,
        )

    def arrow(x0, y0, x1, y1, color="#334E68", style="-|>", lw=1.25, ls="-"):
        arr = FancyArrowPatch(
            (x0, y0), (x1, y1), arrowstyle=style, mutation_scale=11,
            linewidth=lw, linestyle=ls, color=color, zorder=5,
        )
        ax.add_patch(arr)

    # Banner
    ax.text(
        50, 60.3,
        "Overall Multimodal Modeling Framework & Strict Offline-vs-Online Information Boundary",
        ha="center", va="center", fontsize=11.0, fontweight="bold", color=PALETTE["navy"],
    )
    ax.text(
        50, 58.1,
        "10 Converter Heats (13,589 frames x 2,047 native wavelengths)  |  Dual Clock Audit (H1 & 4 Conditional H2 Axes)",
        ha="center", va="center", fontsize=8.3, color=PALETTE["slate"],
    )

    # Stage 1: Raw Data & Audit (Left Column)
    box(
        1.0, 34.0, 22.0, 21.5,
        "1. Multimodal Data & Audit",
        [
            "- Flame spectra I_hij (2,047 ch):",
            "  6B: 340.5-1028.0 nm (4 heats)",
            "  6C: 339.4-1023.3 nm (6 heats)",
            "- Oxygen counter O_h (m^3):",
            "  non-decreasing, 31-53% stalls",
            "- Off-gas CO & CO2 channels:",
            "  O2 balance: 5.46-6.53x lance O2",
            "  -> report channel units & ch x s",
        ],
        "#F0F4F8", PALETTE["navy"],
    )

    box(
        1.0, 11.0, 22.0, 20.2,
        "2. Fifth-Heat Clock Hypotheses",
        [
            "- Heat 6C02057: 775 rows, 3,536.6 m^3",
            "  (H0 0.5 s => 9.14 m^3/s, retired)",
            "- H1: uniform 1.0 s/row (774 s)",
            "- H2: 0.5 s grid + irregular loss",
            "  (31.3% zero steps matches H2)",
            "- 4 pre-specified H2 axes:",
            "  R711, R740, R763, C740",
            "  (RNG seeds 20261128-20261131)",
        ],
        "#FFF8EB", PALETTE["amber"],
    )
    arrow(12.0, 34.0, 12.0, 31.4, PALETTE["navy"])

    # Zone containers: Offline vs Online
    off_zone = FancyBboxPatch(
        (25.0, 31.8), 49.4, 24.2, boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor="#F4F9F9", edgecolor=PALETTE["teal"], linewidth=1.1, linestyle="--", zorder=1,
    )
    on_zone = FancyBboxPatch(
        (25.0, 3.2), 49.4, 25.4, boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor="#FDF6F5", edgecolor=PALETTE["coral"], linewidth=1.1, linestyle="--", zorder=1,
    )
    ax.add_patch(off_zone)
    ax.add_patch(on_zone)

    ax.text(
        49.7, 54.8,
        "OFFLINE RETROSPECTIVE RECONSTRUCTION & MECHANISM AUDIT (Two-Sided Historical Access)",
        ha="center", va="center", fontsize=7.9, fontweight="bold", color=PALETTE["teal"],
    )
    ax.text(
        49.7, 27.3,
        "ONLINE NON-ANTICIPATIVE FORECASTING (Strictly <= Issue Time t_pub = tau_det - d_g; Zero Leakage)",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color=PALETTE["coral"],
    )

    # Boundary warning bar between zones
    ax.plot([25.0, 74.4], [29.9, 29.9], color=PALETTE["red"], lw=1.5, ls=":")
    ax.text(
        49.7, 30.35,
        "STRICT INFORMATION FIREWALL: No two-sided test-heat smoothing or future timestamps cross downward",
        ha="center", va="bottom", fontsize=7.4, fontweight="bold", color=PALETTE["red"],
    )

    # Offline Boxes (Q1 & Q2)
    box(
        26.5, 33.2, 22.5, 20.0,
        "Q1: Spectral Surface F_h(t, lambda)",
        [
            "- Log-scale multiscale residual screen",
            "  (51,236 candidates across 10 heats)",
            "- Bilateral shoulder-agreed gate:",
            "  5,074 repairs; preserves narrow lines",
            "- Ceiling 65,535 (14,805 nodes):",
            "  conditional max(template, 65,535)",
            "- C^0 bilinear surface on native grid",
        ],
        "#FFFFFF", PALETTE["teal"],
    )

    box(
        50.5, 33.2, 22.5, 20.0,
        "Q2: Process, Dose & Apparent Lag",
        [
            "- Q2a: Nonnegative integral B-spline",
            "  q_h(t) >= 0; exact analytic integral",
            "- Q2b: Common oxygen dose [0, Q*];",
            "  CO plateau vs early CO2 peak & tail",
            "- Q2c: V2 apparent lag (30-50 / 40-60 s);",
            "  shift-aliasing proof & stage confounding",
            "  explain non-monotone flow-lag curves",
        ],
        "#FFFFFF", PALETTE["blue"],
    )

    # Online Boxes (Q3)
    box(
        26.5, 4.6, 22.5, 21.0,
        "Q3a: One-Sided Causal Features",
        [
            "- Causal 1-sided spectral screen (offsets",
            "  1,3,5) -> 32-band & 8-band features",
            "- Trailing 30 s nonnegative spline ->",
            "  monotone online dose O_tilde_h(t)",
            "- Startup optical descriptor pref (t=0)",
            "- Training-only 90 s lag window median",
            "  sets fold lead d_g (13-14 s on H1)",
        ],
        "#FFFFFF", PALETTE["coral"],
    )

    box(
        50.5, 4.6, 22.5, 21.0,
        "Q3b: Cross-Heat Prior & Feedback",
        [
            "- Dose prior m(u): median, similarity,",
            "  or 2-mode functional PCA (prior_fpcr)",
            "- Equal-heat ridge normal equations",
            "  & averaged 9-heat experts + clip >= 0",
            "- Optional scheduled feedback at s <= t_pub:",
            "  G_hat = [v(t+d) + gamma(G(s)-v(s))]_+",
            "- Inner-LOHO cross-family model selector",
        ],
        "#FFFFFF", PALETTE["plum"],
    )

    # Validation Column (Right)
    box(
        76.5, 31.8, 22.3, 24.2,
        "3. Mechanism & Identifiability",
        [
            "- Formal repair gate, spike controls:",
            "  Prec. 0.998/1.000, recall 0.386/0.193",
            "- Blocked counter CV: 2.397 m^3 (H1);",
            "  analytic vs grid trapezoid separated",
            "- Circular-shift null (4,200 panels) &",
            "  semi-synthetic SNR lag recovery",
            "- Heat-bootstrap 95% CIs & cluster",
            "  stage-adjusted regression audit",
        ],
        "#F0F4F8", PALETTE["blue"],
    )

    box(
        76.5, 3.2, 22.3, 25.4,
        "4. Outer-LOHO Generalization",
        [
            "- All 10 held-out heats (incl. 6C02057)",
            "  scored on raw targets >= 60 s (12,449)",
            "- Open-loop R^2: CO 0.869, CO2 0.697*",
            "- 5 s feedback (10% read rate):",
            "  CO 0.975 (fusion), CO2 0.931 (prior*)",
            "- 2D Lead (5-60 s) x Feedback (Off-60 s)",
            "  applicability map & parity/residuals",
            "- 0 clock violations; 300 prefix checks",
        ],
        "#F5F0FF", PALETTE["plum"],
    )

    # Connecting arrows
    arrow(22.7, 44.5, 26.3, 44.5, PALETTE["teal"])
    arrow(22.7, 21.0, 26.3, 16.0, PALETTE["coral"])
    arrow(22.7, 24.0, 26.3, 38.0, PALETTE["amber"], ls="--")
    arrow(49.0, 43.2, 50.4, 43.2, PALETTE["blue"])
    arrow(49.0, 15.1, 50.4, 15.1, PALETTE["plum"])
    arrow(61.7, 33.2, 61.7, 25.8, PALETTE["blue"], ls="--")  # Training-only historical calibration
    ax.text(62.3, 32.15, "Training heats only", fontsize=6.4, color=PALETTE["blue"], fontweight="bold", bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.9))
    arrow(73.0, 43.2, 76.3, 43.2, PALETTE["blue"])
    arrow(73.0, 15.1, 76.3, 15.1, PALETTE["plum"])

    ax.text(
        50, 0.9,
        "* Key empirical finding: Initial-spectrum functional prior (0.9313 at 5 s; 0.6966 open-loop) outperforms full fusion on CO2 across all 5 clock scenarios.",
        ha="center", va="center", fontsize=7.3, style="italic", color="#2D3748",
    )

    save_dual(fig, FIG_DIR, "fig01_overall_framework")


def build_fig02_fifth_heat_clock_audit() -> None:
    """Figure 2: Data & Clock Audit for Fifth Heat 6C02057 (H0 vs H1 vs H2)."""
    proc = pd.read_csv(OPT_RES / "supplemental_diagnostics/process_raw.csv")
    q2_core = load_module(
        "q2_core_fig2",
        REPO / "Submission/Supporting_Materials/Source_Code/experiments/delivery_validation_h1_h2/validate_q2_core.py",
    )
    core_val = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q2/core_validation.csv")

    fig, axes = plt.subplots(2, 2, figsize=(10.0, 6.2), layout="constrained")
    axA, axB, axC, axD = axes.flat

    # Panel A: Implied mean oxygen supply rate across heats under 0.5 s/row (H0) vs H1 (1.0 s/row for 6C02057)
    h1_sub = core_val[core_val.scenario == "H1"].set_index("heat").loc[list(HEATS)]
    rates_h0 = []
    rates_h1 = []
    for h in HEATS:
        d = proc[proc.heat == h].sort_values("row")
        net_o = float(d.O.iloc[-1] - d.O.iloc[0])
        n_r = len(d)
        rates_h0.append(net_o / ((n_r - 1) * 0.5))
        rates_h1.append(net_o / ((n_r - 1) * (1.0 if h == "6C02057" else 0.5)))

    y_pos = np.arange(len(HEATS))
    axA.barh(y_pos - 0.17, rates_h0, height=0.34, color=PALETTE["lightgray"], edgecolor=PALETTE["slate"], label="Nominal 0.5 s/row (H0)")
    bars_h1 = axA.barh(y_pos + 0.17, rates_h1, height=0.34, color=PALETTE["blue"], label="Uniform H1 (1.0 s/row on 6C02057)")
    bars_h1[4].set_color(PALETTE["coral"])
    axA.axvspan(min(rates_h1[:4] + rates_h1[5:]), max(rates_h1[:4] + rates_h1[5:]), color=PALETTE["teal"], alpha=0.13, label="9-heat normal range (4.59-5.07)")
    axA.annotate(
        "9.14 m^3/s under H0\n(2x physical lance rate!)",
        xy=(rates_h0[4], 4 - 0.17), xytext=(6.05, 2.2),
        arrowprops=dict(arrowstyle="->", color=PALETTE["red"], lw=1.0),
        fontsize=7.3, fontweight="bold", color=PALETTE["red"],
    )
    axA.set_yticks(y_pos, HEATS)
    axA.invert_yaxis()
    axA.set_xlabel("Implied mean oxygen rate Delta O / T (m^3/s)")
    axA.set_xlim(0, 10.3)
    clean_ax(axA, "x")
    axA.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.9, fontsize=6.9)
    panel_label(axA, "A", "Implied mean lance rate: retired H0 vs H1")

    # Panel B: Zero-increment share & step-increment pattern on 6C02057
    d5 = proc[proc.heat == "6C02057"].sort_values("row")
    do5 = np.diff(d5.O.to_numpy(float))
    axB.vlines(np.arange(1, len(d5)), 0, do5, color=PALETTE["blue"], alpha=0.65, linewidth=0.65, label="Observed step Delta O")
    zero_idx = np.flatnonzero(do5 == 0.0) + 1
    axB.scatter(zero_idx, np.zeros_like(zero_idx), s=5, color=PALETTE["coral"], zorder=4, label=f"Zero steps: {len(zero_idx)}/{len(do5)} (31.3%)")
    axB.text(
        0.03, 0.93,
        "Zero-increment diagnostic:\n"
        "- Observed 6C02057: 31.3%\n"
        "- Regular 1 s thinning proxy: 6.6-8.6%\n"
        "- Irregular 0.5 s loss (H2): 24.9-32.3%",
        transform=axB.transAxes, va="top", ha="left", fontsize=7.2,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF8EB", edgecolor=PALETTE["amber"], lw=0.8),
    )
    axB.set_xlabel("Observed row transition index (1 to 774)")
    axB.set_ylabel("Counter increment Delta O (m^3)")
    axB.set_ylim(-2, 59)
    clean_ax(axB)
    axB.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.9)
    panel_label(axB, "B", "6C02057 counter jumps favor irregular loss (H2)")

    # Panel C: Cumulative oxygen curves under H1 and the 4 pre-specified H2 clocks
    t_h1 = np.arange(len(d5)) * 1.0
    _, fit_h1 = q2_core.fit_one("6C02057", d5, t_h1, "H1")
    axC.plot(t_h1, fit_h1.oxygen_cumulative_fit_m3, color=PALETTE["navy"], lw=1.8, ls="--", label="H1 uniform (774 s, 1.0 s/row)")
    h2_colors = [PALETTE["coral"], PALETTE["teal"], PALETTE["amber"], PALETTE["plum"]]
    h2_labels = {
        "H2_random_711": "H2 R711 (711 s, seed 20261128)",
        "H2_random_740": "H2 R740 (740 s, seed 20261129)",
        "H2_random_763": "H2 R763 (763 s, seed 20261130)",
        "H2_shortcluster_740": "H2 C740 (740 s, seed 20261131)",
    }
    audit_rows = []
    for (scen, span, seed, mode), col in zip(q2_core.SPECS, h2_colors):
        t_h2 = q2_core.axis(len(d5), span, seed, mode)
        row_h2, fit_h2 = q2_core.fit_one("6C02057", d5, t_h2, scen)
        axC.plot(t_h2, fit_h2.oxygen_cumulative_fit_m3, color=col, lw=1.15, alpha=0.9, label=h2_labels[scen])
        audit_rows.append(dict(scenario=scen, duration_s=span, seed=seed, max_gap_s=float(np.max(np.diff(t_h2))), cv_mae_m3=row_h2["cv_mae_m3"]))
    axC.set_xlabel("Conditional elapsed time (s)")
    axC.set_ylabel("Fitted cumulative oxygen (m^3)")
    clean_ax(axC)
    axC.legend(loc="lower right", frameon=True, facecolor="white", fontsize=6.7)
    panel_label(axC, "C", "Pre-specified conditional H1 & H2 time axes")

    # Panel D: Raw gas channels on observed row index (highlighting row 753 drop & tail CO2 rise)
    rows_idx = np.arange(1, len(d5) + 1)
    axD.plot(rows_idx, d5.CO.to_numpy(float), color=PALETTE["navy"], lw=1.15, label="CO raw channel")
    axD.plot(rows_idx, d5.CO2.to_numpy(float), color=PALETTE["coral"], lw=1.15, label="CO2 raw channel")
    axD.axvline(753, color=PALETTE["slate"], ls=":", lw=1.0)
    axD.annotate(
        "Row 753 sharp CO drop\n& end-of-blow CO2 rise",
        xy=(753, 21.0), xytext=(495, 29.5),
        arrowprops=dict(arrowstyle="->", color=PALETTE["slate"], lw=0.9),
        fontsize=7.1, color="#102A43",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#CBD5E0"),
    )
    axD.set_xlabel("Observed workbook row index (1 to 775)")
    axD.set_ylabel("Recorded analyzer channel units")
    clean_ax(axD)
    axD.legend(loc="upper left", frameon=True, facecolor="white", fontsize=7.0)
    panel_label(axD, "D", "6C02057 raw off-gas channels on native row index")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(audit_rows).to_csv(DATA_DIR / "fig02_fifth_heat_h2_axes.csv", index=False)
    save_dual(fig, FIG_DIR, "fig02_fifth_heat_clock_audit")


def build_fig03_q1_spectral_diagnostics() -> None:
    """Figure 3: Comprehensive 6-panel Q1 Spectral Reconstruction & Validation Diagnostics."""
    fig, axes = plt.subplots(3, 2, figsize=(10.4, 9.2), layout="constrained")
    axA, axB, axC, axD, axE, axF = axes.flat

    # Load 6C02058 (rich ceiling + transient repairs) and 6B03205
    d58 = np.load(REPO / "data/processed/scenarios/6C02058_scenario.npz")
    raw58 = d58["raw"].astype(float)
    scen58 = d58["scenario"].astype(float)
    wl58 = d58["wl"].astype(float)
    sat58 = d58["saturated"].astype(bool)
    app58 = d58["approved"].astype(bool)
    t58 = np.arange(len(raw58)) * 0.5

    # Anomaly-only repaired matrix: replace only approved non-saturated cells
    anom_rep58 = raw58.copy()
    anom_rep58[app58] = scen58[app58]
    cond58 = scen58.copy()
    cond58[sat58] = np.maximum(cond58[sat58], 65535.0)

    # Panel A: 2D Time-Wavelength Spectral Intensity Heatmap + Approved & Ceiling spatial distribution
    s_t, s_w = slice(0, None, 4), slice(0, None, 4)
    imA = axA.pcolormesh(
        t58[s_t], wl58[s_w], np.log10(1.0 + raw58[s_t, s_w]).T,
        cmap="magma", shading="auto", rasterized=True,
    )
    cbA = fig.colorbar(imA, ax=axA, pad=0.015, fraction=0.045)
    cbA.set_label("log10(1 + Intensity)", fontsize=7.4)
    ti_sat, wi_sat = np.where(sat58)
    ti_app, wi_app = np.where(app58)
    axA.scatter(t58[ti_sat[::6]], wl58[wi_sat[::6]], s=1.8, color="#38BDF8", alpha=0.75, rasterized=True, label="Ceiling 65,535 (5,805)")
    axA.scatter(t58[ti_app], wl58[wi_app], s=4.5, color="#22C55E", marker="x", linewidths=0.6, rasterized=True, label="Approved repairs (548)")
    axA.set_xlabel("Elapsed time (s)")
    axA.set_ylabel("Wavelength (nm)")
    axA.legend(loc="lower left", frameon=True, facecolor="#0F172A", labelcolor="white", fontsize=6.7)
    panel_label(axA, "A", "Heat 6C02058: 2D intensity & anomaly/ceiling map")

    # Panel B: Local Raw-Minus-Repaired Difference Heatmap around intense transient disturbance
    row_diffs = np.abs(raw58 - anom_rep58).sum(axis=1)
    f_center = int(np.argmax(row_diffs))
    w_center = int(np.argmax(np.abs(raw58[f_center] - anom_rep58[f_center])))
    f_lo, f_hi = max(0, f_center - 22), min(len(t58), f_center + 23)
    w_lo, w_hi = max(0, w_center - 45), min(len(wl58), w_center + 46)
    diff_patch = raw58[f_lo:f_hi, w_lo:w_hi] - anom_rep58[f_lo:f_hi, w_lo:w_hi]
    vmax_d = max(float(np.max(np.abs(diff_patch))), 50.0)
    imB = axB.pcolormesh(
        t58[f_lo:f_hi], wl58[w_lo:w_hi], diff_patch.T,
        cmap="RdBu_r", norm=SymLogNorm(linthresh=25.0, vmin=-vmax_d, vmax=vmax_d),
        shading="auto", rasterized=True,
    )
    cbB = fig.colorbar(imB, ax=axB, pad=0.015, fraction=0.045)
    cbB.set_label("I_raw - I_repaired", fontsize=7.4)
    axB.set_xlabel("Elapsed time (s)")
    axB.set_ylabel("Wavelength (nm)")
    panel_label(axB, "B", f"Local repair difference heatmap (around t = {t58[f_center]:.1f} s)")

    # Panel C: Approved transient spike repair (Heat 6B03205 largest log-residual spike)
    d05 = np.load(REPO / "data/processed/scenarios/6B03205_scenario.npz")
    raw05, scen05, wl05, app05 = d05["raw"].astype(float), d05["scenario"].astype(float), d05["wl"].astype(float), d05["approved"].astype(bool)
    log_jump05 = np.where(app05, np.abs(np.log1p(raw05) - np.log1p(scen05)), 0.0)
    fi05, wi05 = np.unravel_index(int(np.argmax(log_jump05)), log_jump05.shape)
    w_slice = slice(max(0, wi05 - 16), min(len(wl05), wi05 + 17))
    axC.plot(wl05[w_slice], raw05[fi05 - 1, w_slice], color=PALETTE["gray"], lw=0.95, ls="--", label=f"Adjacent t={(fi05-1)*0.5:.1f} s")
    axC.plot(wl05[w_slice], raw05[fi05 + 1, w_slice], color=PALETTE["sky"], lw=0.95, ls=":", label=f"Adjacent t={(fi05+1)*0.5:.1f} s")
    axC.plot(wl05[w_slice], raw05[fi05, w_slice], color=PALETTE["red"], lw=1.5, marker="o", ms=2.8, label=f"Raw spike t={fi05*0.5:.1f} s")
    axC.plot(wl05[w_slice], scen05[fi05, w_slice], color=PALETTE["teal"], lw=1.6, label="Approved bilateral repair")
    axC.set_xlabel("Wavelength (nm)")
    axC.set_ylabel("Recorded intensity")
    clean_ax(axC)
    axC.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.7)
    panel_label(axC, "C", f"Approved 1-frame spike repair (6B03205, {wl05[wi05]:.2f} nm)")

    # Panel D: Preserved narrow recurring atomic emission line vs naive 2D median clipping
    med2d_58 = median_filter(raw58[600:640, 1100:1350], size=(3, 5))
    sub_raw = raw58[620, 1100:1350]
    sub_rep = anom_rep58[620, 1100:1350]
    sub_med = med2d_58[20]
    sub_wl = wl58[1100:1350]
    pk_local = int(np.argmax(sub_raw - sub_med))
    z_lo, z_hi = max(0, pk_local - 18), min(len(sub_wl), pk_local + 19)
    axD.plot(sub_wl[z_lo:z_hi], sub_raw[z_lo:z_hi], color=PALETTE["navy"], lw=2.0, label="Raw narrow emission line")
    axD.plot(sub_wl[z_lo:z_hi], sub_rep[z_lo:z_hi], color=PALETTE["amber"], lw=1.4, ls="--", label="Proposed bilateral gate (preserved!)")
    axD.plot(sub_wl[z_lo:z_hi], sub_med[z_lo:z_hi], color=PALETTE["coral"], lw=1.35, ls="-.", label="Naive 3x5 median filter (clipped)")
    axD.set_xlabel("Wavelength (nm)")
    axD.set_ylabel("Recorded intensity")
    clean_ax(axD)
    axD.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.7)
    panel_label(axD, "D", "Preservation of genuine recurring narrow peak (6C02058)")

    # Panel E: Saturated detector ceiling plateau zoom (65,535) & conditional max(template, 65535)
    sat_counts_per_frame = sat58.sum(axis=1)
    # Pick a frame with both >65535 and <65535 neighbor templates if available
    best_f = int(np.argmax((sat58 & (scen58 > 66500)).sum(axis=1) + (sat58 & (scen58 < 65000)).sum(axis=1) * 2))
    sat_cols = np.flatnonzero(sat58[best_f])
    c_lo, c_hi = max(0, int(sat_cols[0]) - 22), min(len(wl58), int(sat_cols[-1]) + 23)
    axE.plot(wl58[c_lo:c_hi], raw58[best_f, c_lo:c_hi] / 1000.0, color=PALETTE["red"], lw=1.8, label="Raw clipped plateau (65.535k)")
    axE.plot(wl58[c_lo:c_hi], scen58[best_f, c_lo:c_hi] / 1000.0, color=PALETTE["sky"], lw=1.25, ls=":", label="Unconstrained neighbor template")
    axE.plot(wl58[c_lo:c_hi], cond58[best_f, c_lo:c_hi] / 1000.0, color=PALETTE["navy"], lw=1.6, ls="--", label="Conditional max(template, 65,535)")
    axE.axhline(65.535, color=PALETTE["slate"], lw=0.85, ls="-.")
    axE.set_xlabel("Wavelength (nm)")
    axE.set_ylabel("Intensity / 1000")
    clean_ax(axE)
    axE.legend(loc="lower right", frameon=True, facecolor="white", fontsize=6.6)
    panel_label(axE, "E", f"Detector ceiling zoom (6C02058, t = {t58[best_f]:.1f} s)")

    # Panel F: Quantitative Synthetic Benchmark (Precision, Recall, F1, 1 - FPR)
    bench = pd.read_csv(OPT_RES / "supplemental_diagnostics/q1_synthetic_benchmark_metrics.csv")
    # Formal pipeline benchmark (same patches, same positives/negatives for all three methods)
    # is shown with solid bars; the historical archived joint temporal screen, evaluated on a
    # different patch sample by an earlier peak-classification study, is shown hatched and
    # separated by a vertical divider so the two benchmarks are never read as one result.
    methods_show = [
        ("proposed_bilateral_gate", "Formal repair gate", PALETTE["navy"], ""),
        ("multiscale_screen_only", "Multiscale screen only", PALETTE["blue"], ""),
        ("separable_median2d", "3x5 median filter", PALETTE["coral"], ""),
        ("archived_joint", "Archived joint screen\n(historical, other sample)", PALETTE["slate"], "////"),
    ]
    amps = [0.12, 0.40]
    width = 0.19
    centers = np.array([0.0, 1.18])
    for idx_m, (m_key, lbl, col, hatch) in enumerate(methods_show):
        recs, precs = [], []
        for amp in amps:
            r = bench[(bench.method == m_key) & (np.isclose(bench.amplitude, amp))].iloc[0]
            recs.append(float(r.recall))
            precs.append(float(r.precision))
        n_pos = [int(bench[(bench.method == m_key) & np.isclose(bench.amplitude, a)].iloc[0].n_positive) for a in amps]
        offs = (idx_m - 1.5) * width + (0.06 if idx_m == 3 else 0.0)
        bars = axF.bar(centers + offs, recs, width=width, color=col, hatch=hatch,
                       edgecolor="white" if not hatch else "0.25",
                       linewidth=0.4, label=f"{lbl} (n+={n_pos[0]:,}/{n_pos[1]:,})")
        for b_rect, rv, pv in zip(bars, recs, precs):
            axF.text(b_rect.get_x() + b_rect.get_width() / 2, rv + 0.022,
                     f"R {rv:.3f}\nP {pv:.3f}", ha="center", va="bottom", fontsize=4.8, linespacing=1.18)
    for c in centers:
        axF.axvline(c + 0.5 * width + 0.5 * width + 0.03, color="0.55", lw=0.7, ls=":")
    axF.set_xticks(centers, ["Spike amplitude dz = 0.12", "Spike amplitude dz = 0.40"])
    axF.set_ylim(0, 1.44)
    axF.set_ylabel("Recall (labels: R recall, P precision)")
    clean_ax(axF, "y")
    axF.legend(loc="upper left", frameon=True, facecolor="white", fontsize=5.3, ncol=2)
    panel_label(axF, "F", "Synthetic spike controls: formal gate vs archived screen")

    bench.to_csv(DATA_DIR / "fig03_q1_benchmark_metrics.csv", index=False)
    save_dual(fig, FIG_DIR, "fig03_q1_spectral_diagnostics")


def build_fig04_05_q1_surfaces() -> None:
    """Figures 4 & 5: All 10 native-grid continuous 3D spectral surfaces (fixing 6C02057 axis to [1, 775]!)."""
    ledger = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q1/q1_full_reconstruction_summary.csv")
    norm = Normalize(0, 70)

    for plate_idx, start in enumerate((0, 5), 1):
        fig = plt.figure(figsize=(10.8, 10.4))
        gs = fig.add_gridspec(3, 2, left=0.03, right=0.97, bottom=0.05, top=0.95, hspace=0.24, wspace=0.08)
        for slot, r in enumerate(ledger.iloc[start : start + 5].itertuples(), 0):
            d = np.load(REPO / f"data/processed/scenarios/{r.heat}_scenario.npz")
            sat = d["saturated"].astype(bool)
            z = d["scenario"].astype(float).copy()
            z[sat] = np.maximum(z[sat], 65535.0)
            wave = d["wl"].astype(float)

            is_fifth = r.heat == "6C02057"
            if is_fifth:
                x_coord = np.arange(1, len(z) + 1, dtype=float)
                xlim = (1, 775)
                xticks = [1, 250, 500, 775]
                xlabel = "Frame idx (1-775)"
            else:
                x_coord = np.arange(len(z), dtype=float) * 0.5
                xlim = (0, 800)
                xticks = [0, 400, 800]
                xlabel = "Time (s)"

            i_idx = np.unique(np.r_[np.arange(0, len(x_coord), 8), len(x_coord) - 1])
            j_idx = np.unique(np.r_[np.arange(0, len(wave), 6), len(wave) - 1])
            xx, yy = np.meshgrid(x_coord[i_idx], wave[j_idx], indexing="ij")

            ax = fig.add_subplot(gs[slot // 2, slot % 2], projection="3d")
            ax.plot_surface(
                xx, yy, z[np.ix_(i_idx, j_idx)] / 1000.0,
                rstride=1, cstride=1, cmap="viridis", norm=norm,
                linewidth=0, antialiased=False, rasterized=True,
            )
            a_sat, b_sat = np.where(sat)
            if len(a_sat):
                ax.scatter(
                    x_coord[a_sat[::2]], wave[b_sat[::2]], z[a_sat[::2], b_sat[::2]] / 1000.0,
                    s=0.55, color=PALETTE["red"], rasterized=True, depthshade=False,
                )
            ax.set(
                xlim=xlim, ylim=(335, 1035), zlim=(0, max(70.0, min(95.0, float(z.max() / 1000.0)))),
                xticks=xticks, yticks=[350, 650, 950], zticks=[0, 30, 60],
            )
            ax.set_xlabel(xlabel, fontsize=7.0, labelpad=-2)
            ax.set_ylabel("Wavelength (nm)", fontsize=7.0, labelpad=-2)
            ax.set_zlabel("Int. / 1000", fontsize=7.0, labelpad=-2)
            ax.tick_params(axis="both", labelsize=6.4, pad=-1)
            ax.view_init(elev=25, azim=-58)
            tag = "native frame index [1, 775]" if is_fifth else "0.5 s/frame"
            ax.set_title(
                f"{r.heat}  |  {r.n_time:,} frames ({tag})  |  ceil: {r.saturation_points:,}",
                fontsize=8.1, fontweight="bold", color=PALETTE["navy"], pad=1,
            )

        ax_leg = fig.add_subplot(gs[2, 1])
        ax_leg.axis("off")
        ax_leg.text(
            0.05, 0.82,
            f"Continuous Native-Grid Spectral Surfaces (Plate {plate_idx}/2)",
            fontsize=9.5, fontweight="bold", color=PALETTE["navy"], transform=ax_leg.transAxes,
        )
        cb = fig.colorbar(
            plt.cm.ScalarMappable(norm=norm, cmap="viridis"),
            cax=ax_leg.inset_axes([0.05, 0.57, 0.78, 0.08]),
            orientation="horizontal",
        )
        cb.set_label("Recorded intensity / 1,000 (conditional clipping-consistent surface)", fontsize=7.8)
        note = (
            "- Bilinear C^0 surface F_h(t, lambda) retains all 2,047 native channels.\n"
            "- Red markers locate detector ceiling readings (I = 65,535).\n"
            "- Clipped nodes display conditional Z = max(template, 65,535),\n"
            "  satisfying hard clipping without claiming true peak recovery.\n"
            "- Heat 6C02057 (Plate 1) uses its exact [1, 775] frame-index axis."
        )
        ax_leg.text(0.05, 0.08, note, fontsize=7.6, color="#2D3748", linespacing=1.35, transform=ax_leg.transAxes)
        save_dual(fig, FIG_DIR, f"fig0{3 + plate_idx}_q1_surfaces_plate{plate_idx}", dpi=220)


def build_fig06_q2_1_flow_and_six_curves() -> None:
    """Figure 6: Local counter stall-and-jump comparison + Six reconstructed process curves."""
    local_df = pd.read_csv(OPT_RES / "supplemental_diagnostics/q2_1_local_flow_comparison.csv")
    prop_df = pd.read_csv(OPT_RES / "supplemental_diagnostics/q2_1_method_properties.csv")
    proc = pd.read_csv(OPT_RES / "supplemental_diagnostics/process_raw.csv")
    q2_core = load_module(
        "q2_core_fig6",
        REPO / "Submission/Supporting_Materials/Source_Code/experiments/delivery_validation_h1_h2/validate_q2_core.py",
    )

    fig = plt.figure(figsize=(10.4, 9.4), layout="constrained")
    gs = fig.add_gridspec(4, 2, height_ratios=[1.15, 1.0, 1.0, 1.0])

    # Top-left (A): Local counter stall-and-jump flow comparison on 6B03206 (t in [180, 235] s)
    axA = fig.add_subplot(gs[0, 0])
    s06 = local_df[(local_df.heat == "6B03206") & (local_df.time_s >= 180) & (local_df.time_s <= 235)]
    axA.step(s06.time_s, s06.q_raw_fd, where="mid", color=PALETTE["lightgray"], lw=0.95, label="Raw Delta O / Delta t (48.4% zeros + spikes)")
    axA.plot(s06.time_s, s06.q_pchip, color=PALETTE["amber"], lw=1.0, ls=":", label="PCHIP derivative (89.9% zeros)")
    axA.plot(s06.time_s, s06.q_savgol, color=PALETTE["sky"], lw=1.15, ls="-.", label="Savitzky-Golay (15 s cubic)")
    axA.fill_between(s06.time_s, s06.q_bspline_1se_low, s06.q_bspline_1se_high, color=PALETTE["navy"], alpha=0.18, label="Integral B-spline +-1 SE band")
    axA.plot(s06.time_s, s06.q_bspline, color=PALETTE["navy"], lw=1.85, label="Nonnegative Integral B-Spline")
    axA.set_xlabel("Time in 6B03206 zoom window (s)")
    axA.set_ylabel("Inferred flow (m^3/s)")
    axA.set_ylim(-0.8, 21.5)
    clean_ax(axA)
    axA.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.3, ncol=1)
    panel_label(axA, "A", "Counter stall-and-jump zoom (6B03206, 180-235 s)")

    # Top-right (B): Local counter comparison on 6C02057 (H1, t in [200, 310] s) + blocked CV inset note
    axB = fig.add_subplot(gs[0, 1])
    s57 = local_df[(local_df.heat == "6C02057") & (local_df.time_s >= 200) & (local_df.time_s <= 310)]
    axB.step(s57.time_s, s57.q_raw_fd, where="mid", color=PALETTE["lightgray"], lw=0.95, label="Raw Delta O / Delta t (max 54.9 m^3/s)")
    axB.plot(s57.time_s, s57.q_savgol, color=PALETTE["sky"], lw=1.15, ls="-.", label="Savitzky-Golay (oscillatory)")
    axB.fill_between(s57.time_s, s57.q_bspline_1se_low, s57.q_bspline_1se_high, color=PALETTE["coral"], alpha=0.20, label="Integral B-spline +-1 SE")
    axB.plot(s57.time_s, s57.q_bspline, color=PALETTE["coral"], lw=1.85, label="Nonnegative Integral B-Spline")
    axB.text(
        0.03, 0.93,
        f"10-heat blocked counter CV MAE:\n"
        f"- Integral B-Spline: {prop_df.bspline_cv_mae_m3.mean():.3f} m^3 (min q >= 0.67)\n"
        f"- Savitzky-Golay: {prop_df.sg_cv_mae_m3.mean():.3f} m^3 (2 monotone viol.)\n"
        f"- PCHIP counter: 5.278 m^3 (58-97% zero flow)",
        transform=axB.transAxes, va="top", ha="left", fontsize=6.8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF8EB", edgecolor=PALETTE["amber"], lw=0.75),
    )
    axB.set_xlabel("Time in 6C02057 H1 zoom window (s)")
    axB.set_ylabel("Inferred flow (m^3/s)")
    axB.set_ylim(-1.0, 28.0)
    clean_ax(axB)
    axB.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.4)
    panel_label(axB, "B", "Disputed fifth heat zoom (6C02057) & method CV")

    # Panels C-H: Six reconstructed continuous process curves across all 10 heats (H1 + H2 envelope)
    curve_specs = [
        (gs[1, 0], "C", "oxygen_cumulative_fit_m3", "Cumulative oxygen counter", "m^3"),
        (gs[1, 1], "D", "oxygen_flow_analytic_m3_s", "Analytic lance oxygen flow", "m^3/s"),
        (gs[2, 0], "E", "CO_flow_k2_m3_s", "Reconstructed CO channel", "Channel units"),
        (gs[2, 1], "F", "CO2_flow_k2_m3_s", "Reconstructed CO2 channel", "Channel units"),
        (gs[3, 0], "G", "CO_cumulative_k2_m3", "Time-integrated CO channel", "Channel units x s"),
        (gs[3, 1], "H", "CO2_cumulative_k2_m3", "Time-integrated CO2 channel", "Channel units x s"),
    ]
    curve_axes = [fig.add_subplot(sp) for sp, *_ in curve_specs]

    # Precompute H2 envelope for 6C02057 on a common 0..763 s grid
    d5 = proc[proc.heat == "6C02057"].sort_values("row")
    h2_fits = []
    for scen, span, seed, mode in q2_core.SPECS:
        t_h2 = q2_core.axis(len(d5), span, seed, mode)
        _, f_h2 = q2_core.fit_one("6C02057", d5, t_h2, scen)
        f_h2 = f_h2.copy()
        f_h2["t"] = t_h2
        h2_fits.append(f_h2)
    t_env = np.linspace(0, 711.0, 356)

    for hi, h in enumerate(HEATS):
        d = proc[proc.heat == h].sort_values("row")
        t = np.arange(len(d)) * (1.0 if h == "6C02057" else 0.5)
        _, fit = q2_core.fit_one(h, d, t, "H1")
        is_5 = h == "6C02057"
        for ax, (_, let, col, title, ylabel) in zip(curve_axes, curve_specs):
            if is_5:
                vals_h2 = np.stack([np.interp(t_env, fh["t"].to_numpy(), fh[col].to_numpy()) for fh in h2_fits])
                ax.fill_between(t_env, vals_h2.min(0), vals_h2.max(0), color=PALETTE["coral"], alpha=0.22, zorder=3)
                ax.plot(t, fit[col], color=PALETTE["red"], lw=1.65, ls="--", zorder=4, label="6C02057 (H1 + H2 span)")
            else:
                ax.plot(t, fit[col], color=HEAT_COLORS[hi], lw=0.85, alpha=0.82, label=h)

    for idx_ax, (ax, (_, let, col, title, ylabel)) in enumerate(zip(curve_axes, curve_specs)):
        ax.set_ylabel(ylabel)
        if idx_ax >= 4:
            ax.set_xlabel("Elapsed time in tested clock scenario (s)")
        clean_ax(ax)
        panel_label(ax, let, title)

    handles, labels = curve_axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=5, frameon=False, fontsize=7.3)
    prop_df.to_csv(DATA_DIR / "fig06_q2_1_method_properties.csv", index=False)
    save_dual(fig, FIG_DIR, "fig06_q2_1_flow_and_six_curves")


def build_fig07_q2_2_continuous_dose_and_stages() -> None:
    """Figure 7: Continuous trajectories vs cumulative oxygen dose + 4-stage equal-dose summary."""
    cont = pd.read_csv(OPT_RES / "supplemental_diagnostics/q2_2_continuous_dose_curves.csv.gz")
    rel = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q2/relationships_summary.csv")

    fig, axes = plt.subplots(3, 2, figsize=(10.2, 8.4), layout="constrained")
    c_h1 = cont[cont.scenario == "H1"]
    q_star = float(c_h1[c_h1.in_shared_support]["dose_m3"].max())

    cont_panels = [
        (axes[0, 0], "A", "CO_channel", "CO channel vs net oxygen dose", "Recorded channel units"),
        (axes[0, 1], "B", "CO2_channel", "CO2 channel vs net oxygen dose", "Recorded channel units"),
        (axes[1, 0], "C", "CO_integral", "Cumulative CO integral vs oxygen dose", "Channel units x s"),
        (axes[1, 1], "D", "CO2_integral", "Cumulative CO2 integral vs oxygen dose", "Channel units x s"),
    ]

    for ax, let, var_name, title, ylabel in cont_panels:
        sub = c_h1[c_h1.variable == var_name]
        for hi, h in enumerate(HEATS):
            dh = sub[sub.heat == h].sort_values("dose_m3")
            is_5 = h == "6C02057"
            ax.plot(
                dh.dose_m3, dh.value,
                color=(PALETTE["red"] if is_5 else HEAT_COLORS[hi]),
                lw=(1.6 if is_5 else 0.85),
                ls=("--" if is_5 else "-"),
                alpha=(0.95 if is_5 else 0.65),
                label=h,
            )
        # Cross-heat mean and IQR on shared support [0, Q*]
        shared = sub[sub.in_shared_support].pivot(index="dose_m3", columns="heat", values="value")
        d_grid = shared.index.to_numpy(float)
        ax.fill_between(d_grid, shared.quantile(0.25, axis=1), shared.quantile(0.75, axis=1), color=PALETTE["navy"], alpha=0.16)
        ax.plot(d_grid, shared.mean(axis=1), color="#000000", lw=2.0, label="10-heat mean (shared support)")
        ax.axvline(q_star, color=PALETTE["slate"], ls=":", lw=1.0)
        for s_frac in (0.25, 0.50, 0.75):
            ax.axvline(s_frac * q_star, color="#CBD5E0", ls="--", lw=0.65)
        ax.set_xlabel("Cumulative net oxygen dose x = O_hat(t) - O_hat(t_0) (m^3)")
        ax.set_ylabel(ylabel)
        clean_ax(ax)
        panel_label(ax, let, title)

    axes[0, 0].text(
        q_star - 45, 56, f"Shared Q* =\n{q_star:,.0f} m^3",
        ha="right", va="top", fontsize=6.9, color=PALETTE["slate"],
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#CBD5E0"),
    )

    # Bottom Row (E & F): Four equal-dose stage averages & marginal yields with H2 min-max
    stages = np.arange(1, 5)
    stage_labels = ["S1 (0-25%)", "S2 (25-50%)", "S3 (50-75%)", "S4 (75-100%)"]
    for ax, let, metric_col, ylabel, title in [
        (axes[2, 0], "E", "channel_time_mean", "Stage mean (channel units)", "Equal-dose stage mean channel G_bar"),
        (axes[2, 1], "F", "integral_per_oxygen", "Yield (channel x s / m^3 O2)", "Marginal channel integral per m^3 O2"),
    ]:
        for gi, (gname, col, off) in enumerate([("CO", PALETTE["navy"], -0.16), ("CO2", PALETTE["coral"], 0.16)]):
            r_h1 = rel[(rel.scenario == "H1") & (rel.gas == gname)].sort_values("stage")
            r_h2 = rel[(rel.scenario != "H1") & (rel.gas == gname)]
            h2_min = r_h2.groupby("stage")[metric_col].min().reindex(stages).to_numpy()
            h2_max = r_h2.groupby("stage")[metric_col].max().reindex(stages).to_numpy()
            vals = r_h1[metric_col].to_numpy()
            bars = ax.bar(stages + off, vals, width=0.30, color=col, alpha=0.88, label=f"{gname} (H1, H2 min-max)")
            yerr = np.vstack([np.maximum(0, vals - h2_min), np.maximum(0, h2_max - vals)])
            ax.errorbar(stages + off, vals, yerr=yerr, fmt="none", ecolor="#000000", elinewidth=1.1, capsize=3)
            for b_rect, v in zip(bars, vals):
                ax.text(b_rect.get_x() + b_rect.get_width() / 2, v + 0.02 * vals.max(), f"{v:.2f}", ha="center", va="bottom", fontsize=6.5)
        ax.set_xticks(stages, stage_labels)
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.16)
        clean_ax(ax, "y")
        ax.legend(loc="upper left", frameon=True, facecolor="white", fontsize=6.9)
        panel_label(ax, let, title)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=6, frameon=False, fontsize=7.0)
    rel.to_csv(DATA_DIR / "fig07_q2_2_stage_summary.csv", index=False)
    save_dual(fig, FIG_DIR, "fig07_q2_2_continuous_dose_and_stages")


def build_fig08_q2_3_lag_identifiability() -> None:
    """Figure 8: Q2.3 Apparent Lag Analysis, Local CCF Peaks, Paired Heat Bootstrap & SNR Recovery."""
    ccf = pd.read_csv(OPT_RES / "supplemental_diagnostics/q2_3_representative_ccf_curves.csv")
    paired = pd.read_csv(OPT_RES / "supplemental_diagnostics/q2_3_paired_heat_differences.csv")
    boot = pd.read_csv(OPT_RES / "supplemental_diagnostics/q2_3_heat_bootstrap_summary.csv")
    long_w = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/h1_h2/long_window.csv")
    v2_main = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/summary.csv")
    sim_sum = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check/simulation_summary.csv")

    fig, axes = plt.subplots(3, 2, figsize=(10.2, 8.6), layout="constrained")
    axA, axB, axC, axD, axE, axF = axes.flat

    # Panel A: Representative local detrended CCF curves r_W(k) showing broad/multi-peaked profiles
    for heat_id, reg, col, ls in [
        ("6B03205", "low", PALETTE["sky"], "--"),
        ("6B03205", "high", PALETTE["navy"], "-"),
        ("6C02058", "low", PALETTE["amber"], ":"),
        ("6C02058", "high", PALETTE["coral"], "-."),
    ]:
        sub = ccf[(ccf.heat == heat_id) & (ccf.regime == reg) & (ccf.gas == "CO")]
        first_start = sub["start_s"].min()
        curve = sub[sub.start_s == first_start].sort_values("lag_s")
        pk_idx = int(curve["corr"].idxmax())
        pk_lag = float(curve.loc[pk_idx, "lag_s"])
        pk_val = float(curve.loc[pk_idx, "corr"])
        q_med = float(curve["flow_median_m3_s"].iloc[0])
        axA.plot(curve["lag_s"], curve["corr"], color=col, lw=1.4, ls=ls, label=f"{heat_id} {reg} ({q_med:.2f} m^3/s, peak {pk_lag:.0f} s)")
        axA.scatter([pk_lag], [pk_val], color=col, s=24, zorder=5)
    axA.axhline(0, color="#94A3B8", lw=0.7)
    axA.set_xlabel("Candidate lag k (s)")
    axA.set_ylabel("Detrended window Pearson r_W(k)")
    clean_ax(axA)
    axA.legend(loc="lower right", frameon=True, facecolor="white", fontsize=6.4)
    panel_label(axA, "A", "Local 60 s detrended CCF curves (broad/flat peaks)")

    # Panel B: 9-heat window-length sensitivity (120 / 180 / 240 s)
    win_tags = [("w120", "120 s"), ("main", "180 s"), ("w240", "240 s")]
    x_w = np.arange(len(win_tags))
    for ti, (tier, col, off) in enumerate([("low", PALETTE["sky"], -0.22), ("mid", PALETTE["amber"], 0.0), ("high", PALETTE["navy"], 0.22)]):
        vals_co = [float(v2_main[(v2_main.config == tg) & (v2_main.gas == "CO")][tier].iloc[0]) for tg, _ in win_tags]
        vals_co2 = [float(v2_main[(v2_main.config == tg) & (v2_main.gas == "CO2")][tier].iloc[0]) for tg, _ in win_tags]
        axB.bar(x_w + off - 0.05, vals_co, width=0.10, color=col, label=f"CO {tier} tertile")
        axB.bar(x_w + off + 0.05, vals_co2, width=0.10, color=col, alpha=0.50, hatch="//", label=f"CO2 {tier} tertile")
    axB.set_xticks(x_w, [lbl for _, lbl in win_tags])
    axB.set_xlabel("V2 correlation window length (9 undisputed heats)")
    axB.set_ylabel("Median apparent lag (s)")
    axB.set_ylim(0, 74)
    clean_ax(axB, "y")
    axB.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.0, ncol=2)
    panel_label(axB, "B", "V2 tertile lags across window lengths (none monotone)")

    # Panel C: 180 s tertile lags across all 5 clock scenarios (H1 + 4 H2)
    scens = ["H1", "H2_random_711", "H2_random_740", "H2_random_763", "H2_shortcluster_740"]
    scen_short = ["H1", "R711", "R740", "R763", "C740"]
    x_s = np.arange(len(scens))
    for tier, col, mk in [("low", PALETTE["sky"], "o"), ("mid", PALETTE["amber"], "s"), ("high", PALETTE["navy"], "^")]:
        y_co = [float(long_w[(long_w.scenario == s) & (long_w.gas == "CO")][tier].iloc[0]) for s in scens]
        y_co2 = [float(long_w[(long_w.scenario == s) & (long_w.gas == "CO2")][tier].iloc[0]) for s in scens]
        axC.plot(x_s - 0.06, y_co, color=col, marker=mk, lw=1.3, ms=4.8, label=f"CO {tier}")
        axC.plot(x_s + 0.06, y_co2, color=col, marker=mk, lw=1.2, ls="--", ms=4.8, fillstyle="none", label=f"CO2 {tier}")
    axC.set_xticks(x_s, scen_short)
    axC.set_xlabel("Fifth-heat clock scenario (54-55 windows/gas)")
    axC.set_ylabel("Median apparent lag (s)")
    axC.set_ylim(20, 80)
    clean_ax(axC)
    axC.legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.1, ncol=2)
    panel_label(axC, "C", "180 s tertile apparent lags across H1 & H2 clocks")

    # Panel D: Heat-level paired differences Delta_h = tau_low - tau_high on H1
    p_h1 = paired[paired.scenario == "H1"]
    y_h = np.arange(len(HEATS))
    co_d = p_h1[p_h1.gas == "CO"].set_index("heat").reindex(HEATS)["diff_low_minus_high_s"].to_numpy()
    co2_d = p_h1[p_h1.gas == "CO2"].set_index("heat").reindex(HEATS)["diff_low_minus_high_s"].to_numpy()
    axD.axvline(0, color=PALETTE["red"], lw=1.1, ls="--")
    axD.scatter(co_d, y_h - 0.14, color=PALETTE["navy"], s=28, label="CO Delta_h (med -5.5 s)")
    axD.scatter(co2_d, y_h + 0.14, color=PALETTE["coral"], marker="D", s=24, label="CO2 Delta_h (med -15.0 s)")
    for yi in y_h:
        axD.plot([0, co_d[yi]], [yi - 0.14, yi - 0.14], color=PALETTE["navy"], lw=0.8, alpha=0.6)
        axD.plot([0, co2_d[yi]], [yi + 0.14, yi + 0.14], color=PALETTE["coral"], lw=0.8, alpha=0.6)
    axD.set_yticks(y_h, HEATS)
    axD.invert_yaxis()
    axD.set_xlabel("Within-heat paired difference tau_low - tau_high (s) [>0 means shorter lag at high flow]")
    clean_ax(axD, "x")
    axD.legend(loc="lower left", frameon=True, facecolor="white", fontsize=6.6)
    panel_label(axD, "D", "Per-heat paired regime contrasts on H1 (2.41 vs 4.84 m^3/s)")

    # Panel E: 10,000-replicate heat-bootstrap 95% CIs for paired median difference across all 5 clocks
    for gi, (gname, col, off) in enumerate([("CO", PALETTE["navy"], -0.14), ("CO2", PALETTE["coral"], 0.14)]):
        b_sub = boot[boot.gas == gname].set_index("scenario").reindex(scens)
        meds = b_sub["median_diff_s"].to_numpy()
        lo_ci = b_sub["boot_median_ci95_low_s"].to_numpy()
        hi_ci = b_sub["boot_median_ci95_high_s"].to_numpy()
        yerr = np.vstack([np.maximum(0, meds - lo_ci), np.maximum(0, hi_ci - meds)])
        axE.errorbar(
            x_s + off, meds, yerr=yerr, fmt="o", color=col, ecolor=col,
            elinewidth=1.5, capsize=4, ms=5.2, label=f"{gname} median +- 95% heat-bootstrap CI",
        )
    axE.axhline(0, color=PALETTE["red"], lw=1.0, ls="--")
    axE.set_xticks(x_s, scen_short)
    axE.set_xlabel("Clock scenario (n = 9-10 matched heats)")
    axE.set_ylabel("Paired median Delta = tau_low - tau_high (s)")
    clean_ax(axE)
    axE.legend(loc="lower left", frameon=True, facecolor="white", fontsize=6.5)
    panel_label(axE, "E", "Heat-bootstrap 95% CIs across H1 & H2 scenarios")

    # Panel F: Semi-synthetic delay recovery hit rate (+-6 s) across SNR = 0.15, 0.5, 1.0 + null false-monotone note
    for snr_val, col, mk in [(1.0, PALETTE["teal"], "o"), (0.5, PALETTE["blue"], "s"), (0.15, PALETTE["coral"], "^")]:
        for gname, ls in [("CO", "-"), ("CO2", "--")]:
            ss = sim_sum[(np.isclose(sim_sum.snr, snr_val)) & (sim_sum.gas == gname)].sort_values("true")
            lbl = f"SNR={snr_val:g} ({gname})" if gname == "CO" else f"SNR={snr_val:g} (CO2)"
            axF.plot(ss["true"], ss["hit6"] * 100.0, color=col, ls=ls, marker=mk, lw=1.3, ms=4.5, label=lbl)
    axF.text(
        0.03, 0.50,
        "Circular-shift null (no true coupling):\n"
        "12.3-19.7% false nonincreasing tertiles!",
        transform=axF.transAxes, fontsize=6.8, color="#102A43",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF8EB", edgecolor=PALETTE["amber"], lw=0.75),
    )
    axF.set_xlabel("Injected true shift lag (s)")
    axF.set_ylabel("Recovery within +-6 s (%)")
    axF.set_ylim(15, 90)
    clean_ax(axF)
    axF.legend(loc="center right", frameon=True, facecolor="white", fontsize=6.0, ncol=2)
    panel_label(axF, "F", "Semi-synthetic lag recovery vs SNR (2,400 panels)")

    boot.to_csv(DATA_DIR / "fig08_q2_3_bootstrap_summary.csv", index=False)
    save_dual(fig, FIG_DIR, "fig08_q2_3_lag_identifiability")


def build_figA1_q1_audit_counts() -> None:
    """Appendix Figure A1: Per-heat Q1 screening, approved repairs, and ceiling disposition."""
    ledger = pd.read_csv(REPO / "Submission/Supporting_Materials/Results/Delivery_Validation_H1_H2/Q1/q1_full_reconstruction_summary.csv")
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.6), sharey=True, layout="constrained")
    y = np.arange(len(ledger))
    heats = ledger["heat"].tolist()

    axes[0].barh(y, ledger["screen_candidates"], color=PALETTE["blue"], height=0.62)
    for yi, v in zip(y, ledger["screen_candidates"]):
        axes[0].text(v + 80, yi, f"{v:,}", va="center", fontsize=6.8)
    axes[0].set_xlim(0, 7400)
    axes[0].set_yticks(y, heats)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Screened cells")
    clean_ax(axes[0], "x")
    panel_label(axes[0], "A", "Screened candidates (51,236)")

    axes[1].barh(y, ledger["approved_anomaly_repairs"], color=PALETTE["teal"], height=0.62)
    for yi, (v, sc) in enumerate(zip(ledger["approved_anomaly_repairs"], ledger["screen_candidates"])):
        axes[1].text(v + 12, yi, f"{v:,} ({100*v/sc:.1f}%)", va="center", fontsize=6.7)
    axes[1].set_xlim(0, 1120)
    axes[1].set_xlabel("Approved repairs (% of screened)")
    clean_ax(axes[1], "x")
    panel_label(axes[1], "B", "Approved repairs (5,074 = 9.9%)")

    b1 = ledger["saturation_template_above_ceiling"].to_numpy()
    b2 = ledger["saturation_template_below_ceiling"].to_numpy()
    b3 = ledger["saturation_unresolved"].to_numpy()
    axes[2].barh(y, b1, color=PALETTE["navy"], height=0.62, label="Template >= 65,535 (11,352)")
    axes[2].barh(y, b2, left=b1, color=PALETTE["amber"], height=0.62, label="Template < 65,535 (3,021)")
    axes[2].barh(y, b3, left=b1 + b2, color=PALETTE["red"], height=0.62, label="Unresolved (432)")
    axes[2].set_xlim(0, 6600)
    axes[2].set_xlabel("Detector ceiling cells (65,535)")
    clean_ax(axes[2], "x")
    axes[2].legend(loc="upper right", frameon=True, facecolor="white", fontsize=6.5)
    panel_label(axes[2], "C", "Ceiling disposition (14,805)")

    ledger.to_csv(DATA_DIR / "figA1_q1_audit_counts.csv", index=False)
    save_dual(fig, FIG_DIR, "figA1_q1_audit_counts")


def main() -> None:
    apply_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    force = "--force" in sys.argv
    steps = [
        ("fig01_overall_framework.pdf", "Fig 1 (Overall Framework)", build_fig01_overall_framework),
        ("fig02_fifth_heat_clock_audit.pdf", "Fig 2 (Fifth-Heat Clock Audit)", build_fig02_fifth_heat_clock_audit),
        ("fig03_q1_spectral_diagnostics.pdf", "Fig 3 (Q1 Spectral Diagnostics)", build_fig03_q1_spectral_diagnostics),
        ("fig05_q1_surfaces_plate2.pdf", "Figs 4-5 (Q1 3D Continuous Surfaces)", build_fig04_05_q1_surfaces),
        ("fig06_q2_1_flow_and_six_curves.pdf", "Fig 6 (Q2.1 Flow Comparison & Six Curves)", build_fig06_q2_1_flow_and_six_curves),
        ("fig07_q2_2_continuous_dose_and_stages.pdf", "Fig 7 (Q2.2 Continuous Dose & Stages)", build_fig07_q2_2_continuous_dose_and_stages),
        ("fig08_q2_3_lag_identifiability.pdf", "Fig 8 (Q2.3 Apparent Lag & Identifiability)", build_fig08_q2_3_lag_identifiability),
        ("figA1_q1_audit_counts.pdf", "Fig A1 (Q1 Per-Heat Audit)", build_figA1_q1_audit_counts),
    ]
    for fname, label, fn in steps:
        if force or not (FIG_DIR / fname).exists():
            print(f"Building {label}...", flush=True)
            fn()
        else:
            print(f"Reusing existing {fname}", flush=True)
    print("Completed Figures 1-8 and A1!", flush=True)


if __name__ == "__main__":
    main()
