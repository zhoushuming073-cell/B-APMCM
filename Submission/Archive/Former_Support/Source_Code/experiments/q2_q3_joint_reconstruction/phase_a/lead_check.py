"""Random shared mask validation using training-only Q3 lead selection; compare same timelines."""
import numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
from run import ROOT,HEATS,load,q2fit,q2features,spline,interp,score
from q3_lead import select_leads,q3_fit_tuned,q3_predict_tuned

def main():
    D=load();ms=pd.read_csv(ROOT/'masks.csv');assert len(ms)==200;out=[];leadsrows=[]
    for h in HEATS:
        d=D[h];tr=[v for k,v in D.items() if k!=h];leads=select_leads(tr);m3=q3_fit_tuned(tr,leads);m2=q2fit(tr,14);leadsrows.append(dict(heat=h,CO2_lead=leads[0],CO_lead=leads[1]));print('lead check',h,leads,flush=True)
        for r in ms.query("heat==@h and kind=='random'").itertuples():
            s=np.fromstring(r.true_idx,sep=' ',dtype=int);sh=np.fromstring(r.est_idx,sep=' ',dtype=int);o=d['O'][s];g=d['G'][s];b=d['B'][s];miss=np.setdiff1d(np.arange(len(d['O'])),s)
            for task,si,N in [('oracle',s,len(d['O'])),('blind',sh,sh[-1]+1)]:
                ol=interp(si,o,N);bl=interp(si,b,N);gl=interp(si,g,N);gp=interp(si,g,N,True);os,q=spline(si,o,N)
                p2=np.maximum(0,m2.predict(q2features(os,q,14)));p3=q3_predict_tuned(m3,ol,bl,leads)
                def correct(pred):
                    valid=np.isfinite(pred[:,0]);v=si[valid[si]];p=gl.copy();z=np.flatnonzero(valid)
                    if len(v)>1:
                        base=pred[z]+np.column_stack([np.interp(z,v,g[np.searchsorted(si,v),j]-pred[v,j]) for j in range(2)]);p[z]=.5*gp[z]+.5*np.maximum(0,base)
                    p[si]=g;return p
                p2=correct(p2);p3=correct(p3);ix=miss[miss<N]
                for method,p in [('Q3_train_lead',p3),('joint_train_lead',(p2+p3)/2)]:
                    for j,gname in enumerate(['CO2','CO']):
                        out.append(dict(heat=h,rep=r.rep,task=task,method=method,variable=gname,**score(d['G'][ix,j],p[ix,j])))
    pd.DataFrame(out).to_csv(ROOT/'lead_check.csv',index=False);pd.DataFrame(leadsrows).to_csv(ROOT/'lead_values.csv',index=False);print('DONE',flush=True)
if __name__=='__main__':
    with threadpool_limits(1):main()
