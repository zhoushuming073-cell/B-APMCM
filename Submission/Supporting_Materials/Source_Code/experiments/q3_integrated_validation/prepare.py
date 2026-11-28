"""Causal online adaptation of Q1/Q2, and historical Q2 lag re-estimation.
No full-series test-heat reconstruction enters runtime features. Offline Q2 arrays
are stored separately and are only used when the heat is in the training set.
"""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.ndimage import uniform_filter1d
from scipy.interpolate import BSpline,PchipInterpolator
from scipy.optimize import nnls,lsq_linear
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import json
ROOT=Path(__file__).resolve().parent
# Frozen H0 reconstruction settings, used for historical calibration ONLY.
PARAM=dict(zip(['6B03205','6B03206','6B03270','6B03271','6C02057','6C02058','6C02059','6C02060','6C02107','6C02108'],[(20,1),(5,10),(10,10),(5,10),(5,1),(5,10),(10,1),(20,.1),(10,100),(5,100)]))
DT=.5

def shift_left(x,k):return x[np.maximum(0,np.arange(len(x))-k)]

def spectral(x,wl):
    # One-sided adaptation of Q1 log-intensity and shoulder-corrected temporal templates.
    # No future-frame scale estimate; thresholds fixed in advance, not optimized on gas scores.
    z=np.log1p(x.astype(float)); ps=[]; ds=[]
    for k in (1,3,5):
        prev=shift_left(z,k); r=z-prev
        sm=uniform_filter1d(r,9,axis=1,mode='nearest')
        base=(np.roll(sm,5,axis=1)+np.roll(sm,-5,axis=1))/2
        ps.append(prev+base); ds.append(r-base)
    p=np.stack(ps); e=np.stack(ds); gap=np.ptp(p,axis=0)
    # Agreement of three past templates; exclude edge channels, startup and saturation.
    local=uniform_filter1d(np.abs(e[0]),41,axis=1,mode='nearest')
    lim=np.maximum(.12,6*1.4826*local)
    mask=(np.all(e>0,axis=0)|np.all(e<0,axis=0)) & (np.min(abs(e),axis=0)>np.maximum(lim,2*gap))
    mask[:5]=False;mask[:,:40]=False;mask[:,-40:]=False;mask &= x<65535
    # Repair only narrow runs, as in Q1's conservative template policy.
    for i in np.flatnonzero(mask.any(1)):
        ids=np.flatnonzero(mask[i]); runs=np.split(ids,np.where(np.diff(ids)>1)[0]+1)
        for run in runs:
            if len(run)>25:mask[i,run]=False
    v=x.astype(float).copy();v[mask]=np.expm1(np.mean(p,axis=0)[mask])
    # Preserve saturated values as observed lower bounds, not invented true peaks.
    assert np.array_equal(v[x>=65535],x[x>=65535]); assert (v>=0).all()
    # Exact integral of Q1's piecewise-linear wavelength interpolant across each band.
    bands=[];contrast=[];edges=np.linspace(345,1015,33)
    for lo,hi in zip(edges[:-1],edges[1:]):
        ind=np.flatnonzero((wl>lo)&(wl<hi)); a=np.searchsorted(wl,lo);b=np.searchsorted(wl,hi)
        lv=v[:,a-1]+(v[:,a]-v[:,a-1])*(lo-wl[a-1])/(wl[a]-wl[a-1]);rv=v[:,b-1]+(v[:,b]-v[:,b-1])*(hi-wl[b-1])/(wl[b]-wl[b-1])
        vx=np.column_stack([lv,v[:,ind],rv]);wx=np.r_[lo,wl[ind],hi]
        bands.append(np.log1p(np.trapezoid(vx,wx,axis=1)/(hi-lo)))
        contrast.append(np.log1p(np.quantile(vx,.95,axis=1))-np.log1p(np.median(vx,axis=1)))
    return np.stack(bands,1),np.stack(contrast,1),int(mask.sum())

@lru_cache(None)
def basis(n,spacing,dt=.5):
    t=np.arange(n)*dt;knots=np.r_[[0.]*4,np.arange(spacing,t[-1],spacing),[t[-1]]*4]
    b=BSpline(knots,np.eye(len(knots)-4),3,extrapolate=False);anti=b.antiderivative()
    A=anti(t)-anti(0.);B=b(t);D2=np.diff(np.eye(A.shape[1]),n=2,axis=0)
    return A,B,D2

def fit_cubic(O,spacing,penalty,offline=False):
    O=np.asarray(O,float);A,B,D2=basis(len(O),spacing);y=O-O[0];w=np.ones(len(O))
    for _ in range(2):
        X=np.vstack([A*np.sqrt(w)[:,None],np.sqrt(penalty)*D2]);Y=np.r_[y*np.sqrt(w),np.zeros(len(D2))]
        c=lsq_linear(X,Y,bounds=(0,np.inf),max_iter=120).x if offline else nnls(X,Y,maxiter=500)[0]
        r=y-A@c;s=max(1.4826*np.median(abs(r-np.median(r))),.1);w=np.minimum(1.,1.345*s/np.maximum(abs(r-np.median(r)),1e-9))
    return B@c,O[0]+A@c

