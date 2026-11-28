"""Render seven publication figures from the archived H1/H2 validation results."""

import argparse
from itertools import product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "Results" / "Delivery_Validation_H1_H2"
V2 = ROOT / "Results" / "Delivery_Validation_H1_H2_Replay" / "Q2_3_V2"
OUTPUT = ROOT / "Figures" / "paper" / "H1_H2_update_2026-11-29"

GASES = ("CO", "CO2")
GAS_LABELS = ("CO", "CO₂")
SCENARIOS = ("H1", "H2_random_711", "H2_random_740", "H2_random_763", "H2_shortcluster_740")
LABELS = ("H1", "H2 random 711 s", "H2 random 740 s", "H2 random 763 s", "H2 short-cluster 740 s")
COLORS = ("#193A58", "#268779", "#00769A", "#BF6B34", "#6E747F")
MARKERS = ("o", "s", "^", "v", "D")
FIFTH = "6C02057"
FAMILIES = ("fusion", "prior", "process", "spectral", "persistence")
STEPS = (0, 5, 15)
STAGES = (1, 2, 3, 4)
TERTILES = ("low", "mid", "high")
INK = "#1E3141"
GRID = "#DCE4E9"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.3,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#8293A2", "axes.labelcolor": INK,
    "axes.titlecolor": INK, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK,
    "pdf.fonttype": 42, "svg.fonttype": "none", "svg.hashsalt": "apmcm-h1-h2",
    "savefig.facecolor": "white",
})


def require(condition, description):
    if not condition:
        raise ValueError(description)


def read_table(path, keys, numbers, expected):
    """Validate exact row keys, finite numeric columns and required fields."""
    frame = pd.read_csv(path)
    required = set(keys) | set(numbers)
    require(required.issubset(frame), f"{path}: missing columns {required - set(frame)}")
    found = set(frame[list(keys)].itertuples(index=False, name=None))
    require(len(frame) == len(found) and found == set(expected),
            f"{path}: missing, duplicated or unexpected row keys for {keys}")
    require(np.isfinite(frame[list(numbers)].to_numpy(dtype=float)).all(),
            f"{path}: invalid numeric values in {numbers}")
    return frame.set_index(list(keys)).sort_index()


def load_evidence():
    heat_qa = pd.read_csv(CORE / "Q2/core_validation.csv")
    heat_ids = sorted(heat_qa.loc[heat_qa.scenario.eq("H1"), "heat"].unique())
    require(len(heat_ids) == 10 and FIFTH in heat_ids, "Expected ten H1 heats including the fifth")
    read_table(CORE / "Q2/core_validation.csv", ("scenario", "heat"), ("n_rows",),
               list(product(SCENARIOS[:1], heat_ids)) + list(product(SCENARIOS[1:], [FIFTH])))
    axes = read_table(CORE / "Q2/candidate_axis_protocol.csv", ("scenario",),
                      ("duration_s", "n_observed"), ((s,) for s in SCENARIOS[1:]))
    require(axes.loc[list(SCENARIOS[1:]), "duration_s"].tolist() == [711, 740, 763, 740]
            and axes["n_observed"].eq(775).all(), "Unexpected H2 candidate-axis dimensions")
    dose = read_table(CORE / "Q2/relationships_summary.csv", ("scenario", "gas", "stage"),
                      ("channel_time_mean", "integral_per_oxygen"),
                      product(SCENARIOS, GASES, STAGES))

    w = pd.read_csv(V2 / "final_check/summary.csv")
    window_configs = ("w120", "main", "w240")
    windows = w[w.config.isin(window_configs)].set_index(["config", "gas"]).sort_index()
    require(windows.index.is_unique and set(windows.index) == set(product(window_configs, GASES))
            and np.isfinite(windows[[*TERTILES, "n"]].to_numpy(dtype=float)).all()
            and windows["n"].gt(0).all(), "Missing or invalid V2 nine-heat window summaries")
    lags = read_table(V2 / "h1_h2/long_window.csv", ("scenario", "gas"),
                      (*TERTILES, "n", "nonincreasing"), product(SCENARIOS, GASES))
    paired = read_table(V2 / "h1_h2/direct_stage.csv", ("scenario", "gas"),
                        ("paired_diff", "heats"), product(SCENARIOS, GASES))
    require(paired["heats"].between(1, len(heat_ids)).all() and lags["n"].gt(0).all(),
            "V2 has invalid support counts")
    for frame in (windows, lags):
        require(frame[list(TERTILES)].stack().between(0, 90).all(), "V2 peak outside search range")

    summaries, scores = load_q3(heat_ids)
    return dose, windows, lags, paired, summaries, scores


