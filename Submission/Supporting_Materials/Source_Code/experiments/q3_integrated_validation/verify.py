"""Independent score, clock, and raw-source audit of the four saved runs."""
from pathlib import Path
import pandas as pd,numpy as np,json
ROOT=Path(__file__).resolve().parent
RUNS=['integrated_90','raw_90','integrated_180','integrated_90_H1']; results=[]
raw={h.stem:np.load(h)['gas'] for h in (ROOT/'raw').glob('6*.npz')}
for run in RUNS:
 d=ROOT/run; f=pd.read_csv(d/'fold_metrics.csv');pred=pd.read_csv(d/'predictions.csv.gz');qa=pd.read_csv(d/'prediction_qa.csv')
 keys=['heat','gas','family','interval_s'];assert not f.duplicated(keys).any() and not pred.duplicated(keys+['detector_s']).any()
 assert f.heat.nunique()==10 and qa.shape[0]==20 and set(pred.heat)==set(raw)
 errors=[];clock_errors=0;feedback_rows=0;covered=set()
 for k,z in pred.groupby(keys,sort=False):
  h,g,fam,step=k;z=z.sort_values('detector_s');dt=1. if run.endswith('H1') and h=='6C02057' else .5;start=60.;i=np.round(z.detector_s/dt).astype(int);y=raw[h][i,0 if g=='CO2' else 1];v=z.prediction.to_numpy();m=f.set_index(keys).loc[k]
  assert np.array_equal(z.observed.to_numpy(),y) and len(i)==len(raw[h])-int(start/dt) and len(i)==m.n
  assert np.array_equal(i,np.arange(int(start/dt),len(raw[h])))
  assert np.allclose(z.detector_s-z.publish_s,m.lead_s,atol=1e-12) and (z.publish_s>=0).all() and np.isfinite(v).all() and (v>=0).all()
  err=y-v;calc=np.array([1-np.sum(err**2)/np.sum((y-y.mean())**2),np.sqrt(np.mean(err**2)),np.mean(abs(err))]);errors.append(float(np.max(abs(calc-m[['r2','rmse','mae']].to_numpy(float)))))
  if step:
   avail=z.publish_s.to_numpy();expected=np.where(avail>=start,start+np.floor((avail-start)/step)*step,np.nan);assert np.allclose(z.feedback_s,expected,equal_nan=True)
   feedback_rows+=int(z.feedback_s.notna().sum());clock_errors+=int((z.feedback_s>z.publish_s).sum())
  else: assert z.feedback_s.isna().all()
  covered.update(zip([h]*len(i),[g]*len(i),i))
 assert max(errors)<1e-10 and clock_errors==0
 results.append(dict(run=run,heats=10,metric_rows=len(f),prediction_records=len(pred),unique_raw_target_records=len(covered),feedback_records=feedback_rows,clock_violations=clock_errors,metric_max_error=max(errors),prefix_prediction_max_error=qa.prefix_prediction_max_error.max(),stream_feedback_max_error=qa.stream_feedback_max_error.max(),prefix_reexecution_count=int(qa.prefix_checks.sum())))
 print(run,results[-1],flush=True)
pd.DataFrame(results).to_csv(ROOT/'independent_qa.csv',index=False)
