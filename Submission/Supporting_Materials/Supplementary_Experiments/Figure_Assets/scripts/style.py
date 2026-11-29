"""Unified publication-grade Matplotlib styling and export helpers for APMCM Problem B."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Cohesive academic palette (colorblind-safe, high print & screen contrast)
PALETTE = {
    "navy": "#0B3C5D",
    "blue": "#1D6996",
    "sky": "#38A6A5",
    "teal": "#0F8554",
    "amber": "#E17C05",
    "coral": "#CC503E",
    "red": "#A51C30",
    "plum": "#5F4690",
    "slate": "#4A5568",
    "gray": "#7F8C8D",
    "lightgray": "#D9E2EC",
    "bg_soft": "#F7FAFC",
}

HEAT_COLORS = [
    "#0B3C5D", "#1D6996", "#38A6A5", "#0F8554", "#CC503E",
    "#E17C05", "#5F4690", "#2F855A", "#8B5CF6", "#64748B",
]


def apply_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.titlesize": 9.3,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.5,
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 7.6,
        "figure.titlesize": 11.0,
        "figure.titleweight": "bold",
        "axes.edgecolor": "#334E68",
        "axes.linewidth": 0.75,
        "axes.grid": True,
        "grid.color": "#CBD5E0",
        "grid.alpha": 0.40,
        "grid.linewidth": 0.55,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.05,
    })


def clean_ax(ax, grid_axis: str = "both") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis == "none":
        ax.grid(False)
    else:
        ax.grid(True, axis=grid_axis, alpha=0.38, linewidth=0.55)


def panel_label(ax, letter: str, title: str = "", x: float = 0.0, y: float = 1.05) -> None:
    txt = f"{letter}   {title}" if title else letter
    ax.text(
        x, y, txt, transform=ax.transAxes,
        fontsize=9.1, fontweight="bold", color="#102A43",
        va="bottom", ha="left",
    )


def save_dual(fig, fig_dir: Path, stem: str, dpi: int = 240) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_dir / f"{stem}.pdf", dpi=dpi)
    fig.savefig(fig_dir / f"{stem}.svg", dpi=dpi)
    plt.close(fig)
