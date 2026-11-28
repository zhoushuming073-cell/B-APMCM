"""V2 H1/H2 observed-fit sensitivity, conditional on four already frozen axes.
No reconstructed raw rows; H2 is aggregated on 2 s physical bins, with linear
interpolation only for empty internal bins in the derived analysis signal.
Historical nine-heat panel simulation is separately replayed unchanged.
"""
from pathlib import Path
import argparse, json, sys, importlib.util
import numpy as np
import pandas as pd

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True,help='q2_regime_delay_v2 source directory');p.add_argument('--core',type=Path,required=True,help='delivery_validation_h1_h2/validate_q2_core.py');p.add_argument('--input',type=Path,required=True);p.add_argument('--e1',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--rep',type=int,default=300);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    # E1 import uses the original package's experimental flow core.
    sys.path.insert(0,str(a.source.resolve().parent.parent));e1=load('e1',a.source/'e1.py');dmod=load('e345',a.source/'e345.py');fmod=load('final_v2',a.source/'final_check/run.py');core=load('q2core',a.core)
    profiles=pd.read_csv(a.e1/'profiles.csv');regimes=pd.read_csv(a.e1/'regimes.csv');raw=pd.read_csv(a.input);d=raw[raw.heat==core.H].sort_values('row');O=d.O.to_numpy(float);base=profiles[(profiles.attachment!=5)&(profiles.scenario=='H0')].copy();base_reg=regimes[(regimes.attachment!=5)&(regimes.scenario=='H0')].copy();nine=fmod.prepare(base,'nine','spline',60)
    qa=[];long=[];stage=[];dynamic=[];folds=[];rng=np.random.default_rng(20261129)
    cases=[('H1',None,None,None)]+list(core.SPECS)
    for scenario,span,seed,mode in cases:
        if scenario=='H1':
            fifth=profiles[(profiles.attachment==5)&(profiles.scenario=='H1')].copy();fr=regimes[(regimes.attachment==5)&(regimes.scenario=='H1')].copy();heats=fmod.prepare(pd.concat([base,fifth]),'H1','spline',60);qa.append(dict(scenario=scenario,duration_s=774,observed_rows=775,bins=len([h for h in heats if h[0]==5][0][1]),empty_bins=0,fit_success=True))
        else:
            t=core.axis(len(d),span,seed,mode);spacing,penalty,_=core.PARAMS[core.H];q,oh,ok=core.fit_integral_bspline(O,t,spacing,penalty,np.ones(len(t),bool));assert ok and q.min()>=-1e-10 and np.diff(oh).min()>=-1e-10
            n=int(t[-1]//2);bins=pd.DataFrame(dict(bin=(t//2).astype(int),flow=q,O=O,CO=d.CO.to_numpy(float),CO2=d.CO2.to_numpy(float))).groupby('bin').mean().reindex(np.arange(n));empty=int(bins.flow.isna().sum());bins=bins.interpolate(method='linear',limit_area='inside');assert bins.notna().all().all(), 'Cannot extrapolate empty endpoint bin'
            grid=np.arange(n)*2+1;fifth=bins.assign(attachment=5,heat=core.H,scenario=scenario,time_s=grid).reset_index(drop=True);qr=bins.flow.to_numpy();rs=[]
            for penalty in (4,8,16):
                for i,j in e1.segment(qr,penalty):
                    z=qr[i:j];rs.append(dict(attachment=5,heat=core.H,scenario=scenario,penalty=penalty,start_s=2*i,end_s=2*j,duration_s=2*(j-i),flow_mean=z.mean(),flow_median=np.median(z),flow_sd=z.std()))
            fr=pd.DataFrame(rs);heats=sorted(nine+[(5,qr,fmod.detr(qr,2,60),{g:fmod.detr(bins[g].to_numpy(),2,60) for g in ('CO','CO2')})],key=lambda x:x[0]);qa.append(dict(scenario=scenario,duration_s=span,observed_rows=len(t),bins=n,empty_bins=empty,fit_success=bool(ok)))
        pp=pd.concat([base,fifth],ignore_index=True);rr=pd.concat([base_reg,fr],ignore_index=True)
        # Original E3–E5 primary common650 model, all ten heats. Same model grid and LOHO.
        F=dmod.Fit(dmod.design(pp,rr,scenario,8,90,120,0,650));assert len(F.H)==10 and all(len(v)==325 for v in F.Y)
        for k,gas in enumerate(['CO','CO2']):
            y=[v[:,k:k+1] for v in F.Y];s=F.stats(y);f,_=F.fit(s);cv,ids=F.cv(y,s)
            for model,(i,g,b,e) in f.items():
                delay=F.p[i[0]] if i[0]>=0 else [np.nan]*3;dynamic.append(dict(scenario=scenario,gas=gas,model=model,low=delay[0],high=delay[1],inertia=delay[2],gain=g[0],train_rmse=np.sqrt(max(0,e[0])/len(y)),loho_rmse=np.sqrt(cv[model].mean())))
                for h,j in enumerate(ids[model]):folds.append(dict(scenario=scenario,gas=gas,model=model,attachment=F.H[h],rmse=np.sqrt(cv[model][h,0])))
        # Original positive rolling-correlation primary 180 s window, 90 s lag support.
        rows=fmod.make_windows(heats,180,90);groups,a0,b0=fmod.assign(rows)
        for gas in ['CO','CO2']:
            ys={h:y[gas] for h,q,x,y in heats};z=fmod.estimate(rows,ys);s=fmod.stats(rows,groups,z);null=[fmod.stats(rows,groups,fmod.estimate(rows,{h:np.roll(y,int(rng.integers(1,len(y)))) for h,y in ys.items()})) for _ in range(a.rep)];long.append(dict(scenario=scenario,gas=gas,cut1=a0,cut2=b0,**s,null_monotone=np.mean([v['nonincreasing'] for v in null]),null_tail=(1+sum(v['diff']>=s['diff'] for v in null))/(a.rep+1)))
        # Original direct-stage primary 60 s window/60 s detrend; all ten where matched.
        rows=[];lab=[];W=60;w=W//2
        for h,q,x,ys in heats:
            r=rr[(rr.attachment==h)&(rr.penalty==8)];low=r[(r.flow_mean<3.5)&(r.duration_s>=W)].sort_values('start_s');high=r[(r.flow_mean>=3.5)&(r.duration_s>=W)].sort_values('duration_s',ascending=False)
            if low.empty or high.empty:continue
            for label,v in [('low',low.iloc[0]),('high',high.iloc[0])]:
                lo=int(v.start_s)//2;hi=int(v.end_s)//2
                for i in range(lo,min(hi,len(q)-45)-w+1,w):
                    if np.std(x[i:i+w])<1e-6:continue
                    rows.append((h,i,w,float(np.median(q[i:i+w])),fmod.unit(x[i:i+w]),45));lab.append(label)
        hh=np.array([v[0] for v in rows]);lab=np.array(lab)
        def summarize(z):
            v=[]
            for h in np.unique(hh):
                lo=z[(hh==h)&(lab=='low'),0];hi=z[(hh==h)&(lab=='high'),0]
                if len(lo) and len(hi):v.append((h,np.median(lo),np.median(hi)))
            v=np.array(v);delta=v[:,1]-v[:,2];return v,float(np.median(delta)),int((delta>0).sum())
        for gas in ['CO','CO2']:
            ys={h:y[gas] for h,q,x,y in heats};z=fmod.estimate(rows,ys);v,diff,pos=summarize(z);null=[]
            for _ in range(a.rep):
                zz={h:np.roll(y,int(rng.integers(1,len(y)))) for h,y in ys.items()};_,dd,_=summarize(fmod.estimate(rows,zz));null.append(dd)
            stage.append(dict(scenario=scenario,gas=gas,heats=len(v),fifth_matched=bool((v[:,0]==5).any()),low_windows=int((lab=='low').sum()),high_windows=int((lab=='high').sum()),low=np.median(v[:,1]),high=np.median(v[:,2]),paired_diff=diff,positive=pos,null_tail=(1+sum(z>=diff for z in null))/(a.rep+1)))
        print(scenario,qa[-1],flush=True)
    for n,v in [('axis_qa',qa),('long_window',long),('direct_stage',stage),('common650',dynamic),('common650_folds',folds)]:pd.DataFrame(v).to_csv(a.out/(n+'.csv'),index=False)
    (a.out/'protocol.json').write_text(json.dumps(dict(seed=20261129,rep=a.rep,h2='previously frozen four conditional axes; observed 2 s bin means, empty internal derived bins linearly interpolated, incomplete terminal bin dropped; no raw rows restored',common650='all ten heats; original E345 model grid, equal heat LOHO; historical nine heat controls separately replayed',scope='primary H1/H2 sensitivity; not repeat of all historical settings for each H2 axis'),indent=2))
if __name__=='__main__':main()
