"""Rebuild the original raw spectral feature comparator from the official extracted arrays."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
 (ROOT/'baseline_cache').mkdir(exist_ok=True);edges=np.linspace(345,1015,33)
 for p in sorted((ROOT/'raw').glob('6*.npz')):
  a=np.load(p);x=a['x'].astype(float);wl=a['wl'];masks=[(wl>=lo)&(wl<hi) for lo,hi in zip(edges[:-1],edges[1:])]
  bands=np.stack([np.log1p(x[:,m].mean(1)) for m in masks],1);contrast=np.stack([np.log1p(np.quantile(x[:,m],.95,axis=1))-np.log1p(np.median(x[:,m],axis=1)) for m in masks],1)
  np.savez_compressed(ROOT/'baseline_cache'/p.name,O=a['O'],gas=a['gas'],wl=wl,bands=bands,contrast=contrast)
