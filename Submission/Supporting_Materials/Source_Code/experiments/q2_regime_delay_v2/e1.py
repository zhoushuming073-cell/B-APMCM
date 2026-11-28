"""E1 oxygen-only regime audit. Run from repository root; frozen inputs are read-only."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'Source_Code'))
from experiments.q2_instantaneous_flow.v4.run import fit_integral_bspline

def segment(y, penalty, minlen=10):
    n = len(y)
    c = np.r_[0., np.cumsum(y)]
    d = np.r_[0., np.cumsum(y*y)]
    f = np.full(n+1, np.inf)
    f[0] = -penalty
    prev = np.full(n+1, -1)
    for j in range(minlen, n+1):
        i = np.arange(j-minlen+1)
        v = f[i]+d[j]-d[i]-(c[j]-c[i])**2/(j-i)+penalty
        k = np.argmin(v)
        f[j], prev[j] = v[k], i[k]
    out = []
    j = n
    while j > 0:
        i = prev[j]
        assert i >= 0
        out.append((i,j))
        j = i
    return out[::-1]

def run(input_path, summary_path, out):
    df = pd.read_csv(input_path).sort_values(["attachment","row"])
    ref = pd.read_csv(summary_path)
    assert len(df)==13589 and df.heat.nunique()==10
    out.mkdir(parents=True, exist_ok=True)
    segs, profiles, qa = [], [], []
    fig, axs = plt.subplots(5,2,figsize=(14,14),layout="constrained")
    for k, d in df.groupby("attachment"):
        O = d.O.to_numpy(float)
        heat = d.heat.iloc[0]
        for scenario in (["H0","H1"] if k==5 else ["H0"]):
            dt = 1. if scenario=="H1" else .5
            t = (d.row.to_numpy(float)-1)*dt
            r = ref[(ref.heat==heat)&(ref.scenario==scenario)].iloc[0]
            q, _, success = fit_integral_bspline(O,t,float(r.selected_spacing_s),
                float(r.selected_penalty),np.ones(len(t),bool),irls_iter=2)
            error = abs(np.median(q)-r.flow_median_m3_s)
            assert success and error < 1e-6
            qa.append(dict(attachment=k,heat=heat,scenario=scenario,median_flow=np.median(q),
                           reference=r.flow_median_m3_s,abs_difference=error))
            n = int((t[-1]+dt)//2)
            y = np.array([q[(t>=2*i)&(t<2*i+2)].mean() for i in range(n)])
            for penalty in (4,8,16):
                for i,j in segment(y,penalty):
                    lo,hi = 2*i,2*j
                    take = (t>=lo)&(t<hi)
                    o,tt = O[take],t[take]
                    segs.append(dict(attachment=k,heat=heat,scenario=scenario,penalty=penalty,
                        start_s=lo,end_s=hi,duration_s=hi-lo,flow_median=np.median(q[take]),
                        flow_mean=np.mean(q[take]),flow_sd=np.std(q[take]),
                        raw_secant=(o[-1]-o[0])/(tt[-1]-tt[0])))
            profiles.append(pd.DataFrame(dict(attachment=k,heat=heat,scenario=scenario,
                time_s=t,flow=q,O=O,CO2=d.CO2,CO=d.CO)))
            if scenario=="H0":
                ax=axs.flat[k-1]
                ax.plot(t,q,lw=.9,label="Frozen spline flow")
                for r in segs:
                    if r["attachment"]==k and r["scenario"]==scenario and r["penalty"]==8:
                        ax.hlines(r["flow_mean"],r["start_s"],r["end_s"],color="tab:orange",lw=2)
                        ax.axvline(r["start_s"],color="gray",lw=.5,alpha=.5)
                ax.set(title=f"Heat {k} | {heat}"+(" (clock disputed)" if k==5 else ""),
                       xlabel="Nominal time (s)",ylabel="Oxygen flow (m³/s)")
                ax.grid(alpha=.2)
    fig.suptitle("E1: oxygen-only change points | H0, 2 s bins, 20 s minimum, penalty 8",fontsize=16)
    fig.savefig(out/"flow_regimes.png",dpi=160)
    plt.close(fig)
    s=pd.DataFrame(segs)
    s.to_csv(out/"regimes.csv",index=False)
    pd.concat(profiles).to_csv(out/"profiles.csv",index=False)
    pd.DataFrame(qa).to_csv(out/"qa.csv",index=False)
    events=[]
    for k,d in s[(s.scenario=="H0")&(s.attachment!=5)&(s.penalty==8)].groupby("attachment"):
        d=d.reset_index(drop=True)
        for i in range(1,len(d)):
            l,r=d.iloc[i-1],d.iloc[i]
            events.append(dict(heat=k,time=r.start_s,old=l.flow_mean,new=r.flow_mean,
                change=r.flow_mean-l.flow_mean,pre_duration=l.duration_s,post_duration=r.duration_s))
    pd.DataFrame(events).to_csv(out/"events.csv",index=False)
    print(s[s.penalty==8].round(3).to_string(index=False))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"data/interim/extracted/process.csv")
    p.add_argument("--summary",type=Path,default=ROOT/"Results/Q2/instantaneous_flow/v4/flow_summary.csv")
    p.add_argument("--out",type=Path,default=ROOT/"Results/Q2/regime_delay_v2/e1/rerun")
    a=p.parse_args()
    run(a.input,a.summary,a.out)