def load_q3(heat_ids):
    q3 = CORE / "Q3"
    combos = [(gas, family, step) for gas, family, step in product(GASES, FAMILIES, STEPS)
              if family != "persistence" or step != 0]
    qa = read_table(q3 / "independent_qa.csv", ("scenario",),
                    ("metric_rows", "clock_violations", "target_mismatches"),
                    ((s,) for s in SCENARIOS))
    require(qa.metric_rows.eq(len(heat_ids)*len(combos)).all()
            and qa[["clock_violations", "target_mismatches"]].eq(0).all().all(),
            "Q3 archive verification or fold totals failed")
    summaries, scores = {}, {}
    for scenario in SCENARIOS:
        folder = q3 / f"integrated_90_{scenario}"
        summary = read_table(folder / "summary.csv", ("gas", "family", "interval_s"),
                             ("macro_r2", "macro_rmse", "pooled_r2", "heats"), combos)
        folds = read_table(folder / "fold_metrics.csv", ("heat", "gas", "family", "interval_s"),
                           ("lead_s", "n", "r2", "rmse"),
                           ((h, *combo) for h in heat_ids for combo in combos))
        require(summary.heats.eq(len(heat_ids)).all() and folds["n"].gt(0).all(),
                f"{scenario}: expected ten scored heats and positive row counts")
        domain = folds.groupby(level=["heat", "gas"])[["lead_s", "n"]].nunique()
        require(domain.eq(1).all().all(), f"{scenario}: unmatched lead or row counts within fold")
        macro = folds.groupby(level=["gas", "family", "interval_s"])[["r2", "rmse"]].mean()
        require(np.allclose(macro, summary[["macro_r2", "macro_rmse"]], rtol=0, atol=1e-12),
                f"{scenario}: macro results disagree with fold scores")
        summaries[scenario], scores[scenario] = summary, folds
    return summaries, scores
def panel(ax, letter, title, axis="y"):
    ax.set_title(f"{letter}   {title}", loc="left", fontweight="bold", pad=9)
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=GRID, lw=0.7)
    ax.tick_params(length=3, color="#8293A2")


def scenario_plot(ax, x, y, i, *, line=False, zorder=None):
    return ax.plot(x, y, marker=MARKERS[i], ms=6 if i == 0 else 4.8,
                   ls="-" if line else "none", lw=1.8 if i == 0 else 1,
                   color=COLORS[i], mfc=COLORS[i] if i == 0 else "white",
                   mew=1.2, zorder=zorder)[0]


def scenario_legend(fig):
    handles = [Line2D([0], [0], color=color, marker=marker, ls="none", ms=5.5,
                      mfc=color if i == 0 else "white", label=label)
               for i, (label, color, marker) in enumerate(zip(LABELS, COLORS, MARKERS))]
    fig.legend(handles=handles, loc="outside lower center", ncols=3, frameon=False,
               fontsize=8.1, columnspacing=1.6, handletextpad=.5)


def title(fig, heading, context):
    fig.suptitle(heading + "\n" + context, fontsize=11.6, fontweight="semibold",
                 linespacing=1.45)


def dose_figure(dose, metric):
    is_ratio = metric == "integral_per_oxygen"
    ylabel = ("Channel integral per oxygen dose\n(channel units × s per m³ O₂)"
              if is_ratio else "Time-weighted mean (recorded channel units)")
    fig, axes = plt.subplots(1, 2, figsize=(9.1, 4.1), sharey=True, layout="constrained")
    title(fig, "Channel integral per unit oxygen dose" if is_ratio else "Channel response by oxygen dose",
          "Ten-heat means across four stages of shared cumulative net oxygen support")
    x = np.arange(4)
    offsets = np.array([0, -.21, -.08, .08, .21])
    for ax, gas, label, letter in zip(axes, GASES, GAS_LABELS, "AB"):
        panel(ax, letter, label)
        values = np.vstack([dose.loc[(scenario, gas), metric].to_numpy() for scenario in SCENARIOS])
        if is_ratio:
            ax.vlines(x, values[1:].min(axis=0), values[1:].max(axis=0),
                      lw=7, color="#D5E1E3", zorder=1, capstyle="round")
        for i in (1, 2, 3, 4, 0):
            scenario_plot(ax, x + offsets[i], values[i], i, line=i == 0, zorder=3+i*(i > 0))
        ax.set_xticks(x, ("0–25%", "25–50%", "50–75%", "75–100%"))
        ax.set(xlabel="Share of common oxygen support", ylim=(0, None), xlim=(-.45, 3.45))
    axes[0].set_ylabel(ylabel)
    scenario_legend(fig)
    if is_ratio:
        fig.legend(handles=[Line2D([0], [0], color="#D5E1E3", lw=5, label="H2 scenario min–max")],
                   loc="outside upper right", frameon=False, fontsize=8.2)
    return fig


