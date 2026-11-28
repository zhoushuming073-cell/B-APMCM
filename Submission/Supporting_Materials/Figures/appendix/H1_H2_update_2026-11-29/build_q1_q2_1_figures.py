#!/usr/bin/env python3
"""Regenerate the Q1 and Q2.1 H1/H2 appendix figures.

Expected input:
  <repo-root>/data/raw/official/Data.zip
  (or pass --data-zip PATH)

Dependencies: pandas, matplotlib, scipy, pyxlsb.
The script extracts the ten XLSB workbooks to a temporary directory and writes
all figures beside this script. It never modifies the source workbook.

Q1 audit counts are loaded from q1_audit_counts.csv. They are frozen native-grid
counts transcribed from the project's prior audit ledger; this script does not
re-run the spectral anomaly/saturation detection pipeline.
"""
from __future__ import annotations

import argparse
import re
import tempfile
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from scipy.interpolate import PchipInterpolator

HEAT_ORDER = [
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
]
COLORS = {
    "navy": "#24476B", "blue": "#4C78A8", "teal": "#59A14F",
    "cyan": "#72B7B2", "orange": "#F28E2B", "red": "#E15759",
    "grey": "#9AA5B1", "grid": "#DCE3EA",
}
plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 11, "axes.labelsize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.spines.top": False, "axes.spines.right": False,
})


def style_axis(ax):
    ax.grid(True, color=COLORS["grid"], linewidth=0.7)
    ax.set_axisbelow(True)


def load_q1_counts(output_dir: Path) -> pd.DataFrame:
    counts = pd.read_csv(output_dir / "q1_audit_counts.csv")
    if counts["heat"].tolist() != HEAT_ORDER:
        raise ValueError("q1_audit_counts.csv heat order/content does not match HEAT_ORDER")
    return counts


def extract_workbooks(data_zip: Path, temp_dir: Path) -> list[Path]:
    with zipfile.ZipFile(data_zip) as archive:
        archive.extractall(temp_dir)
    files = list(Path(temp_dir).rglob("Attachment *.xlsb"))
    files.sort(key=lambda p: int(re.search(r"Attachment (\d+)", p.name).group(1)))
    if len(files) != 10:
        raise ValueError(f"Expected 10 XLSB workbooks; found {len(files)} in {data_zip}")
    return files


def load_process_channels(workbook: Path) -> pd.DataFrame:
    # Source layout: sequence, 2,047 spectral channels, then oxygen, CO2 and CO.
    frame = pd.read_excel(
        workbook, engine="pyxlsb", usecols=[0, 2048, 2049, 2050]
    )
    frame.columns = ["Sequence", "cumulative_oxygen", "CO2_channel", "CO_channel"]
    return frame


