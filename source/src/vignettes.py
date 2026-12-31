# -*- coding: utf-8 -*-
"""Petites images de l'en-tête de la page Réalisations (photos/v-*.webp), découpées dans les vraies photos ; et le reflet du photographe effacé dans la fenêtre noire, chez Caroline."""
import cv2, numpy as np, os, shutil
D='/home/claude/work/dist/'; O='/home/claude/work/photos_orig/'
def rd(p): return cv2.imread(p,cv2.IMREAD_COLOR)
def wr(p,a,q=84): cv2.imwrite(p,np.clip(np.round(a),0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
# ---- chez Caroline : il fait nuit dehors, on voyait la silhouette du photographe dans la vitre. La vitre reste noire, rien d'autre ne change
def vitre(im,quads):
    f=im.astype(np.float32); h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8)
    for q in quads: cv2.fillPoly(m,[np.round(np.array(q)*[w,h]).astype(np.int32)],255)
    L=f.max(2); k=(m>0)&(cv2.GaussianBlur(L,(0,0),2)<70); k=cv2.GaussianBlur(k.astype(np.float32),(0,0),2.2)[...,None]
    noir=np.float32([7,6.5,6.5])+np.random.default_rng(3).normal(0,.8,(h,w,1)).astype(np.float32); return f*(1-k)+noir*k
Q=[[(.519,-.01),(.800,-.01),(.796,.556),(.519,.562)],[(.840,-.01),(1.01,-.01),(1.01,.56),(.836,.558)]]
for src,out in (('photos/caroline-1.webp','photos/caroline-4.webp'),):   # la photo plein écran est faite par relief_caroline.py
    o=O+src.replace('/','-')
    if not os.path.exists(o): shutil.copy(D+src,o)
    wr(D+out,vitre(rd(o),Q),86)
if os.path.exists(D+'photos/caroline-1.webp'): os.remove(D+'photos/caroline-1.webp')   # une photo changée change de nom
# ---- vignettes 16/10 : fichier, haut du cadre (0 à 1), zoom, centre horizontal
V=dict(daniel=('daniel-4',.5,1,.5),caroline=('caroline-2',.62,1,.5),olivier=('olivier-1',.68,1,.5),onyxdore=('onyxdore-1',.42,1,.5),arche=('cathedrale-5',.62,1,.5),quartznoir=('quartznoir-9',.9,1,.5),marbre=('marbre-2',.5,1,.5),noyerblanc=('noyerblanc-2',.62,1,.5))
for k,(f,cy,z,cx) in V.items():
    a=rd(D+f'photos/{f}.webp'); h,w=a.shape[:2]; cw=min(w,h*1.6)/z; ch=cw/1.6; x=(w-cw)*cx; y=(h-ch)*cy; b=a[int(y):int(y+ch),int(x):int(x+cw)]
    wr(D+f'photos/v-{k}.webp',cv2.resize(b,(720,450),interpolation=cv2.INTER_AREA),80)
