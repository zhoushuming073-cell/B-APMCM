"""Partial delivery-code verification, not full repository reproduction.
Q2.1 numerical kernels transcribed from source snapshot bd75e80; fixed archived
H1 hyperparameters, four original CV blocks. H2 uses predeclared synthetic
candidate axes, not recovered times. No missing observations are invented.
"""
from pathlib import Path
import argparse,hashlib,json,platform
import numpy as np,pandas as pd,scipy
from scipy.interpolate import BSpline,PchipInterpolator
from scipy.optimize import lsq_linear
from scipy.integrate import trapezoid

ROOT=Path(__file__).resolve().parent
# exact core from experiments/q2_instantaneous_flow/v4/run.py (blob 27465607...)
def fit_integral_bspline(O, t, spacing_s, penalty, train_mask, irls_iter=2):
    O = np.asarray(O, dtype=float)
    t = np.asarray(t, dtype=float)
    train_mask = np.asarray(train_mask, dtype=bool)
    knots = np.r_[
        [t[0]] * 4,
        np.arange(t[0] + spacing_s, t[-1], spacing_s),
        [t[-1]] * 4,
    ]
    n_basis = len(knots) - 4
    basis = BSpline(knots, np.eye(n_basis), 3, extrapolate=False)
    B = np.asarray(basis(t))
    anti = basis.antiderivative()
    A = np.asarray(anti(t) - anti(t[0]))
    D2 = np.diff(np.eye(n_basis), n=2, axis=0)
    weights = np.ones(train_mask.sum())
    coef = np.zeros(n_basis)
    success = False
    for _ in range(irls_iter):
        X = np.vstack([
            A[train_mask] * np.sqrt(weights)[:, None],
            np.sqrt(penalty) * D2,
        ])
        y = np.r_[
            (O[train_mask] - O[0]) * np.sqrt(weights),
            np.zeros(len(D2)),
        ]
        fit = lsq_linear(X, y, bounds=(0, np.inf), max_iter=120)
        coef = fit.x
        success = bool(fit.success)
        residual = O[train_mask] - O[0] - A[train_mask] @ coef
        center = np.median(residual)
        scale = max(1.4826 * np.median(np.abs(residual - center)), 0.1)
        weights = np.minimum(
            1.0,
            1.345 * scale / np.maximum(np.abs(residual - center), 1e-9),
        )
    q = B @ coef
    O_hat = O[0] + A @ coef
    return q, O_hat, success

# core from q2_finalization/run.py (blob b7cf5b75...)
def fit_k2(t, y):
    t, y = np.asarray(t, float), np.asarray(y, float)
    knots = np.unique(np.r_[t[0], np.arange(t[0]+2.0, t[-1], 2.0), t[-1]])
    centers, means = [t[0]], [y[0]]
    for knot in knots[1:-1]:
        take = np.abs(t-knot) <= 1.0
        if take.sum() >= 2:
            centers.append(float(t[take].mean()))
            means.append(float(y[take].mean()))
    centers.append(t[-1]); means.append(y[-1])
    return PchipInterpolator(centers, np.maximum(means, 0), extrapolate=False)

# archived H1 parameters and full-CV MAE (four blocks), from flow_summary.csv
PARAMS={'6B03205':(20,1,1.8667317802861505),'6B03206':(5,10,2.877582868101522),'6B03270':(10,10,2.311742981080897),'6B03271':(5,10,2.3575950040114355),'6C02057':(10,10,4.001841666747076),'6C02058':(5,10,2.6208320672692405),'6C02059':(10,1,1.9876512784590465),'6C02060':(20,.1,2.2000006389244957),'6C02107':(10,100,1.978639000112457),'6C02108':(5,100,1.7677316838445156)}
H='6C02057'
# predeclared using B/C conditional duration range 710.68–763.02 s;
# three durations, random endpoint-retaining masks, plus short-cluster mask.
# Not a confidence interval or reconstruction; shared mask is an assumption.
SPECS=[('H2_random_711',711,20261128,'random'),('H2_random_740',740,20261129,'random'),('H2_random_763',763,20261130,'random'),('H2_shortcluster_740',740,20261131,'cluster')]
def axis(n,duration,seed,mode):
    rng=np.random.default_rng(seed);total=int(round(duration*2))+1
    if mode=='random': idx=np.r_[0,np.sort(rng.choice(np.arange(1,total-1),n-2,replace=False)),total-1]
    else:
        # distribute absent frames in contiguous runs, without looking at gas/O/spectra
        gaps=np.ones(n-1,dtype=int);remaining=total-n
        while remaining:
            k=int(rng.integers(n-1));a=min(remaining,int(rng.integers(2,5)));gaps[k]+=a;remaining-=a
        idx=np.r_[0,np.cumsum(gaps)]
    assert len(idx)==n and idx[-1]==total-1 and np.all(np.diff(idx)>0)
    return idx*.5

