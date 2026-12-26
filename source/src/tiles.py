import json, glob, os
from PIL import Image
D='/home/claude/work/dist/k/t/'; os.makedirs(D,exist_ok=True); seen=set()
for f in sorted(glob.glob('/home/claude/work/b3d/k3d/*/tile_*.png')):
    n=os.path.basename(f)[5:-4]
    if n in seen: continue
    seen.add(n); i=Image.open(f).convert('RGB'); i.save(D+n+'.webp','WEBP',quality=84,method=5); w=int(i.width*.58); y=i.height-w if n!='quartz_noir_veine' else 0; i.crop((0,y,w,y+w)).resize((640,640),Image.LANCZOS).save(D+'s_'+n+'.webp','WEBP',quality=84,method=5)
print(len(seen),sum(os.path.getsize(x) for x in glob.glob(D+'*'))//1024,'k')
