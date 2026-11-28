import numpy as np, pandas as pd, json, hashlib, sys, time
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import balanced_accuracy_score, f1_score, confusion_matrix, recall_score
from sklearn.preprocessing import RobustScaler
from sklearn.neighbors import NearestNeighbors
from scipy.stats import spearmanr
from scipy.ndimage import gaussian_filter1d
P=Path(__file__).parent; OUT=P/'results'; OUT.mkdir(exist_ok=True)
HEATS=[6,7,8,9,10]; CL=['H1','H2-R','H2-B-short','H2-B-long','H2-S']; OPEN=['stage','threshold','drift','partial','phase','H0']; MODES=CL+OPEN
SEED=20261128; REPS=40; GRID=np.linspace(0,1,101)

def load(h):
 a=np.load(P/f'heat{h}.npz'); x=a['x'].astype(float); v=a['v'].astype(float)
 assert np.isfinite(x).all() and np.isfinite(v).all() and np.all(np.diff(v[:,0])>=0)
 # 32 coarse-band log intensities, shape and absolute intensity; deterministic, no fitting
 b=np.stack([np.log1p(np.maximum(x[:,i],0)).mean(1) for i in np.array_split(np.arange(x.shape[1]),32)],1)
 return v,b,x

def mask(n,m,r,mode,ep,v):
 if mode=='H0':return np.arange(n)
 if mode=='H1' or mode=='phase':
  off=int(r.integers(2)); idx=np.arange(off,n,2)
  if mode=='phase':idx=idx[(idx>0)&(idx<n-1)]
  return idx
 if mode=='drift':
  # irregular but deterministic sampling-clock rate drift, not random deletion
  u=np.linspace(0,1,m); z=u+0.15*np.sin(np.pi*u); idx=np.unique(np.rint(z*(n-1)).astype(int));return idx
 if mode.startswith('H2-B'):
  # Markov keep/remove runs, conditioned approximately on sample size (exact count by boundary random adjustment)
  stay=.65 if mode.endswith('short') else .92
  keep=np.empty(n,dtype=bool); keep[0]=r.random()<m/n
  a=(1-stay)*(m/n)/(1-m/n)
  for i in range(1,n): keep[i]=r.random() < (stay if keep[i-1] else min(a,1))
  # Use clustered propensity via smoothed state + jitter; exact retained size
  weights=keep.astype(float)+r.random(n)*.8
 elif mode=='stage':weights=r.random(n)+1.1*np.sin(np.linspace(0,np.pi,n))
 elif mode=='threshold':weights=r.random(n)+1.0*np.abs(np.gradient(v[:,2]))/(np.quantile(np.abs(np.gradient(v[:,2])),.95)+1e-8)
 else:weights=r.random(n)
 if ep:weights[[0,-1]]=np.inf
 return np.sort(np.argpartition(weights,-m)[-m:])

def observed(h,rep,mode):
 v,b,x=D[h]; n=len(v); rng=np.random.default_rng(np.random.SeedSequence([SEED,h,rep,MODES.index(mode)])); frac=rng.uniform(.45,.60); m=int(round(frac*n)); ep=bool(rep%2)
 i=mask(n,m,rng,mode,ep,v); j=i.copy(); k=i.copy()
 if mode in ('H2-S','partial'):
  j=mask(n,len(i),rng,'H2-R',ep,v)
  k=mask(n,len(i),rng,'H2-R',ep,v)
  if mode=='partial':j=i.copy()
 z=np.column_stack([v[i,0],v[j,1],v[j,2]]); s=b[k]
 return z,s,i,j,k

def quant(a,qs=(.1,.25,.5,.75,.9,.95)):
 return np.quantile(a,qs).tolist() if len(a) else [0]*len(qs)
def corr(a,b):
 if np.std(a)<1e-10 or np.std(b)<1e-10:return 0.
 return float(np.corrcoef(a,b)[0,1])
