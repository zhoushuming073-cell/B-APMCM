"""Integrated Q1/Q2/Q3 experiment: nested LOHO, prefix replay, fixed feedback intervals.
All outputs score raw detector observations, never the reconstructed target.
"""
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import argparse,json, numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
from scipy.ndimage import uniform_filter1d
import model_core_h2 as m
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--variant',choices=['integrated','raw'],default='integrated');p.add_argument('--window',type=int,choices=[90,180],default=90);p.add_argument('--baseline-cache',type=Path,default=ROOT/'baseline_cache');p.add_argument('--scenario',choices=['H2_random_711','H2_random_740','H2_random_763','H2_shortcluster_740'],required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
OUT=ROOT/f'{a.variant}_{a.window}_{a.scenario}';OUT.mkdir(exist_ok=True)
L=pd.read_csv(ROOT/a.scenario/'lag_windows.csv');L=L[L.window_s==a.window];HS=tuple(sorted(L.heat.unique()));assert len(HS)==10
STEPS=(5.,15.); GAINS=np.arange(0,1.50001,.1); START_S=60. # detector time in seconds

def trailing(x,n):
 x=np.asarray(x);s=np.concatenate([np.zeros_like(x[:1]),np.cumsum(x,axis=0)]);j=np.arange(1,len(x)+1);k=np.maximum(0,j-n);return (s[j]-s[k])/(j-k).reshape((-1,)+(1,)*(x.ndim-1))
def lag(x,n):return x[np.maximum(0,np.arange(len(x))-n)]

def make_data(O,z,c,y,q=None,Ofit=None,template=None,dt=.5,time_grid=None):
 t=np.arange(len(O))*dt if time_grid is None else np.asarray(time_grid,float)
 assert len(t)==len(O) and np.all(np.diff(t)>0)
 def tr(x,sec):
  x=np.asarray(x);ss=np.concatenate([np.zeros_like(x[:1]),np.cumsum(x,axis=0)]);j=np.arange(1,len(t)+1);k=np.searchsorted(t,t-sec,side='right');return (ss[j]-ss[k])/(j-k).reshape((-1,)+(1,)*(x.ndim-1))
 def lg(x,sec):return x[np.maximum(0,np.searchsorted(t,t-sec,side='right')-1)]
 O=O-O[0];z8=z.reshape(-1,8,4).mean(2);c8=c.reshape(-1,8,4).mean(2);x=tr(z8,15);sh=x-x.mean(1)[:,None]
 if q is None:q=(O-lg(O,10))/np.maximum(t-lg(t,10),dt)
 if Ofit is not None:O=np.maximum.accumulate(np.maximum(Ofit-Ofit[0],0.))
 q60=(O-lg(O,60))/np.maximum(t-lg(t,60),dt)
 S=np.c_[x,sh,sh-sh[0],tr(c8,15),x-lg(x,10),x-tr(z8,60),tr(z8,60),tr(z8,3)-x]
 S32=np.c_[tr(z,15),tr(c,15),tr(z,15)-lg(tr(z,15),10),S]
 pref=np.r_[x[0].mean(),0.,q[0],0.,sh[0].reshape(4,2).mean(1),c[0].mean()]
 idx=np.flatnonzero(t>=START_S);target_t=t[idx];sel=np.unique(np.floor(target_t),return_index=True)[1]
 return dict(dt=dt,t=t,O=O,q=q,q60=q60,S=S,S32=S32,pref=pref,y=y,template_y=template,idx=idx,target_t=target_t,train_rows=sel)

CACHE={}
for h in HS:
 fifth=h=='6C02057';b=np.load((ROOT/a.scenario if fifth else ROOT/'cache')/f'{h}.npz');raw={k:b[k] for k in ('O','bands','contrast','gas')};raw.update(q=b['q'],Ofit=b['O_fit'],template=b['gas_k2']);raw['time_grid']=b['t'] if fifth else np.arange(len(raw['O']))*.5
 CACHE[h]=raw;m.D[h]=make_data(raw['O'],raw['bands'],raw['contrast'],raw['gas'],raw['q'],raw['Ofit'],raw['template'],.5,raw['time_grid'])

