"""Ridge/template model core adapted from run_expanded_search.py. Loaded by run.py."""
import numpy as np
from functools import lru_cache
from sklearn.linear_model import Ridge
D={}
lead=None

@lru_cache(None)
def features(h,d):
 a=D[h];i=np.searchsorted(a['t'],a['target_t']-d,side='right')-1;assert np.all(i>=0) and np.all(a['t'][i]<=a['target_t']-d);t=a['t'][i];O=a['O'][i];q=a['q'][i];u=np.maximum.accumulate(O+1.25*d*O/np.maximum(t,1));p=u/1000
 X=np.c_[p,p*p,p*p*p,np.maximum(p[:,None]-np.array([.5,1,1.5,2,2.5,3,3.5]),0)**2,q,a['q60'][i],O/np.maximum(t,1),t/100,q*p,a['q60'][i]*p]
 return u,X,a['S'][i],a['S32'][i]
@lru_cache(None)
def template(h,d,g):
 u=features(h,d)[0];y=D[h]['template_y'][D[h]['idx'],g];keep=np.r_[True,np.diff(u)>1e-7];return u[keep],y[keep]
G=np.linspace(0,5000,201)
@lru_cache(4096)
def prior(train,h,d,g):
 u=features(h,d)[0];V=np.array([np.interp(G,*template(j,d,g)) for j in train]);mu=V.mean(0);med=np.median(V,0);z=np.stack([D[j]['pref'] for j in train]);sd=np.maximum(z.std(0),1e-5);z=(z-z.mean(0))/sd;pt=np.clip((D[h]['pref']-np.stack([D[j]['pref'] for j in train]).mean(0))/sd,-3,3);s=max(mu.std(),1);coef=[]
 for v in V:
  A=np.c_[np.ones(len(mu)),mu/s];aa,bb=np.linalg.solve(A.T@A/len(mu)+np.eye(2)*.05,A.T@((v-mu)/s)/len(mu));coef.append([aa,np.log(np.clip(1+bb,.25,4))])
 aa,bb=Ridge(alpha=10).fit(z,coef).predict(pt[None])[0];sim=aa*s+np.exp(np.clip(bb,-.7,.7))*mu
 _,_,vt=np.linalg.svd(V-mu,full_matrices=False);phi=vt[:2];fp=mu+Ridge(alpha=10).fit(z,(V-mu)@phi.T).predict(pt[None])[0]@phi
 return {'median':np.interp(u,G,med),'sim':np.interp(u,G,sim),'fpcr':np.interp(u,G,fp)}
def design(h,d,mode):
 u,p,s,s32=features(h,d);phase=np.clip(u/3000,0,1.5)[:,None]
 if mode=='process':return p
 if mode=='spectral':return s
 if mode=='spectral32':return s32
 if mode=='fusion':return np.c_[p,s,s[:,:16]*(phase-.5)]
 if mode=='fusion32':return np.c_[p,s32,s[:,:16]*(phase-.5)]
 raise ValueError(mode)
def trainpredict(train,h,d,g,mode,base=None):
 X=[design(j,d,mode)[D[j]['train_rows']] for j in train];xt=design(h,d,mode);Y=[]
 for j in train:
  y=D[j]['y'][D[j]['idx'],g];Y.append((y if base is None else y-prior(tuple(k for k in train if k!=j),j,d,g)[base])[D[j]['train_rows']])
 mu=np.mean([x.mean(0) for x in X],0);sd=np.maximum(np.sqrt(np.mean([((x-mu)**2).mean(0) for x in X],0)),1e-6);X=[np.clip((x-mu)/sd,-5,5) for x in X];xt=np.clip((xt-mu)/sd,-5,5);X=[np.c_[np.ones(len(x)),x] for x in X];xt=np.c_[np.ones(len(xt)),xt]
 AA=np.array([x.T@x/len(x) for x in X]);bb=np.array([x.T@y/len(y) for x,y in zip(X,Y)]);reg=np.eye(xt.shape[1]);reg[0,0]=1e-8;outp={};a0=0 if base is None else prior(train,h,d,g)[base]
 for alpha in (.03,.3,3.):
  coef=np.linalg.solve(AA.mean(0)+alpha*reg,bb.mean(0));v=xt@coef
  for strength in ((1.,) if base is None else (.25,.5,1.)):
   outp[f'{mode}_{base or "direct"}_ridge{alpha}_s{strength}']=a0+strength*v
  if base is None and mode in ('spectral','fusion'):
   co=np.linalg.solve(AA+alpha*reg,bb[...,None]).squeeze(-1);outp[f'{mode}_experts_ridge{alpha}']=xt@co.mean(0)
 return outp
@lru_cache(128)
def candidates(train,h,g):
 assert h not in train
 d=lead(train,g);pr=prior(train,h,d,g);p={'process_template':pr['median'],'prior_sim':pr['sim'],'prior_fpcr':pr['fpcr']}
 for mode in ('process','spectral','spectral32','fusion','fusion32'):p.update(trainpredict(train,h,d,g,mode))
 for mode in ('process','fusion','fusion32'):
  for base in (('median',) if mode=='process' else ('median','sim' if g==0 else 'fpcr')):p.update(trainpredict(train,h,d,g,mode,base))
 return {k:np.maximum(v,0) for k,v in p.items()},d
def family(n):
 if n.startswith('prior'):return 'prior'
 if n.startswith('process'):return 'process'
 if n.startswith('spectral'):return 'spectral'
 if n.startswith('fusion'):return 'fusion'
 raise ValueError(n)
def score(y,v):
 e=y-v;return dict(r2=1-np.sum(e**2)/np.sum((y-y.mean())**2),rmse=np.sqrt(np.mean(e**2)),mae=np.mean(abs(e)))
