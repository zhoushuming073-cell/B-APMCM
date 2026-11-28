"""Aggregate repetitions within each independent heat, then equal-weight across heats."""
from pathlib import Path
import pandas as pd
import numpy as np
ROOT=Path(__file__).parent

def macro(file,keys,metrics,out):
    d=pd.read_csv(ROOT/file);a=d.groupby(['heat',*keys],as_index=False)[metrics].mean();b=a.groupby(keys,as_index=False)[metrics].mean();a.to_csv(ROOT/(out+'_per_heat.csv'),index=False);b.to_csv(ROOT/(out+'_macro.csv'),index=False)
    return b
T=pd.read_csv(ROOT/'time.csv');M=pd.read_csv(ROOT/'mechanism.csv');S=pd.read_csv(ROOT/'sync.csv');V=pd.read_csv(ROOT/'value.csv');U=pd.read_csv(ROOT/'uncertainty.csv');L=pd.read_csv(ROOT/'lead_check.csv');P=pd.read_csv(ROOT/'spectra.csv');A=pd.read_csv(ROOT/'audit.csv');K=pd.read_csv(ROOT/'masks.csv')
assert len(A)==5 and len(T)==1000 and len(M)==200 and len(S)==150 and len(V)==8400 and len(U)==100 and len(L)==400 and len(P)==100 and len(K)==200
assert not any('6C02057' in set(d.heat) for d in [T,M,S,V,U,L,P,A,K])
assert (T.groupby(['heat','kind','method']).size()==10).all()
for r in K.itertuples():
    i=np.fromstring(r.true_idx,sep=' ',dtype=int);j=np.fromstring(r.est_idx,sep=' ',dtype=int)
    assert len(i)==len(j)==775 and i[0]==j[0]==0 and (np.diff(i)>0).all() and (np.diff(j)>0).all()
    assert i[-1]+1==int(A.set_index('heat').loc[r.heat,'rows'])
macro('time.csv',['kind','method'],['gap_accuracy','gap_mae','time_mae_rows','time_p95_rows','length_error'],'time_summary')
macro('value.csv',['kind','task','method','variable'],['mae','rmse','r2','coverage','integral_rel_error'],'value_summary')
macro('uncertainty.csv',['mode'],['coverage90','width90_rows','median_time_mae_rows','map_time_mae_rows','p95_abs_error_rows'],'uncertainty_summary')
macro('spectra.csv',['task'],['cosine_median','nrmse','band_rmse'],'spectra_summary')
macro('lead_check.csv',['task','method','variable'],['mae','rmse','r2'],'lead_summary')
pd.crosstab(M.kind,M.pred).to_csv(ROOT/'mechanism_confusion.csv');pd.crosstab(S.kind,S.pred).to_csv(ROOT/'sync_confusion.csv')
print('PASS: counts, five outer heats, target exclusion, balanced repetitions, mask monotonicity, endpoint checks')
