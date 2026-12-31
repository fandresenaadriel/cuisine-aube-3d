# -*- coding: utf-8 -*-
"""Chez Caroline, la photo plein écran montrait surtout une fenêtre noire : on montre maintenant le coin de la cuisinière (photos/caroline-2.webp).
Sa carte de relief est tracée à la main, plan par plan (clair = près de nous), puis ajustée aux bords de la photo par profondeur.py."""
import cv2, numpy as np, shutil, subprocess, sys, os
D='/home/claude/work/dist/'; T='/tmp/dep/'; os.makedirs(T,exist_ok=True)
for f in os.listdir(T): os.remove(T+f)
W,H=640,800; S=W/420
def plan(z,P,v):
    """P : polygone en unités de la vignette 420 × 525 ; v : valeurs (x,y,valeur) qui définissent un plan incliné"""
    A=np.array([[x,y,1] for x,y,_ in v],float); c=np.linalg.lstsq(A,np.array([q for *_,q in v],float),rcond=None)[0]
    yy,xx=np.mgrid[0:H,0:W]/S; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(P,float)*S).astype(np.int32)],1); z[m>0]=(c[0]*xx+c[1]*yy+c[2])[m>0]
z=np.full((H,W),150.)
plan(z,[(208,150),(420,130),(420,330),(208,320)],[(208,250,122),(420,250,172),(208,320,122)])                    # dosseret, à droite
plan(z,[(0,130),(208,150),(208,320),(0,335)],[(208,250,122),(0,250,165),(208,320,122)])                          # dosseret, à gauche
plan(z,[(208,-5),(425,-5),(425,173),(208,201)],[(208,0,150),(420,0,205),(208,200,150)])                          # armoires du haut, à droite
plan(z,[(98,-5),(208,-5),(208,201),(98,186)],[(208,0,150),(98,0,176),(208,200,150)])                             # armoires du haut, à gauche
plan(z,[(-5,-5),(98,-5),(98,88),(-5,60)],[(98,0,178),(0,0,204),(98,80,178)])
plan(z,[(48,135),(98,120),(98,186),(48,193)],[(98,150,176),(48,150,186),(98,190,176)])
plan(z,[(-5,54),(123,84),(123,100),(48,147),(-5,139)],[(123,90,204),(0,60,222),(48,147,200)])                     # hotte
plan(z,[(120,319),(208,316),(425,322),(425,369),(210,343),(160,351)],[(208,316,126),(420,322,176),(210,343,168)])  # comptoir
plan(z,[(210,343),(425,369),(425,530),(210,530)],[(210,350,168),(420,370,220),(210,520,172)])                    # armoires du bas, à droite
plan(z,[(162,349),(210,343),(210,530),(162,530)],[(210,350,168),(162,350,186),(210,520,172)])
plan(z,[(-5,241),(56,244),(56,300),(-5,300)],[(56,250,168),(0,250,184),(56,300,170)])                             # cuisinière
plan(z,[(-5,298),(56,298),(162,334),(162,372),(-5,384)],[(56,300,170),(162,336,196),(0,380,222)])
plan(z,[(-5,382),(162,370),(162,530),(-5,530)],[(162,375,200),(0,385,226),(162,520,206)])
plan(z,[(175,268),(253,268),(253,320),(175,320)],[(175,300,152),(253,300,158),(175,320,154)])                     # grille-pain
z=cv2.GaussianBlur(np.clip(z,0,255).astype(np.float32),(0,0),3.2)
cv2.imwrite(T+'caroline.webp',cv2.merge([z.astype(np.uint8)]*3),[cv2.IMWRITE_WEBP_QUALITY,100])
shutil.copy(D+'photos/caroline-2.webp',D+'cine/caroline.webp')
subprocess.run([sys.executable,'/home/claude/work/src/profondeur.py',T,D+'relief/'],check=True)
if os.path.exists(D+'relief/caroline.png'): os.remove(D+'relief/caroline.png')
