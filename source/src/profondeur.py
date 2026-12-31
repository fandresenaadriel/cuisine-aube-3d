# affine les cartes de profondeur des photos plein écran : le bord des objets suit la photo, sans marches d'escalier
import cv2, numpy as np, glob, os, sys
D='/home/claude/work/dist/'; SRC=sys.argv[1] if len(sys.argv)>1 else '/home/claude/work/depth_src/'; OUT=sys.argv[2] if len(sys.argv)>2 else D+'relief/'
for f in sorted(glob.glob(SRC+'*.webp')):
    k=os.path.basename(f)[:-5]; d=cv2.imread(f)[:,:,0]; h,w=d.shape; H,W=h*2,w*2
    g=cv2.imread(D+f'cine/{k}.webp'); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA)
    lab=cv2.cvtColor(g,cv2.COLOR_BGR2LAB)
    u=cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC)
    # le bord est repris de la photo : moyenne des voisins de même couleur, deux passes
    x=u
    for r,sc,ss in ((9,14,4.5),(7,10,3.0)): x=cv2.ximgproc.jointBilateralFilter(lab,x,r,sc,ss)
    # loin des bords, on garde la carte d'origine ; près des bords, la carte affinée
    rng=cv2.dilate(u,np.ones((9,9),np.uint8))-cv2.erode(u,np.ones((9,9),np.uint8)); m=np.clip((rng.astype(np.float32)-10)/20,0,1); m=cv2.GaussianBlur(m,(0,0),3)
    y=(x*m+cv2.GaussianBlur(u,(0,0),2)*(1-m)).astype(np.float32)
    y=cv2.medianBlur(np.clip(y,0,255).astype(np.uint8),7); y=cv2.GaussianBlur(y,(0,0),1.1)
    cv2.imwrite(OUT+k+'.png',y); cv2.imwrite(OUT+k+'.webp',cv2.merge([y,y,y]),[cv2.IMWRITE_WEBP_QUALITY,88]); print(k,d.shape,'→',y.shape,os.path.getsize(f)//1024,'→',os.path.getsize(OUT+k+'.webp')//1024,'Ko')
