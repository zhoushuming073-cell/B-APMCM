"""Replay the partial H1/H2 delivery validation in a fresh working directory.
Original executed sources remain archived unchanged. Only location-specific
paths are adapted in the working copy. Does not perform the full V2 lag audit.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from concurrent.futures import ProcessPoolExecutor
import argparse,hashlib,os,re,shutil,subprocess,sys
import numpy as np
import pandas as pd
from pyxlsb import open_workbook

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[1]
DATA_SHA='cb662ce5ea17c247d0733ec8a4245fec37abf82d823a0ddc08597b300d95a727'
EXPECTED={'prepare.py':'6115eba3d15a9151d608e7fc9aade3c0b88fe382','prepare_h1.py':'1a7f6b28fe6bf5442a4fc92446329d4b6ff1af29','run.py':'10414046d66f531c97b734774349486c27cef921','model_core.py':'671152a8a19fa78ef00c28e93349f8e271680e6a','reconstruct.py':'f25b0082649aacda2bb719bf6e1c36e9a6df0981'}
SCENARIOS=('H2_random_711','H2_random_740','H2_random_763','H2_shortcluster_740')

def blob(p):
    b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()

def extract(task):
    archive,name,out=task
    m=re.search(r'Attachment (\d+)\. Heat No\. (\w+)\.xlsb',name)
    a,h=int(m[1]),m[2]
    with ZipFile(archive) as z,TemporaryDirectory() as tmp:
        dest=Path(tmp)/(h+'.xlsb');dest.write_bytes(z.read(name))
        with open_workbook(dest) as book,book.get_sheet(1) as sheet:
            rows=sheet.rows();header=[c.v for c in next(rows)];d=np.array([[c.v for c in row] for row in rows],dtype=np.float64)
    assert d.shape[1]==2051 and np.isfinite(d).all() and np.array_equal(d[:,0],np.arange(1,len(d)+1))
    np.savez(out/f'{h}.npz',wl=np.array(header[1:-3],float),x=d[:,1:-3].astype('f4'),O=d[:,-3],gas=d[:,-2:],sequence=d[:,0])
    return pd.DataFrame(dict(attachment=a,heat=h,row=np.arange(1,len(d)+1),O=d[:,-3],CO2=d[:,-2],CO=d[:,-1]))

def main():
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--part',choices=['all','q1','q2','q3'],default='all');p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    archive=a.archive.resolve();root=a.out.resolve()
    if root.exists() and any(root.iterdir()):raise ValueError('Use a fresh output directory; never overwrite archived results.')
    with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==DATA_SHA
    root.mkdir(parents=True,exist_ok=True);raw=root/'raw';raw.mkdir()
    with ZipFile(archive) as z:names=[n for n in z.namelist() if n.endswith('.xlsb')]
    assert len(names)==10
    with ProcessPoolExecutor(max_workers=a.workers) as e:frames=list(e.map(extract,[(archive,n,raw) for n in names]))
    data=pd.concat(frames).sort_values(['attachment','row']);assert len(data)==13589 and data.heat.nunique()==10
    env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    def run(*args,cwd=root):subprocess.run([sys.executable,*map(str,args)],cwd=cwd,env=env,check=True)
    if a.part in ('all','q1'):
        q1=root/'q1';pkg=q1/'apmcm';(pkg/'common').mkdir(parents=True);(pkg/'q1').mkdir()
        for f in [pkg/'__init__.py',pkg/'common/__init__.py',pkg/'q1/__init__.py']:f.touch()
        original=SOURCE/'src/apmcm/q1/reconstruct.py';assert blob(original)==EXPECTED['reconstruct.py'];shutil.copyfile(original,pkg/'q1/reconstruct.py')
        qp=q1/'raw';qp.mkdir()
        for f in raw.glob('*.npz'):os.link(f,qp/f'raw_{f.name}')
        (pkg/'common/paths.py').write_text(f'from pathlib import Path\nDT=.5\nPROC=Path({str(qp)!r})\nSOURCE_SHA256={DATA_SHA!r}\n')
        # DT is a nominal row label only in this historical export; use native-grid summary, not physical-second labels.
        run('-c',"from apmcm.q1.reconstruct import reconstruct; from pathlib import Path; reconstruct(Path('out'))",cwd=q1)
    q2=root/'q2';q2.mkdir();data.to_csv(q2/'process.csv',index=False)
    q2_text=(HERE/'validate_q2_core.py').read_text().replace("open('/mnt/data/Data.zip','rb')",f'open({str(archive)!r},\'rb\')')
    (q2/'validate_q2_core.py').write_text(q2_text)
    if a.part in ('all','q2'):run(q2/'validate_q2_core.py',cwd=q2)
    if a.part in ('all','q3'):
        for name in ['prepare.py','prepare_h1.py','run.py','model_core.py']:
            src=SOURCE/'experiments/q3_integrated_validation'/name;assert blob(src)==EXPECTED[name];shutil.copyfile(src,root/name)
        for name in ['build_h2_adapter.py','model_core_h2.py','run_h2.py']:
            shutil.copyfile(HERE/name,root/name)
        # Only the machine-specific import path is replaced, not H2 numerical logic.
        (root/'prepare_h2.py').write_text((HERE/'prepare_h2.py').read_text().replace("'/mnt/data/q2_validation'",repr(str(q2))))
        run(root/'prepare.py');run(root/'prepare_h1.py');run(root/'prepare_h2.py')
        run(root/'run.py','--scenario','H1','--window','90','--workers',a.workers)
        for name in SCENARIOS:run(root/'run_h2.py','--scenario',name,'--window','90','--workers',a.workers)
        run(HERE/'verify_runs.py','--root',root,'--out',root/'independent_qa.csv')
    print('Partial core validation completed. Full V2 and final release checks are separate.')

if __name__=='__main__':main()
