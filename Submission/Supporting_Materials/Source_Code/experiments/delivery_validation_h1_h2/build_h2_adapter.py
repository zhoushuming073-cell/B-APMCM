from pathlib import Path
R=Path(__file__).resolve().parent
s=(R/'model_core.py').read_text()
s=s.replace("i=a['idx']-int(round(d/a['dt']))", "i=np.searchsorted(a['t'],a['target_t']-d,side='right')-1;assert np.all(i>=0) and np.all(a['t'][i]<=a['target_t']-d)")
s=s.replace("[::int(round(1/D[j]['dt']))]", "[D[j]['train_rows']]")
assert "a['target_t']-d" in s and s.count("[D[j]['train_rows']]")==2
(R/'model_core_h2.py').write_text(s)
s=(R/'run.py').read_text().replace('import model_core as m','import model_core_h2 as m')
s=s.replace("choices=['H0','H1'],default='H0'", "choices=['H2_random_711','H2_random_740','H2_random_763','H2_shortcluster_740'],required=True")
s=s.replace("OUT=ROOT/f'{a.variant}_{a.window}{\"_H1\" if a.scenario==\"H1\" else \"\"}'", "OUT=ROOT/f'{a.variant}_{a.window}_{a.scenario}'")
s=s.replace("ROOT/('q2_lag_windows_h1.csv' if a.scenario=='H1' else 'q2_lag_windows.csv')", "ROOT/a.scenario/'lag_windows.csv'")
s=s.replace("STEPS=(.5,5.,15.) if a.scenario=='H0' else (5.,15.)", "STEPS=(5.,15.)")
start=s.index('def make_data(');end=s.index('\n@lru_cache(None)\ndef lead',start)
s=s[:start]+'''def make_data(O,z,c,y,q=None,Ofit=None,template=None,dt=.5,time_grid=None):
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
''' +s[end:]
start=s.index('def feedback(');end=s.index('\ndef fit(task):',start)
s=s[:start]+'''def last_at_clock(t,d,step):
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
''' +s[end:]
s=s.replace("grid(v,y,d,s,m.D[j]['dt'])", "grid(v,y,d,s,m.D[j]['target_t'])").replace("t=m.D[h]['idx']*dt", "t=m.D[h]['target_t']").replace('feedback(v,y,d,step,gain,dt)','feedback(v,y,d,step,gain,t)').replace('replay(v,y,d,step,gain,dt)','replay(v,y,d,step,gain,t)').replace('START_S+last*dt','t[np.maximum(last,0)]')
s=s.replace("k=np.arange(len(y));nstep=int(round(step/dt));last=(k-int(round(d/dt)))//nstep*nstep;ok=last>=0;", "last=last_at_clock(t,d,step);ok=last>=0;")
assert "nstep=" not in s and "'H0'" not in s and "'H1'" not in s
(R/'run_h2.py').write_text(s)
