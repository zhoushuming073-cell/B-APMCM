from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from pyxlsb import open_workbook
import hashlib, re, numpy as np, argparse
from concurrent.futures import ProcessPoolExecutor
root=Path(__file__).resolve().parent
def one(task):
 archive,name=task
 heat=re.search(r'Heat No\. (\w+)',name)[1]
 with ZipFile(archive) as z,TemporaryDirectory() as tmp:
  dest=Path(tmp)/(heat+'.xlsb');dest.write_bytes(z.read(name))
  with open_workbook(dest) as book:
   with book.get_sheet(1) as sheet:
    rows=sheet.rows();header=[c.v for c in next(rows)]; a=np.array([[c.v for c in row] for row in rows],dtype=np.float64)
  assert a.shape[1]==2051 and np.isfinite(a).all() and np.all(np.diff(a[:,0])==1)
  np.savez(root/'raw'/f'{heat}.npz',wl=np.array(header[1:-3],float),x=a[:,1:-3].astype('f4'),O=a[:,-3],gas=a[:,-2:]); print(heat,len(a),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,default=root.parent/'Data.zip');args=p.parse_args();archive=args.archive
 assert hashlib.file_digest(archive.open('rb'),'sha256').hexdigest()=='cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727'
 (root/'raw').mkdir(exist_ok=True)
 with ZipFile(archive) as z:names=[n for n in sorted(z.namelist()) if n.endswith('.xlsb')]
 with ProcessPoolExecutor(max_workers=4) as ex:list(ex.map(one,[(archive,n) for n in names]))