def k2_smoother(x_seconds: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Two-second local-mean knots followed by shape-preserving PCHIP."""
    x = np.asarray(x_seconds, dtype=float)
    y = np.asarray(values, dtype=float)
    if len(x) < 2:
        return y.copy()
    knots = np.r_[x[0], np.arange(x[0] + 2.0, x[-1], 2.0), x[-1]]
    centers, means = [x[0]], [y[0]]
    for knot in knots[1:-1]:
        mask = np.abs(x - knot) <= 1.0
        if mask.sum() >= 2:
            centers.append(float(x[mask].mean()))
            means.append(float(y[mask].mean()))
    centers.append(x[-1])
    means.append(y[-1])
    return PchipInterpolator(np.asarray(centers), np.asarray(means), extrapolate=False)(x)


def downsample(x: np.ndarray, y: np.ndarray, max_points: int = 400):
    if len(x) <= max_points:
        return x, y
    idx = np.linspace(0, len(x) - 1, max_points).astype(int)
    return x[idx], y[idx]


def build_q1(output_dir: Path, counts: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.8), constrained_layout=True)
    x = np.arange(len(counts))
    axes[0].bar(x, counts["screen_candidates"], color=COLORS["blue"])
    axes[0].set_title("A. Screened anomaly candidates")
    axes[0].set_ylabel("Count")
    axes[1].bar(x, counts["approved_anomaly_repairs"], color=COLORS["teal"])
    axes[1].set_title("B. Approved anomaly repairs")
    axes[1].set_ylabel("Count")
    axes[2].bar(x, counts["template_below_ceiling"], color=COLORS["cyan"], label="Template below ceiling")
    axes[2].bar(
        x, counts["template_above_ceiling"],
        bottom=counts["template_below_ceiling"],
        color=COLORS["orange"], label="Template above ceiling",
    )
    base = counts["template_below_ceiling"] + counts["template_above_ceiling"]
    axes[2].bar(x, counts["unresolved"], bottom=base, color=COLORS["red"], label="Unresolved")
    axes[2].set_title("C. Saturation disposition")
    axes[2].set_ylabel("Count")
    axes[2].legend(frameon=False, loc="upper left")
    for ax in axes:
        style_axis(ax)
        ax.set_xticks(x)
        ax.set_xticklabels(counts["heat"], rotation=45, ha="right")
    total_screen = int(counts["screen_candidates"].sum())
    total_repairs = int(counts["approved_anomaly_repairs"].sum())
    total_sat = int(counts["saturation_points"].sum())
    total_unresolved = int(counts["unresolved"].sum())
    fig.suptitle("Q1 | Native-grid anomaly screening and saturation audit", fontsize=16, fontweight="bold")
    fig.text(
        0.01, -0.03,
        f"Frozen counts: {total_screen:,} screened candidates, {total_repairs:,} approved repairs, "
        f"{total_sat:,} saturated observations, {total_unresolved:,} unresolved. "
        "Native frame-wavelength counts are invariant to the fifth-heat H1/H2 timebase policy.",
        fontsize=8, color="#64748B",
    )
    fig.savefig(output_dir / "q1_anomaly_saturation_summary.pdf", bbox_inches="tight")
    fig.savefig(output_dir / "q1_anomaly_saturation_summary.svg", bbox_inches="tight")
    plt.close(fig)


def make_q21_page(frame: pd.DataFrame, heat: str, scenario: str):
    seq = frame["Sequence"].to_numpy(dtype=float)
    oxygen = frame["cumulative_oxygen"].to_numpy(dtype=float)
    co2 = frame["CO2_channel"].to_numpy(dtype=float)
    co = frame["CO_channel"].to_numpy(dtype=float)

    if scenario == "H1_nonfifth":
        x = (seq - 1.0) * 0.5
        x_label = "Elapsed time (s)"
        subtitle = "Non-fifth heats use the undisputed 0.5-s/row clock."
        note = "CO and CO2 remain in native recorded units; concentration-versus-flow semantics remain unresolved."
        tag, smooth = "0.5-s/row clock", True
        oxygen_proxy = np.r_[np.nan, np.diff(oxygen) / 0.5]
    elif scenario == "H1_fifth":
        x = (seq - 1.0) * 1.0
        x_label = "Elapsed time under H1 (s)"
        subtitle = "H1 assumes the fifth heat is approximately 1 s per recorded row."
        note = "Scenario-specific fifth-heat page. Gas channels are shown in native recorded units."
        tag, smooth = "H1: ~1 s/row", True
        oxygen_proxy = np.r_[np.nan, np.diff(oxygen)]
    elif scenario == "H2_fifth":
        x = seq
        x_label = "Observed row index under H2"
        subtitle = "H2 treats the fifth heat as an approximately 0.5-s process with irregular missing records."
        note = "Missing-record locations are not uniquely identified; no second-based smoother is imposed under H2."
        tag, smooth = "H2: 0.5-s latent sampling + irregular missingness", False
        oxygen_proxy = np.r_[np.nan, np.diff(oxygen)]
    else:
        raise ValueError(f"Unknown scenario: {scenario}")

    fig, axes = plt.subplots(2, 2, figsize=(11.7, 8.3), constrained_layout=True)
    ax = axes.ravel()
    xx, yy = downsample(x, oxygen)
    ax[0].plot(xx, yy, color=COLORS["navy"], linewidth=1.2)
    ax[0].set_title("A. Cumulative oxygen counter")
    ax[0].set_ylabel("Recorded cumulative oxygen")
    style_axis(ax[0])

    valid = np.isfinite(oxygen_proxy)
    xx, yy = downsample(x[valid], oxygen_proxy[valid])
    ax[1].plot(xx, yy, color=COLORS["orange"], linewidth=0.9)
    ax[1].set_title("B. Oxygen-increment proxy")
    ax[1].set_ylabel("Native O unit / " + ("s" if scenario != "H2_fifth" else "observed row"))
    style_axis(ax[1])

    for axis, values, title in (
        (ax[2], co2, "C. CO2 recorded channel"),
        (ax[3], co, "D. CO recorded channel"),
    ):
        xx, yy = downsample(x, values)
        axis.plot(xx, yy, color=COLORS["grey"], linewidth=0.8, alpha=0.8, label="Raw")
        if smooth:
            fit = k2_smoother(x, values)
            xx, yy = downsample(x, fit)
            axis.plot(xx, yy, color=COLORS["blue"], linewidth=1.8, label="K2 smoother")
        else:
            axis.text(
                0.98, 0.96, "No unique second-based smoother under H2",
                transform=axis.transAxes, ha="right", va="top", fontsize=7,
                color="#8A4B08",
                bbox=dict(boxstyle="round", facecolor="#FFF3E0", edgecolor="#F3C27A"),
            )
        axis.set_title(title)
        axis.set_ylabel("Native recorded unit")
        style_axis(axis)
        axis.legend(frameon=False, loc="upper left")

    for axis in ax:
        axis.set_xlabel(x_label)
    title = f"Q2.1 | Process-channel diagnostics - Heat {heat}"
    if heat == "6C02057":
        title += " (H1)" if scenario == "H1_fifth" else " (H2)"
    fig.suptitle(title, fontsize=14, fontweight="bold")
    fig.text(0.01, 0.985, subtitle, ha="left", va="top", fontsize=8.5, color="#64748B")
    fig.text(
        0.99, 0.985, tag, ha="right", va="top", fontsize=8, color="#8A4B08",
        bbox=dict(boxstyle="round", facecolor="#FFF3E0", edgecolor="#F3C27A"),
    )
    fig.text(0.01, -0.025, note, fontsize=7.4, color="#64748B")
    return fig


def build_q21(output_dir: Path, frames: dict[str, pd.DataFrame]) -> None:
    with PdfPages(output_dir / "q2_1_raw_reconstruction_all_heats.pdf") as pdf:
        for heat in HEAT_ORDER:
            scenarios = [("H1_fifth", "H1"), ("H2_fifth", "H2")] if heat == "6C02057" else [("H1_nonfifth", None)]
            for scenario, suffix in scenarios:
                fig = make_q21_page(frames[heat], heat, scenario)
                stem = f"q2_1_raw_reconstruction_{heat}_{suffix}" if suffix else f"q2_1_raw_reconstruction_{heat}"
                fig.savefig(output_dir / f"{stem}.svg", bbox_inches="tight")
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-zip", type=Path, default=None, help="Path to official Data.zip")
    args = parser.parse_args()
    output_dir = Path(__file__).resolve().parent
    repo_root = output_dir.parents[4]
    data_zip = args.data_zip or (repo_root / "data" / "raw" / "official" / "Data.zip")
    if not data_zip.exists():
        raise FileNotFoundError(f"Data.zip not found: {data_zip}. Pass --data-zip explicitly.")

    counts = load_q1_counts(output_dir)
    with tempfile.TemporaryDirectory(prefix="apmcm_h1_h2_") as tmp:
        workbooks = extract_workbooks(data_zip, Path(tmp))
        frames = {}
        for workbook in workbooks:
            match = re.search(r"Heat No\. ([^.]+)\.xlsb", workbook.name)
            if not match:
                raise ValueError(f"Cannot parse heat number from {workbook.name}")
            heat = match.group(1)
            frames[heat] = load_process_channels(workbook)
        if set(frames) != set(HEAT_ORDER):
            raise ValueError(f"Unexpected heat set: {sorted(frames)}")
        build_q1(output_dir, counts)
        build_q21(output_dir, frames)
    print(f"Figures regenerated in: {output_dir}")


if __name__ == "__main__":
    main()
