"""Conditional H2 sensitivity; retain actual rows. No recovered timestamps."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
from scipy.interpolate import BSpline
from scipy.optimize import nnls,lsq_linear
from prepare import lag_windows,k2
sys.path.insert(0, str(Path(__file__).resolve().parent / 'q2'))
from validate_q2_core import SPECS,axis
R=Path(__file__).resolve().parent;H='6C02057'
def fit(O,t,spacing,penalty,offline=False,details=False):
 t=np.asarray(t)-t[0];O=np.asarray(O,float);knots=np.r_[[0.]*4,np.arange(spacing,t[-1],spacing),[t[-1]]*4];b=BSpline(knots,np.eye(len(knots)-4),3,extrapolate=False);anti=b.antiderivative();A=anti(t)-anti(0.);B=b(t);D2=np.diff(np.eye(A.shape[1]),n=2,axis=0);y=O-O[0];w=np.ones(len(O))
 for _ in range(2):
  X=np.vstack([A*np.sqrt(w)[:,None],np.sqrt(penalty)*D2]);Y=np.r_[y*np.sqrt(w),np.zeros(len(D2))];c=lsq_linear(X,Y,bounds=(0,np.inf),max_iter=120).x if offline else nnls(X,Y,maxiter=500)[0];r=y-A@c;s=max(1.4826*np.median(abs(r-np.median(r))),.1);w=np.minimum(1.,1.345*s/np.maximum(abs(r-np.median(r)),1e-9))
 if details:return B@c,O[0]+A@c,BSpline(knots,c,3,extrapolate=False)
 return B@c,O[0]+A@c

def online(O,t):
 q=np.zeros(len(O));oh=np.empty(len(O));oh[0]=O[0]
 for i in range(1,len(O)):
  j=min(i-1,int(np.searchsorted(t,t[i]-30,side='left')));qq,oo=fit(O[j:i+1],t[j:i+1],5.,10.);q[i]=qq[-1];oh[i]=oo[-1]
 return q,oh
if __name__=='__main__':
 a=np.load(R/'cache_h1'/f'{H}.npz');O=a['O'];gas=a['gas'];b=a['bands'];c=a['contrast'];wl=a['wl'];L=pd.read_csv(R/'q2_lag_windows_h1.csv');qa=[]
 for name,span,seed,mode in SPECS:
  t=axis(len(O),span,seed,mode);q,oh=online(O,t);qoff,ooff,spline=fit(O,t,10.,10.,offline=True,details=True);gk=np.column_stack([k2(t,gas[:,i]) for i in range(2)]);err=0.
  for cut in [1,5,20,60,120,len(O)//2,len(O)-1]:
   qp,op=online(O[:cut],t[:cut]);err=max(err,float(np.max(abs(qp-q[:cut]))),float(np.max(abs(op-oh[:cut]))))
  assert err<1e-10 and min(q)>=-1e-10 and min(np.diff(ooff))>=-1e-10
  out=R/name;out.mkdir(exist_ok=True);np.savez_compressed(out/f'{H}.npz',O=O,bands=b,contrast=c,gas=gas,wl=wl,q=q,O_fit=oh,gas_k2=gk,t=t)
  lag=pd.concat([L[L.heat!=H],pd.DataFrame(lag_windows(H,t,qoff,gk))],ignore_index=True);lag.to_csv(out/'lag_windows.csv',index=False)
  dense=np.linspace(0,t[-1],int(round(t[-1]/.01))+1);delta=ooff[-1]-ooff[0];exact=float(spline.integrate(0,t[-1]));dense_err=abs(np.trapezoid(spline(dense),dense)-delta)
  qa.append(dict(scenario=name,n=len(O),duration_s=span,prefix_error=err,observed_grid_mass_error=abs(np.trapezoid(qoff,t)-delta),analytic_mass_error=abs(exact-delta),dense_grid_mass_error=dense_err,q_min=q.min(),offline_q_min=float(spline(dense).min())));print(qa[-1],flush=True)
 pd.DataFrame(qa).to_csv(R/'h2_preprocess_qa.csv',index=False)
