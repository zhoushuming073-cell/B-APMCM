"""Reconstruct fifth heat at native 1 s sampling (H1 sensitivity only)."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.interpolate import BSpline
from scipy.optimize import nnls,lsq_linear
from prepare import spectral,k2,lag_windows,basis
ROOT=Path(__file__).resolve().parent
H='6C02057'

def fit(O,spacing,penalty,offline=False):
 A,B,D2=basis(len(O),spacing,1.);y=O-O[0];w=np.ones(len(O))
 for _ in range(2):
  X=np.vstack([A*np.sqrt(w)[:,None],np.sqrt(penalty)*D2]);Y=np.r_[y*np.sqrt(w),np.zeros(len(D2))]
  c=lsq_linear(X,Y,bounds=(0,np.inf),max_iter=120).x if offline else nnls(X,Y,maxiter=500)[0]
  r=y-A@c;s=max(1.4826*np.median(abs(r-np.median(r))),.1);w=np.minimum(1.,1.345*s/np.maximum(abs(r-np.median(r)),1e-9))
 return B@c,O[0]+A@c

def online(O):
 q=np.zeros(len(O));oh=np.empty(len(O));oh[0]=O[0]
 for i in range(1,len(O)):
  j=max(0,i-30);qq,oo=fit(O[j:i+1],5.,10.);q[i]=qq[-1];oh[i]=oo[-1]
 return q,oh

if __name__=='__main__':
 a=np.load(ROOT/'raw'/f'{H}.npz');x=a['x'];wl=a['wl'];O=a['O'];gas=a['gas'];t=np.arange(len(O),dtype=float)
 b,c,n=spectral(x,wl);q,oh=online(O);qoff,ooff=fit(O,10.,10.,offline=True);gk=np.column_stack([k2(t,gas[:,i]) for i in range(2)])
 errs=[]
 for cut in [1,5,20,60,120,len(O)//2,len(O)-1]:
  qp,op=online(O[:cut]);errs.append(max(np.max(abs(qp-q[:cut])),np.max(abs(op-oh[:cut]))))
 assert max(errs)<1e-10
 (ROOT/'cache_h1').mkdir(exist_ok=True);np.savez_compressed(ROOT/'cache_h1'/f'{H}.npz',O=O,bands=b,contrast=c,gas=gas,wl=wl,q=q,O_fit=oh,gas_k2=gk)
 lag=pd.read_csv(ROOT/'q2_lag_windows.csv');lag=pd.concat([lag[lag.heat!=H],pd.DataFrame(lag_windows(H,t,qoff,gk))],ignore_index=True);lag.to_csv(ROOT/'q2_lag_windows_h1.csv',index=False)
 qa=pd.DataFrame([dict(heat=H,n=len(O),native_dt_s=1.,q_min=q.min(),offline_mass_error=abs(np.trapezoid(qoff,t)-(ooff[-1]-ooff[0])),q_prefix_max_error=max(errs))]);qa.to_csv(ROOT/'preprocess_qa_h1.csv',index=False);print(qa.to_string(index=False));print(lag.groupby(['window_s','gas']).lag_s.agg(['size','median']))
