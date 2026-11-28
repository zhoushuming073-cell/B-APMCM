"""Report-based E2 reimplementation, NOT the missing original source."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import rankdata

CONFIGS=[('main',90,110,1,0,40,8),('quadratic',90,110,2,0,40,8),('ramp20',90,110,1,20,40,8),('inertia80',90,110,1,0,80,8),('post140',90,140,1,0,40,8),('lag120',120,140,1,0,40,8),('short',60,80,1,0,40,8),('pen4',90,110,1,0,40,4),('pen16',90,110,1,0,40,16)]

def responses(t,ds,ts,ramp):
    z=[]; params=[]
    for d in ds:
        for T in ts:
            shifts=np.linspace(-ramp/2,ramp/2,9) if ramp else [0.]
            x=t[:,None]-d-np.array(shifts)
            v=(x>=0).astype(float) if T==0 else -np.expm1(-np.maximum(x,0)/T)
            z.append(v.mean(1));params.append((d,T))
    return np.asarray(params),np.array(z).T

def residual_basis(t,degree,limit,ramp,cap):
    B=np.column_stack([(t/100)**j for j in range(degree+1)])
    U=np.linalg.qr(B)[0];par,Z=responses(t,range(0,limit+1,2),[0,2,5,10,20,40]+([80] if cap==80 else []),ramp)
    V=Z-U@(U.T@Z);norm=np.linalg.norm(V,axis=0);good=norm>1e-10
    V=V[:,good]/norm[good];return U,par[good],V

def select(Y,U,V):
    Y=np.asarray(Y);res=Y-U@(U.T@Y);a=V.T@res;j=np.argmax(a*a,axis=0)
    gain=np.take_along_axis(a*a,np.atleast_1d(j)[None,:],axis=0)[0] if Y.ndim==2 else a[j]**2
    return j,gain,res

def block_resample(e,rng,R,block=6):
    n=len(e);s=rng.integers(0,n,(R,(n+block-1)//block));idx=(s[:,:,None]+np.arange(block))%n
    return e[idx.reshape(R,-1)[:,:n]].T

def run(inp,out,rep):
    p=pd.read_csv(inp/'profiles.csv');r=pd.read_csv(inp/'regimes.csv');out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(20261128);rows=[]
    for tag,limit,post,deg,ramp,cap,pen in CONFIGS:
        for (h,sc),g in r[r.penalty==pen].groupby(['attachment','scenario']):
            g=g.sort_values('start_s').reset_index(drop=True);f=p[(p.attachment==h)&(p.scenario==sc)]
            a=f.assign(bin=(f.time_s//2).astype(int)).groupby('bin')[['CO','CO2']].mean()
            for j in range(1,len(g)):
                l,v=g.iloc[j-1],g.iloc[j];event=int(v.start_s);change=v.flow_mean-l.flow_mean
                if abs(change)<.5 or l.duration_s<40 or v.duration_s<post:continue
                ids=np.arange((event-30)//2,(event+post)//2);win=a.reindex(ids)
                if win.isna().any().any():continue
                t=2*ids+1-event;U,par,V=residual_basis(t,deg,limit,ramp,cap)
                for gas in ['CO','CO2']:
                    y=win[gas].values;i,gain,e=select(y,U,V);sse0=e@e;sse=sse0-gain
                    fitted=y-e+V[:,i]*(V[:,i]@e);res=y-fitted
                    if tag=='main':
                        ys=block_resample(e,rng,rep);_,null,_=select(ys,U,V);pv=(1+np.sum(null>=gain))/(rep+1)
                        ys=fitted[:,None]+block_resample(res,rng,rep);ii,_,_=select(ys,U,V);lo,hi=np.quantile(par[ii,0],[.05,.95])
                    else:pv=lo=hi=np.nan
                    all_sse=sse0-(V.T@e)**2;near=par[all_sse<=1.05*sse+1e-12,0]
                    rows.append(dict(config=tag,heat=h,scenario=sc,event_s=event,gas=gas,event_type='first_rise' if j==1 and change>0 else 'later',old=l.flow_mean,new=v.flow_mean,delay_s=par[i,0],inertia_s=par[i,1],sse=sse,baseline_sse=sse0,p=pv,bootstrap_p05=lo,bootstrap_p95=hi,near_min=near.min(),near_max=near.max()))
    d=pd.DataFrame(rows);d['holm_p']=np.nan;ix=d.index[(d.config=='main')&(d.heat!=5)];order=ix[np.argsort(d.loc[ix,'p'])];d.loc[order,'holm_p']=np.minimum(1,np.maximum.accumulate(d.loc[order,'p'].values*(len(order)-np.arange(len(order)))))
    d.to_csv(out/'events.csv',index=False);s=d[d.heat!=5].groupby(['config','event_type','gas']).agg(n=('delay_s','size'),median_delay_s=('delay_s','median')).reset_index();s.to_csv(out/'summary.csv',index=False)
    print(s.to_string(index=False));print('main events');print(d[(d.config=='main')&(d.heat!=5)][['heat','event_s','gas','delay_s','inertia_s','p','holm_p']].to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--rep',type=int,default=399);a=p.parse_args();run(a.input_dir,a.out,a.rep)
