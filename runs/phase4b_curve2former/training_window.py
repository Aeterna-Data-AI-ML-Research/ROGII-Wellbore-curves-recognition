"""Native-width training crops at arbitrary y offsets. The overfit proof pins its four cores."""
import numpy as np
from decode import horizontal_starts
from pilot_data import targets

def random_window(image,gt,zone,metric,rng):
    height,width=image.size[1],image.size[0]
    top=int(rng.integers(0,max(0,height-1600)+1))
    strips=horizontal_starts(width)
    left,right=strips[int(rng.integers(len(strips)))]
    rgb=np.full((1600,right-left,3),255,np.uint8)
    crop=np.asarray(image.crop((left,top,right,min(height,top+1600))).convert('RGB'))
    rgb[:len(crop)]=crop
    rows,mask=targets(metric,gt,zone,top,right-left,left=left)
    return dict(top=top,left=left,image=rgb,rows=rows,mask=mask)
