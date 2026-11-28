"""Compare equal-length input windows in E1 low and main high oxygen regimes."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from run import prepare, unit, estimate

def run(p,r,out,rep=300):
    rng=np.random.default_rng(20261129);results=[];detail=[];null=[]
    for roll in [30,60,120]:
      heats=prepare(p,'nine','spline',roll)
      for W in [40,60]:
        rows=[];lab=[]
        for h,q,x,ys in heats:
          d=r[(r.attachment==h)&(r.scenario=='H0')&(r.penalty==8)]
          low=d[(d.flow_mean<3.5)&(d.duration_s>=W)].sort_values('start_s'); high=d[(d.flow_mean>=3.5)&(d.duration_s>=W)].sort_values('duration_s',ascending=False)
          if low.empty or high.empty:continue
          for label,v in [('low',low.iloc[0]),('high',high.iloc[0])]:
            a=int(v.start_s)//2;b=int(v.end_s)//2;w=W//2
            for i in range(a,min(b,len(q)-45)-w+1,w):
              if np.std(x[i:i+w])<1e-6:continue
              rows.append((h,i,w,float(np.median(q[i:i+w])),unit(x[i:i+w]),45));lab.append(label)
        hh=np.array([v[0] for v in rows]);lab=np.array(lab)
        def summarize(z):
          per=[]
          for h in np.unique(hh):
            a=z[(hh==h)&(lab=='low'),0];b=z[(hh==h)&(lab=='high'),0]
            if len(a) and len(b):per.append((h,np.median(a),np.median(b)))
          a=np.array(per);delta=a[:,1]-a[:,2];return a,float(np.median(delta)),int((delta>0).sum())
        for gas in ['CO','CO2']:
          ys={h:y[gas] for h,q,x,y in heats};z=estimate(rows,ys);a,diff,pos=summarize(z);ds=[]
          for j in range(rep):
            zz={h:np.roll(y,int(rng.integers(1,len(y)))) for h,y in ys.items()};_,dd,pp=summarize(estimate(rows,zz));ds.append(dd);null.append(dict(roll=roll,window=W,gas=gas,rep=j,diff=dd,positive=pp))
          results.append(dict(roll=roll,window=W,gas=gas,heats=len(a),low_windows=int((lab=='low').sum()),high_windows=int((lab=='high').sum()),low=np.median(a[:,1]),high=np.median(a[:,2]),paired_diff=diff,positive=pos,p=(1+sum(v>=diff for v in ds))/(rep+1)))
          for h,l,b in a:detail.append(dict(roll=roll,window=W,gas=gas,heat=int(h),low=l,high=b,diff=l-b))
    pd.DataFrame(results).to_csv(out/'stage_summary.csv',index=False);pd.DataFrame(detail).to_csv(out/'stage_pairs.csv',index=False);pd.DataFrame(null).to_csv(out/'stage_null.csv',index=False);print(pd.DataFrame(results).to_string(index=False))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input-dir',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--rep',type=int,default=300);v=a.parse_args();v.out.mkdir(parents=True,exist_ok=True);run(pd.read_csv(v.input_dir/'profiles.csv'),pd.read_csv(v.input_dir/'regimes.csv'),v.out,v.rep)