@lru_cache(None)
def lead(train,g):
 # Train-only Q2 frozen lag estimator, no use of held-out heat or predictive test scores.
 z=L[(L.heat.isin(train))&(L.gas==('CO2','CO')[g])];assert set(z.heat)==set(train)
 return int(np.floor(z.lag_s.median()+.5))
m.lead=lead

def last_at_clock(t,d,step):
 pub=t-d;tick=START_S+np.floor((pub-START_S)/step)*step
 last=np.searchsorted(t,tick,side='right')-1
 last[tick<START_S]=-1
 ok=last>=0;assert np.all(t[last[ok]]<=pub[ok]+1e-10)
 return last

def feedback(v,y,d,step,gain,t):
 last=last_at_clock(t,d,step);ok=last>=0;r=np.zeros(len(v));r[ok]=y[last[ok]]-v[last[ok]];return np.maximum(0,v+gain*r)

def grid(v,y,d,step,t):
 last=last_at_clock(t,d,step);ok=last>=0;r=np.zeros_like(v);r[:,ok]=y[last[ok]][None,:]-v[:,last[ok]]
 e=np.maximum(0,v[:,None,:]+GAINS[None,:,None]*r[:,None,:])-y
 return 1-(e*e).sum(2)/((y-y.mean())**2).sum()

def replay(v,y,d,step,gain,t):
 out=np.empty(len(y));last=-1;next_sample=START_S;err=0.;idxs=[];j=-1
 for k in range(len(y)):
  now=t[k]-d
  while next_sample<=now:
   while j+1<len(t) and t[j+1]<=next_sample:j+=1
   if j>=0:err=y[j]-v[j];last=j
   next_sample+=step
  assert last<k or d==0
  assert last==-1 or t[last]<=now
  out[k]=max(0.,v[k]+gain*err);idxs.append(last)
 return out,np.array(idxs)