def fit_one(heat,d,t,scen):
    O=d.O.to_numpy(float);n=len(O);spacing,penalty,ref=PARAMS[heat]
    full=np.ones(n,bool);q,oh,ok=fit_integral_bspline(O,t,spacing,penalty,full)
    # Four held blocks identical to original full-CV rule; fixed hyperparameters.
    cv=[]
    for frac in (.12,.42,.57,.87):
        start=max(20,int(n*frac));end=min(n-20,start+16);hold=np.arange(start,end);mask=full.copy();mask[hold]=False
        _,pred,_=fit_integral_bspline(O,t,spacing,penalty,mask);cv.append(float(np.abs(pred[hold]-O[hold]).mean()))
    cv_mae=float(np.mean(cv));err=float(abs(trapezoid(q,t)-(oh[-1]-oh[0])))
    result=dict(scenario=scen,heat=heat,n_rows=n,duration_s=t[-1],gap_max_s=np.diff(t).max(),mean_oxygen_raw_m3_s=(O[-1]-O[0])/t[-1],flow_min=q.min(),flow_median=np.median(q),flow_mean_time_weighted=trapezoid(q,t)/t[-1],flow_p95=np.quantile(q,.95),cv_mae_m3=cv_mae,archived_h1_cv_mae=ref if scen=='H1' else None,cv_abs_diff=abs(cv_mae-ref) if scen=='H1' else None,observed_grid_mass_error_m3=err,pass_original_mass_gate=err<=.1,fit_success=ok,nonnegative=bool(np.min(q)>=-1e-10),monotone=bool(np.min(np.diff(oh))>=-1e-10))
    f=pd.DataFrame(dict(heat=heat,time_s=t,oxygen_cumulative_fit_m3=oh,oxygen_flow_analytic_m3_s=q))
    for gas in ['CO2','CO']:
        raw=d[gas].to_numpy(float);p=fit_k2(t,raw);y=p(t);E=p.antiderivative()(t)-p.antiderivative()(t[0]);tr=trapezoid(raw,t)
        result.update({gas+'_channel_integral':float(E[-1]),gas+'_raw_trapezoid':float(tr),gas+'_integral_difference_pct':float(100*(E[-1]/tr-1)),gas+'_reconstruction_mae_channel':float(np.abs(y-raw).mean())})
        f[gas+'_flow_k2_m3_s']=y;f[gas+'_cumulative_k2_m3']=E
    assert np.isfinite(f.select_dtypes('number')).all().all()
    return result,f

# Q2.3 historical primary Pearson window kernel from q2_relationship_study/run.py;
# no full V2 rerun, no synthetic significance claim.
def corr(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);x=x-x.mean();y=y-y.mean();den=np.sqrt(x@x*(y@y));return float(x@y/den) if den>0 else np.nan
def detrend(x):
    x=np.asarray(x,float);t=np.arange(len(x),dtype=float);X=np.column_stack([np.ones(len(x)),t]);return x-X@np.linalg.lstsq(X,x,rcond=None)[0]
def whiten(x,y):
    x=detrend(x);y=detrend(y);den=x[:-1]@x[:-1];phi=np.clip((x[:-1]@x[1:])/den if den>0 else 0.,-.98,.98);return x[1:]-phi*x[:-1],y[1:]-phi*y[:-1],float(phi)
