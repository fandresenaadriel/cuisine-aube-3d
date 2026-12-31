# -*- coding: utf-8 -*-
"""Rendus de la cuisine Quartz (images calculées, pas des photos) : la veine à gauche de la fenêtre dessinait une flèche « ‹ » qu'on prenait pour un bouton ;
elle descend maintenant tout droit jusqu'au comptoir. Sur la vue de face, la planche ronde de l'îlot (caché dans ce rendu) flottait devant les armoires : retirée.
Ligne : vue de face recadrée à l'intérieur de la pièce. Part des images gardées dans k_orig/veines/ (après repare.py et cadrage.py), peut être relancé."""
import cv2, numpy as np
O='/home/claude/work/k_orig/veines/'; D='/home/claude/work/dist/k/'
def rd(p): return cv2.imread(p,cv2.IMREAD_COLOR)
def wr(p,a,q=88): cv2.imwrite(p,np.clip(np.round(a),0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def trait(sh,pts,e):
    m=np.zeros(sh[:2],np.uint8); cv2.polylines(m,[np.round(np.array(pts)*16).astype(np.int32)],False,255,e,cv2.LINE_AA,4); return m
def redresse(im,P,ybas,e=9):
    """P : haut de la veine, coude, puis la suite à effacer ; la partie du haut est prolongée jusqu'à ybas"""
    P=[np.array(p,float) for p in P]; f=im.astype(np.float32)
    B=cv2.inpaint(im,(trait(im.shape,P,e)>20).astype(np.uint8)*255,4,cv2.INPAINT_TELEA).astype(np.float32)
    n=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]); fin=P[1]-n*4; v=fin-P[0]-n*2                     # le coude lui-même n'est pas repris
    up=trait(im.shape,[P[0]-n*2,fin],e).astype(np.float32)[...,None]/255; d=np.maximum(f-B,0)*up
    s=cv2.warpAffine(d,np.float32([[1,0,v[0]],[0,1,v[1]]]),(im.shape[1],im.shape[0]),flags=cv2.INTER_CUBIC)
    y=np.arange(im.shape[0],dtype=np.float32)[:,None,None]; s*=np.clip((ybas-y)/2+.5,0,1)
    return B+np.maximum(d,s)
H=[(684.6,561.3),(656.2,590.6),(673.4,606.8),(660.8,618.5)]
for f in ('g0','g1','g2','g3','poster'): wr(D+f'quartz/{f}.webp',redresse(rd(O+f'quartz/{f}.webp'),H,606.8),90)
for f in ('g0m','g1m','g2m','g3m'): wr(D+f'quartz/{f}.webp',redresse(rd(O+f'quartz/{f}.webp'),[(x-470,y) for x,y in H],606.8),90)
wr(D+'quartz/thumb.webp',redresse(rd(O+'quartz/thumb.webp'),[(x/2,y/2) for x,y in H],303.4,7),84)
wr(D+'quartz/r2.webp',redresse(rd(O+'quartz/r2.webp'),[(683,542.5),(663,564),(675,576),(664.5,589.5),(667.5,594)],576,8),86)
wr(D+'quartz/r1.webp',redresse(rd(O+'quartz/r1.webp'),[(94.5,760.8),(69.5,786),(85,798),(71,814)],798,8),86)
r4=redresse(rd(O+'quartz/r4.webp'),[(376.5,442.5),(330.5,489.5),(356,514)],513.5,8); r4=np.clip(r4,0,255).astype(np.uint8)
m=np.zeros(r4.shape[:2],np.uint8); m[504:516,640:750]=255; wr(D+'quartz/r4.webp',cv2.inpaint(r4,m,3,cv2.INPAINT_NS),86)
from PIL import Image
im=Image.open(O+'ligne/r4.webp').convert('RGB').crop((70,92,1734,926)); im.save(D+'ligne/r4.webp','WEBP',quality=88,method=6); print('ligne/r4',im.size)
