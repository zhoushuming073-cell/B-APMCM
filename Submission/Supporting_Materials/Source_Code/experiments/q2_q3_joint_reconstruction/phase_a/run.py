"""Phase A: blind compressed-index and oracle-gap LOHO. Five complete 6C heats only.
Q3 tree/boost residual models ported from repository curve_transfer/boosted_curve.
Q2 spline ported from instantaneous_flow/v4, fixed spacing/penalty for pilot.
"""
import argparse, hashlib, json, platform
from pathlib import Path
import numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator, BSpline
from scipy.optimize import lsq_linear
from scipy.ndimage import gaussian_filter1d
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import Ridge
from sklearn.metrics import confusion_matrix
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).parent
HEATS=['6C02058','6C02059','6C02060','6C02107','6C02108']
GRID=np.arange(0.,6001.,10.); K=24; SEED=20261128

def bands(w,x):
 out=[]
 for a,b in zip(np.linspace(345,1015,17)[:-1],np.linspace(345,1015,17)[1:]):
  v=x[:,(w>=a)&(w<b)]; hi,med=np.percentile(v,[95,50],axis=1);out.extend([np.log1p(v.mean(1)),np.log1p(hi)-np.log1p(med)])
 return np.stack(out,1)
def load():
 D={}; w=None
 for h in HEATS:
  with np.load(ROOT/(h+'.npz')) as z:
   x=z['X'];o=z['O'];g=z['G'];wl=z['wl'];assert w is None or np.array_equal(w,wl);w=wl
   D[h]={'O':o,'G':g,'X':x,'B':bands(w,x),'sha':str(z['sha'])}
 return D

def interp(s,v,n,pchip=False):
 t=np.arange(n)
 if pchip:return PchipInterpolator(s,v,axis=0)(t)
 if v.ndim==1:return np.interp(t,s,v)
 return np.column_stack([np.interp(t,s,z) for z in v.T])
def spline(s,o,n):
 t=np.arange(n)*.5;kn=np.r_[[0.]*4,np.arange(20,t[-1],20),[t[-1]]*4];nb=len(kn)-4
 b=BSpline(kn,np.eye(nb),3,extrapolate=False);a=b.antiderivative();A=a(t)-a(0);D=np.diff(np.eye(nb),n=2,axis=0);w=np.ones(len(s))
 for _ in range(2):
  fit=lsq_linear(np.vstack([A[s]*np.sqrt(w)[:,None],np.sqrt(10)*D]),np.r_[(o-o[0])*np.sqrt(w),np.zeros(len(D))],bounds=(0,np.inf),max_iter=120)
  r=o-o[0]-A[s]@fit.x;sc=max(.1,1.4826*np.median(abs(r-np.median(r))));w=np.minimum(1,1.345*sc/np.maximum(abs(r-np.median(r)),1e-9))
 return o[0]+A@fit.x,b(t)@fit.x

def trailing(a,n):
 p=np.vstack([np.zeros(a.shape[1]),np.cumsum(a,axis=0)]);e=np.arange(1,len(a)+1);s=np.maximum(0,e-n);return (p[e]-p[s])/(e-s)[:,None]
def prepare(o,b):
 t=np.arange(len(o))*.5; d=o-o[0];i=np.arange(len(t));q=[]
 for sec in [10,30,60]:
  j=np.maximum(0,i-int(sec/.5));q.append((d-d[j])/np.maximum(.5,t-t[j]))
 short=trailing(b,10);long=trailing(b,60);sp=np.column_stack([short,short-long,short-short[t<=60].mean(0)])
 return t,d,np.column_stack(q),sp

def rows(pre,lag):
 t,d,q,sp=pre;e=np.flatnonzero(t>=120);i=e-int(lag/.5);ti=t[i];do=d[i];phase=np.maximum.accumulate(do+1.25*lag*do/ti);p=np.column_stack([phase/3000,do/3000,ti/600,q[i]/5,do/ti/5]);return e,phase,np.column_stack([p,sp[i]])

