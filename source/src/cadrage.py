# -*- coding: utf-8 -*-
"""Vues recadrées : les murs coupés et le fond qui dépassaient sur les côtés n'apparaissent plus. Une photo réchauffée (balance des blancs)."""
import os,shutil,numpy as np
from PIL import Image
D='/home/claude/work/dist/'; O='/home/claude/work/k_orig/cadre/'; os.makedirs(O,exist_ok=True)
# cuisine/vue : gauche, haut, droite, bas (en pixels de l'image d'origine)
C={'chene/r4':(126,0,1800,1013),'chene/r5':(72,0,1722,1013),'clair/r4':(121,0,1800,1013),'quartz/r4':(72,172,1728,980),'quartz/r5':(12,0,1140,641),'noyer/r3':(80,0,1800,1013),'noyer/r4':(80,0,1800,1013)}
for n,b in C.items():
    o=O+n.replace('/','-')+'.webp'
    if not os.path.exists(o): shutil.copy(D+f'k/{n}.webp',o)
    im=Image.open(o).convert('RGB').crop(b); im.save(D+f'k/{n}.webp','WEBP',quality=88,method=6); print(n,im.size)
# le coin café en chêne, photographié à l'ombre : les armoires blanches redeviennent blanches, le bois reprend sa chaleur
o=O+'onyxdore-5.webp'
if not os.path.exists(o): shutil.copy(D+'photos/onyxdore-5.webp',o)
im=np.array(Image.open(o).convert('RGB')).astype(np.float64)/255; lin=im**2.2; H,W=lin.shape[:2]
ref=lin[int(H*.28):int(H*.46),int(W*.36):int(W*.70)].reshape(-1,3).mean(0); g=ref.mean()/ref; g=1+(g*np.array([1.05,1.0,.93])-1)*.9; print('gains',np.round(g,3))
out=np.clip(lin*g,0,1)**(1/2.2); Image.fromarray((out*255+.5).astype(np.uint8)).save(D+'photos/onyxdore-6.webp','WEBP',quality=87,method=6)
if os.path.exists(D+'photos/onyxdore-5.webp'): os.remove(D+'photos/onyxdore-5.webp')
