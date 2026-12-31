# affiche et vignette d'une cuisine, recalculées à partir de ses couches de lumière et des poids de kdata.json : python3 affiches.py foret
import json,sys,numpy as np,cv2
sys.path.insert(0,'/home/claude/work/b3d')
from grade import agx
D='/home/claude/work/dist/k/'; K=json.load(open('/home/claude/work/src/kdata.json'))
for k in sys.argv[1:]:
    q=K[k]; a=0
    for i,g in enumerate(q['groups']): im=cv2.imread(f'{D}{k}/g{i}.webp')[:,:,::-1].astype(np.float32)/255; a=a+im*im*g['r']*g['w']
    o=(agx(a,q['exp'],1.16,q.get('sat',1))*255+.5).astype(np.uint8)[:,:,::-1]; cv2.imwrite(D+k+'/poster.webp',o,[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(D+k+'/thumb.webp',cv2.resize(o,(960,540),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82]); print(k,'ok')
