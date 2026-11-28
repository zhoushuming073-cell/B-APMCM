"""Offline test only: repack installed distributions, NOT original PyPI wheels."""
import argparse, base64, csv, hashlib, importlib.metadata as md, io, re, zipfile
from pathlib import Path
NAMES=['numpy','pandas','scipy','scikit-learn','pyxlsb','threadpoolctl','joblib','python-dateutil','pytz','tzdata','six']
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    for name in NAMES:
        d=md.distribution(name);meta=d.read_text('WHEEL');tag=re.findall(r'^Tag: (.+)$',meta,re.M)[-1];norm=re.sub(r'[-_.]+','_',name);wheel=out/f'{norm}-{d.version}-{tag}.whl';rows=[];record=None
        with zipfile.ZipFile(wheel,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            for file in d.files:
                p=str(file);parts=file.parts
                if '..' in parts or p.endswith('.pyc') or '__pycache__' in parts:continue
                if p.endswith('.dist-info/RECORD'):record=p;continue
                if p.endswith(('.dist-info/INSTALLER','.dist-info/REQUESTED','.dist-info/direct_url.json')):continue
                src=d.locate_file(file)
                if not src.is_file():raise FileNotFoundError(src)
                b=src.read_bytes();sha=base64.urlsafe_b64encode(hashlib.sha256(b).digest()).decode().rstrip('=');z.writestr(p,b);rows.append([p,'sha256='+sha,len(b)])
            assert record;rows.append([record,'','']);s=io.StringIO();csv.writer(s,lineterminator='\n').writerows(rows);z.writestr(record,s.getvalue())
        print(wheel.name,wheel.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);main(p.parse_args().out)
