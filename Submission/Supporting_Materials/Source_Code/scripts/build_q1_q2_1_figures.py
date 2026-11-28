#!/usr/bin/env python3
"""Build Q1 anomaly/saturation and Q2.1 process-channel appendix figures.

The script reads committed, processed source tables only. It never edits raw data.
Q2.1 gas-channel smoothing is shown for the nine non-fifth heats; the fifth heat
is raw-only until the H1/H2 downstream recomputation is complete.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from scipy.interpolate import PchipInterpolator

HEAT_ORDER = [
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
]
FIFTH_HEAT = "6C02057"
COLORS = {
    "navy": "#24476B", "blue": "#4C78A8", "teal": "#59A14F",
    "cyan": "#72B7B2", "orange": "#F28E2B", "red": "#E15759",
    "grey": "#9AA5B1", "grid": "#DCE3EA",
}


def fit_k2(time_s: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Fit 2-second local means at 2-second knots with shape-preserving PCHIP."""
    knots = np.unique(np.r_[time_s[0], np.arange(time_s[0] + 2.0, time_s[-1], 2.0), time_s[-1]])
    centers = [float(time_s[0])]
    means = [float(values[0])]
    for knot in knots[1:-1]:
        mask = np.abs(time_s - knot) <= 1.0
        if mask.sum() >= 2:
            centers.append(float(time_s[mask].mean()))
            means.append(float(values[mask].mean()))
    centers.append(float(time_s[-1]))
    means.append(float(values[-1]))
    return PchipInterpolator(centers, means, extrapolate=False)(time_s)


def style_axes(ax):
    """Apply a restrained, consistent figure style."""
    ax.grid(True, color=COLORS["grid"], linewidth=0.65)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8, colors="#475569")


def build_q1(root: Path, out: Path):
    """Plot frozen ten-heat anomaly and saturation audit counts."""
    summary = pd.read_csv(root / "Submission/Supporting_Materials/Results/Q1/finalization/q1_full_reconstruction_summary.csv")
    summary = summary.set_index("heat").loc[HEAT_ORDER].reset_index()
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.6), constrained_layout=True)
    x = np.arange(len(summary))
    axes[0].bar(x, summary["screen_candidates"], color=COLORS["blue"])
    axes[0].set_title("A. Anomaly candidates screened")
    axes[0].set_ylabel("Candidate points")
    axes[1].bar(x, summary["approved_anomaly_repairs"], color=COLORS["teal"])
    axes[1].set_title("B. Approved anomaly repairs")
    axes[1].set_ylabel("Approved points")
    axes[2].bar(x, summary["saturation_template_below_ceiling"], color=COLORS["cyan"], label="Template below ceiling")
    axes[2].bar(x, summary["saturation_template_above_ceiling"],
                bottom=summary["saturation_template_below_ceiling"],
                color=COLORS["orange"], label="Template above ceiling")
    base = summary["saturation_template_below_ceiling"] + summary["saturation_template_above_ceiling"]
    axes[2].bar(x, summary["saturation_unresolved"], bottom=base,
                color=COLORS["red"], label="Unresolved")
    axes[2].set_title("C. Saturation disposition")
    axes[2].set_ylabel("Saturated observations")
    axes[2].legend(fontsize=7, frameon=False)
    for ax in axes:
        ax.set_xticks(x, summary["heat"], rotation=45, ha="right")
        style_axes(ax)
    fig.suptitle("Q1 | Anomaly Screening and Saturation Audit", fontsize=16, fontweight="bold")
    fig.text(0.01, -0.02,
             "Screening candidates are not confirmed sensor faults. Saturation repairs use temporal templates; unresolved points remain uncorrected.",
             fontsize=8, color="#64748B")
    fig.savefig(out / "q1_anomaly_saturation_summary.pdf", bbox_inches="tight")
    fig.savefig(out / "q1_anomaly_saturation_summary.svg", bbox_inches="tight")
    plt.close(fig)


