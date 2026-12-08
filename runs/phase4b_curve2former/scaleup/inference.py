import csv,gzip,hashlib,io,json,os,zipfile
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from runtime import CACHE,OUT,ROOT,setup,model,predict,metric_module,atomic,encode

def main():
    setup();selection=json.loads((OUT/'selected.json').read_text());cal=json.loads((OUT/'calibration.json').read_text())
    assert selection['step']==cal['step'] and selection['dev_only']
    parity=json.loads((OUT/'runtime-parity.json').read_text())
    assert parity['sha256']==selection['sha256'] and len(parity['wells'])==3 and parity['max_error']<=1e-8
    path=OUT/f"ema-{selection['step']}.pt"
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==selection['sha256']
    net=model();net.load_state_dict(torch.load(path,weights_only=True,map_location='cpu'));net.eval()
    ct,vt=cal['deployment_thresholds'];metric=metric_module(ROOT/'metric.py');assert metric._NATIVE is not None
    test_dir=Path(os.environ.get('CURVE4_TEST',str(CACHE/'test')))
    sample=test_dir/'sample_submission.csv';dest=OUT/'test';dest.mkdir(exist_ok=True)
    with sample.open() as f:ids=[r['id'] for r in csv.DictReader(f)]
    assert len(ids)==len(set(ids))==1000
    for i,w in enumerate(ids,1):
        tmp=dest/(w+'.partial');result=dest/(w+'.json.gz')
        if not result.is_file():
            src=test_dir/(w+'.tif')
            with Image.open(src) as im:curves,cap=predict(net,im,[(ct,vt)])[0]
            raw=encode(curves);metric._parse_curves(raw,ValueError,w)
            with gzip.open(tmp,'wt',compresslevel=2) as f:json.dump(dict(well=w,weights=selection['sha256'],thresholds=[ct,vt],curves=raw,cap=cap),f,separators=(',',':'),allow_nan=False)
            tmp.replace(result)
        if i%10==0:print('TEST',i,'of',len(ids),flush=True)
    final=OUT/'submission.csv.zip';temp=final.with_suffix('.partial');nonempty=0;caps=0
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2,allowZip64=True) as z,z.open('submission.csv','w',force_zip64=True) as entry,io.TextIOWrapper(entry,encoding='utf-8',newline='') as f:
        wr=csv.writer(f,lineterminator='\n');wr.writerow(['id','curves'])
        for w in ids:
            with gzip.open(dest/(w+'.json.gz'),'rt') as inp:r=json.load(inp)
            assert r['well']==w and r['weights']==selection['sha256'] and r['thresholds']==[ct,vt]
            metric._parse_curves(r['curves'],ValueError,w)
            nonempty+=bool(r['curves']);caps+=r['cap'];wr.writerow([w,json.dumps(r['curves'],separators=(',',':'),allow_nan=False)])
    temp.replace(final)
    with final.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    atomic(OUT/'archive.json',dict(rows=len(ids),nonempty=nonempty,cap_wells=caps,archive_sha256=digest,weights=selection['sha256'],bytes=final.stat().st_size,header=['id','curves'],thresholds=[ct,vt]))
if __name__=='__main__':main()
