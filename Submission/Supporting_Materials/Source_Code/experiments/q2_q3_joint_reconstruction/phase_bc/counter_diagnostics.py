import numpy as np,pandas as pd
from pathlib import Path
P=Path(__file__).parent; R=P/'results'; m=pd.read_csv(R/'simulation_index.csv'); masks=np.load(R/'masks.npz');out=[];audit=[]
for h in range(1,11):
 v=np.load(P/f'heat{h}.npz')['v'][:,0]; d=np.diff(v); p=d[d>0]; audit.append(dict(heat=h,n=len(v),net_oxygen=v[-1]-v[0],mean_flow_H0=2*d.mean(),zero_fraction=np.mean(d==0),positive_p90=np.quantile(p,.9)))
 for r in m[m.heat==h].itertuples():
  d=np.diff(v[masks[r.name+'_o']]); p=d[d>0];out.append((h,r.mode,np.mean(d==0),np.quantile(p,.9)))
pd.DataFrame(out,columns=['heat','mode','zero','p90']).to_csv(R/'B0_counter_diagnostics.csv',index=False)
pd.DataFrame(audit).to_csv(R/'raw_audit_all10.csv',index=False)