def build_q2_1(root: Path, out: Path):
    """Create one 2x2 appendix page per heat and a combined ten-page PDF."""
    data = pd.read_csv(root / "data/interim/extracted/process.csv")
    data["heat"] = data["heat"].astype(str)
    with PdfPages(out / "q2_1_raw_reconstruction_all_heats.pdf") as pdf:
        for heat in HEAT_ORDER:
            d = data.loc[data["heat"] == heat].sort_values("row").copy()
            if d.empty:
                raise ValueError(f"Missing process rows for {heat}")
            row = d["row"].to_numpy(float)
            oxygen = d["O"].to_numpy(float)
            delta_oxygen = np.r_[np.nan, np.diff(oxygen)]
            co2 = d["CO2"].to_numpy(float)
            co = d["CO"].to_numpy(float)
            fig, axes = plt.subplots(2, 2, figsize=(11.7, 8.3), constrained_layout=True)
            axes = axes.ravel()
            axes[0].plot(row, oxygen, color=COLORS["navy"], linewidth=1.1)
            axes[0].set_title("A. Cumulative oxygen counter")
            axes[0].set_ylabel("Native counter value")
            axes[1].plot(row, delta_oxygen, color=COLORS["orange"], linewidth=0.9)
            axes[1].set_title("B. Oxygen increment per row")
            axes[1].set_ylabel("Native unit / row")
            axes[2].plot(row, co2, color=COLORS["grey"], linewidth=0.7, alpha=0.75, label="Raw")
            axes[3].plot(row, co, color=COLORS["grey"], linewidth=0.7, alpha=0.75, label="Raw")
            if heat != FIFTH_HEAT:
                time_s = (row - 1.0) * 0.5
                axes[2].plot(row, fit_k2(time_s, co2), color=COLORS["blue"], linewidth=1.7, label="K2")
                axes[3].plot(row, fit_k2(time_s, co), color=COLORS["blue"], linewidth=1.7, label="K2")
            else:
                for ax in (axes[2], axes[3]):
                    ax.text(0.98, 0.96, "RAW ONLY: H1/H2 RECOMPUTATION PENDING",
                            transform=ax.transAxes, ha="right", va="top", fontsize=7,
                            color="#8A4B08",
                            bbox={"boxstyle": "round", "facecolor": "#FFF3E0", "edgecolor": "#F3C27A"})
            axes[2].set_title("C. CO2 recorded channel")
            axes[2].set_ylabel("Native recorded unit")
            axes[3].set_title("D. CO recorded channel")
            axes[3].set_ylabel("Native recorded unit")
            for ax in axes:
                ax.set_xlabel("Sample row")
                style_axes(ax)
                if ax in (axes[2], axes[3]):
                    ax.legend(frameon=False, fontsize=7)
            fig.suptitle(f"Q2.1 | Raw and Smoothed Process Channels - Heat {heat}",
                         fontsize=14, fontweight="bold")
            note = ("Heat 6C02057 is raw-only; no timebase-dependent smoother is presented. "
                    if heat == FIFTH_HEAT else
                    "K2 overlay uses the 0.5-s/row assumption for this non-fifth heat. ")
            fig.text(0.01, -0.025,
                     note + "CO/CO2 fields have concentration-versus-flow ambiguity; no verified m3/s or absolute-emission interpretation is assigned.",
                     fontsize=7, color="#64748B")
            pdf.savefig(fig, bbox_inches="tight")
            fig.savefig(out / f"q2_1_raw_reconstruction_{heat}.svg", bbox_inches="tight")
            plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Build Q1 and Q2.1 appendix figures.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    root = args.root.resolve()
    out = (args.out or root / "Submission/Supporting_Materials/Figures/appendix").resolve()
    out.mkdir(parents=True, exist_ok=True)
    build_q1(root, out)
    build_q2_1(root, out)
    print(f"Figures written to: {out}")


if __name__ == "__main__":
    main()
