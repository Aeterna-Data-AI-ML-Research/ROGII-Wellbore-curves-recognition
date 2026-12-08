import io,json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from pilot_data import BASE,PROJECT
from regime import scope
def encode(rec):
    well,b,top,n,group=rec
    with Image.open(PROJECT/'data'/f'train_images_{b}'/(well+'.tif')) as img:
        im=img.crop((0,top,img.width,top+1600)).convert('RGB')
    result={}
    for f,kwargs in [('PNG',{'compress_level':6}),('WEBP',{'lossless':True,'method':4}),('JPEG',{'quality':95,'subsampling':0})]:
        dest=io.BytesIO();im.save(dest,format=f,**kwargs)
        value=np.asarray(Image.open(io.BytesIO(dest.getvalue())).convert('RGB'))
        diff=int(np.abs(value.astype(np.int16)-np.asarray(im)).max())
        if f!='JPEG':assert diff==0
        result[f]=dict(bytes=dest.tell(),max_rgb_diff=diff)
    return dict(well=well,batch=b,top=top,width=im.width,n=n,group=group,formats=result)
if __name__=='__main__':
    train,batches=scope()
    data=[(r,b.stem) for b in sorted((BASE/'mac').glob('b??.json')) for r in json.loads(b.read_text())]
    assert len(data)==5018
    rng=np.random.default_rng(40132);chosen=[];used=set()
    for group in ['crowded','general']:
        seen=set()
        for i in rng.permutation(len(data)):
            r,b=data[i];w=r['well'];assert w in train
            if w in used or b in seen:continue
            eligible=[(int(k),n) for k,n in r['windows'].items() if (n>=8)==(group=='crowded')]
            p=PROJECT/'data'/f'train_images_{b}'/(w+'.tif')
            if not eligible or not p.is_file():continue
            with Image.open(p) as im:eligible=[(k,n) for k,n in eligible if (k+1)*1600<=im.height]
            if not eligible:continue
            k,n=eligible[rng.integers(len(eligible))];seen.add(b);used.add(w);chosen.append((w,b,k*1600,n,group))
            if len(seen)==10:break
    assert len(chosen)==20
    with ThreadPoolExecutor(2) as ex:rows=list(ex.map(encode,chosen))
    (BASE/'mac/formats.json').write_text(json.dumps(rows,indent=2))