def q3_fit(train):
 # Fixed 30s registered Q3 scenario, same published model hyperparameters.
 out=[];lag=30; R=[rows(prepare(d['O'],d['B']),lag) for d in train]
 for j in range(2):
  curves=[];valid=[]
  for d,(e,ph,x) in zip(train,R):
   k=np.r_[np.diff(ph)>0,True];curves.append(gaussian_filter1d(np.interp(GRID,ph[k],d['G'][e[k],j]),6,mode='nearest'));valid.append((GRID>=ph[0])&(GRID<=ph[-1]))
  C=np.array(curves);V=np.array(valid)
  def shared(ix):
   c=C[ix];v=V[ix];return np.divide((c*v).sum(0),v.sum(0),out=c.mean(0),where=v.sum(0)>0)
  xx=[];yy=[];ww=[]
  for k,(d,(e,ph,x)) in enumerate(zip(train,R)):
   base=shared(np.arange(len(train))!=k);res=d['G'][e,j]-np.interp(ph,GRID,base);xx.append(x[::4]);yy.append(res[::4]);ww.append(np.full(len(xx[-1]),1/len(xx[-1])))
  w=np.concatenate(ww);m=ExtraTreesRegressor(n_estimators=96,min_samples_leaf=20,max_features=.65,random_state=20261127,n_jobs=1) if j==0 else HistGradientBoostingRegressor(loss='squared_error',learning_rate=.04,max_iter=160,max_leaf_nodes=7,min_samples_leaf=30,l2_regularization=10.,early_stopping=False,random_state=20261127)
  m.fit(np.vstack(xx),np.concatenate(yy),sample_weight=w if j==0 else w/w.mean());out.append((shared(np.ones(len(train),bool)),m))
 return out

def q3_predict(models,o,b):
 e,ph,x=rows(prepare(o,b),30);y=np.full((len(o),2),np.nan)
 for j,(base,m) in enumerate(models):y[e,j]=np.maximum(0,np.interp(ph,GRID,base)+.5*m.predict(x))
 return y

def q2features(o,q,lag):
 u=(o-o[0])/max(o[-1]-o[0],1);i=np.arange(len(o));k=np.maximum(0,i-int(lag/.5));return np.column_stack([u,np.maximum(u[:,None]-[.15,.4,.7,.9],0),q[k]/5,q[k]**2/25])
def q2fit(train,lag=14):
 # Weak 14s apparent lag, compare against zero-lag and no lag in validation.
 xx=[];yy=[];ww=[]
 for d in train:
  n=len(d['O']);o,q=spline(np.arange(n),d['O'],n);xx.append(q2features(o,q,lag)[::4]);yy.append(d['G'][::4]);ww.append(np.full(len(xx[-1]),1/len(xx[-1])))
 return Ridge(alpha=.01).fit(np.vstack(xx),np.vstack(yy),sample_weight=np.concatenate(ww))

def masks(n,m,kind,rng):
 if kind=='random':return np.r_[0,np.sort(rng.choice(np.arange(1,n-1),m-2,False)),n-1]
 if kind=='regular':return np.rint(np.linspace(0,n-1,m)).astype(int)
 # Exact-count bursty sampling using randomized runs; endpoint retention explicit.
 p=m/n;state=True;a=np.zeros(n,bool);cyc=int(kind[6:]);
 for i in range(n):
  a[i]=state
  if rng.random()<(1/max(1,cyc*(p if state else 1-p))):state=not state
 a[0]=a[-1]=True;delta=a.sum()-m
 if delta>0:a[rng.choice(np.flatnonzero(a[1:-1])+1,delta,False)]=False
 elif delta<0:a[rng.choice(np.flatnonzero(~a[1:-1])+1,-delta,False)]=True
 return np.flatnonzero(a)

