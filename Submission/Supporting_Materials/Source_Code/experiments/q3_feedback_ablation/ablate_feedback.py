"""Ablate 5s feedback while keeping selected base models fixed; default H0/90s."""
import run as r
import model_core as m
import numpy as np
import pandas as pd
from pathlib import Path
from threadpoolctl import threadpool_limits
out=Path(__file__).resolve().parent/'feedback_ablation';out.mkdir(exist_ok=True)
f=pd.read_csv(r.OUT/'fold_metrics.csv');p=pd.read_csv(r.OUT/'predictions.csv.gz');rows=[];preds=[]
with threadpool_limits(limits=1):
 for h in r.HS:
  train=tuple(j for j in r.HS if j!=h)
  for g,gas in enumerate(('CO2','CO')):
   ps,d=m.candidates(train,h,g);a=m.D[h];y=a['y'][a['idx'],g];t=a['t'][a['idx']];dt=a['dt']
   def archived(interval):
    z=f[(f.heat==h)&(f.gas==gas)&(f.family=='fusion')&(f.interval_s==interval)].iloc[0]
    v=p[(p.heat==h)&(p.gas==gas)&(p.family=='fusion')&(p.interval_s==interval)].sort_values('detector_s')
    np.testing.assert_allclose(v.observed.to_numpy(),y,rtol=0,atol=1e-12);assert np.array_equal(v.detector_s.to_numpy(),t) and z.lead_s==d
    return z,v.prediction.to_numpy()
   z,v5=archived(5.);z0,v0=archived(0.);base=ps[z.model]
   np.testing.assert_allclose(r.feedback(base,y,d,5.,z.gain,dt),v5,rtol=1e-10,atol=1e-10)
   np.testing.assert_allclose(ps[z0.model],v0,rtol=1e-10,atol=1e-10)
   for label,v,model,gain in [('fixed_5s_feedback',v5,z.model,z.gain),('fixed_model_no_feedback',base,z.model,0.),('retuned_no_feedback',v0,z0.model,0.)]:
    rows.append(dict(heat=h,gas=gas,variant=label,model=model,gain=gain,lead_s=d,n=len(y),**m.score(y,v)))
    preds.append(pd.DataFrame(dict(heat=h,gas=gas,variant=label,detector_s=t,publish_s=t-d,observed=y,prediction=v)))
fold=pd.DataFrame(rows);pp=pd.concat(preds,ignore_index=True);summary=[]
for (gas,variant),z in fold.groupby(['gas','variant']):
 a=pp[(pp.gas==gas)&(pp.variant==variant)];summary.append(dict(gas=gas,variant=variant,macro_r2=z.r2.mean(),pooled_r2=m.score(a.observed.to_numpy(),a.prediction.to_numpy())['r2'],macro_rmse=z.rmse.mean(),macro_mae=z.mae.mean(),worst_r2=z.r2.min(),heats=len(z)))
fold.to_csv(out/'fold_metrics.csv',index=False);pd.DataFrame(summary).to_csv(out/'summary.csv',index=False);pp.to_csv(out/'predictions.csv.gz',index=False)
print(pd.DataFrame(summary).to_string(index=False));print(fold.pivot(index='heat',columns=['gas','variant'],values='r2').round(4).to_string());print('PASS archived predictions reproduced for both original configurations, 20 folds each')
