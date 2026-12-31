# -*- coding: utf-8 -*-
"""Deux défauts des fichiers 3D d'origine, corrigés dans les images calculées (les fichiers Blender ne sont pas touchés) :
Clair, un petit appareil flotte au bout du comptoir ; Quartz, il manque du quartz dans le coin, à côté de la cuisinière.
Lit k_orig/ (copie des images d'origine), écrit dans dist/k/. Le même calcul est fait sur chaque couche de lumière."""
import numpy as np, cv2, sys, os
from PIL import Image
sys.path.insert(0,'/home/claude/work/src')
O='/home/claude/work/k_orig/'; D='/home/claude/work/dist/k/'; PO='/home/claude/work/plans_orig/k/'
rd=lambda p: np.array(Image.open(p).convert('RGB')).astype(np.float32)
def wr(p,a,q=90): Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(p,quality=q,method=6)
# ---------- Clair : le mur, le bout du dosseret et le côté du meuble sont prolongés derrière l'appareil
def appareil(a,x0,x1,xe,y0,y1,yl0,sl,k=1.0):
    """x0..x1 : largeur à refaire ; xe : arête du dosseret ; y0,y1 : rangées saines au-dessus et au-dessous ; yl0,sl : bord du comptoir"""
    A=a.copy(); H=y1-y0; top=a[y0-3:y0+1].mean(0); bot=a[y1:y1+4].mean(0); right=a[y0:y1+1,x1+1:x1+5].mean(1); left=a[y0:y1+1,x0-4:x0].mean(1)
    for y in range(y0,y1+1):
        t=(y-y0)/H
        for x in range(x0,x1+1):
            if x<xe-4:                                             # le mur : dégradé entre le dessus, le dessous et la gauche
                v=top[x]*(1-t)+bot[x]*t; w=np.clip((x-x0)/14,0,1); v=v*w+left[y-y0]*(1-w)
            else:
                yl=yl0+(x-xe)*sl; hi=top[x]+(right[y-y0]-right[0])*np.clip((x-xe+4)/12,.25,1); lo=bot[x]; m=np.clip(y-yl+.5,0,1); v=hi*(1-m)+lo*m
            A[y,x]=v
    m=np.zeros(a.shape[:2],np.float32); m[y0:y1+1,x0:x1+1]=1; m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]; return a*(1-m)+A*m if k else A
for n in ('g0','g1','g2','poster','z'):
    a=rd(O+f'clair/{n}.webp'); b=appareil(a,386,474,441,547,610,593.5,.226); wr(D+f'clair/{n}.webp',b,92) if n!='z' else Image.fromarray(np.repeat(np.clip(b[...,:1]+.5,0,255).astype(np.uint8),3,2)).save(D+'clair/z.webp','WEBP',lossless=True,quality=70,method=5)
p=Image.open(D+'clair/poster.webp').resize((960,540),Image.LANCZOS); t=rd(O+'clair/thumb.webp'); q=np.array(p).astype(np.float32); y0,y1,x0,x1=268,308,188,242
d=(t[y0:y1,x0-6:x0].mean((0,1))-q[y0:y1,x0-6:x0].mean((0,1))); t[y0:y1,x0:x1]=q[y0:y1,x0:x1]+d; wr(D+'clair/thumb.webp',t,88)
a=rd(O+'clair/r2.webp'); wr(D+'clair/r2.webp',appareil(a,362,444,409,520,586,563,.27),90)
for src,dst in ((PO+'clair/r3.webp',PO+'clair/r3c.webp'),):     # le plan vu de dessus : le carrelage repris de part et d'autre
    a=rd(src); x0,x1,y0,y1=162,256,882,946; l=a[y0:y1,x0-5:x0].mean(1); r=a[y0:y1,x1:x1+5].mean(1); w=np.linspace(0,1,x1-x0)[None,:,None]; a[y0:y1,x0:x1]=l[:,None]*(1-w)+r[:,None]*w; wr(dst,a,95)
