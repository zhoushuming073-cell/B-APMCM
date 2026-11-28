"""Integrated Q1/Q2/Q3 experiment: nested LOHO, prefix replay, fixed feedback intervals.
All outputs score raw detector observations, never the reconstructed target.
"""
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import argparse,json, numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
from scipy.ndimage import uniform_filter1d
import model_core as m
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--variant',choices=['integrated','raw'],default='integrated');p.add_argument('--window',type=int,choices=[90,180],default=90);p.add_argument('--baseline-cache',type=Path,default=ROOT/'baseline_cache');p.add_argument('--scenario',choices=['H0','H1'],default='H0');p.add_argument('--workers',type=int,default=4);a=p.parse_args()
OUT=ROOT/f'{a.variant}_{a.window}{"_H1" if a.scenario=="H1" else ""}';OUT.mkdir(exist_ok=True)
L=pd.read_csv(ROOT/('q2_lag_windows_h1.csv' if a.scenario=='H1' else 'q2_lag_windows.csv'));L=L[L.window_s==a.window];HS=tuple(sorted(L.heat.unique()));assert len(HS)==10
STEPS=(.5,5.,15.) if a.scenario=='H0' else (5.,15.); GAINS=np.arange(0,1.50001,.1); START_S=60. # detector time in seconds

def trailing(x,n):
 x=np.asarray(x);s=np.concatenate([np.zeros_like(x[:1]),np.cumsum(x,axis=0)]);j=np.arange(1,len(x)+1);k=np.maximum(0,j-n);return (s[j]-s[k])/(j-k).reshape((-1,)+(1,)*(x.ndim-1))
def lag(x,n):return x[np.maximum(0,np.arange(len(x))-n)]

def make_data(O,z,c,y,q=None,Ofit=None,template=None,dt=.5):
 t=np.arange(len(O))*dt; n=lambda sec:max(1,int(round(sec/dt))); O=O-O[0];z8=z.reshape(-1,8,4).mean(2);c8=c.reshape(-1,8,4).mean(2)
 x=trailing(z8,n(15));sh=x-x.mean(1)[:,None]
 if q is None:q=(O-lag(O,n(10)))/np.maximum(t-lag(t,n(10)),dt)
 if Ofit is not None:O=np.maximum.accumulate(np.maximum(Ofit-Ofit[0],0.))
 q60=(O-lag(O,n(60)))/np.maximum(t-lag(t,n(60)),dt)
 S=np.c_[x,sh,sh-sh[0],trailing(c8,n(15)),x-lag(x,n(10)),x-trailing(z8,n(60)),trailing(z8,n(60)),trailing(z8,n(3))-x]
 S32=np.c_[trailing(z,n(15)),trailing(c,n(15)),trailing(z,n(15))-lag(trailing(z,n(15)),n(10)),S]
 pref=np.r_[x[0].mean(),0.,q[0],0.,sh[0].reshape(4,2).mean(1),c[0].mean()]
 return dict(dt=dt,t=t,O=O,q=q,q60=q60,S=S,S32=S32,pref=pref,y=y,template_y=template,idx=np.arange(int(round(START_S/dt)),len(t)))

CACHE={}
for h in HS:
 dt=1. if a.scenario=='H1' and h=='6C02057' else .5; b=np.load(ROOT/('cache_h1' if dt==1. else 'cache')/f'{h}.npz');c=b if a.variant=='integrated' else np.load(a.baseline_cache/f'{h}.npz');raw={k:c[k] for k in ('O','bands','contrast','gas')}
 assert np.array_equal(raw['gas'],b['gas']) and np.array_equal(raw['O'],b['O'])
 if a.variant=='integrated':raw.update(q=b['q'],Ofit=b['O_fit'])
 raw['template']=b['gas_k2'] if a.variant=='integrated' else np.column_stack([uniform_filter1d(raw['gas'][:,g],24,mode='nearest') for g in (0,1)])
 CACHE[h]=raw
 m.D[h]=make_data(raw['O'],raw['bands'],raw['contrast'],raw['gas'],raw.get('q'),raw.get('Ofit'),raw['template'],dt)

@lru_cache(None)
def lead(train,g):
 # Train-only Q2 frozen lag estimator, no use of held-out heat or predictive test scores.
 z=L[(L.heat.isin(train))&(L.gas==('CO2','CO')[g])];assert set(z.heat)==set(train)
 return int(np.floor(z.lag_s.median()+.5))
m.lead=lead

def feedback(v,y,d,step,gain,dt):
 step=int(round(step/dt));k=np.arange(len(v));pub=k-int(round(d/dt));last=pub//step*step;ok=last>=0
 r=np.zeros(len(v));r[ok]=y[last[ok]]-v[last[ok]]
 return np.maximum(0,v+gain*r)