def lag_figure(windows, lags, paired):
    fig, axes = plt.subplots(3, 2, figsize=(9.4, 8.1), layout="constrained")
    title(fig, "Q2.3 V2 apparent response lags",
          "The primary long-window estimator does not show a consistent decline with flow")
    paired_min = min(0, paired.paired_diff.min())
    paired_max = max(0, paired.paired_diff.max())
    for j, (gas, label) in enumerate(zip(GASES, GAS_LABELS)):
        ax = axes[0, j]
        panel(ax, "AB"[j], f"{label} | nine-heat window sensitivity")
        v = windows.loc[[("w120", gas), ("main", gas), ("w240", gas)], :]
        for key, color, marker, text in zip(TERTILES, COLORS[1:4], MARKERS[1:4],
                                            ("Low", "Middle", "High")):
            ax.plot([120, 180, 240], v[key], lw=1.4, marker=marker, ms=5.5,
                    color=color, label=text)
        ax.set_xticks([120, 180, 240])
        ax.set(xlabel="V2 window length (s)", ylabel="Median apparent lag (s)", ylim=(0, 90))
        ax.legend(loc="upper right", frameon=False, fontsize=7.8, ncols=3,
                  handletextpad=.35, columnspacing=.8)

        ax = axes[1, j]
        panel(ax, "CD"[j], f"{label} | 180 s across clock scenarios")
        for i, scenario in enumerate(SCENARIOS):
            values = lags.loc[(scenario, gas), list(TERTILES)].to_numpy()
            scenario_plot(ax, np.arange(3), values, i, line=True, zorder=5 if i == 0 else 3)
        ax.set_xticks(range(3), ("Low", "Middle", "High"))
        ax.set(xlabel="Window-mean lance flow tertile", ylabel="Median apparent lag (s)",
               ylim=(0, 90), xlim=(-.18, 2.18))

        ax = axes[2, j]
        panel(ax, "EF"[j], f"{label} | direct-stage matched heats", axis="x")
        ax.axvline(0, color="#91A2AE", lw=1, ls="--")
        for i, scenario in enumerate(SCENARIOS):
            row = paired.loc[(scenario, gas)]
            scenario_plot(ax, row.paired_diff, i, i)
            ax.annotate(f"n={int(row.heats)}", (row.paired_diff, i), xytext=(7, 0),
                        textcoords="offset points", va="center", fontsize=7.5)
        ax.set_yticks(range(5), ("H1", "R711", "R740", "R763", "C740"))
        ax.set(xlabel="Median within-heat low minus high lag (s)", xlim=(paired_min - 5, paired_max + 6),
               ylim=(4.5, -.5))
    scenario_legend(fig)
    return fig
def fold_performance(summaries, scores):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 5.3), sharex=True, sharey=True, layout="constrained")
    title(fig, "Held-out heat performance for integrated fusion",
          "5 s feedback | Training-fold lead | Detector targets ≥60 s | * Fifth heat")
    offsets = np.linspace(-.28, .28, len(SCENARIOS))
    for ax, gas, label, letter in zip(axes, GASES, GAS_LABELS, "AB"):
        panel(ax, letter, label, axis="x")
        profiles = [scores[s].xs((gas, "fusion", 5), level=("gas", "family", "interval_s"))
                    for s in SCENARIOS]
        labels = ["Macro mean", *profiles[0].index.tolist()]
        labels[labels.index(FIFTH)] += "  *"
        macro = [summaries[s].loc[(gas, "fusion", 5), "macro_r2"] for s in SCENARIOS]
        values = np.vstack([macro, np.column_stack([d.r2 for d in profiles])])
        y = np.arange(len(labels))
        ax.axhspan(-.5, .5, color="#EAF1F4", zorder=0)
        ax.axhline(.5, lw=.7, color="#B5C7D0")
        ax.axvline(1, color="#A8B7C1", lw=.7)
        ax.hlines(y, values.min(axis=1), values.max(axis=1), color="#C1CED6", linewidth=1.25)
        for i in range(len(SCENARIOS)):
            scenario_plot(ax, values[:, i], y + offsets[i], i, zorder=4)
        ax.set_yticks(y, labels)
        ax.set(xlabel="Held-out R² (macro row is an equal-heat mean)", ylim=(len(labels)-.5, -.5))
        ax.tick_params(axis="y", length=0)
    axes[0].set_xlim(right=1.008)
    scenario_legend(fig)
    return fig