def feat(o,g,b,a,z):
 u=(o[a]-o[0])/max(o[-1]-o[0],1);do=o[z]-o[a];dg=np.abs(g[z]-g[a]);db=np.abs(b[z]-b[a]);return np.column_stack([u,do,g[a],dg,db.mean(1),db.max(1),db[:,::2].mean(1),db[:,1::2].mean(1),db])
def gapfit(train):
 x=[];y=[]
 for d in train:
  n=len(d['O'])
  for k in range(1,K+1):
   a=np.arange(0,n-k,12);x.append(feat(d['O'],d['G'],d['B'],a,a+k));y.append(np.full(len(a),k))
 X=np.vstack(x);Y=np.concatenate(y);models={}
 for name,cols in [('O',[0,1]),('Gspec',list(range(2,X.shape[1]))),('joint',list(range(X.shape[1])))]:
  model=RandomForestClassifier(n_estimators=24,max_depth=8,min_samples_leaf=12,random_state=SEED,n_jobs=1);model.fit(X[:,cols],Y);models[name]=(model,cols)
 return models

def dp(logp,n):
 # exact total span, MAP conditional on proposed n; equal priors over compositions at fixed n.
 m=len(logp)+1;prev=np.full(n,-np.inf);prev[0]=0;back=np.zeros((m,n),np.int8)
 for j in range(1,m):
  v=np.full(n,-np.inf);bp=back[j]
  for k in range(1,K+1):
   a=prev[:-k]+logp[j-1,k-1];cur=v[k:];better=a>cur;cur[better]=a[better];bp[k:][better]=k
  prev=v
 if not np.isfinite(prev[-1]):raise ValueError('infeasible')
 s=np.empty(m,int);s[-1]=n-1
 for j in range(m-1,0,-1):s[j-1]=s[j]-back[j,s[j]]
 assert s[0]==0 and np.all(np.diff(s)>0);return s

def mechfeatures(o,g,b):
 a=np.arange(len(o)-1);f=feat(o,g,b,a,a+1);f=f[:,1:10];return np.r_[np.quantile(f,[0,.25,.5,.75,.9,.99],axis=0).ravel(),(f==0).mean(0),np.mean(f,0),np.std(f,0),np.mean((f[:-1]-f.mean(0))*(f[1:]-f.mean(0)),0)/(f.var(0)+1e-8)]
KINDS=['random','regular','bursty8','bursty16']
def mechfit(train,rng):
 X=[];y=[]
 for d in train:
  for kind in KINDS:
   for _ in range(25):
    s=masks(len(d['O']),775,kind,rng);X.append(mechfeatures(d['O'][s],d['G'][s],d['B'][s]));y.append(kind)
 return RandomForestClassifier(n_estimators=60,min_samples_leaf=3,random_state=SEED,n_jobs=1).fit(X,y)

def score(y,p):
 e=p-y;return dict(mae=float(np.mean(abs(e))),rmse=float(np.sqrt(np.mean(e**2))),r2=float(1-np.sum(e**2)/max(np.sum((y-y.mean())**2),1e-12)))
def restore(s,o,g,b,n,model2,model3):
 ol=interp(s,o,n);bl=interp(s,b,n);gl=interp(s,g,n);gp=interp(s,g,n,True);os,q=spline(s,o,n)
 g2=np.maximum(0,model2[14].predict(q2features(os,q,14)));g3=q3_predict(model3,ol,bl)
 # Local residual correction anchors predictions to actual available values. Weight .5 fixed before test.
 def corrected(pred):
  valid=np.isfinite(pred[:,0]);v=s[valid[s]];out=gl.copy()
  if len(v)>1:
   z=np.flatnonzero(valid);base=pred[z]+np.column_stack([np.interp(z,v,g[np.searchsorted(s,v),j]-pred[v,j]) for j in range(2)]);out[z]=.5*gp[z]+.5*np.maximum(0,base)
  out[s]=g;return out
 p2=corrected(g2);p3=corrected(g3);joint=(p2+p3)/2
 return {'linear':(ol,gl),'pchip':(interp(s,o,n,True),gp),'Q2':(os,p2),'Q3':(ol,p3),'joint':(os,joint),**{f'Q2_lag{lag}':(os,corrected(np.maximum(0,model2[lag].predict(q2features(os,q,lag))))) for lag in [0,36]}},bl

