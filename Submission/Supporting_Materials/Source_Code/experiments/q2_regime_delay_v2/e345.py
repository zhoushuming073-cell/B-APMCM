import numpy as np,pandas as pd
from scipy.signal import lfilter
from scipy.interpolate import BSpline
from pathlib import Path
import argparse

def design(p,r,sc='nine',pen=8,limit=90,spacing=120,start=0,end=800):
    ds=np.arange(0,limit+1,6); pars=np.array([(a,b,c) for a in ds for b in ds for c in (0,10,30)]); B=[];X=[];Y=[];H=[]
    knots=np.r_[[0.]*4,np.arange(spacing,800,spacing),[800.]*4]
    for (h,s),d in p.groupby(['attachment','scenario']):
        if (h==5 and s!=sc) or (h!=5 and s!='H0'):continue
        d=d.sort_values('time_s');t=d.time_s.values;n=int((t[-1]+np.median(np.diff(t)))//2);a=d.assign(bin=(t//2).astype(int)).groupby('bin')[['flow','CO','CO2']].mean().iloc[:n];t=np.arange(n)*2+1;q=a.flow.values;low=np.zeros(n,bool);keep=(t>=start)&(t<end)
        for v in r[(r.attachment==h)&(r.scenario==s)&(r.penalty==pen)].itertuples():
            if v.flow_mean<3.5:low|=(t>=v.start_s)&(t<v.end_s)
        def shift(x,d):
            k=d//2;return np.r_[np.zeros(k),x[:n-k]] if k else x.copy()
        l={d:shift(q*low,d) for d in ds};u={d:shift(q*~low,d) for d in ds};xx=[]
        for dl,dh,T in pars:
            z=l[dl]+u[dh]
            if T:k=np.exp(-2/T);z=lfilter([1-k],[1,-k],z)
            xx.append(z[keep])
        B.append(BSpline.design_matrix(t[keep],knots,3).toarray());X.append(np.array(xx).T);Y.append(a[['CO','CO2']].values[keep]);H.append(h)
    return pars,B,X,Y,H

class Fit:
    def __init__(self,D):
        self.p,self.B,self.X,self.Y,self.H=D;self.w=[1/len(b) for b in self.B];p=self.p;self.m={'zero':(p[:,0]==0)&(p[:,1]==0),'fixed':p[:,0]==p[:,1],'free':np.ones(len(p),bool),'monotone':p[:,0]>=p[:,1]};self.cache={}
        bb=np.array([w*b.T@b for w,b in zip(self.w,self.B)]);bx=np.array([w*b.T@x for w,b,x in zip(self.w,self.B,self.X)]);xx=np.array([w*(x*x).sum(0) for w,x in zip(self.w,self.X)])
        for h in [-1,*range(len(self.H))]:
            i=np.array([j for j in range(len(self.H)) if j!=h]);inv=np.linalg.pinv(bb[i].sum(0),rcond=1e-9);BX=bx[i].sum(0);proj=inv@BX;den=np.maximum(xx[i].sum(0)-(BX*proj).sum(0),1e-9);self.cache[h]=(i,inv,proj,den)
    def stats(self,Y):return np.array([w*b.T@y for w,b,y in zip(self.w,self.B,Y)]),np.array([w*x.T@y for w,x,y in zip(self.w,self.X,Y)]),np.array([w*(y*y).sum(0) for w,y in zip(self.w,Y)])
    def fit(self,st,h=-1):
        by,xy,yy=st;i,inv,proj,den=self.cache[h];BY=by[i].sum(0);beta=inv@BY;base=yy[i].sum(0)-(BY*beta).sum(0);num=xy[i].sum(0)-proj.T@BY;gain=num/den[:,None];imp=num*gain;j=np.arange(len(base));f={'baseline':(np.full(len(base),-1),np.zeros(len(base)),beta,base)}
        for m,mask in self.m.items():
            ii=np.flatnonzero(mask);k=ii[np.argmax(imp[ii],0)];a=gain[k,j];f[m]=(k,a,beta-proj[:,k]*a,base-imp[k,j])
        return f,base-imp
    def pred(self,f,h):
        k,a,b,_=f;z=self.B[h]@b;good=k>=0
        if good.any():z[:,good]+=self.X[h][:,k[good]]*a[good]
        return z
    def cv(self,Y,st):
        scores={m:[] for m in ['baseline',*self.m]};idx={m:[] for m in scores}
        for h in range(len(Y)):
            f,_=self.fit(st,h)
            for m,v in f.items():scores[m].append(np.mean((Y[h]-self.pred(v,h))**2,0));idx[m].append(v[0])
        return {m:np.array(v) for m,v in scores.items()},idx

def run(root,out,R):
    p=pd.read_csv(root/'profiles.csv');r=pd.read_csv(root/'regimes.csv');rows=[];folds=[];profiles=[]
    for tag,sc,pen,lim,sp,st in [('primary','nine',8,90,120,0),('trend60','nine',8,90,60,0),('wide120','nine',8,120,120,0),('omit120','nine',8,90,120,120),('pen4','nine',4,90,120,0),('pen16','nine',16,90,120,0),('H0','H0',8,90,120,0),('H1','H1',8,90,120,0)]:
        F=Fit(design(p,r,sc,pen,lim,sp,st));
        if tag=='primary':primary=F
        for k,gas in enumerate(['CO','CO2']):
            y=[v[:,k:k+1] for v in F.Y];s=F.stats(y);f,loss=F.fit(s);cv,ids=F.cv(y,s)
            for m,(i,a,b,e) in f.items():
                d=F.p[i[0]] if i[0]>=0 else [np.nan]*3;rows.append([tag,gas,m,*d,a[0],np.sqrt(max(0,e[0])/len(y)),np.sqrt(cv[m].mean())])
                for h,j in enumerate(ids[m]):folds.append([tag,gas,m,F.H[h],*(F.p[j[0]] if j[0]>=0 else [np.nan]*3),np.sqrt(cv[m][h,0])])
            for d,e in zip(F.p,loss[:,0]):profiles.append([tag,gas,*d,np.sqrt(max(0,e)/len(y))])
        print(tag,flush=True)
    pd.DataFrame(rows,columns='config gas model low high inertia gain train_rmse loho_rmse'.split()).to_csv(out/'real_models.csv',index=False);pd.DataFrame(folds,columns='config gas model heat low high inertia rmse'.split()).to_csv(out/'loho_folds.csv',index=False);pd.DataFrame(profiles,columns='config gas low high inertia rmse'.split()).to_csv(out/'loss_profiles.csv',index=False)
    # Common support avoids unsupported long-tail extrapolation in leave-one-heat evaluation.
    for tag,sc,lim,sp,end in [('common650','nine',90,120,650),('common650_trend60','nine',90,60,650),('common650_wide120','nine',120,120,650),('common380_H0','H0',90,120,380),('common650_H1','H1',90,120,650)]:
        F=Fit(design(p,r,sc,8,lim,sp,0,end))
        if tag=='common650':primary=F
        for k,gas in enumerate(['CO','CO2']):
            y=[v[:,k:k+1] for v in F.Y];s=F.stats(y);f,loss=F.fit(s);cv,ids=F.cv(y,s)
            for m,(i,a,b,e) in f.items():
                d=F.p[i[0]] if i[0]>=0 else [np.nan]*3;rows.append([tag,gas,m,*d,a[0],np.sqrt(max(0,e[0])/len(y)),np.sqrt(cv[m].mean())])
                for h,j in enumerate(ids[m]):folds.append([tag,gas,m,F.H[h],*(F.p[j[0]] if j[0]>=0 else [np.nan]*3),np.sqrt(cv[m][h,0])])
            for d,e in zip(F.p,loss[:,0]):profiles.append([tag,gas,*d,np.sqrt(max(0,e)/len(y))])
        print(tag,flush=True)
    pd.DataFrame(rows,columns='config gas model low high inertia gain train_rmse loho_rmse'.split()).to_csv(out/'real_models.csv',index=False);pd.DataFrame(folds,columns='config gas model heat low high inertia rmse'.split()).to_csv(out/'loho_folds.csv',index=False);pd.DataFrame(profiles,columns='config gas low high inertia rmse'.split()).to_csv(out/'loss_profiles.csv',index=False)
    F=primary;rng=np.random.default_rng(20261128);rows=[]
    for k,gas in enumerate(['CO','CO2']):
        y=[v[:,k:k+1] for v in F.Y];f,_=F.fit(F.stats(y));base=[F.pred(f['baseline'],h)[:,0] for h in range(len(y))];res=[v[:,0]-b for v,b in zip(y,base)];sd=np.sqrt(np.mean([np.mean(e**2) for e in res]));B=np.vstack([np.sqrt(w)*b for w,b in zip(F.w,F.B)])
        for case,dl,dh,snr in [('zero_response',0,0,0),('constant',36,36,1),('decreasing',48,12,1),('increasing',12,48,1),('weak',48,12,.5),('stress',48,12,1)]:
            i=np.flatnonzero(np.all(F.p==[dl,dh,10],1))[0];xx=[x[:,i] for x in F.X];z=np.concatenate([np.sqrt(w)*x for w,x in zip(F.w,xx)]);z-=B@np.linalg.lstsq(B,z,rcond=None)[0];a=snr*sd/max(np.sqrt((z*z).sum()/len(y)),1e-8);Y=[]
            for h,b in enumerate(base):
                n=len(b);yy=np.empty((n,R))
                for j in range(R):
                    e=res[rng.choice([i for i in range(len(y)) if i!=h])];e=e-e.mean();ix=rng.integers(0,len(e),size=(n+5)//6);noise=e[(ix[:,None]+np.arange(6))%len(e)].ravel()[:n];bg=b;amp=a
                    if case=='stress':bg=np.interp(np.arange(n)-rng.integers(-5,6),np.arange(n),b);amp=a*rng.uniform(.7,1.3)
                    yy[:,j]=bg+amp*xx[h]+noise
                Y.append(yy)
            s=F.stats(Y);f,_=F.fit(s);cv,_=F.cv(Y,s)
            for m in ['fixed','free','monotone']:
                g=1-cv[m].mean(0)/cv['baseline'].mean(0);gf=1-cv[m].mean(0)/cv['fixed'].mean(0)
                for j,dd in enumerate(F.p[f[m][0]]):rows.append([gas,case,m,j,dl if snr else np.nan,dh if snr else np.nan,*dd,g[j],gf[j]])
            print(gas,case,flush=True)
    d=pd.DataFrame(rows,columns='gas case model rep true_low true_high low high inertia gain gain_vs_fixed'.split());d.to_csv(out/'simulation_replicates.csv',index=False);rows=[]
    for (g,m),v in d.groupby(['gas','model']):
        th=np.quantile(v[(v.case=='zero_response')&(v.rep<R//2)].gain,.95);tf=np.quantile(v[(v.case=='constant')&(v.rep<R//2)].gain_vs_fixed,.95)
        for c,s in v.groupby('case'):
            e=abs(s.low-s.true_low);f=abs(s.high-s.true_high);t=s[s.rep>=R//2] if c in ['zero_response','constant'] else s;rows.append([g,c,m,e.mean(),f.mean(),((e<=6)&(f<=6)).mean() if c!='zero_response' else np.nan,(s.low>s.high).mean(),(s.low==s.high).mean(),s.gain.median(),s.gain_vs_fixed.median(),th,(t.gain>th).mean(),tf,(t.gain_vs_fixed>tf).mean(),len(t)])
    pd.DataFrame(rows,columns='gas case model mae_low mae_high both_within6 decreasing equal median_gain median_gain_vs_fixed threshold_null exceed_null threshold_fixed exceed_fixed n_test'.split()).to_csv(out/'simulation_summary.csv',index=False)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input-dir',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--simulations',type=int,default=100);v=a.parse_args();v.out.mkdir(parents=True,exist_ok=True);run(v.input_dir,v.out,v.simulations)
