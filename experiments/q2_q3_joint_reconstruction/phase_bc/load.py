import numpy as np, glob, re
from pyxlsb import open_workbook
from pathlib import Path
for p in sorted(glob.glob('Data/*.xlsb')):
 i=int(re.search(r'Attachment (\d+)',p)[1]); out=Path(f'heat{i}.npz')
 if out.exists():continue
 with open_workbook(p) as w:
  with w.get_sheet(1) as s:
   r=s.rows(); head=next(r); a=np.array([[c.v for c in row] for row in r],dtype=np.float32)
 np.savez_compressed(out,x=a[:,1:2048],v=a[:,2048:],seq=a[:,0]); print(i,a.shape,flush=True)
