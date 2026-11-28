"""Q3 train-only lead selection: port of Experiment.lead from curve_transfer.py."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
from run import GRID,rows,prepare

def select_leads(train):
    out=[];pre=[prepare(d['O'],d['B']) for d in train]
    for g in range(2):
        losses=[]
        for lag in range(6,61,6):
            stats=[]
            for d,a in zip(train,pre):
                e,_,_=rows(a,lag);e=e[::4];i=e-int(lag/.5);t,dose,q,sp=a
                u=dose[e]/3000;flow=q[i,0]/5
                X=np.column_stack([np.ones(len(u)),t[e]/600,u,np.maximum(u[:,None]-[.15,.4,.7,.9],0),flow,flow*flow]);y=d['G'][e,g]
                stats.append((X,y,X.T@X/len(X),X.T@y/len(X)))
            pen=np.eye(stats[0][2].shape[0])*.001;pen[0,0]=0
            A=sum(x[2] for x in stats)+(len(train)-1)*pen;b=sum(x[3] for x in stats)
            losses.append(np.mean([np.abs(y-X@np.linalg.solve(A-aa,b-bb)).mean() for X,y,aa,bb in stats]))
        out.append(6*(1+int(np.argmin(losses))))
    return tuple(out)

def q3_fit_tuned(train,leads):
 # Fixed 30s registered Q3 scenario, same published model hyperparameters.
 out=[]
 for j,lag in enumerate(leads):
  R=[rows(prepare(d['O'],d['B']),lag) for d in train]
  curves=[];valid=[]
  for d,(e,ph,x) in zip(train,R):
   k=np.r_[np.diff(ph)>0,True];curves.append(gaussian_filter1d(np.interp(GRID,ph[k],d['G'][e[k],j]),6,mode='nearest'));valid.append((GRID>=ph[0])&(GRID<=ph[-1]))
  C=np.array(curves);V=np.array(valid)
  def shared(ix):
   c=C[ix];v=V[ix];return np.divide((c*v).sum(0),v.sum(0),out=c.mean(0),where=v.sum(0)>0)
  xx=[];yy=[];ww=[]
  for k,(d,(e,ph,x)) in enumerate(zip(train,R)):
   base=shared(np.arange(len(train))!=k);res=d['G'][e,j]-np.interp(ph,GRID,base);xx.append(x[::4]);yy.append(res[::4]);ww.append(np.full(len(xx[-1]),1/len(xx[-1])))
  w=np.concatenate(ww);m=ExtraTreesRegressor(n_estimators=96,min_samples_leaf=20,max_features=.65,random_state=20261127,n_jobs=1) if j==0 else HistGradientBoostingRegressor(loss='squared_error',learning_rate=.04,max_iter=160,max_leaf_nodes=7,min_samples_leaf=30,l2_regularization=10.,early_stopping=False,random_state=20261127)
  m.fit(np.vstack(xx),np.concatenate(yy),sample_weight=w if j==0 else w/w.mean());out.append((shared(np.ones(len(train),bool)),m))
 return out

def q3_predict_tuned(models,o,b,leads):
 y=np.full((len(o),2),np.nan);pre=prepare(o,b)
 for j,(base,m) in enumerate(models):
  e,ph,x=rows(pre,leads[j]);y[e,j]=np.maximum(0,np.interp(ph,GRID,base)+.5*m.predict(x))
 return y