def f(v,b):
 o=v[:,0]; d=np.diff(o); p=d[d>1e-5]; g=v[:,1:]; dg=np.abs(np.diff(g,axis=0)); ab=b.mean(1); shape=b-ab[:,None]; ds=np.linalg.norm(np.diff(shape,axis=0),axis=1); da=np.abs(np.diff(ab));
 ff=[np.mean(d<1e-5),np.mean(d),np.std(d),*quant(p),*quant(d),np.mean(p>7),np.mean(p>9),np.mean(p>12),corr(d[:-1],d[1:])]
 # update intervals (rows), stage oxygen increments / zero mass
 upd=np.flatnonzero(d>1e-5); ff+=quant(np.diff(upd))
 for z in np.array_split(d,4):ff+=[np.mean(z),np.std(z),np.mean(z<1e-5)]
 for c in range(2):
  a=dg[:,c]; scale=np.quantile(g[:,c],.95)-np.quantile(g[:,c],.05)+1e-6; a=a/scale
  ff+=[*quant(a),np.mean(a),np.std(a),np.mean(a<1e-5),corr(a[:-1],a[1:]),corr(d,a)]
  for lag in (2,4,8):ff+=[np.median(np.abs(g[lag:,c]-g[:-lag,c]))/scale]
 ng=len(ff)
 sf=[*quant(ds),*quant(da),np.mean(ds),np.std(ds),np.mean(da),np.std(da),corr(ds[:-1],ds[1:]),corr(da[:-1],da[1:])]
 for z in np.array_split(ds,4):sf+=[np.median(z),np.quantile(z,.9)]
 cross=[corr(ds,d),corr(da,d),corr(ds,dg[:,0]),corr(ds,dg[:,1]),corr(da,dg[:,0]),corr(da,dg[:,1]),corr(ab,g[:,0]),corr(ab,g[:,1])]
 for lag in (1,4,8):cross.extend([corr(ds[:-lag],dg[lag:,0]),corr(ds[:-lag],dg[lag:,1])])
 return np.asarray(ff+sf+cross),ng,len(sf)

def fit(x,y):return RandomForestClassifier(n_estimators=160,min_samples_leaf=2,max_features='sqrt',class_weight='balanced',random_state=SEED,n_jobs=1).fit(x,y)

