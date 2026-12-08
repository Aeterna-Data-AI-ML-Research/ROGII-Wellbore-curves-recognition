"""Reproducible train-only sample, lossless native-width shards and full dev scans."""
import csv,hashlib,io,json,mmap,os,sys,zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pilot_data import BASE,PROJECT,targets,metric_module,verify,clip_zone
HERE=Path(__file__).resolve().parent
DATA=PROJECT/'data'
RUN=PROJECT/'runs'
SEED=421057
csv.field_size_limit(sys.maxsize)
M=metric_module(DATA/'metric.py')

def atomic(path,obj):
    t=path.with_suffix('.partial');t.write_text(json.dumps(obj,sort_keys=True,indent=1));t.replace(path)
def split():
    train,batch=verify([RUN/'event-v3/shards/splits.json',RUN/'phase1b/linker_partition.json',RUN/'phase1c/checkpoints/convnext_v2_ema.pt',RUN/'phase1c/convnext_v2_config.json'])
    wells=[r for f in sorted((BASE/'mac').glob('b??.json')) for r in json.loads(f.read_text())]
    assert {r['well'] for r in wells}==train
    available={r['well']:r for r in wells if r['windows'] and (DATA/f"train_images_{batch[r['well']]}" / (r['well']+'.tif')).is_file()}
    domains={}
    with (RUN/'event-v3/audit/domain_rows.csv').open() as f:
        for r in csv.DictReader(f):
            if r['well'] in available:domains[r['well']]=float(r['luma'])<214.33 or float(r['chroma'])>8.823
    batches=sorted(set(batch[w] for w in train));rng=np.random.default_rng(SEED);used={'18236aad'}
    def take(count,condition):
        groups={b:[w for w in sorted(available) if batch[w]==b and w not in used and condition(w)] for b in batches}
        for v in groups.values():rng.shuffle(v)
        result=[]
        while len(result)<count:
            before=len(result)
            for b in rng.permutation(batches):
                if groups[b]:
                    w=groups[b].pop();result.append(w);used.add(w)
                    if len(result)==count:break
            assert len(result)>before,'Insufficient eligible wells'
        return result
    crowded=lambda w:max(available[w]['windows'].values())>=6
    dev_c=take(16,crowded);dev_g=take(4,lambda w:not crowded(w) and domains.get(w,False))+take(12,lambda w:not crowded(w))
    hard=take(600,crowded);general=take(600,lambda w:True)
    groups={'dev_crowded':dev_c,'dev_general':dev_g,'hard':hard,'general':general}
    assert len(set.union(*(set(v) for v in groups.values())))==1232 and used<=train
    return dict(seed=SEED,groups=groups,batch={w:batch[w] for ids in groups.values() for w in ids},available=len(available),source_population=len(train),pilot_excluded='18236aad',windows_per_well=12,steps=2500,accumulation=16,dev_every=1000,crowded_kill_at_2000=.35)
def native_strips(w):
    if w<=2048:return [(0,w)]
    starts=list(range(0,w-1792+1,1536))
    if starts[-1]+1792<w:starts.append(starts[-1]+1536)
    return [(x,min(w,x+1792)) for x in starts]
def pack(args):
    w,b,kind,offset,end,scored=args
    dest=HERE/('dev' if kind.startswith('dev') else 'train')/(w+'.zip')
    if dest.is_file():
        with zipfile.ZipFile(dest) as z:assert json.loads(z.read('meta.json'))['well']==w
        return
    with (DATA/f'train_curves_{b}.csv').open('rb') as f:
        f.seek(offset);line=f.read(end-offset).decode()
    rec=next(csv.DictReader([line],fieldnames=['id','curves','zone']));assert rec['id']==w
    source=DATA/f'train_images_{b}'/(w+'.tif')
    temp=dest.with_suffix('.partial');meta=dict(well=w,batch=b,kind=kind,items=[])
    with zipfile.ZipFile(temp,'w') as z,Image.open(source) as im:
        if kind.startswith('dev'):
            z.write(source,'scan.tif');z.writestr('label.json',json.dumps(dict(id=w,curves=json.loads(rec['curves']),zone=json.loads(rec['zone']))),compress_type=zipfile.ZIP_DEFLATED,compresslevel=1)
        else:
            gt=M._parse_curves(rec['curves'],ValueError,w);zone=M._parse_zone(rec['zone'])
            rng=np.random.default_rng(int(w,16)^SEED)
            windows=np.array(sorted(int(k) for k in scored))
            for i in range(12):
                choices=windows
                if kind=='hard' and i<8:
                    choices=[k for k in windows if scored[str(k)]>=6]
                if i==0 and 0 in windows:choices=[0]
                k=int(rng.choice(choices));center=min(k*1600+800,im.height-1)
                top=int(np.clip(center-rng.integers(0,1600),0,max(0,im.height-1600)))
                # Randomize spatial offsets, keeping an annotated rectangle in the field.
                strips=[(a,b) for a,b in native_strips(im.width) if len(clip_zone(zone,a,top,b-a,1600))]
                if not strips:
                    top=max(0,min(k*1600,im.height-1600))
                    strips=[(a,b) for a,b in native_strips(im.width) if len(clip_zone(zone,a,top,b-a,1600))]
                assert strips,(w,k,top)
                left,right=strips[rng.integers(len(strips))];width=right-left
                crop=im.crop((left,top,right,min(im.height,top+1600))).convert('RGB')
                if crop.height<1600:
                    padded=Image.new('RGB',(width,1600),'white');padded.paste(crop);crop=padded
                rows,_=targets(M,gt,zone,top,width,left=left)
                rows=rows[np.isfinite(rows).any(1)];assert len(rows)<=48,(w,i,len(rows))
                img=io.BytesIO();crop.save(img,'WEBP',lossless=True,method=3)
                buf=io.BytesIO();np.save(buf,rows,allow_pickle=False)
                z.writestr(f'{i}.webp',img.getvalue());z.writestr(f'{i}.npy',buf.getvalue(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=1)
                meta['items'].append(dict(top=top,left=left,width=width,zone=clip_zone(zone,left,top,width,1600).tolist()))
        z.writestr('meta.json',json.dumps(meta))
    temp.replace(dest)
def main():
    for d in ['train','dev']:(HERE/d).mkdir(exist_ok=True)
    path=HERE/'split.json'
    if not path.exists():atomic(path,split())
    manifest=json.loads(path.read_text());batch=manifest['batch'];kind={w:k for k,v in manifest['groups'].items() for w in v}
    jobs=[]
    for b in sorted(set(batch.values())):
        wells=set(w for w in batch if batch[w]==b);ledger={r['well']:r['windows'] for r in json.loads((BASE/'mac'/(b+'.json')).read_text())}
        with (DATA/f'train_curves_{b}.csv').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
            start=mm.find(b'\n')+1
            while start<len(mm):
                end=mm.find(b'\n',start);end=end if end>=0 else len(mm)
                w=mm[start:start+8].decode()
                if w in wells:jobs.append((w,b,kind[w],start,end,ledger[w]))
                start=end+1
    assert len(jobs)==len(kind)==1232
    np.random.default_rng(SEED).shuffle(jobs)
    with ProcessPoolExecutor(3) as pool:
        for i,_ in enumerate(pool.map(pack,jobs,chunksize=1),1):
            if i%25==0:print(i,'/ 1232',flush=True)
    atomic(HERE/'shards-complete.json',dict(train=1200,dev=32,windows=14400,bytes=sum(p.stat().st_size for d in ['train','dev'] for p in (HERE/d).glob('[!.]*.zip')),manifest_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
if __name__=='__main__':main()
