# -*- coding: utf-8 -*-
"""Images calculées des cuisines 3D (pas des photos) : dans les fichiers d'origine, quelques petites pièces sont restées toutes noires.
Coins des fenêtres et des vitrines, bouts des rails de tiroirs, chants de l'étagère de chêne, fond du coin café d'Arche, verres des vitrines ; plus une tache blanche dans une vitre.
Chaque pièce reprend la couleur de ce qui la touche. Le même calcul est fait sur chaque couche de lumière. Part de k_orig/coins/ (état d'avant), peut être relancé. À lancer après repare.py, cadrage.py et veines.py."""
import cv2, numpy as np, os, shutil, json
D='/home/claude/work/dist/k/'; O='/home/claude/work/k_orig/coins/'
K=json.load(open('/home/claude/work/src/kdata.json'))
def rd(p): return cv2.imread(p,cv2.IMREAD_COLOR).astype(np.float32)
def wr(p,a,q=90): cv2.imwrite(p,np.clip(np.round(a),0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def garde(k,f):
    o=O+f'{k}-{f}.webp'
    if not os.path.exists(o): shutil.copy(D+f'{k}/{f}.webp',o)
    return rd(o)
# (centre x, centre y, demi-largeur, demi-hauteur) : petits carrés à refaire à partir de leur voisinage
CAR=dict(
 quartz=[(692,367,8,8),(800.5,367,8,8),(693,571,8,8),(908,571,8,8)],
 chene=[(976,380,7,7),(1012.7,376.7,7,7),(976,539,7,7),(1012,541,7,7)],
 clair=[(1070,357,7,7),(1136,350,7,7),(1069,549,7,7),(1135,552,7,7)],
 ligne=[(227,235.6,7,7),(232.6,892,7,8),(5,1008,8,10)],
 noyer=[(1062,368,8,8),(1075.5,381,9,10)],
 arche=[(353.5,352,6,6),(431.5,351,6,6),(349,667,7,7),(428,667,7,7),(725,351.5,6,6),(803,351.5,6,6),(724,666,7,7),(802,666,7,7)],
 onyx=[])
VERRES=[(399.5,476,414.5,508.5),(398,550,413,583.5),(397,635,413,661),(761.5,475.7,776.7,506.7),(761,549.5,776.7,582.4),(761,633.8,776.7,661)]
# tache dans une vitre : rectangle, et de combien on va chercher la vitre voisine
REFLETS=dict(quartz=[(883,433,900.5,451,-20,0)])
# chants noirs : polygone, et d'où vient la couleur (décalage en pixels)
CHANTS=dict(clair=[([(1478,196),(1484,195),(1518,215),(1518,226),(1478,206)],(0,13)),([(1470,464),(1514,471),(1514,484),(1470,479)],(0,-15))],
            chene=[([(1420,213),(1426,212),(1460,231),(1460,241),(1420,223)],(0,13)),([(1413,469),(1454,473),(1454,485),(1413,482)],(0,-15))])
def fondu(a,b,m,s=1.0):
    k=cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]; return a*(1-k)+b*k
def refait(a,m,r=4): return cv2.inpaint(np.clip(a,0,255).astype(np.uint8),(m>0).astype(np.uint8)*255,r,cv2.INPAINT_TELEA).astype(np.float32)
for k in ('arche','noyer','onyx','quartz','ligne','chene','clair'):
    n=len(K[k]['groups']); F=[f'g{i}' for i in range(n)]+['poster']; A={f:garde(k,f) for f in F}; h,w=A['poster'].shape[:2]
    X=np.max([A[f'g{i}'].max(2) for i in range(n)],0); yy,xx=np.mgrid[0:h,0:w]
    m=np.zeros((h,w),np.uint8); rail=[]
    for cx,cy,rx,ry in CAR[k]: m[(abs(xx-cx)<=rx)&(abs(yy-cy)<=ry)]=1
    if k=='onyx':                                                     # bouts des rails : les petits carrés tout noirs, sous le comptoir
        nb,lab,st,_=cv2.connectedComponentsWithStats((X<14).astype(np.uint8),connectivity=8)
        for i in range(1,nb):
            x,y,ww,hh,s=st[i]
            if s>=20 and ww<=16 and hh<=16 and y>620: rail.append((x-2,y-2,x+ww+1,y+hh+1))
    v=np.zeros((h,w),np.uint8)                                        # les verres : seul le noir est remplacé par le bois, le trait clair du verre reste
    if k=='arche':
        P=A['poster'].max(2)
        for x0,y0,x1,y1 in VERRES:
            x0,y0,x1,y1=int(x0)-2,int(y0)-2,int(x1)+3,int(y1)+2; z=P[y0:y1,x0:x1]; v[y0:y1,x0:x1]=(z<np.median(P[y0:y1,x0-10:x0-3])*.62)
        v=cv2.dilate(v,np.ones((2,2),np.uint8))
    B={}
    for f in F:
        a=A[f]; b=a.copy()
        if m.any(): b=fondu(b,refait(b,m),m,.8)
        if v.any(): b=fondu(b,refait(b,v,3),v,.6)
        for poly,(dx,dy) in CHANTS.get(k,[]):
            c=np.zeros((h,w),np.uint8); cv2.fillPoly(c,[np.array(poly,np.int32)],1); s=np.roll(b,(-dy,-dx),(0,1)); b=fondu(b,s,c,.7)
        for x0,y0,x1,y1 in rail:                                      # le bois juste à gauche
            b[y0:y1+1,x0:x1+1]=b[y0:y1+1,2*x0-x1-1:x0][:,::-1]
        for x0,y0,x1,y1,dx,dy in REFLETS.get(k,[]):
            c=((xx>=x0)&(xx<=x1)&(yy>=y0)&(yy<=y1)).astype(np.uint8); b=fondu(b,np.roll(b,(-dy,-dx),(0,1)),c,1.6)
        B[f]=b
    if k=='arche':                                                    # le fond du coin café, en chêne éclairé, repris de la vue large (même point de vue)
        T=np.float32([[82.6/119,0,801.8-818*82.6/119],[0,61/95,550-571*61/95]])
        pan=np.clip(cv2.warpAffine(rd(D+'arche/r2.webp'),T,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP),0,255)*.9; trou=((X<12)&(xx>=812)&(xx<=942)&(yy>=566)&(yy<=670)).astype(np.uint8)
        # quelle valeur de la couche « coin café » donne quelle couleur à l'écran : appris sur le chêne éclairé de la grande niche, juste à côté
        z=(slice(400,600),slice(480,680)); lut=[]
        for c in range(3):
            p,g=A['poster'][z][...,c].ravel(),A['g0'][z][...,c].ravel(); q=np.arange(0,256,8); y=np.array([np.median(g[abs(p-v)<6]) if (abs(p-v)<6).sum()>40 else np.nan for v in q]); o=~np.isnan(y); y=np.maximum.accumulate(np.interp(np.arange(256),q[o],y[o])); lut.append(y)
        cote=lambda q: np.median(q[585:655,811:815].reshape(-1,3),0); doux=cv2.GaussianBlur(pan,(0,0),16)
        for f in F:
            if f=='poster': q=pan
            elif f=='g0': q=np.dstack([np.interp(pan[...,c],np.arange(256),lut[c]) for c in range(3)])
            else: q=pan/np.maximum(doux,1)*cote(B[f])*.78
            B[f]=fondu(B[f],np.clip(q,0,255),cv2.dilate(trou,np.ones((3,3),np.uint8)),.7)
    for f in F:
        wr(D+f'{k}/{f}.webp',B[f],91)
        if f!='poster':                                               # version téléphone : un recadrage de la même image
            mm=garde(k,f+'m'); x0=round(K[k]['m'][0]*1920); ww=mm.shape[1]; d=(np.abs(B[f]-A[f]).max(2)[:,x0:x0+ww]>1.5).astype(np.float32); c=cv2.GaussianBlur(cv2.dilate(d,np.ones((5,5))),(0,0),1.2)[...,None]; wr(D+f'{k}/{f}m.webp',mm*(1-c)+B[f][:,x0:x0+ww]*c,90)
    t=garde(k,'thumb'); red=lambda q: cv2.resize(q,(960,540),interpolation=cv2.INTER_AREA); wr(D+f'{k}/thumb.webp',t+red(B['poster'])-red(A['poster']),88)
    print(k,int(m.sum()),int(v.sum()))
# ---- Quartz, le mur de la cuisinière : la planche ronde de l'îlot (caché dans ce rendu) flottait devant le garde-manger
a=garde('quartz','r5'); y0,y1,x0,x1=338,364,812,960; t=np.linspace(0,1,y1-y0)[:,None,None]; b=a.copy(); b[y0:y1,x0:x1]=a[y0-3:y0,x0:x1].mean(0)[None]*(1-t)+a[y1:y1+3,x0:x1].mean(0)[None]*t; wr(D+'quartz/r5.webp',b,90)
# ---- Onyx, les quatre vues : les mêmes petits carrés noirs aux angles des tiroirs, remplacés par le bois juste à gauche
def bois(a,R):
    for x0,y0,x1,y1 in R:
        w=x1-x0; a[y0:y1,x0:x1]=a[y0:y1,x0-w:x0][:,::-1]
    return a
for f in ('r1','r2'):
    a=garde('onyx',f); nb,lab,st,_=cv2.connectedComponentsWithStats((a.max(2)<62).astype(np.uint8),connectivity=8); R=[(int(c-7),370,int(c+8),381) for c in (422.7,502,593.3,674.7,761.3,853.3)]
    for i in range(1,nb):
        x,y,ww,hh,s=st[i]
        if s>=14 and ww<=16 and hh<=30 and 360<y<500 and 315<x<345: R.append((x-2,y-2,x+ww+2,y+hh+2))
    wr(D+f'onyx/{f}.webp',bois(a,R),90); print('onyx',f,len(R))
wr(D+'onyx/r3.webp',bois(garde('onyx','r3'),[(655,177,672,202),(653,235,672,260),(650,291,672,300)]),90)
wr(D+'onyx/r4.webp',bois(garde('onyx','r4'),[(552,136,567,158),(548,183,562,207),(543,228,556,236),(556,97,581,109)]),90)
# ---- Forêt : dans la visite libre, le marbre noir paraissait gris et craquelé. Le noir redevient noir, les veines blanches restent
o=O+'t-marbre_noir_marquina.webp'
if not os.path.exists(o): shutil.copy(D+'t/marbre_noir_marquina.webp',o)
a=rd(o); L=a.max(2); k=np.interp(L,[0,20,40,70,110,160,255],[0,10,17,30,72,150,255])/np.maximum(L,1); wr(D+'t/marbre_noir_marquina.webp',a*k[...,None],92)
