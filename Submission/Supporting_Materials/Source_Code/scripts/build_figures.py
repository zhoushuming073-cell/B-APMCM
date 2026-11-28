"""Plot archived estimates. Run from any directory with --curves FINAL_CURVES.csv."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Figures" / "paper"
RESULTS = ROOT / "Results"
COLORS = ["#176b85", "#b44a24"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "axes.labelcolor": "#23394a",
                     "axes.titlelocation": "left", "axes.titleweight": "bold"})

def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / (name + ".pdf"), bbox_inches="tight", pad_inches=.14,
                metadata={"Creator": "Matplotlib", "Author": "", "CreationDate": None})
    plt.close(fig)

def surfaces():
    ledger = pd.read_csv(RESULTS / "Q1/finalization/q1_full_reconstruction_summary.csv")
    for sheet in range(2):
        fig = plt.figure(figsize=(8.5, 10.2))
        for slot, row in enumerate(ledger.iloc[5*sheet:5*sheet+5].itertuples(), 1):
            with np.load(ROOT / f"Results/Q1/rerun/finalization/scenarios/{row.heat}_scenario.npz") as d:
                sat = d["saturated"]
                assert sat.sum() == row.saturation_points
                assert d["approved"].sum() == row.approved_anomaly_repairs
                z = d["scenario"].copy()
                z[sat] = np.maximum(z[sat], 65535)
                t = (d["seq"] - d["seq"][0]) * .5
                lam = d["wl"]
            ii = np.unique(np.r_[np.arange(0, len(t), 10),len(t)-1])
            jj = np.unique(np.r_[np.arange(0, len(lam), 8),len(lam)-1])
            xx, yy = np.meshgrid(t[ii], lam[jj], indexing="ij")
            ax=fig.add_subplot(3,2,slot, projection="3d")
            ax.plot_surface(xx, yy, z[np.ix_(ii,jj)]/1000, rstride=1, cstride=1,
                            cmap="viridis", norm=Normalize(0,70), linewidth=0, rasterized=True)
            a,b=np.where(sat)
            if len(a):
                ax.scatter(t[a],lam[b],z[a,b]/1000,s=.4,c="#b72e2e",alpha=.45,
                           depthshade=False,rasterized=True)
            ax.set(xlim=(0,800),ylim=(330,1040),zlim=(0, max(70,z.max()/1000)),
                   xticks=[0,400,800],yticks=[350,650,950],zticks=[0,30,60],
                   xlabel="Time (s)",ylabel="Wavelength (nm)",zlabel="Intensity / 1000")
            ax.tick_params(labelsize=7,pad=0)
            for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
                axis.label.set_size(8)
                axis.labelpad=0
            ax.set_title(f"{row.heat}   |   {row.n_time:,} frames",fontsize=10)
            ax.view_init(27,-55)
        ax=fig.add_subplot(3,2,6)
        ax.axis("off")
        ax.text(.05,.68,"Recorded intensity scale",weight="bold",transform=ax.transAxes)
        cb=fig.colorbar(ScalarMappable(norm=Normalize(0,70),cmap="viridis"),
                        cax=ax.inset_axes([.06,.43,.78,.08]),orientation="horizontal")
        cb.set_label("Intensity / 1000")
        ax.text(.06,.15,"Red points: recorded ceiling (65,535).",transform=ax.transAxes,fontsize=8)
        fig.subplots_adjust(hspace=.35,wspace=.20,bottom=.055,top=.965)
        save(fig,f"spectra_{sheet+1}")

def repair_example():
    with np.load(ROOT / "Results/Q1/rerun/finalization/scenarios/6B03205_scenario.npz") as a:
        raw, clean, mask = a["raw"], a["scenario"], a["approved"]
        change = np.where(mask, np.abs(np.log1p(raw)-np.log1p(clean)), -1)
        i,j = np.unravel_index(np.argmax(change),change.shape)
        wave = a["wl"]
        time = (a["seq"]-a["seq"][0])*.5
        region = slice(max(0,j-15),min(len(wave),j+16))
        frames = slice(max(0,i-8),min(len(time),i+9))
        fig,axes=plt.subplots(1,2,figsize=(8.2,2.9),layout="constrained")
        for ax,x,observed,fit in [(axes[0],wave[region],raw[i,region],clean[i,region]),
                                  (axes[1],time[frames],raw[frames,j],clean[frames,j])]:
            ax.plot(x,observed,"o-",ms=3,color=COLORS[1],label="Recorded")
            ax.plot(x,fit,".--",ms=4,color=COLORS[0],label="Repair scenario")
            ax.grid(axis="y",alpha=.2)
            ax.set_ylabel("Recorded intensity units")
        axes[0].set(xlabel="Wavelength (nm)",title=f"Frame at {time[i]:g} s")
        axes[1].set(xlabel="Time (s)",title=f"Channel at {wave[j]:.2f} nm")
        axes[0].legend(frameon=False,fontsize=8)
        save(fig,"repair_example")

def curves(path):
    data = pd.read_csv(path)
    data=data[data.scenario=="H0"]
    assert len(data)==13589 and data.heat.nunique()==10
    panels = [("oxygen_cumulative_fit_m3","Cumulative oxygen","Volume (m³)"),
              ("oxygen_flow_analytic_m3_s","Lance oxygen flow","Flow (m³/s)"),
              ("CO_flow_k2_m3_s","CO signal","Channel units"),
              ("CO2_flow_k2_m3_s","CO₂ signal","Channel units"),
              ("CO_cumulative_k2_m3","Integrated CO","Channel units × s"),
              ("CO2_cumulative_k2_m3","Integrated CO₂","Channel units × s")]
    fig,axes=plt.subplots(3,2,figsize=(8.4,7.2),sharex=True)
    for ax,(col,title,unit) in zip(axes.flat,panels):
        for i,(h,g) in enumerate(data.groupby("heat",sort=True)):
            ax.plot(g.time_s,g[col],label=h,color=plt.get_cmap("tab10")(i),
                    lw=1.5 if h=="6C02057" else .85,ls="--" if h=="6C02057" else "-")
        ax.set_title(title);ax.set_ylabel(unit);ax.grid(axis="y",alpha=.2)
    for ax in axes[-1]:ax.set_xlabel("Time since first recorded frame (s)")
    fig.subplots_adjust(top=.86,bottom=.085,left=.12,right=.98,hspace=.48,wspace=.32)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="upper center",
               bbox_to_anchor=(.5,.99),ncols=5,fontsize=8,frameon=False)
    save(fig,"process_curves")

def lags():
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
    save(fig, "lag_identification_v2")

def folds():
    df=pd.read_csv(RESULTS/"Q3/feedback_ablation/fold_r2.csv")
    fig,axes=plt.subplots(1,2,figsize=(8,3.9),sharey=True)
    for ax,gas in zip(axes,["CO","CO2"]):
        p=df[df.gas==gas].pivot(index="heat",columns="variant",values="r2")
        assert len(p)==10
        y=np.arange(10)
        a=p.retuned_no_feedback;b=p.fixed_5s_feedback
        ax.hlines(y,a,b,color="#98a7af");ax.scatter(a,y,color=COLORS[1],s=22,label="Without feedback")
        ax.scatter(b,y,color=COLORS[0],s=22,label="5 s feedback")
        ax.set(yticks=y,yticklabels=p.index,xlim=(.38,1.015),xlabel="Held-out heat R²",
               title=gas.replace("2","₂"))
        ax.grid(axis="x",alpha=.2)
    axes[0].invert_yaxis()
    fig.subplots_adjust(left=.10,right=.98,bottom=.24,top=.91,wspace=.15)
    fig.legend(*axes[1].get_legend_handles_labels(),loc="lower center",ncols=2,frameon=False)
    save(fig,"forecast_folds")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--curves",type=Path)
    parser.add_argument("--v2-lags-only", action="store_true", help="Build only the V2 lag figure")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    if args.output_dir is not None:
        OUT = args.output_dir
    elif args.v2_lags_only:
        OUT = ROOT / "Figures" / "Q2_3_V2"
    if args.v2_lags_only:
        lags()
        raise SystemExit(0)
    if args.curves is None:
        parser.error("--curves is required for the historical non-lag figures")
    surfaces()
    repair_example()
    curves(args.curves)
    lags()
    folds()