def online_oxygen(O):
    # Same integral cubic B-spline model class as Q2, trailing 30 s, fixed 5 s knots and penalty 10.
    # The endpoint estimates are not claimed to be a single mass-conserving global curve.
    q=np.zeros(len(O));oh=np.empty(len(O));oh[0]=O[0]
    for i in range(1,len(O)):
        j=max(0,i-60);qq,oo=fit_cubic(O[j:i+1],5.,10.);q[i]=qq[-1];oh[i]=oo[-1]
    return q,oh

def k2(t,y):
    knots=np.unique(np.r_[t[0],np.arange(t[0]+2,t[-1],2),t[-1]])
    centers=[t[0]];means=[y[0]]
    for k in knots[1:-1]:
        take=abs(t-k)<=1
        if take.sum()>=2:centers.append(t[take].mean());means.append(y[take].mean())
    centers.append(t[-1]);means.append(y[-1]);return PchipInterpolator(centers,np.maximum(means,0),extrapolate=False)(t)

def detrend(x):
    a=np.column_stack([np.ones(len(x)),np.arange(len(x))]);return x-a@np.linalg.lstsq(a,x,rcond=None)[0]
def lag_windows(heat,t,q,gas):
    rows=[]
    for win in (90,180):
        nin=win//3;maxlag=win//6
        for start in np.arange(0,t[-1]-win+1e-8,win):
            grid=start+2*np.arange(win//2);xr=np.interp(grid[:nin],t,q)
            for g in range(2):
                yr=np.interp(grid,t,gas[:,g]);x=detrend(xr);y=detrend(yr);den=x[:-1]@x[:-1];phi=np.clip(x[:-1]@x[1:]/den if den>0 else 0,-.98,.98);x=x[1:]-phi*x[:-1];y=y[1:]-phi*y[:-1]
                if min(x.std(),y.std())<1e-9:continue
                r=[abs(np.corrcoef(x,y[k:k+len(x)])[0,1]) for k in range(maxlag+1)];i=int(np.nanargmax(r));rows.append(dict(heat=heat,gas=('CO2','CO')[g],window_s=win,start_s=start,lag_s=2*i,peak=r[i]))
    return rows

def one(path):
    h=path.stem;a=np.load(path);x=a['x'];wl=a['wl'];O=a['O'];gas=a['gas'];t=np.arange(len(O))*.5
    b,c,n=spectral(x,wl);q,oh=online_oxygen(O)
    qoff,ooff=fit_cubic(O,*PARAM[h],offline=True);gk=np.column_stack([k2(t,gas[:,i]) for i in range(2)])
    # Truncated raw input re-execution; include early boundaries and interior points.
    err=0.;qe=0.;oe=0.
    for cut in sorted(set([1,5,20,120,240,len(O)//2,len(O)-1])):
        bp,cp,_=spectral(x[:cut],wl);qp,op=online_oxygen(O[:cut]);err=max(err,float(np.max(abs(bp-b[:cut]))),float(np.max(abs(cp-c[:cut]))));qe=max(qe,float(np.max(abs(qp-q[:cut]))));oe=max(oe,float(np.max(abs(op-oh[:cut]))))
    assert err<1e-10 and qe<1e-10 and oe<1e-10
    np.savez_compressed(ROOT/'cache'/f'{h}.npz',O=O,bands=b,contrast=c,gas=gas,wl=wl,q=q,O_fit=oh,gas_k2=gk)
    print(h,'repairs',n,'prefix error',err,qe,flush=True)
    return dict(heat=h,n=len(O),repairs=n,saturated=int((x>=65535).sum()),q_min=q.min(),offline_mass_error=abs(np.trapezoid(qoff,t)-(ooff[-1]-ooff[0])),prefix_max_error=err,q_prefix_max_error=qe,O_fit_prefix_max_error=oe),lag_windows(h,t,qoff,gk)
if __name__=='__main__':
    (ROOT/'cache').mkdir(exist_ok=True);paths=sorted((ROOT/'raw').glob('6*.npz'));assert len(paths)==10
    with ProcessPoolExecutor(max_workers=4) as ex:results=list(ex.map(one,paths))
    qa=pd.DataFrame([a for a,b in results]);qa.to_csv(ROOT/'preprocess_qa.csv',index=False);pd.DataFrame([r for a,b in results for r in b]).to_csv(ROOT/'q2_lag_windows.csv',index=False);print(qa.to_string(index=False),flush=True)
