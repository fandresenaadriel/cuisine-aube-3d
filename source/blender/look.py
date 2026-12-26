import numpy as np, sys, cv2, json
sys.path.insert(0,'/home/claude/work/b3d')
from grade import agx, kelvin
key=sys.argv[1]; specs=json.loads(sys.argv[2]); out=sys.argv[3]
d=np.load(f'/home/claude/work/b3d/hero/{key}_wide/lin.npz'); L={k:d[k].astype(np.float32) for k in d.files}
for i,(w,e) in enumerate(specs):
    s=sum(L[g]*v for g,v in w.items()); cv2.imwrite(f'{out}_{i}.jpg',(agx(s,e)*255).astype(np.uint8)[:,:,::-1],[1,90])
