import zipfile, hashlib, pathlib, numpy as np
from pyxlsb import open_workbook
from concurrent.futures import ProcessPoolExecutor
root=pathlib.Path(__file__).parent
controls=['6C02058','6C02059','6C02060','6C02107','6C02108']
def extract(h):
 with zipfile.ZipFile(root.parent/'Data.zip') as z:
  p=next(x for x in z.namelist() if h in x); b=z.read(p)
 f=root/(h+'.xlsb'); f.write_bytes(b)
 with open_workbook(str(f)) as w:
  with w.get_sheet(1) as s:
   a=np.array([[c.v for c in row] for row in s.rows()],dtype=object)
 wl=a[0,1:2048].astype(float); v=a[1:].astype(float)
 assert v.shape[1]==2051 and np.isfinite(v).all() and np.array_equal(v[:,0],np.arange(1,len(v)+1))
 np.savez(root/(h+'.npz'),wl=wl,X=v[:,1:2048].astype('float32'),O=v[:,2048],G=v[:,2049:],sha=hashlib.sha256(b).hexdigest())
 f.unlink();print(h,v.shape,flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(5) as e: list(e.map(extract,controls))
