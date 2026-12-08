"""Gift ground-truth IDs across disjoint cores to isolate row representation loss."""
import csv,json,mmap,sys
from pathlib import Path
import numpy as np
from pilot_data import BASE,PROJECT,targets,metric_module
from regime import bridges,scope
csv.field_size_limit(sys.maxsize)
IDS='63fae5bf d0ea76a6 d4712206 c3fd7c55 a9cb5ac1 1c958db5 e0ad880c e3638132 3cb9e4b0 2559e1f3'.split()
LARGE=['1c958db5','a9cb5ac1','e3638132','3cb9e4b0','2559e1f3']
M=metric_module(PROJECT/'data/metric.py')
def load(w,b,allow):
    assert w in allow and b!='b12'
    with (PROJECT/'data'/f'train_curves_{b}.csv').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        i=m.find(b'\n'+w.encode()+b',');assert i>=0
        end=m.find(b'\n',i+1);line=m[i+1:end if end!=-1 else len(m)].decode()
    row=next(csv.DictReader([line],fieldnames=['id','curves','zone']));assert row['id']==w
    return M._parse_curves(row['curves'],ValueError,w),M._parse_zone(row['zone'])
def parts(xy):
    if not len(xy):return []
    return [p for p in np.split(xy,np.flatnonzero(np.diff(xy[:,1])>6)+1) if len(p)>=2]
def quantize(x):
    index=np.rint(x/2);offset=x-2*index
    assert (np.abs(offset)<=1.000001).all()
    return 2*index+offset
def intersects(a,b,rect):
    d=b-a;lo=0.;hi=1.
    for k in (0,1):
        if d[k]==0:
            if not rect[k]<=a[k]<=rect[k+2]:return False
        else:
            u,v=sorted(((rect[k]-a[k])/d[k],(rect[k+2]-a[k])/d[k]))
            lo=max(lo,u);hi=min(hi,v)
    return hi>=lo
def one(w,b,cal):
    gt,z=load(w,b,cal);width=int(np.ceil(z[:,2].max()))+1
    first=int(np.floor(z[:,1].min()/1600))*1600;last=int(np.ceil(z[:,3].max()))
    pred=[[] for c in gt]
    for top in range(first,last,1600):
        for owner,c in enumerate(gt):
            local=[p for p in c if p[:,1].min()<=top+1664 and p[:,1].max()>=top-64]
            if not local:continue
            rows,_=targets(M,[local],z,top-64,width,height=1728)
            if len(rows):
                xs=rows[0,32:832];iy=np.flatnonzero(np.isfinite(xs))
                pred[owner].append(np.c_[quantize(xs[iy]),top+2*iy])
    curves=[parts(np.concatenate(p)) for p in pred if p];curves=[c for c in curves if c]
    metrics=M.score_well(gt,curves,z,chunk=1600,details=True);assert np.isfinite(metrics).all()
    result=dict(well=w,batch=b,metrics=list(metrics),official_scorer='native' if M._NATIVE is not None else 'python',curves=len(curves))
    clipped=z.copy();clipped[:,1]=np.maximum(0,clipped[:,1]);clipped[:,3]=np.minimum(1600,clipped[:,3]);clipped=clipped[clipped[:,1]<clipped[:,3]]
    if w=='63fae5bf':
        orig=[p for curve in gt for p in curve if len(p)==2 and any(intersects(p[0],p[1],r) for r in clipped)]
        result['two_vertex_parts_touching_zone_window0']=bridges([orig]) if orig else [0]*9
        all_edges=[np.array([a,b]) for curve in gt for p in curve for a,b in zip(p[:-1],p[1:]) if any(intersects(a,b,r) for r in clipped)]
        result['all_edges_touching_zone_window0']=bridges([all_edges]) if all_edges else [0]*9
    # Exact counts of scored header windows in the 3 requested comparison wells.
    if w in ['d0ea76a6','63fae5bf','c3fd7c55']:
        pre=M._Parts(gt);windows=[]
        for top in range(first,last,1600):
            zz=z.copy();zz[:,1]=np.maximum(top,zz[:,1]);zz[:,3]=np.minimum(top+1600,zz[:,3]);zz=zz[zz[:,3]>zz[:,1]]
            if len(zz) and pre.window(zz):windows.append(top//1600)
        result['header']=[float(z[:,1].min()),sum(i in (0,1) for i in windows),len(windows)]
    print(w,result['metrics'],flush=True);return result
if __name__=='__main__':
    train,mapping=scope();cal=set(json.loads((PROJECT/'runs/phase1b/linker_partition.json').read_text())['calib_60'])
    assert set(IDS)<=cal and set(IDS).isdisjoint(train)
    rows=[one(w,mapping[w],cal) for w in IDS]
    scores={key:float(np.mean([r['metrics'][0] for r in rows if r['well'] in which])) for key,which in [('bottom10',IDS),('large5',LARGE)]}
    passed=min(scores.values())>=.980
    (BASE/'mac'/'ceiling.json').write_text(json.dumps(dict(wells=rows,means=scores,passed=passed),indent=2))
    print(scores,flush=True)
    assert passed,('Stride-2 round-trip gate requires both means >= 0.980',scores)