def syncfeatures(o,g,b):
    a=np.column_stack([np.diff(o)>0,np.diff(g,axis=0)!=0,np.abs(np.diff(b,axis=0)).mean(1),np.abs(np.diff(b[:,::2],axis=0)).mean(1)])
    def corr(x,y):
        x=x-x.mean();y=y-y.mean();return float(x@y/max(np.linalg.norm(x)*np.linalg.norm(y),1e-12))
    return np.array([corr(a[:,i],a[:,j]) for i,j in [(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(2,3),(1,4),(2,4)]])
def syncfit(train,rng):
    X=[];Y=[]
    for d in train:
        n=len(d['O'])
        for _ in range(40):
            s=masks(n,775,'random',rng);t=masks(n,775,'random',rng);u=masks(n,775,'random',rng)
            for label,sg,sb in [('shared',s,s),('spectra_independent',s,t),('all_independent',t,u)]:
                X.append(syncfeatures(d['O'][s],d['G'][sg],d['B'][sb]));Y.append(label)
    return RandomForestClassifier(n_estimators=80,min_samples_leaf=5,random_state=SEED,n_jobs=1).fit(X,Y)
def main(rep):
 D=load(); rng=np.random.default_rng(SEED);time=[];value=[];mechanism=[];maskrows=[];audit=[];spec=[];sync=[];choices=[]
 for h,d in D.items():
  audit.append(dict(heat=h,rows=len(d['O']),sha256=d['sha'],oxygen_net=d['O'][-1]-d['O'][0]));train=[v for k,v in D.items() if k!=h];m2={lag:q2fit(train,lag) for lag in [0,14,36]};m3=q3_fit(train);gm=gapfit(train);mc=mechfit(train,rng);sm=syncfit(train,np.random.default_rng(SEED+HEATS.index(h)));ref=np.median([(z['O'][-1]-z['O'][0])/(len(z['O'])-1) for z in train]);n=len(d['O']);print('fold',h,flush=True)
  for kind in KINDS:
   for r in range(rep):
    s=masks(n,775,kind,rng);o=d['O'][s];g=d['G'][s];b=d['B'][s];m=len(s);nh=max(m,int(round((o[-1]-o[0])/ref))+1);nh=min(nh,(m-1)*K+1)
    f=feat(o,g,b,np.arange(m-1),np.arange(1,m));cand={'uniform':np.rint(np.linspace(0,nh-1,m)).astype(int)}
    for key,(model,cols) in gm.items():
     p=model.predict_proba(f[:,cols]);cand[key]=dp(np.log(np.maximum(p,1e-12)),nh)
    # Candidate selection via observed gas consistency, Q2 weak lag and Q3 models. No hidden truth.
    candidates=list(cand.values());loss=[]; common=np.logical_and.reduce([sh>=240 for sh in candidates])
    for sh in candidates:
     oi=interp(sh,o,nh);bi=interp(sh,b,nh);q=np.maximum(0,np.gradient(gaussian_filter1d(oi,10),.5));g2=m2[14].predict(q2features(oi,q,14))[sh];g3=q3_predict(m3,oi,bi)[sh];scale=np.maximum(np.std(g,0),1)
     loss.append(np.mean(((g[common]-g2[common])/scale)**2)+np.mean(((g[common]-g3[common])/scale)**2))
    choices.append(dict(heat=h,kind=kind,rep=r,chosen=list(cand)[int(np.argmin(loss))],**{f'loss_{k}':v for k,v in zip(cand,loss)}));cand['Q2Q3_select']=candidates[int(np.argmin(loss))]
    for key,sh in cand.items():
     e=sh-s;time.append(dict(heat=h,kind=kind,rep=r,method=key,length_error=nh-n,gap_accuracy=np.mean(np.diff(sh)==np.diff(s)),gap_mae=np.mean(abs(np.diff(sh)-np.diff(s))),time_mae_rows=np.mean(abs(e)),time_p95_rows=np.quantile(abs(e),.95)))
    pr=mc.predict_proba(mechfeatures(o,g,b)[None])[0];mechanism.append(dict(heat=h,kind=kind,rep=r,pred=mc.classes_[np.argmax(pr)],**{f'p_{k}':v for k,v in zip(mc.classes_,pr)}));maskrows.append(dict(heat=h,kind=kind,rep=r,true_idx=' '.join(map(str,s)),est_idx=' '.join(map(str,cand['Q2Q3_select']))))
    if kind=='random':
     rr=np.random.default_rng(SEED+1000*HEATS.index(h)+r);t=masks(n,775,'random',rr);u=masks(n,775,'random',rr)
     for label,sg,sb in [('shared',s,s),('spectra_independent',s,t),('all_independent',t,u)]:
      pp=sm.predict_proba(syncfeatures(o,d['G'][sg],d['B'][sb])[None])[0];sync.append(dict(heat=h,rep=r,kind=label,pred=sm.classes_[np.argmax(pp)],**{f'p_{k}':v for k,v in zip(sm.classes_,pp)}))
    missing=np.setdiff1d(np.arange(n),s)
    for task,sh,N in [('oracle',s,n),('blind',cand['Q2Q3_select'],nh)]:
     preds,bb=restore(sh,o,g,b,N,m2,m3)
     # Absolute time comparison on overlap only for blind; never stretch to true length.
     mi=missing[missing<N]
     for method,(oo,gg) in preds.items():
      for j,name in enumerate(['O','CO2','CO']):
       y=d['O'] if j==0 else d['G'][:,j-1];p=oo if j==0 else gg[:,j-1];res=score(y[mi],p[mi]);value.append(dict(heat=h,kind=kind,rep=r,task=task,method=method,variable=name,coverage=len(mi)/len(missing),**res,integral_rel_error=(float((np.trapezoid(p,dx=.5)-np.trapezoid(y,dx=.5))/max(abs(np.trapezoid(y,dx=.5)),1e-8)) if j else np.nan)))
     if kind=='random':
      # All 2047 channels, local linear baseline; no learned inverse spectrum claim.
      xp=interp(sh,d['X'][s],N);yt=d['X'][mi].astype(float);pt=xp[mi];cos=np.sum(yt*pt,1)/np.maximum(np.linalg.norm(yt,axis=1)*np.linalg.norm(pt,axis=1),1e-12);spec.append(dict(heat=h,rep=r,task=task,cosine_median=np.median(cos),nrmse=np.sqrt(np.mean((pt-yt)**2))/np.std(yt),band_rmse=np.sqrt(np.mean((bb[mi]-d['B'][mi])**2))))
  pd.DataFrame(time).to_csv(ROOT/'time.csv',index=False);pd.DataFrame(value).to_csv(ROOT/'value.csv',index=False);pd.DataFrame(mechanism).to_csv(ROOT/'mechanism.csv',index=False);pd.DataFrame(maskrows).to_csv(ROOT/'masks.csv',index=False);pd.DataFrame(spec).to_csv(ROOT/'spectra.csv',index=False);pd.DataFrame(audit).to_csv(ROOT/'audit.csv',index=False);pd.DataFrame(sync).to_csv(ROOT/'sync.csv',index=False);pd.DataFrame(choices).to_csv(ROOT/'choices.csv',index=False)
 print('DONE',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rep',type=int,default=10);args=p.parse_args()
 with threadpool_limits(1):main(args.rep)
