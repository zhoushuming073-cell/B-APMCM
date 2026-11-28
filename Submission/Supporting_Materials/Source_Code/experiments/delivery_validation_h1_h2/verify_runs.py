"""Independently check raw targets, exact forecast/feedback clocks, scores and prefix QA."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def audit(root):
    root=Path(root)
    raw={p.stem:np.load(p)['gas'] for p in (root/'raw').glob('6*.npz')}
    assert len(raw)==10 and sum(map(len,raw.values()))==13589
    keys=['heat','gas','family','interval_s']; results=[]
    scenarios=['H1','H2_random_711','H2_random_740','H2_random_763','H2_shortcluster_740']
    for name in scenarios:
        d=root/f'integrated_90_{name}'
        f=pd.read_csv(d/'fold_metrics.csv'); pr=pd.read_csv(d/'predictions.csv.gz'); qa=pd.read_csv(d/'prediction_qa.csv')
        assert len(f)==280 and not f.duplicated(keys).any() and len(qa)==20
        assert set(pr.heat)==set(raw) and not pr.duplicated(keys+['detector_s']).any()
        ff=f.set_index(keys); err=0.; clock=mm=0; coverage=set()
        for (h,g,fam,step),z in pr.groupby(keys):
            z=z.sort_values('detector_s'); t=np.arange(len(raw[h]))*.5
            if h=='6C02057':
                t=np.arange(len(raw[h]),dtype=float) if name=='H1' else np.load(root/name/f'{h}.npz')['t']
            idx=np.searchsorted(t,z.detector_s.to_numpy()); y=raw[h][idx,0 if g=='CO2' else 1]; v=z.prediction.to_numpy(); e=y-v; row=ff.loc[(h,g,fam,step)]
            assert np.array_equal(t[idx],z.detector_s.to_numpy()) and np.array_equal(idx,np.flatnonzero(t>=60)) and len(idx)==row.n
            assert np.allclose(z.detector_s-z.publish_s,row.lead_s,atol=1e-12) and (z.publish_s>=0).all() and np.isfinite(v).all() and (v>=0).all()
            calc=np.array([1-(e@e)/((y-y.mean())@(y-y.mean())),np.sqrt(np.mean(e*e)),np.mean(abs(e))]);err=max(err,float(np.max(np.abs(calc-row[['r2','rmse','mae']].to_numpy(float)))))
            mm+=int(np.sum(y!=z.observed.to_numpy()));clock+=int((z.feedback_s>z.publish_s).sum())
            if step:
                tick=60+np.floor((z.publish_s.to_numpy()-60)/step)*step
                # For H2 use the most recent actual scored detector observation at or before the tick.
                tt=t[idx];last=np.searchsorted(tt,tick,side='right')-1
                expected=np.where(last>=0,tt[np.maximum(last,0)],np.nan)
                assert np.allclose(z.feedback_s,expected,equal_nan=True,atol=1e-12)
            else: assert z.feedback_s.isna().all()
            coverage.update(zip([h]*len(idx),[g]*len(idx),idx))
        assert err<1e-10 and clock==mm==0
        assert qa.prefix_prediction_max_error.max()<1e-8 and qa.stream_feedback_max_error.max()<1e-10
        summary=pd.read_csv(d/'summary.csv')
        for (g,fam,step),z in f.groupby(['gas','family','interval_s']):
            s=summary[(summary.gas==g)&(summary.family==fam)&(summary.interval_s==step)].iloc[0]
            assert len(z)==10 and abs(z.r2.mean()-s.macro_r2)<1e-12
        results.append(dict(scenario=name,metric_rows=len(f),prediction_records=len(pr),unique_raw_targets=len(coverage),metric_max_error=err,clock_violations=clock,target_mismatches=mm,prefix_max_error=qa.prefix_prediction_max_error.max(),feedback_replay_max_error=qa.stream_feedback_max_error.max(),prefix_reexecution_count=int(qa.prefix_checks.sum())))
    return pd.DataFrame(results)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=audit(a.root);a.out.parent.mkdir(parents=True,exist_ok=True);out.to_csv(a.out,index=False);print(out.to_string(index=False))