def component_comparison(summaries):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.4), sharex=True, sharey=True, layout="constrained")
    title(fig, "Model component comparison",
          "Matched target rows and leads within each heat and scenario | 5 s feedback")
    y = np.arange(len(FAMILIES))
    offsets = np.linspace(-.27, .27, len(SCENARIOS))
    names = ("Full fusion", "Initial spectrum prior", "Process only", "Ongoing spectra", "Persistence")
    for ax, gas, label, letter in zip(axes, GASES, GAS_LABELS, "AB"):
        panel(ax, letter, label, axis="x")
        values = np.array([[summaries[s].loc[(gas, f, 5), "macro_r2"] for s in SCENARIOS]
                           for f in FAMILIES])
        ax.hlines(y, values.min(axis=1), values.max(axis=1), color="#C1CED6", linewidth=1.25)
        for i in range(len(SCENARIOS)):
            scenario_plot(ax, values[:, i], y + offsets[i], i, zorder=4)
        ax.axvline(1, color="#A8B7C1", lw=.7)
        ax.set_yticks(y, names)
        ax.set(xlabel="Macro R² across 10 held-out heats", ylim=(len(y)-.5, -.5))
        ax.tick_params(axis="y", length=0)
    axes[0].set_xlim(right=1.008)
    scenario_legend(fig)
    return fig


def feedback_sensitivity(summaries):
    fig, axes = plt.subplots(2, 2, figsize=(9.1, 6.45), layout="constrained")
    title(fig, "Integrated fusion under different feedback schedules",
          "10-heat means | Model variant and feedback gain selected inside each training fold")
    metrics = (("macro_r2", "Macro R²"), ("macro_rmse", "Macro RMSE (recorded channel units)"))
    axes[0, 1].sharey(axes[0, 0])
    for i, (metric, ylabel) in enumerate(metrics):
        for j, (gas, label) in enumerate(zip(GASES, GAS_LABELS)):
            ax = axes[i, j]
            panel(ax, "ABCD"[i*2+j], f"{label} | {ylabel.split(' (')[0]}")
            for k in (*range(1, len(SCENARIOS)), 0):
                s = SCENARIOS[k]
                values = [summaries[s].loc[(gas, "fusion", step), metric] for step in STEPS]
                scenario_plot(ax, np.arange(3), values, k, line=True, zorder=5 if k == 0 else 3)
            ax.set_xticks(range(3), ("Off", "5 s", "15 s"))
            ax.set(ylabel=ylabel, xlim=(-.25, 2.25))
            if i == 1:
                ax.set(xlabel="Scheduled analyzer feedback interval")
    scenario_legend(fig)
    return fig


def save(fig, output, name):
    for suffix in ("pdf", "svg", "png"):
        metadata = {"pdf": {"CreationDate": None}, "svg": {"Date": None}, "png": {}}[suffix]
        fig.savefig(output / f"{name}.{suffix}", dpi=300, metadata=metadata)
    plt.close(fig)
