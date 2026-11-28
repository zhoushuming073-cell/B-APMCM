"""E6 report-based independent implementation; not the missing joint.py."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.signal import lfilter
from scipy.interpolate import BSpline
from scipy.ndimage import gaussian_filter1d
TGRID=[0,10,30,60]
MODELS=['baseline','shared_zero','shared_fixed','shared_free','shared_monotone','shared_reverse','independent']

def design(p,r,sc,limit,spacing,start,end,pen=8,proxy=None):
    delays=np.arange(0,limit+1,6); pairs=np.array([(a,b) for a in delays for b in delays]); B=[];X=[];Y=[];H=[];Q=[];LOW=[];K=[]
    knots=np.r_[[0.]*4,np.arange(spacing,800,spacing),[800.]*4]
    for (h,s),d in p.groupby(['attachment','scenario']):
        if (h==5 and s!=sc) or (h!=5 and s!='H0'):continue
        d=d.sort_values('time_s'); t=d.time_s.values; n=int((t[-1]+np.median(np.diff(t)))//2); a=d.assign(bin=(t//2).astype(int)).groupby('bin')[['flow','CO','CO2']].mean().iloc[:n];t=np.arange(n)*2+1;q=a.flow.values if proxy is None else proxy[h][:n];low=np.zeros(n,bool);keep=(t>=start)&(t<end)
        assert len(q)==n
        for v in r[(r.attachment==h)&(r.scenario==s)&(r.penalty==pen)].itertuples():
            if v.flow_mean<3.5:low|=(t>=v.start_s)&(t<v.end_s)
        def shift(v,d):
            k=int(d)//2;return np.r_[np.zeros(k),v[:n-k]] if k else v.copy()
        xx=[]
        for T in TGRID:
            z=q if T==0 else lfilter([1-np.exp(-2/T)],[1,-np.exp(-2/T)],q)
            l={d:shift(z*low,d) for d in delays};u={d:shift(z*~low,d) for d in delays}
            xx.append(np.array([l[dl]+u[dh] for dl,dh in pairs]).T[keep])
        B.append(BSpline.design_matrix(t[keep],knots,3).toarray());X.append(np.concatenate(xx,axis=1));Y.append(a[['CO','CO2']].values[keep]);H.append(h);Q.append(q);LOW.append(low);K.append(keep)
    return pairs,B,X,Y,H,Q,LOW,K

class Fit:
    def __init__(self,D):
        self.p,self.B,self.X,self.Y,self.H,self.Q,self.LOW,self.K=D;self.w=np.array([1/len(b) for b in self.B]);self.P=len(self.p);self.cache={}
        bb=np.array([w*b.T@b for w,b in zip(self.w,self.B)]);bx=np.array([w*b.T@x for w,b,x in zip(self.w,self.B,self.X)]);xx=np.array([w*(x*x).sum(0) for w,x in zip(self.w,self.X)])
        for h in [-1,*range(len(self.H))]:
            i=np.array([j for j in range(len(self.H)) if j!=h]);inv=np.linalg.pinv(bb[i].sum(0),rcond=1e-9);BX=bx[i].sum(0);proj=inv@BX;den=np.maximum(xx[i].sum(0)-(BX*proj).sum(0),1e-9);self.cache[h]=(i,inv,proj,den)
        self.masks={'shared_zero':np.all(self.p==0,axis=1),'shared_fixed':self.p[:,0]==self.p[:,1],'shared_free':np.ones(self.P,bool),'shared_monotone':self.p[:,0]>=self.p[:,1],'shared_reverse':self.p[:,0]<=self.p[:,1]}
    def stats(self,Y):return np.array([w*b.T@y for w,b,y in zip(self.w,self.B,Y)]),np.array([w*x.T@y for w,x,y in zip(self.w,self.X,Y)]),np.array([w*(y*y).sum(0) for w,y in zip(self.w,Y)])
    def fit(self,st,h=-1):
        by,xy,yy=st;i,inv,proj,den=self.cache[h];BY=by[i].sum(0);beta=inv@BY;base=yy[i].sum(0)-(BY*beta).sum(0);num=xy[i].sum(0)-proj.T@BY;gain=num/den[:,None];imp=num*gain;G=base.shape[0];cols=np.arange(G);f={'baseline':(np.full(G,-1),np.zeros(G),beta,base)}
        arr=imp.reshape(len(TGRID),self.P,G);inertia=arr.argmax(0);best=arr.max(0);norm=best/np.maximum(base,1e-12);pair_score=norm[:,0::2]+norm[:,1::2]
        for m,mask in self.masks.items():
            idx=np.flatnonzero(mask);k=np.repeat(idx[np.argmax(pair_score[idx],axis=0)],2);j=inertia[k,cols]*self.P+k;a=gain[j,cols];f[m]=(j,a,beta-proj[:,j]*a,base-imp[j,cols])
        j=imp.argmax(0);a=gain[j,cols];f['independent']=(j,a,beta-proj[:,j]*a,base-imp[j,cols]);return f,1-pair_score/2
    def pred(self,f,h):
        k,a,b,_=f;z=self.B[h]@b;good=k>=0
        if good.any():z[:,good]+=self.X[h][:,k[good]]*a[good]
        return z
    def cv(self,Y,st):
        scores={m:[] for m in MODELS};ids={m:[] for m in MODELS}
        for h in range(len(Y)):
            f,_=self.fit(st,h)
            for m,v in f.items():scores[m].append(np.mean((Y[h]-self.pred(v,h))**2,0));ids[m].append(v[0])
        return {m:np.array(v) for m,v in scores.items()},ids
    def params(self,k):return (*self.p[k%self.P],TGRID[k//self.P]) if k>=0 else (np.nan,)*3

def evaluate(F,tag,rows,folds):
    st=F.stats(F.Y);f,loss=F.fit(st);cv,ids=F.cv(F.Y,st)
    for m in MODELS:
        k,a,b,e=f[m];pa=[F.params(i) for i in k];rows.append(dict(config=tag,model=m,CO_low=pa[0][0],CO_high=pa[0][1],CO_T=pa[0][2],CO2_low=pa[1][0],CO2_high=pa[1][1],CO2_T=pa[1][2],CO_LOHO_RMSE=np.sqrt(cv[m][:,0].mean()),CO2_LOHO_RMSE=np.sqrt(cv[m][:,1].mean()),normalized_train_loss=np.mean(e/f['baseline'][3])))
        for i,h in enumerate(F.H):
            pa=[F.params(k) for k in ids[m][i]];folds.append(dict(config=tag,model=m,heat=h,CO_low=pa[0][0],CO_high=pa[0][1],CO_T=pa[0][2],CO2_low=pa[1][0],CO2_high=pa[1][1],CO2_T=pa[1][2],CO_RMSE=np.sqrt(cv[m][i,0]),CO2_RMSE=np.sqrt(cv[m][i,1])))
    return loss[:,0]

def spectral_proxies(p,raw):
    result={x:{} for x in ['brightness','shortwave','longwave']}
    for h,d in p[(p.attachment!=5)&(p.scenario=='H0')].groupby('attachment'):
        d=d.sort_values('time_s');z=np.load(raw/(d.heat.iloc[0]+'.npz'));x=np.log1p(z['x'][:,::32].astype(float));assert len(x)==len(d) and np.allclose(z['O'],d.O.values,rtol=0,atol=1e-10) and np.allclose(z['gas'],d[['CO2','CO']].values,rtol=0,atol=1e-10)
        for label,values in zip(result,[np.median(x,1),np.median(x[:,:21],1),np.median(x[:,-21:],1)]):
            v=values-np.median(values[d.time_s.values<10]);result[label][h]=pd.Series(v).groupby((d.time_s.values//2).astype(int)).mean().values
    return result

def simulate(F,rep,out):
    rng=np.random.default_rng(20261128);f,_=F.fit(F.stats(F.Y));base=[F.pred(f['baseline'],h) for h in range(len(F.H))];res=[y-b for y,b in zip(F.Y,base)];sd=np.sqrt(np.mean([np.mean(e**2,0) for e in res],0));B=np.vstack([np.sqrt(w)*b for w,b in zip(F.w,F.B)]);rows=[]
    cases=[('zero',34,34,0,False),('constant',34,34,.15,False),('decreasing',46,16,.15,False),('increasing',16,46,.15,False),('weak',46,16,.075,False),('misspec15',46,16,.15,True),('misspec35',46,16,.35,True)]
    for tag,dl,dh,snr,stress in cases:
        xx=[]
        for q,low,keep in zip(F.Q,F.LOW,F.K):
            tmp=[]
            for T in (13,23):
                z=gaussian_filter1d(q,2) if stress else q;z=lfilter([1-np.exp(-2/T)],[1,-np.exp(-2/T)],z);n=len(q)
                def shift(v,k):k=k//2;return np.r_[np.zeros(k),v[:n-k]] if k else v
                tmp.append((shift(z*low,dl)+shift(z*~low,dh))[keep])
            xx.append(np.column_stack(tmp))
        z=np.vstack([np.sqrt(w)*v for w,v in zip(F.w,xx)]);z-=B@np.linalg.lstsq(B,z,rcond=None)[0];amp=snr*sd/np.maximum(np.sqrt((z*z).sum(0)/len(base)),1e-12);Y=[]
        for h,b in enumerate(base):
            n=len(b);yy=np.empty((n,2*rep))
            for j in range(rep):
                e=res[rng.choice([k for k in range(len(base)) if k!=h])];e=e-e.mean(0);ix=rng.integers(0,len(e),size=(n+5)//6);noise=e[(ix[:,None]+np.arange(6))%len(e)].reshape(-1,2)[:n];bg=b;gain=amp
                if stress:
                    sh=rng.integers(-5,6);bg=np.column_stack([np.interp(np.arange(n)-sh,np.arange(n),b[:,g]) for g in range(2)]);gain=amp*rng.uniform(.6,1.4)
                yy[:,2*j:2*j+2]=bg+xx[h]*gain+noise
            Y.append(yy)
        st=F.stats(Y);f,_=F.fit(st);cv,_=F.cv(Y,st);norm=lambda m:np.mean((cv[m].mean(0)/np.maximum(cv['baseline'].mean(0),1e-12)).reshape(-1,2),1);free=norm('shared_free');fixed=norm('shared_fixed')
        for j,k in enumerate(f['shared_free'][0][::2]):
            a,b,T=F.params(k);rows.append(dict(case=tag,rep=j,true_low=dl if snr else np.nan,true_high=dh if snr else np.nan,low=a,high=b,both_within6=bool(abs(a-dl)<=6 and abs(b-dh)<=6) if snr else False,direction_correct=bool(np.sign(a-b)==np.sign(dl-dh)) if snr else False,gain=1-free[j],gain_vs_fixed=fixed[j]-free[j]))
        print('simulation',tag,flush=True)
    d=pd.DataFrame(rows);d.to_csv(out/'simulation.csv',index=False);th=d[(d.case=='zero')&(d.rep<rep//2)].gain.quantile(.95);tf=d[(d.case=='constant')&(d.rep<rep//2)].gain_vs_fixed.quantile(.95);summ=[]
    for tag,g in d.groupby('case'):
        test=g[g.rep>=rep//2] if tag in ['zero','constant'] else g;summ.append(dict(case=tag,n=len(g),both_within6=g.both_within6.mean() if tag!='zero' else np.nan,direction_correct=g.direction_correct.mean() if tag!='zero' else np.nan,decreasing=(g.low>g.high).mean(),increasing=(g.low<g.high).mean(),threshold=th,exceed_null=(test.gain>th).mean(),threshold_fixed=tf,exceed_fixed=(test.gain_vs_fixed>tf).mean()))
    pd.DataFrame(summ).to_csv(out/'simulation_summary.csv',index=False)

def main(inp,raw,out,rep):
    out.mkdir(parents=True,exist_ok=True);p=pd.read_csv(inp/'profiles.csv');r=pd.read_csv(inp/'regimes.csv');rows=[];folds=[]
    configs=[('main','nine',90,120,0,650,8),('trend60','nine',90,60,0,650,8),('trend180','nine',90,180,0,650,8),('wide','nine',120,120,0,650,8),('H0','H0',90,120,0,380,8),('H1','H1',90,120,0,650,8),('pen4','nine',90,120,0,650,4),('pen16','nine',90,120,0,650,16)]
    for tag,sc,lim,sp,start,end,pen in configs:
        F=Fit(design(p,r,sc,lim,sp,start,end,pen));loss=evaluate(F,tag,rows,folds)
        if tag=='main':primary=F;pd.DataFrame(dict(low=F.p[:,0],high=F.p[:,1],normalized_loss=loss)).to_csv(out/'main_loss.csv',index=False)
        print('real',tag,flush=True)
    if raw:
        for name,proxy in spectral_proxies(p,raw).items():
            for sp in (60,120,180):
                tag=f'{name}_{sp}';evaluate(Fit(design(p,r,'nine',90,sp,120,650,proxy=proxy)),tag,rows,folds);print('spectral',tag,flush=True)
    pd.DataFrame(rows).to_csv(out/'real_models.csv',index=False);pd.DataFrame(folds).to_csv(out/'loho_folds.csv',index=False)
    if rep:simulate(primary,rep,out)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input-dir',type=Path,required=True);p.add_argument('--raw-cache',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--rep',type=int,default=100);a=p.parse_args();main(a.input_dir,a.raw_cache,a.out,a.rep)
