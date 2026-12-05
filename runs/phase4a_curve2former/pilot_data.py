"""Select a training-only four-window pilot using official scored-trace eligibility."""
import csv
import gzip
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
BASE=Path(__file__).resolve().parent
PROJECT=Path('/Volumes/pics/kaggle/oil')
HASHES=('54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8','6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32','db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e','5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b')

def verify(paths):
    for path,expected in zip(paths,HASHES,strict=True):
        with path.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        assert digest==expected,(str(path),digest,expected)
    s,g=(json.loads(p.read_text()) for p in paths[:2])
    groups=[set(x) for x in (s['train_backbone'],g['calib_60'],g['tier1_80'],g['phase2_linker_fit'],g['untouched_reserve_117'],s['lockbox_b12'])]
    assert [len(a) for a in groups]==[5018,60,80,223,117,35] and len(set.union(*groups))==5533
    print('Frozen hashes verified:',HASHES,'cohorts:',[len(a) for a in groups],flush=True)
    return groups[0],s['batch']

def metric_module(path):
    spec=importlib.util.spec_from_file_location('official_metric',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def clip_zone(zone,left,top,width,height):
    z=np.array(zone,dtype=float).copy()
    z[:,0::2]=np.clip(z[:,0::2]-left,0,width-1)
    z[:,1::2]=np.clip(z[:,1::2]-top,0,height)
    return z[(z[:,2]>z[:,0])&(z[:,3]>z[:,1])]

def targets(metric,gt,zone,top,width,height=1600,left=0):
    z=clip_zone(zone,left,top,width,height)
    ys=np.arange(0,height,2);xs=np.arange(width)
    mask=np.zeros((len(ys),width),bool)
    for x0,y0,x1,y1 in z:
        mask|=((ys>=y0)&(ys<=y1))[:,None]&((xs>=x0)&(xs<=x1))
    rows=[]
    for curve in gt:
        coordinates=[]
        for global_part in curve:
            part=global_part-[left,top]
            if not len(z) or part[:,1].min()>height or part[:,1].max()<0:continue
            samples=metric._sample(part)
            official=metric._clip(samples,z)
            if not len(official):continue
            inside=np.zeros(len(samples),bool)
            for x0,y0,x1,y1 in z:
                inside|=(samples[:,0]>=x0)&(samples[:,0]<=x1)&(samples[:,1]>=y0)&(samples[:,1]<=y1)
            edges=np.flatnonzero(np.diff(np.r_[False,inside,False]))
            arclen=np.r_[0,np.cumsum(np.linalg.norm(np.diff(part,axis=0),axis=1))]
            distances=np.minimum(np.arange(len(samples))*metric.STEP,arclen[-1])
            kept=0
            for a,b in edges.reshape(-1,2):
                if b-a<metric.MIN_LEN/metric.STEP:continue
                kept+=b-a
                segment=np.vstack((samples[a],part[(arclen>distances[a])&(arclen<distances[b-1])],samples[b-1]))
                start,end=segment[:-1],segment[1:];dy=end[:,1]-start[:,1]
                lo=np.ceil(np.minimum(start[:,1],end[:,1])/2).astype(int)
                hi=np.floor(np.maximum(start[:,1],end[:,1])/2).astype(int)
                lo=np.maximum(0,lo);hi=np.minimum(len(ys)-1,hi)
                n=np.maximum(hi-lo+1,0);idx=np.repeat(np.arange(len(n)),n)
                ry=np.repeat(lo,n)+np.arange(len(idx))-np.repeat(n.cumsum()-n,n)
                x=start[idx,0]+(end[idx,0]-start[idx,0])*np.divide(2*ry-start[idx,1],dy[idx],out=np.full(len(idx),.5),where=dy[idx]!=0)
                if len(ry):coordinates.append(np.c_[ry,x])
            assert kept==len(official)
        if coordinates:
            v=np.unique(np.concatenate(coordinates),axis=0);row=np.full(len(ys),np.nan,np.float32)
            keys,first,count=np.unique(v[:,0].astype(int),return_index=True,return_counts=True)
            row[keys]=(v[first+(count-1)//2,1]+v[first+count//2,1])*.5
            rows.append(row)
    return np.asarray(rows,np.float32).reshape(-1,len(ys)),mask

def group_rows(v):
    ids,first=np.unique(v[:,0].astype(int),return_index=True)
    return ids,np.split(v,first[1:])

def crowd(rows):
    x=np.sort(np.nan_to_num(rows[:,::4],nan=1e8),axis=0);active=x<1e8
    near=(np.diff(x,axis=0)<=4)&active[1:]&active[:-1]
    return float(((np.pad(near,((1,0),(0,0)))|np.pad(near,((0,1),(0,0))))&active).sum()/max(1,active.sum()))

def main():
    r=PROJECT/'runs';train,batch=verify([r/'event-v3/shards/splits.json',r/'phase1b/linker_partition.json',r/'phase1c/checkpoints/convnext_v2_ema.pt',r/'phase1c/convnext_v2_config.json'])
    metric=metric_module(PROJECT/'data/metric.py')
    # Train-only compact CSVs are already filtered by the immutable manifest.
    csv.field_size_limit(sys.maxsize)
    for b in ['b02','b08','b03','b11','b05','b10','b01','b04','b06','b07','b09']:
        src=Path('/Users/mz/Documents/Codex/2026-11-30/can/work/phase3/training-labels')/f'train_curves_{b}.csv.gz'
        with gzip.open(src,'rt') as f:
            for rec in csv.DictReader(f):
                well=rec['id'];assert well in train and batch[well]==b
                path=PROJECT/'data'/f'train_images_{b}'/(well+'.tif')
                if not path.exists():continue
                with Image.open(path) as im:width,height=im.size
                if not 1640<=width<=1760:continue
                gt=metric._parse_curves(rec['curves'],ValueError,well);zone=metric._parse_zone(rec['zone'])
                if len(gt)<10:continue
                prepared=metric._Parts(gt);chosen=[]
                for top in range(0,height-1599,1600):
                    z=clip_zone(zone,0,top,width,1600)
                    if not len(z) or len(prepared.window(z+[0,top,0,top]))<10:continue
                    rows,_=targets(metric,gt,zone,top,width)
                    c=crowd(rows)
                    if c>=.60 and 10<=len(rows)<=48:chosen.append(dict(top=top,n=len(rows),crowding=c))
                    if len(chosen)==4:break
                if len(chosen)==4:
                    out=BASE/'pilot';out.mkdir(exist_ok=True)
                    (out/'record.json').write_text(json.dumps(dict(id=well,curves=json.loads(rec['curves']),zone=zone.tolist()),separators=(',',':')))
                    import shutil
                    shutil.copyfile(path,out/'scan.tif')
                    result=dict(well=well,batch=b,width=width,height=height,windows=chosen)
                    (out/'selection.json').write_text(json.dumps(result,indent=2));print(result,flush=True);return
    raise ValueError('No qualifying four-window training pilot')
if __name__=='__main__':main()
