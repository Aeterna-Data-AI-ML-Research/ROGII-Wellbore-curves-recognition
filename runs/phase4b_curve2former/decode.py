"""Native-column decoder and overlap-only, one-to-one track stitching."""
from dataclasses import dataclass
import numpy as np
import torch
from scipy.optimize import linear_sum_assignment
from objective import local_x

@dataclass
class Track:
    xy: np.ndarray
    vector: np.ndarray
    score: float

def key(t):
    return (float(np.median(t.xy[:,0])),t.xy.tobytes(),t.vector.tobytes(),t.score)

def parts(points):
    cuts=np.flatnonzero(np.diff(points[:,1])>6)+1
    return [p for p in np.split(points,cuts) if len(p)>=2]

def decode(output,top,left,thr_cls=.5,thr_vis=.5):
    cls,vis,z,q=(x.detach() for x in output)
    tracks=[]
    for i in torch.where(cls.sigmoid()>thr_cls)[0].tolist():
        rows=torch.where(vis[i].sigmoid()>thr_vis)[0]
        x=2*local_x(z[i,rows]).cpu().numpy()+left
        xy=np.c_[x,2*rows.cpu().numpy()+top]
        pieces=parts(xy)
        if pieces:
            vector=q[i].float().cpu().numpy()
            tracks.append(Track(np.concatenate(pieces),vector/max(np.linalg.norm(vector),1e-8),float(cls[i].sigmoid())))
    return sorted(tracks,key=key)

def stitch(previous,current,band,axis=1):
    previous=sorted(previous,key=key);current=sorted(current,key=key)
    cost=np.full((len(previous),len(current)),1e6)
    def overlap(t):
        return t.xy[(t.xy[:,axis]>=band[0])&(t.xy[:,axis]<=band[1])]
    for i,a in enumerate(previous):
        left=overlap(a)
        for j,b in enumerate(current):
            right=overlap(b)
            y,ix,jx=np.intersect1d(left[:,1],right[:,1],return_indices=True)
            if len(y)<2:continue
            d=np.abs(left[ix,0]-right[jx,0]).mean()
            if d<=6:cost[i,j]=d+1-np.clip(a.vector@b.vector,-1,1)
    row,col=linear_sum_assignment(cost);used=set()
    for i,j in zip(row,col):
        if cost[i,j]>=1e6:continue
        a,b=previous[i],current[j];used.add(j)
        points=np.concatenate((a.xy,b.xy));y,index=np.unique(points[:,1],return_inverse=True)
        x=np.bincount(index,weights=points[:,0])/np.bincount(index)
        previous[i]=Track(np.c_[x,y],b.vector,max(a.score,b.score))
    return sorted(previous+[b for j,b in enumerate(current) if j not in used],key=key)

def final_curves(tracks):
    ranked=sorted(tracks,key=lambda t:(-t.score,key(t)))
    return [parts(t.xy) for t in ranked[:300]],len(ranked)>300

def horizontal_starts(width):
    if width<=2048:return [(0,width)]
    starts=list(range(0,width-1792+1,1536))
    if starts[-1]+1792<width:starts.append(starts[-1]+1536)
    return [(x,min(x+1792,width)) for x in starts]

def pairs(left,right,band,axis):
    cost=np.full((len(left),len(right)),1e6)
    for i,a in enumerate(left):
        pa=a.xy[(a.xy[:,axis]>=band[0])&(a.xy[:,axis]<band[1])]
        for j,b in enumerate(right):
            pb=b.xy[(b.xy[:,axis]>=band[0])&(b.xy[:,axis]<band[1])]
            y,ia,ib=np.intersect1d(pa[:,1],pb[:,1],return_indices=True)
            if len(y)<2:continue
            distance=np.abs(pa[ia,0]-pb[ib,0]).mean()
            if distance<=6:cost[i,j]=distance+1-np.clip(a.vector@b.vector,-1,1)
    return {j:i for i,j in zip(*linear_sum_assignment(cost)) if cost[i,j]<1e6}

def combine(points):
    pts=np.concatenate(points)
    y,idx=np.unique(pts[:,1],return_inverse=True)
    return np.c_[np.bincount(idx,weights=pts[:,0])/np.bincount(idx),y] if len(y) else np.empty((0,2))

def horizontal(tiles):
    tracks=[];last_right=0
    for x0,x1,raw in tiles:
        current=sorted(raw,key=key)
        if not tracks:
            tracks=current;last_right=x1;continue
        matches=pairs(tracks,current,(x0,last_right),0)
        seam=(x0+last_right)/2
        owned=[t.xy[t.xy[:,0]<seam] for t in tracks]
        for j,t in enumerate(current):
            pts=t.xy[t.xy[:,0]>=seam]
            if j in matches:
                i=matches[j];owned[i]=combine([owned[i],pts])
            else:tracks.append(t);owned.append(pts)
        tracks=[Track(pts,t.vector,t.score) for t,pts in zip(tracks,owned) if len(pts)>=2]
        last_right=x1
    return sorted(tracks,key=key)

def disjoint_cores(windows):
    history={};previous=[];identity={};scores={};next_id=0
    for top,bottom,tiles in windows:
        current=horizontal(tiles)
        matches=pairs(previous,current,(top-64,top),1)
        next_identity={}
        for j,t in enumerate(current):
            if j in matches:owner=identity[matches[j]]
            else:owner=next_id;next_id+=1
            core=t.xy[(t.xy[:,1]>=top)&(t.xy[:,1]<bottom)]
            if len(core):
                history.setdefault(owner,[]).append(core)
                scores[owner]=max(scores.get(owner,0),t.score)
            next_identity[j]=owner
        previous,identity=current,next_identity
    ranked=sorted(history,key=lambda i:(-scores[i],i))
    curves=[parts(np.concatenate(history[i])) for i in ranked]
    curves=[c for c in curves if c]
    return curves[:300],len(curves)>300