def main():
 global D
 D={h:load(h) for h in HEATS}
 rows=[]; features=[]; masks={}
 for h in HEATS:
  for mode in MODES:
   # periodic unique masks only; H0 one unique, phase proxy two; H1 2 unique, avoid weighting replicas
   seen=set()
   for rep in range(REPS if mode not in ('H0','H1','phase') else 12):
    v,b,i,j,k=observed(h,rep,mode); key=(i.tobytes(),j.tobytes(),k.tobytes())
    if key in seen:continue
    seen.add(key); name=f'{h}_{mode}_{rep}'; masks[name+'_o']=i;masks[name+'_g']=j;masks[name+'_s']=k
    a,ng,ns=f(v,b); features.append(a); rows.append(dict(heat=h,mode=mode,rep=rep,retention=len(i)/len(D[h][0]),n=len(i),full_n=len(D[h][0]),name=name))
 # H1 has only two unique masks; balance via sample weights RF class_weight, do not replicate.
 X=np.asarray(features); M=pd.DataFrame(rows); M.to_csv(OUT/'simulation_index.csv',index=False); np.savez_compressed(OUT/'masks.npz',**masks)
 np.save(OUT/'features.npy',X)
 # target evaluated only AFTER cross-heat tests and fixed thresholds, ablations.
 cols={'process':np.arange(ng),'spectrum':np.arange(ng,ng+ns),'fusion':np.arange(X.shape[1]),'no_cross':np.arange(ng+ns)}
 allpred=[]; metrics=[]; conf=[]; opens=[]; models={}; target=[]; ood_cal={}
 for label,c in cols.items():
  for h in HEATS:
   tr=(M.heat!=h)&M['mode'].isin(CL); te=(M.heat==h); a=X[:,c]; y=M['mode'].to_numpy()
   mod=fit(a[tr],y[tr]); prob=mod.predict_proba(a[te]); pred=mod.classes_[prob.argmax(1)]; tei=np.flatnonzero(te); known=np.isin(y[te],CL)
   # train-only robust feature scaling and nearest simulated neighbors. Calibrate distance from held-out known data later.
   scaler=RobustScaler(quantile_range=(10,90)).fit(a[tr]); zz=np.clip(scaler.transform(a[tr]),-100,100); zt=np.clip(scaler.transform(a[te]),-100,100)
   nn=NearestNeighbors(n_neighbors=1).fit(zz); dist=nn.kneighbors(zt)[0][:,0]/np.sqrt(len(c))
   for ii,idx in enumerate(tei):
    allpred.append(dict(view=label,heat=h,truth=y[idx],rep=M.rep[idx],pred=pred[ii],confidence=prob[ii].max(),distance=dist[ii],**{f'p_{cl}':prob[ii,list(mod.classes_).index(cl)] for cl in CL}))
   yy=y[te][known]; pp=pred[known]; rec=recall_score(yy,pp,labels=CL,average=None,zero_division=0)
   metrics.append(dict(view=label,heat=h,balanced_accuracy=balanced_accuracy_score(yy,pp),macro_f1=f1_score(yy,pp,labels=CL,average='macro',zero_division=0),**{f'recall_{k}':v for k,v in zip(CL,rec)}))
   for t,p,count in [(t,p,confusion_matrix(yy,pp,labels=CL)[i,j]) for i,t in enumerate(CL) for j,p in enumerate(CL)]:conf.append(dict(view=label,heat=h,truth=t,pred=p,count=int(count)))
  print('B1',label,flush=True)
 pred=pd.DataFrame(allpred); met=pd.DataFrame(metrics); met.to_csv(OUT/'B1_fold_metrics.csv',index=False); pd.DataFrame(conf).to_csv(OUT/'B1_confusion.csv',index=False)
 # fixed before target: max of per-heldout-heat 95th percentile distance (conservative OOD), confidence <.60 rejects
 for label,c in cols.items():
  dd=pred[(pred.view==label)&pred.truth.isin(CL)]; threshold=float(dd.groupby('heat').distance.quantile(.95).max()); sel=pred.view==label; pred.loc[sel,'reject']=(pred.loc[sel,'distance']>threshold)|(pred.loc[sel,'confidence']<.60)
  ood_cal[label]=threshold
 pred['binary_pred']=np.where(pred['p_H1']>=.5,'H1','H2')
 pred['binary_truth']=np.where(pred.truth=='H1','H1',np.where(pred.truth.isin(CL),'H2','open'))
 pred.to_csv(OUT/'B1_predictions.csv',index=False)
 binary=[]
 for (view,h),g in pred[pred.truth.isin(CL)].groupby(['view','heat']):
  # class-balanced H2 recall averages subtype recall rather than row count
  rr=g.groupby('truth').apply(lambda z:np.mean(z.binary_pred==z.binary_truth),include_groups=False)
  binary.append(dict(view=view,heat=h,H1=rr['H1'],H2=rr.drop('H1').mean(),balanced_accuracy=(rr['H1']+rr.drop('H1').mean())/2,random_recall=rr['H2-R']))
 pd.DataFrame(binary).to_csv(OUT/'B1_binary_metrics.csv',index=False)
 # per class balanced weighting for multiclass brier, reliability via macro heat classes
 for label,g in pred.groupby('view'):
  for h,gg in g.groupby('heat'):
   for mode,mm in gg.groupby('truth'):
    brier=np.nan if mode not in CL else float(np.mean(np.sum((mm[['p_'+c for c in CL]].values-np.eye(len(CL))[CL.index(mode)])**2,axis=1)))
    opens.append(dict(view=label,heat=h,mode=mode,n=len(mm),reject_rate=mm.reject.mean(),accuracy=(mm.pred==mode).mean() if mode in CL else np.nan,mean_confidence=mm.confidence.mean(),brier=brier,median_dist=mm.distance.median()))
 pd.DataFrame(opens).to_csv(OUT/'B1_rejection_calibration.csv',index=False)
 # B2: empirical duration based on average oxygen rate and progress-curve time; no ground truth from target.
 # inverse cumulative oxygen with unique levels; average times of repeated readings
 def inverse(v):
  d=v[:,0]-v[0,0]; u,ind,cnt=np.unique(d,return_index=True,return_counts=True); tt=.5*(ind+(cnt-1)/2); return np.interp(GRID,u/d[-1],tt)
 curves={h:inverse(D[h][0]) for h in HEATS}; rates={h:(D[h][0][-1,0]-D[h][0][0,0])/(.5*(len(D[h][0])-1)) for h in HEATS}
 b2=[]; ctest=[]
 for h in HEATS:
  tr=[k for k in HEATS if k!=h]; full=D[h][0]; n=len(full); fullx=D[h][2];
  # estimate duration from net oxygen / reference mean flow, with observed count lower bound, no fixed total oxygen
  for rep in range(80,120):
   v,s,i,j,k=observed(h,rep,'H2-R'); m=len(i); dose=v[-1,0]-v[0,0]; u=(v[:,0]-v[0,0])/dose; ord=np.linspace(0,1,m); true=.5*(i-i[0]); true_duration=.5*(n-1)
   durations=np.array([dose/rates[k] for k in tr]); T=max(.5*(m-1),np.median(durations)); lo=max(.5*(m-1),np.quantile(durations,.05)); hi=max(lo,np.quantile(durations,.95));
   # normalized reference time vs dose. Mix with uniform time to shrink staircase ambiguity; anchor first/last.
   profiles=[]
   for kk in tr:
    cr=curves[kk]; z=np.interp(u,GRID,(cr-cr[0])/(cr[-1]-cr[0])); z[0]=0;z[-1]=1; profiles.append(.5*z+.5*ord)
   # use cross-product of four reference duration and shapes to get empirical range, NOT nominal independent conformal guarantee
   paths=np.array([max(.5*(m-1),t)*z for t in durations for z in profiles]); axis=np.median(paths,axis=0); low,high=np.quantile(paths,[.05,.95],axis=0)
   uniform=T*ord; known=.5*(i[-1]-i[0])*ord
   b2.append(dict(heat=h,rep=rep,endpoint_preserved=bool(rep%2),retention=m/n,true_duration=true_duration,span_duration=true[-1],estimate_duration=T,mean_flow_duration_error=abs(T-true_duration),duration_covered=lo<=true_duration<=hi,duration_width=hi-lo,uniform_mae=np.mean(abs(uniform-true)),joint_mae=np.mean(abs(axis-true)),known_duration_uniform_mae=np.mean(abs(known-true)),position_coverage=np.mean((true>=low-1e-9)&(true<=high+1e-9)),position_width=np.mean(high-low)))
   # C validation only: exact axis (oracle) versus estimated axis; interpolating at truly missing times.
   grid=np.arange(i[0],i[-1]+1)*.5-.5*i[0]; miss=~np.isin(np.arange(i[0],i[-1]+1),i); yy=full[i[0]:i[-1]+1,1:]
   for name,t in [('oracle',true),('uniform_known',known),('uniform_est',uniform),('joint_est',axis)]:
    for c,gas in enumerate(('CO2','CO')):
     yhat=np.interp(grid,t,v[:,c+1]); err=yhat[miss]-yy[miss,c]; ct=np.trapz(yy[:,c],grid); est=np.trapz(yhat,grid)
     ctest.append(dict(heat=h,rep=rep,axis=name,gas=gas,mae=np.mean(abs(err)),rmse=np.sqrt(np.mean(err**2)),integral_rel_error=abs(est-ct)/(abs(ct)+1e-8)))
 pd.DataFrame(b2).to_csv(OUT/'B2_length_axis.csv',index=False); pd.DataFrame(ctest).to_csv(OUT/'C_validation_only.csv',index=False)
 # target now opened
 v,b,x=load(5); z,_,_=f(v,b)
 for label,c in cols.items():
  a=X[:,c]; y=M['mode'].to_numpy(); tr=M['mode'].isin(CL); threshold=ood_cal[label]
  for excluded in [0]+HEATS+[-1,-2]:
   tt=tr&(M.heat!=excluded);
   if excluded==-1:tt=tt&((M.retention<=.525)|(M['mode']=='H1'))
   if excluded==-2:tt=tt&((M.retention>=.525)|(M['mode']=='H1'))
   mod=fit(a[tt],y[tt]); p=mod.predict_proba(z[c][None,:])[0]; sc=RobustScaler(quantile_range=(10,90)).fit(a[tt]); nn=NearestNeighbors(n_neighbors=1).fit(np.clip(sc.transform(a[tt]),-100,100)); dist=float(nn.kneighbors(np.clip(sc.transform(z[c][None,:]),-100,100))[0][0,0]/np.sqrt(len(c)))
   target.append(dict(view=label,excluded_heat=excluded,pred=mod.classes_[p.argmax()],confidence=p.max(),distance=dist,distance_threshold=threshold,reject=bool(dist>threshold or p.max()<.60),**{f'p_{cl}':p[list(mod.classes_).index(cl)] for cl in CL}))
 pd.DataFrame(target).to_csv(OUT/'B3_target.csv',index=False)
 audit=[]
 for h in HEATS+[5]:
  vv=D[h][0] if h!=5 else v; dt=np.diff(vv[:,0]); p=dt[dt>1e-5]; audit.append(dict(heat=h,n=len(vv),net_oxygen=vv[-1,0]-vv[0,0],mean_flow_h0=(vv[-1,0]-vv[0,0])/(.5*(len(vv)-1)),zero_fraction=np.mean(dt<1e-5),positive_mean=p.mean(),positive_p90=np.quantile(p,.9)))
 pd.DataFrame(audit).to_csv(OUT/'raw_audit.csv',index=False)
 dose=v[-1,0]-v[0,0]; t=[dose/r for r in rates.values()]; print('target conditional duration',t, 'median',np.median(t),flush=True)
 (OUT/'manifest.json').write_text(json.dumps(dict(seed=SEED,heats=HEATS,classes=CL,open_controls=OPEN,reps=REPS,target_duration_conditional=[float(i) for i in t],ood_thresholds=ood_cal,feature_count=int(X.shape[1]),raw_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((P/'Data').glob('*.xlsb'))}),indent=2))
 print(met.groupby('view').mean(numeric_only=True).to_string()); print(pd.DataFrame(b2).mean(numeric_only=True).to_string()); print(pd.DataFrame(target).query('excluded_heat==0').to_string(index=False));print(pd.DataFrame(ctest).groupby(['axis','gas'])[['mae','rmse','integral_rel_error']].mean().to_string())
if __name__=='__main__':main()