def prefix_predict(train,h,g,d,names,full):
 raw=CACHE[h];old=m.D[h];errs=[];t=old['t'];targets=old['target_t'];start=int(np.searchsorted(t,START_S))
 for cut in (min(start,len(t)-1),len(t)//2,len(t)-2):
  n=int(np.searchsorted(targets,t[cut]+d,side='right'))
  if n<=0:continue
  r={k:v[:cut+1] for k,v in raw.items()}
  short=make_data(r['O'],r['bands'],r['contrast'],r['gas'],r['q'],r['Ofit'],r['template'],.5,r['time_grid']);short['idx']=old['idx'][:n];short['target_t']=targets[:n];short['train_rows']=old['train_rows'][old['train_rows']<n]
  m.D[h]=short;m.features.cache_clear();m.prior.cache_clear();m.candidates.cache_clear()
  ps,ds=m.candidates(train,h,g);assert ds==d
  for name in names:errs.append(float(np.max(abs(ps[name]-full[name][:n]))))
  m.D[h]=old;m.features.cache_clear();m.prior.cache_clear();m.candidates.cache_clear()
 return max(errs,default=0.)

def fit(task):
 h,g=task;tr=tuple(j for j in HS if j!=h);inner=[]
 with threadpool_limits(limits=1):
  for j in tr:
   sub=tuple(k for k in tr if k!=j);ps,d=m.candidates(sub,j,g);names=sorted(ps);v=np.stack([ps[n] for n in names]);y=m.D[j]['y'][m.D[j]['idx'],g]
   inner.append(np.stack([grid(v,y,d,s,m.D[j]['target_t']) for s in STEPS]))
  scores=np.mean(inner,axis=0);ps,d=m.candidates(tr,h,g);assert names==sorted(ps);y=m.D[h]['y'][m.D[h]['idx'],g];dt=m.D[h]['dt'];t=m.D[h]['target_t'];rows=[];pred=[];used=set();maxerr=0.
  for fam in ('fusion','process','prior','spectral'):
   ids=np.array([i for i,n in enumerate(names) if m.family(n)==fam]);base=ids[np.argmax(scores[0,ids,0])]
   for step in (0,)+STEPS:
    if step==0:b=base;gain=0.;inn=scores[0,b,0]
    else:
     r=scores[STEPS.index(step),ids,:];ii,jj=np.unravel_index(np.argmax(r),r.shape);b=ids[ii];gain=GAINS[jj];inn=r[ii,jj]
    v=ps[names[b]];used.add(names[b]);vv=feedback(v,y,d,step,gain,t) if step else v.copy()
    if step:
     check,last=replay(v,y,d,step,gain,t);err=float(np.max(abs(check-vv)));assert err<1e-10;maxerr=max(maxerr,err)
    else:last=np.full(len(y),-1)
    rows.append(dict(heat=h,gas=('CO2','CO')[g],family=fam,interval_s=step,model=names[b],gain=gain,lead_s=d,inner_r2=inn,n=len(y),**m.score(y,vv)))
    pred.append(pd.DataFrame(dict(heat=h,gas=('CO2','CO')[g],family=fam,interval_s=step,publish_s=t-d,detector_s=t,feedback_s=np.where(last>=0,t[np.maximum(last,0)],np.nan),observed=y,prediction=vv)))
  # Persistence baseline: same lead, same observation schedule; no hidden high-frequency readings.
  fallback=np.mean([m.D[j]['y'][m.D[j]['idx'],g].mean() for j in tr])
  for step in STEPS:
   last=last_at_clock(t,d,step);ok=last>=0;vv=np.full(len(y),fallback);vv[ok]=y[last[ok]]
   rows.append(dict(heat=h,gas=('CO2','CO')[g],family='persistence',interval_s=step,model='last_observed',gain=1.,lead_s=d,inner_r2=np.nan,n=len(y),**m.score(y,vv)))
   pred.append(pd.DataFrame(dict(heat=h,gas=('CO2','CO')[g],family='persistence',interval_s=step,publish_s=t-d,detector_s=t,feedback_s=np.where(ok,t[np.maximum(last,0)],np.nan),observed=y,prediction=vv)))
  prefix=prefix_predict(tr,h,g,d,used,ps);assert prefix<1e-8
  print('DONE',a.variant,a.window,h,('CO2','CO')[g],d,'prefix',prefix,flush=True)
  return rows,pd.concat(pred),dict(heat=h,gas=('CO2','CO')[g],lead_s=d,prefix_prediction_max_error=prefix,stream_feedback_max_error=maxerr,models_tested=len(used),prefix_checks=3)

if __name__=='__main__':
 tasks=[(h,g) for h in HS for g in (0,1)];results=[]
 with ProcessPoolExecutor(max_workers=a.workers) as ex:
  for r in ex.map(fit,tasks):
   results.append(r);pd.DataFrame([x for rr,pp,qq in results for x in rr]).to_csv(OUT/'partial.csv',index=False)
 f=pd.DataFrame([x for rr,pp,qq in results for x in rr]);pr=pd.concat([pp for rr,pp,qq in results]);qa=pd.DataFrame([qq for rr,pp,qq in results]);f.to_csv(OUT/'fold_metrics.csv',index=False);pr.to_csv(OUT/'predictions.csv.gz',index=False);qa.to_csv(OUT/'prediction_qa.csv',index=False)
 # Verify all score targets identical within heat/gas and all available feedback <= publication.
 assert (pr.feedback_s.dropna()<=pr.loc[pr.feedback_s.notna(),'publish_s']).all();assert (pr.prediction>=0).all();assert len(f)==20*(4*(1+len(STEPS))+len(STEPS))
 rows=[]
 for (g,fam,s),z in f.groupby(['gas','family','interval_s']):
  pp=pr[(pr.gas==g)&(pr.family==fam)&(pr.interval_s==s)];assert z.heat.nunique()==10
  pooled=m.score(pp.observed.to_numpy(),pp.prediction.to_numpy())['r2'];rows.append(dict(gas=g,family=fam,interval_s=s,macro_r2=z.r2.mean(),pooled_r2=pooled,macro_rmse=z.rmse.mean(),worst_r2=z.r2.min(),heats=len(z)))
 s=pd.DataFrame(rows);s.to_csv(OUT/'summary.csv',index=False);print(s.to_string(index=False),flush=True)