print('clair ok')
# ---------- Quartz : le coin manquant est rempli de quartz, et les veines en miroir (des ovales) disparaissent
from nettoie import clean
Q=O+'quartz/'; c=lambda P: [(880+x/2.2,480+y/2.2) for x,y in P]
OV=[c([(430,78),(500,44),(560,60),(628,64),(700,58),(760,46),(824,80),(824,122),(752,168),(700,140),(628,136),(560,142),(516,168),(500,166),(430,120)]),c([(1118,78),(1190,44),(1250,60),(1316,64),(1366,84),(1366,122),(1316,136),(1250,142),(1206,168),(1190,166),(1118,120)]),c([(70,72),(128,90),(128,112),(70,130)])]
CO=[[(1496,496),(1563,496),(1563,636),(1496,636)],[(1352,599),(1500,601),(1628,603),(1628,618),(1500,618),(1400,614)]]
u8=lambda a: np.clip(a,0,255).astype(np.uint8)
for n in ('g0','g1','g2','g3','poster'):
    a=u8(rd(Q+n+'.webp')); b=clean(a,OV+CO,grow=3,ctx=2.0); wr(D+f'quartz/{n}.webp',b.astype(np.float32),92)
    if n!='poster':                                             # la version téléphone est un recadrage de la même image
        m=rd(Q+n+'m.webp'); x0=round(.24479*1920); w=m.shape[1]; d=np.abs(b.astype(np.float32)-a).max(2)[:,x0:x0+w]>1; k=cv2.GaussianBlur(cv2.dilate(d.astype(np.float32),np.ones((5,5))),(0,0),1.5)[...,None]; wr(D+f'quartz/{n}m.webp',m*(1-k)+b[:,x0:x0+w].astype(np.float32)*k,90)
    print(n)
t0=rd(Q+'thumb.webp'); p0=np.array(Image.open(Q+'poster.webp').convert('RGB').resize((960,540),Image.LANCZOS)).astype(np.float32); p1=np.array(Image.open(D+'quartz/poster.webp').convert('RGB').resize((960,540),Image.LANCZOS)).astype(np.float32); wr(D+'quartz/thumb.webp',t0+(p1-p0),88); print('écart vignette',np.abs(t0-p0).mean())
r=u8(rd(Q+'r1.webp')); wr(D+'quartz/r1.webp',clean(r,[[(395,718),(428,703),(452,708),(480,705),(508,718),(508,730),(486,745),(420,745),(395,730)],[(585,718),(610,703),(646,712),(646,730),(612,744),(585,730)],[(278,716),(298,722),(298,734),(278,738)],[(641,702),(704,702),(704,789),(641,783)],[(548,767),(645,768),(706,776),(706,787),(645,785),(588,780)]],grow=3,ctx=2.0).astype(np.float32),90)
r=u8(rd(Q+'r2.webp')); wr(D+'quartz/r2.webp',clean(r,[[(975,518),(1004,500),(1036,508),(1078,500),(1112,518),(1112,530),(1086,545),(1036,534),(1000,545),(975,530)],[(1214,518),(1242,500),(1270,508),(1301,514),(1301,532),(1246,545),(1214,530)],[(850,506),(870,514),(870,522),(850,528)],[(1295,498),(1358,498),(1358,634),(1295,626)],[(1168,562),(1296,565),(1412,582),(1412,597),(1296,596),(1230,590)]],grow=3,ctx=2.0).astype(np.float32),90)
r=u8(rd(Q+'r4.webp')); wr(D+'quartz/r4.webp',clean(r,[[(1052,548),(1108,514),(1150,522),(1196,526),(1244,522),(1286,512),(1342,548),(1342,566),(1286,598),(1240,566),(1196,560),(1150,566),(1108,598),(1052,566)],[(799,540),(844,556),(844,568),(799,586)]],grow=3,ctx=2.0).astype(np.float32),90)
r=u8(rd(Q+'r6.webp')); wr(D+'quartz/r6.webp',clean(r,[[(770,700),(800,692),(843,690),(843,744),(806,750),(770,730)],[(604,692),(630,704),(630,714),(604,724)]],grow=3,ctx=2.0).astype(np.float32),90)
wr(D+'quartz/r5.webp',rd(Q+'r5.webp')[330:971,330:1470],90)
a=rd(PO+'quartz/r3.webp'); x0,x1,y0,y1=1213,1365,220,287; sh=164; a[y0:y1,x0:x1]=a[y0:y1,x0-sh:x1-sh]; wr(PO+'quartz/r3c.webp',a,95)
r=u8(rd(D+'quartz/r4.webp')); wr(D+'quartz/r4.webp',clean(r,[[(1046,516),(1348,516),(1348,612),(1300,622),(1100,622),(1046,612)]],grow=3,ctx=1.8).astype(np.float32),90); print('quartz ok')
