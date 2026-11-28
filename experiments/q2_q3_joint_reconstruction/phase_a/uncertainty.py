"""Random-mask conditional gap posterior calibration. No use of held-out truth until evaluation.
Assumes local gap classifier probabilities factorize; not calibrated by construction.
The known-length scenario is an oracle diagnostic only.
"""
import numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
from run import ROOT, HEATS, load, gapfit, feat, K, dp

def posterior(p,n):
    m=len(p)+1
    F=np.zeros((m,n));B=np.zeros((m,n));F[0,0]=1;B[-1,0]=1
    for j in range(1,m):
        f=np.convolve(F[j-1],np.r_[0,p[j-1]])[:n]; F[j]=f/max(f.sum(),1e-300)
    for j in range(m-2,-1,-1):
        b=np.convolve(B[j+1],np.r_[0,p[j]])[:n];B[j]=b/max(b.sum(),1e-300)
    z=F*B[:,::-1];den=z.sum(1)
    if np.any(den<=0): raise RuntimeError('posterior normalization failure')
    z/=den[:,None];cdf=z.cumsum(1)
    return np.stack([(cdf>=a).argmax(1) for a in (.05,.5,.95)],1)

def main():
    D=load(); ms=pd.read_csv(ROOT/'masks.csv'); out=[];details=[]
    assert len(ms)==200 and set(ms.heat)==set(HEATS)
    for h in HEATS:
        d=D[h];tr=[v for k,v in D.items() if k!=h];model,cols=gapfit(tr)['joint'];n=len(d['O']);ref=np.median([(x['O'][-1]-x['O'][0])/(len(x['O'])-1) for x in tr]);print('posterior',h,flush=True)
        for r in ms.query("heat==@h and kind=='random'").itertuples():
            s=np.fromstring(r.true_idx,sep=' ',dtype=int);o=d['O'][s];g=d['G'][s];b=d['B'][s];m=len(s);nh=max(m,int(round((o[-1]-o[0])/ref))+1)
            x=feat(o,g,b,np.arange(m-1),np.arange(1,m));p=np.maximum(model.predict_proba(x[:,cols]),1e-12);p/=p.sum(1,keepdims=True)
            for mode,N in [('estimated_length',nh),('oracle_length',n)]:
                q=posterior(p,N);map_idx=dp(np.log(p),N);inside=(s>=q[:,0])&(s<=q[:,2]);e=np.abs(q[:,1]-s)
                out.append(dict(heat=h,rep=r.rep,mode=mode,length_error=N-n,coverage90=inside[1:-1].mean(),width90_rows=np.mean(q[1:-1,2]-q[1:-1,0]),median_time_mae_rows=e.mean(),map_time_mae_rows=np.mean(abs(map_idx-s)),p95_abs_error_rows=np.quantile(e,.95)))
                details.append(dict(heat=h,rep=r.rep,mode=mode,lower=' '.join(map(str,q[:,0])),median=' '.join(map(str,q[:,1])),upper=' '.join(map(str,q[:,2]))))
    pd.DataFrame(out).to_csv(ROOT/'uncertainty.csv',index=False);pd.DataFrame(details).to_csv(ROOT/'uncertainty_paths.csv',index=False);print('DONE',flush=True)
if __name__=='__main__':
    with threadpool_limits(1): main()
