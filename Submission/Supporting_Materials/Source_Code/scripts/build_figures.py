"""Plot the archived V2 apparent-lag and semisynthetic validation panels."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Figures" / "Q2_3_V2"
RESULTS = ROOT / "Results"
COLORS = ["#176b85", "#b44a24"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "axes.labelcolor": "#23394a",
                     "axes.titlelocation": "left", "axes.titleweight": "bold"})

def save(fig, name, output):
    output.mkdir(parents=True, exist_ok=True)
    fig.savefig(output / (name + ".pdf"), bbox_inches="tight", pad_inches=.14,
                metadata={"Creator": "Matplotlib", "Author": "", "CreationDate": None})
    plt.close(fig)

def lags(output):
    """Selected V2 replay; do not re-create the superseded V1 plot."""
    root = RESULTS / "Delivery_Validation_H1_H2_Replay/Q2_3_V2/final_check"
    df = pd.read_csv(root / "summary.csv")
    sim = pd.read_csv(root / "simulation_summary.csv")
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.1), layout="constrained")
    for i, gas in enumerate(["CO", "CO2"]):
        z = df[(df.config == "main") & (df.gas == gas)]
        assert len(z) == 1
        axs[0].plot(range(3), z[["low", "mid", "high"]].iloc[0].to_numpy(),
                    "o-", color=COLORS[i], label=["CO", "CO₂"][i])
        z = sim[(sim.gas == gas) & (sim.snr == 1)].sort_values("true")
        axs[1].plot(z["true"], 100 * z["hit6"], "o-", color=COLORS[i])
    axs[0].set(xticks=range(3), xticklabels=["Low", "Middle", "High"],
               ylabel="Apparent lag (s)", xlabel="Lance flow tertile",
               title="A   V2, 9 heats, 180 s window", ylim=(0, 90))
    axs[1].set(xlabel="Injected delay (s)", ylabel="Recovery within ±6 s (%)",
               title="B   V2 semisynthetic, SNR = 1", ylim=(0, 100))
    axs[0].legend(frameon=False)
    for ax in axs:
        ax.grid(axis="y", alpha=.2)
    save(fig, "lag_identification_v2", output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v2-lags-only", action="store_true", help="Render the V2 plot (the default)")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    lags(args.output_dir)


if __name__ == "__main__":
    main()