def lag_rows(f,scen):
    t=f.time_s.to_numpy();q=f.oxygen_flow_analytic_m3_s.to_numpy();O=f.oxygen_cumulative_fit_m3.to_numpy();res=[]
    for win in [90,180]:
        nin=win//3;maxlag=win//6
        for start in np.arange(0,t[-1]-win+1e-8,win):
            grid=start+2*np.arange(win//2);xr=np.interp(grid[:nin],t,q)
            for gas in ['CO2','CO']:
                yr=np.interp(grid,t,f[gas+'_flow_k2_m3_s']);x,y,_=whiten(xr,yr)
                if np.std(x)<1e-9 or np.std(y)<1e-9:continue
                vals=[abs(corr(x,y[k:k+len(x)])) for k in range(maxlag+1)];k=int(np.nanargmax(vals))
                res.append(dict(scenario=scen,heat=f.heat.iloc[0],gas=gas,window_s=win,lag_s=2*k,boundary=k==maxlag,flow=xr.mean()))
    return res

def relationships(frames,scen):
    # same common dose support as Q2 relationship_tables; integrate actual elapsed
    # seconds for H2 stage average (not row-weighted). No physical emission claim.
    xmax=min(f.oxygen_cumulative_fit_m3.iloc[-1]-f.oxygen_cumulative_fit_m3.iloc[0] for f in frames.values());edges=np.linspace(0,xmax,5);rows=[]
    for heat,f in frames.items():
        t=f.time_s.to_numpy();O=f.oxygen_cumulative_fit_m3.to_numpy();x=O-O[0];keep=np.r_[True,np.diff(x)>1e-10];te=np.interp(edges,x[keep],t[keep])
        for gas in ['CO','CO2']:
            E=f[gas+'_cumulative_k2_m3'].to_numpy();ee=np.interp(te,t,E);flow=f[gas+'_flow_k2_m3_s'].to_numpy()
            for j in range(4):
                m=(t>=te[j])&(t<=te[j+1]);delta=ee[j+1]-ee[j];rows.append(dict(scenario=scen,heat=heat,gas=gas,stage=j+1,channel_time_mean=delta/(te[j+1]-te[j]),historical_row_mean=np.mean(flow[m]) if m.any() else np.nan,integral_per_oxygen=delta/(edges[j+1]-edges[j])))
    return rows

def main(archive):
    D=pd.read_csv(ROOT/'process.csv');assert len(D)==13589 and D.heat.nunique()==10
    summaries=[];lags=[];rels=[];base={};axes=[]
    for heat,d in D.groupby('heat',sort=False):
        t=np.arange(len(d))*(1 if heat==H else .5);r,f=fit_one(heat,d,t,'H1');summaries.append(r);base[heat]=f;lags+=lag_rows(f,'H1');print('H1',heat,r['cv_mae_m3'],r['cv_abs_diff'],r['observed_grid_mass_error_m3'],flush=True)
    rels+=relationships(base,'H1')
    d=D[D.heat==H]
    for scen,span,seed,mode in SPECS:
        t=axis(len(d),span,seed,mode);r,f=fit_one(H,d,t,scen);summaries.append(r);frames=base.copy();frames[H]=f
        for h,ff in frames.items():lags+=lag_rows(ff,scen)
        rels+=relationships(frames,scen);axes.append(dict(scenario=scen,duration_s=span,seed=seed,mode=mode,min_gap_s=float(np.diff(t).min()),max_gap_s=float(np.diff(t).max()),n_observed=len(t)));print(scen,r,flush=True)
    s=pd.DataFrame(summaries);s.to_csv(ROOT/'core_validation.csv',index=False)
    l=pd.DataFrame(lags);l.groupby(['scenario','gas','window_s']).agg(n_windows=('lag_s','size'),n_heats=('heat','nunique'),median_lag_s=('lag_s','median'),boundary_rate=('boundary','mean')).reset_index().to_csv(ROOT/'lag_primary_descriptive.csv',index=False)
    rr=pd.DataFrame(rels);rr.groupby(['scenario','gas','stage'])[['channel_time_mean','historical_row_mean','integral_per_oxygen']].mean().reset_index().to_csv(ROOT/'relationships_summary.csv',index=False)
    pd.DataFrame(axes).to_csv(ROOT/'candidate_axis_protocol.csv',index=False)
    (ROOT/'manifest.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,source_commit='bd75e80c437254c247ddf02f3169479dccb24986',data_sha256=hashlib.file_digest(archive.open('rb'),'sha256').hexdigest(),scope='Q2 core functions transcribed, fixed archived parameters; not whole-package execution',h2='four shared-mask scenarios fixed before result inspection; conditional durations, not observed timestamps',source_integrity='core transcription, not byte-identical full runner'),indent=2))
    print('DONE',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,required=True)
    main(parser.parse_args().archive)