def model_framework():
    """Show model fitting, available inputs, and target times using the archived code."""
    fig, ax = plt.subplots(figsize=(11.4, 7.25))
    fig.subplots_adjust(left=.03, right=.975, top=.96, bottom=.045)
    ax.set(xlim=(0, 12), ylim=(0, 8.2))
    ax.axis("off")

    def box(x, y, width, height, heading, detail, fill="#F3F7FA", edge="#B5C5CF"):
        ax.add_patch(FancyBboxPatch((x, y), width, height, boxstyle="round,pad=0.035,rounding_size=.1",
                                    facecolor=fill, edgecolor=edge, lw=1, zorder=2))
        ax.text(x+.14, y+height-.18, heading, ha="left", va="top", weight="semibold",
                fontsize=9.4, zorder=3)
        ax.text(x+.14, y+height-.45, detail, ha="left", va="top", fontsize=8.25,
                linespacing=1.26, zorder=3)

    def arrow(a, b, *, color="#5D7686", style="-", bend="arc3"):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10,
                                    connectionstyle=bend, lw=1.2, color=color, linestyle=style,
                                    shrinkA=1, shrinkB=2, zorder=4))

    ax.text(.1, 8.08, "Integrated forecast model and information boundary", fontsize=15.5,
            weight="semibold", va="top")
    ax.text(.1, 7.66, "Nested leave-one-heat-out validation on ten converter heats",
            color="#536777", fontsize=9.8, va="top")

    ax.text(.1, 7.08, "A   TRAINING FOLDS", weight="bold", color=COLORS[0])
    box(.1, 5.85, 3.28, .96, "Nine training heats per outer fold",
        "Archived spectra, oxygen and gas targets")
    box(3.79, 5.85, 3.51, .96, "Effective lead by gas and fold",
        "Rounded median of training lag peaks\nfrom 90 s input windows")
    box(7.71, 5.85, 4.18, .96, "Fit and select within training",
        "Shared dose curves, ridge and heat experts.\nInner leave-one-heat-out selects variant and gain.")
    arrow((3.38, 6.34), (3.79, 6.34))
    arrow((7.3, 6.34), (7.71, 6.34))
    ax.plot([.1, 11.89], [5.57, 5.57], color=GRID, lw=1)
    ax.text(.1, 5.31, "B   HELD-OUT HEAT AT PUBLICATION TIME t", weight="bold", color=COLORS[0])

    box(.1, 3.95, 3.7, 1.06, "Flame spectra through t",
        "One-sided repair and wavelength bands.\nTrailing band and contrast features.")
    box(.1, 2.83, 3.7, .91, "Initial spectrum",
        "First-frame bands and startup oxygen\nfor curve adaptation.")
    box(.1, 1.54, 3.7, 1.08, "Oxygen record through t",
        "Trailing nonnegative spline and dose features.\nNo end-of-heat dose in the feature vector.")
    box(4.47, 3.14, 2.87, 1.06, "Base forecast",
        "Dose-aligned curve with optional\nridge residual, or a direct model.", fill="#E9F2F5")
    box(7.91, 3.14, 1.99, 1.06, "Residual update",
        "Apply selected gain\nwhen feedback exists.", fill="#E9F4F0")
    box(10.41, 3.14, 1.48, 1.06, "CO and CO₂",
        "Channels at\nfuture t + d.", fill="#E5EEF4")
    box(7.91, 1.54, 3.98, 1.08, "Analyzer feedback when enabled",
        "Latest scheduled observation at or before t.\nUse its residual against the base forecast.",
        fill="#EDF6F3", edge="#A9CBBF")
    for origin, sink in ((4.48, 3.9), (3.29, 3.62), (2.08, 3.33)):
        arrow((3.8, origin), (4.47, sink))
    arrow((7.34, 3.67), (7.91, 3.67))
    arrow((9.9, 3.67), (10.41, 3.67))
    arrow((8.91, 2.62), (8.91, 3.14), color=COLORS[1])
    arrow((7.27, 5.85), (6.57, 4.2), style="--")
    arrow((9.6, 5.85), (9.2, 4.2), style="--")

    ax.text(.1, 1.05, "C   SCORING CLOCK", weight="bold", color=COLORS[0])
    arrow((2.44, .91), (11.89, .91))
    for x, label in [(3.65, "Latest eligible\nanalyzer reading"),
                     (7.12, "Publication t"),
                     (10.52, "Detector target t + d")]:
        ax.plot([x], [.91], marker="o", ms=5, color=COLORS[0], zorder=5)
        ax.text(x, .71, label, ha="center", va="top", fontsize=8.8)
    ax.text(2.44, .02, "d is a forecast lead in the tested clock scenario. Scored detector times are ≥60 s.",
            fontsize=8.3, va="bottom", color="#536777")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    dose, windows, lags, paired, summaries, scores = load_evidence()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("q2_2_oxygen_dose_response", dose_figure, (dose, "channel_time_mean")),
        ("q2_2_stage_integral_per_oxygen", dose_figure, (dose, "integral_per_oxygen")),
        ("q2_3_v2_lag_sensitivity", lag_figure, (windows, lags, paired)),
        ("q3_model_framework", model_framework, ()),
        ("q3_heldout_performance", fold_performance, (summaries, scores)),
        ("q3_component_comparison", component_comparison, (summaries,)),
        ("q3_feedback_sensitivity", feedback_sensitivity, (summaries,)),
    ]
    for name, plot, inputs in jobs:
        save(plot(*inputs), args.output_dir, name)
    print(f"Generated {len(jobs)} figures in PDF, SVG and 300 DPI PNG: {args.output_dir}")


if __name__ == "__main__":
    main()