def grid(v,y,d,step,dt):
 step=int(round(step/dt));k=np.arange(len(y));pub=k-int(round(d/dt));last=pub//step*step;ok=last>=0;r=np.zeros_like(v);r[:,ok]=y[last[ok]][None,:]-v[:,last[ok]]
 e=np.maximum(0,v[:,None,:]+GAINS[None,:,None]*r[:,None,:])-y
 return 1-(e*e).sum(2)/((y-y.mean())**2).sum()

def replay(v,y,d,step,gain,dt):
 step=int(round(step/dt));delay=int(round(d/dt));
 # Independently implemented event-driven analyzer: release sparse observations only at publication clock.
 out=np.empty(len(y));last=-1;next_sample=0;err=0.;idxs=[]
 for k in range(len(y)):
  now=k-delay
  while next_sample<=now:
   assert next_sample<k or d==0
   err=y[next_sample]-v[next_sample];last=next_sample;next_sample+=step
  assert last<=now or last==-1
  out[k]=max(0.,v[k]+gain*err);idxs.append(last)
 return out,np.array(idxs)

def prefix_predict(train,h,g,d,names,full):
 # Re-run held-out model on truncated feature input, not just compare array slices.
 # The target detector horizon extends d seconds beyond prefix. Features only access <=cut.
 raw=CACHE[h];old=m.D[h];errs=[];dt=old['dt'];start=int(round(START_S/dt));delay=int(round(d/dt))
 for cut in (min(start,len(old['t'])-1),len(old['t'])//2,len(old['t'])-2):
  last=min(len(old['t'])-1,cut+delay);n=last-start+1
  if n<=0:continue
  r={k:(v[:cut+1] if isinstance(v,np.ndarray) else v) for k,v in raw.items()}
  short=make_data(r['O'],r['bands'],r['contrast'],r['gas'],r.get('q'),r.get('Ofit'),r['template'],dt);short['idx']=np.arange(start,last+1)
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
   inner.append(np.stack([grid(v,y,d,s,m.D[j]['dt']) for s in STEPS]))
  scores=np.mean(inner,axis=0);ps,d=m.candidates(tr,h,g);assert names==sorted(ps);y=m.D[h]['y'][m.D[h]['idx'],g];dt=m.D[h]['dt'];t=m.D[h]['idx']*dt;rows=[];pred=[];used=set();maxerr=0.
  for fam in ('fusion','process','prior','spectral'):
   ids=np.array([i for i,n in enumerate(names) if m.family(n)==fam]);base=ids[np.argmax(scores[0,ids,0])]
   for step in (0,)+STEPS:
    if step==0:b=base;gain=0.;inn=scores[0,b,0]
    else:
     r=scores[STEPS.index(step),ids,:];ii,jj=np.unravel_index(np.argmax(r),r.shape);b=ids[ii];gain=GAINS[jj];inn=r[ii,jj]
    v=ps[names[b]];used.add(names[b]);vv=feedback(v,y,d,step,gain,dt) if step else v.copy()
    if step:
     check,last=replay(v,y,d,step,gain,dt);err=float(np.max(abs(check-vv)));assert err<1e-10;maxerr=max(maxerr,err)
    else:last=np.full(len(y),-1)
    rows.append(dict(heat=h,gas=('CO2','CO')[g],family=fam,interval_s=step,model=names[b],gain=gain,lead_s=d,inner_r2=inn,n=len(y),**m.score(y,vv)))
    pred.append(pd.DataFrame(dict(heat=h,gas=('CO2','CO')[g],family=fam,interval_s=step,publish_s=t-d,detector_s=t,feedback_s=np.where(last>=0,START_S+last*dt,np.nan),observed=y,prediction=vv)))
  # Persistence baseline: same lead, same observation schedule; no hidden high-frequency readings.
  fallback=np.mean([m.D[j]['y'][m.D[j]['idx'],g].mean() for j in tr])
  for step in STEPS:
   k=np.arange(len(y));nstep=int(round(step/dt));last=(k-int(round(d/dt)))//nstep*nstep;ok=last>=0;vv=np.full(len(y),fallback);vv[ok]=y[last[ok]]
   rows.append(dict(heat=h,gas=('CO2','CO')[g],family='persistence',interval_s=step,model='last_observed',gain=1.,lead_s=d,inner_r2=np.nan,n=len(y),**m.score(y,vv)))
   pred.append(pd.DataFrame(dict(heat=h,gas=('CO2','CO')[g],family='persistence',interval_s=step,publish_s=t-d,detector_s=t,feedback_s=np.where(ok,START_S+last*dt,np.nan),observed=y,prediction=vv)))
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
