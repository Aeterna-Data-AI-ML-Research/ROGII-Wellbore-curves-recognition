import json
import numpy as np
from PIL import Image
from pilot_data import BASE,PROJECT,targets,metric_module

def alignment(image,rows,zone,seed):
    rng=np.random.default_rng(seed);owner,y=np.where(np.isfinite(rows))
    x=np.rint(rows[owner,y]).astype(int);x=np.clip(x,0,image.shape[1]-1)
    mask=zone.copy();mask[y,x]=False
    back=np.full(len(y),-1,int)
    for v in np.unique(y):
        selected=y==v;candidates=np.flatnonzero(mask[v]);assert len(candidates)>0
        back[selected]=rng.choice(candidates,size=selected.sum())
    def stats(p):
        p=p.astype(float)
        return [float(np.mean(p@np.array([.2126,.7152,.0722]))),float(np.ptp(p,axis=1).mean())]
    return dict(n=len(y),gt=stats(image[2*y,x]),bg=stats(image[2*y,back]))
def pilot_alignment(metric,root):
    info=json.loads((root/'selection.json').read_text());rec=json.loads((root/'record.json').read_text());assert rec['id']==info['well']
    gt=metric._parse_curves(rec['curves'],ValueError,rec['id']);z=metric._parse_zone(rec['zone']);results=[]
    with Image.open(root/'scan.tif') as im:
        for v in info['windows']:
            t=v['top'];rgb=np.asarray(im.crop((0,t,im.width,t+1600)).convert('RGB'))
            rows,zone=targets(metric,gt,z,t,im.width)
            results.append(alignment(rgb,rows,zone,t+771))
    n=[r['n'] for r in results]
    gt,bg=[np.average([r[k] for r in results],axis=0,weights=n).tolist() for k in ('gt','bg')]
    return dict(gt=gt,bg=bg,windows=results,passed=gt[0]<bg[0] and gt[1]>bg[1])
if __name__=='__main__':
    r=pilot_alignment(metric_module(PROJECT/'data/metric.py'),BASE/'pilot')
    print(r,flush=True)
    (BASE/'mac/alignment.json').write_text(json.dumps(r,indent=2))
    assert r['passed'],r
