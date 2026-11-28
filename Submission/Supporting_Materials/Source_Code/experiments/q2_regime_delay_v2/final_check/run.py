"""Final independent rolling-detrended cross-correlation check. Offline, exploratory."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import spearmanr
from numpy.lib.stride_tricks import sliding_window_view

def detr(x,dt,s):
    k=max(3,int(round(s/dt))); k+=1-k%2
    return x-pd.Series(x).rolling(k,center=True,min_periods=1).mean().to_numpy()

def unit(x,axis=-1):
    x=x-x.mean(axis=axis,keepdims=True); n=np.linalg.norm(x,axis=axis,keepdims=True)
    return x/np.maximum(n,1e-12)

def prepare(p,clock,flow,roll):
    out=[]
    for h,d in p.groupby('attachment'):
        d=d[d.scenario==('H1' if h==5 and clock=='H1' else 'H0')].sort_values('time_s')
        if h==5 and clock=='nine':continue
        t=d.time_s.to_numpy();dt=np.median(np.diff(t));o=d.O.to_numpy();q=d.flow.to_numpy()
        if flow=='sg':q=np.gradient(savgol_filter(o,int(round(10/dt))//2*2+1,3),dt)
        # 2s equal bins; last incomplete bin dropped
        n=int((t[-1]+dt)//2); a=pd.DataFrame(dict(b=(t//2).astype(int),q=q,CO=d.CO.to_numpy(),CO2=d.CO2.to_numpy())).groupby('b').mean().iloc[:n]
        q=a.q.to_numpy();x=detr(q,2,roll); ys={g:detr(a[g].to_numpy(),2,roll) for g in ['CO','CO2']}
        out.append((int(h),q,x,ys))
    return out

def make_windows(heats,w,maxlag,common=90):
    # Input window fixed; shifted response has same length and can extend beyond input window.
    W=w//2; L=maxlag//2; C=common//2; rows=[]
    for h,q,x,ys in heats:
        for i in range(0,len(q)-W-C+1,W//2):
            if np.std(x[i:i+W])<1e-6:continue
            rows.append((h,i,W,float(np.median(q[i:i+W])),unit(x[i:i+W]),L))
    return rows

def assign(rows):
    q=np.array([r[3] for r in rows]); a,b=np.quantile(q,[1/3,2/3]);return np.where(q<=a,0,np.where(q<=b,1,2)),a,b

def estimate(rows, ys, absolute=False):
    result=[]
    for h,i,W,q,x,L in rows:
        v=sliding_window_view(ys[h][i:i+W+L],W); r=unit(v)@x; k=int(np.argmax(abs(r) if absolute else r));result.append((2*k,float(r[k])))
    return np.array(result)

def stats(rows,groups,z):
    m=[float(np.median(z[groups==g,0])) for g in range(3)]; q=[float(np.median([r[3] for r,k in zip(rows,groups) if k==g])) for g in range(3)]
    hs=np.array([r[0] for r in rows]); dif=[]
    for h in sorted(set(hs)):
        a=z[(hs==h)&(groups==0),0];b=z[(hs==h)&(groups==2),0]
        if len(a) and len(b):dif.append(float(np.median(a)-np.median(b)))
    return dict(low=m[0],mid=m[1],high=m[2],q_low=q[0],q_mid=q[1],q_high=q[2],diff=m[0]-m[2],nonincreasing=int(m[0]>=m[1]>=m[2]),n=len(rows),matched=len(dif),matched_diff=float(np.median(dif)) if dif else np.nan,matched_positive=sum(a>0 for a in dif),median_peak=float(np.median(z[:,1])),boundary=float(np.mean((z[:,0]==0)|(z[:,0]==rows[0][-1]*2))))

def run(input,out,rep):
    p=pd.read_csv(input);out.mkdir(parents=True,exist_ok=True); summaries=[]; details=[]; rng=np.random.default_rng(20261128)
    configs=[('main','nine','spline',60,180,90,False),('w120','nine','spline',60,120,90,False),('w240','nine','spline',60,240,90,False),('roll30','nine','spline',30,180,90,False),('roll120','nine','spline',120,180,90,False),('lag30','nine','spline',60,180,30,False),('lag60','nine','spline',60,180,60,False),('sg','nine','sg',60,180,90,False),('H0','H0','spline',60,180,90,False),('H1','H1','spline',60,180,90,False),('absolute','nine','spline',60,180,90,True)]
    for tag,clock,flow,roll,w,lag,ab in configs:
        heats=prepare(p,clock,flow,roll);rows=make_windows(heats,w,lag); groups,a,b=assign(rows)
        for g in ['CO','CO2']:
            ys={h:y[g] for h,q,x,y in heats}; z=estimate(rows,ys,ab);s=stats(rows,groups,z); summaries.append(dict(config=tag,gas=g,cut1=a,cut2=b,**s))
            for r,k,v in zip(rows,groups,z):details.append(dict(config=tag,gas=g,heat=r[0],start=2*r[1],flow=r[3],group=k,delay=v[0],peak=v[1]))
        if tag=='main':main=(heats,rows,groups)
    pd.DataFrame(summaries).to_csv(out/'summary.csv',index=False);pd.DataFrame(details).to_csv(out/'windows.csv',index=False)
    heats,rows,groups=main; null=[]; sim=[]
    for g in ['CO','CO2']:
        ys={h:y[g] for h,q,x,y in heats}; real=stats(rows,groups,estimate(rows,ys))
        for j in range(rep):
            zz={h:np.roll(y,int(rng.integers(1,len(y)))) for h,y in ys.items()}; s=stats(rows,groups,estimate(rows,zz));null.append(dict(gas=g,rep=j,**s))
        # Inject known constant shifts into detrended observed oxygen, using other-heat detrended gas noise.
        # Simulated layer is the detrended 2s grid, not the original data pipeline.
        for snr in [.15,.5,1.0]:
            for lag in [10,30,60,80]:
                for j in range(rep//3):
                    yy={}
                    for h,q,x,y in heats:
                        e=ys[rng.choice([k for k in ys if k!=h])]; e=e[np.arange(len(x))%len(e)];e=np.roll(e,int(rng.integers(len(e))));e=e-e.mean();e=e/max(e.std(),1e-9)
                        dx=np.r_[np.zeros(lag//2),x[:-lag//2]]; dx=dx/max(dx.std(),1e-9); yy[h]=snr*dx+e
                    z=estimate(rows,yy);sim.append(dict(gas=g,snr=snr,true=lag,rep=j,mae=np.mean(abs(z[:,0]-lag)),hit6=np.mean(abs(z[:,0]-lag)<=6),median=np.median(z[:,0])))
    n=pd.DataFrame(null); n.to_csv(out/'null.csv',index=False); s=pd.DataFrame(sim);s.to_csv(out/'simulation.csv',index=False);s.groupby(['gas','snr','true'])[['mae','hit6','median']].mean().to_csv(out/'simulation_summary.csv')
    main_summary=pd.DataFrame(summaries).query("config=='main'")
    for g in ['CO','CO2']:
        z=n[n.gas==g];v=main_summary[main_summary.gas==g].iloc[0];print(g,'null monotone',z.nonincreasing.mean(),'p low-high',(1+(z['diff']>=v['diff']).sum())/(len(z)+1),'null median diff',z['diff'].median(),'null mean low/mid/high',z[['low','mid','high']].median().to_dict())
    print(pd.DataFrame(summaries).round(3).to_string(index=False));print(s.groupby(['gas','snr'])[['mae','hit6']].mean())
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--rep',type=int,default=300);v=a.parse_args();run(v.input,v.out,v.rep)
