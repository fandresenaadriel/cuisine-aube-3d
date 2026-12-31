# couleur des photos d'un même projet, pour qu'elles aillent ensemble. Aucun objet n'est ajouté ni effacé.
# quartz noir : la lumière jaune des DEL et le bleu du jour sont calmés (cuisine blanche et noire) ; chêne et pierre veinée : la dernière photo prend la lumière chaude des autres
import shutil,os,numpy as np,cv2
P='/home/claude/work/dist/photos/'; O='/home/claude/work/photos_orig/'
def rd(f): return cv2.imread(f)[:,:,::-1].astype(np.float32)/255
def wr(f,a): cv2.imwrite(f,(np.clip(a,0,1)*255+.5).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
def keep(n):
    if not os.path.exists(O+n+'.webp'): shutil.copy(P+n+'.webp',O+n+'.webp')
def calme(a,k=.42):
    l=cv2.cvtColor(a,cv2.COLOR_RGB2LAB); c=np.hypot(l[...,1],l[...,2]); q=k+(1-k)*np.exp(-c/9); l[...,1]*=q; l[...,2]*=q; l[...,2]+=1.2*np.clip(l[...,0]/60,0,1); return cv2.cvtColor(l,cv2.COLOR_LAB2RGB)
for a,b in(('quartznoir-7','quartznoir-8'),('quartznoir-6','quartznoir-9'),('quartznoir-5','quartznoir-10'),('quartznoir-2','quartznoir-11')): keep(a); wr(P+b+'.webp',calme(rd(O+a+'.webp')))
c='/home/claude/work/dist/cine/quartznoir.webp'; o='/home/claude/work/k_orig/cine-quartznoir-v12.webp'
if not os.path.exists(o): shutil.copy(c,o)
wr(c,calme(rd(o)))
keep('onyxdore-6'); l=cv2.cvtColor(rd(O+'onyxdore-6.webp'),cv2.COLOR_RGB2LAB); w=np.clip((l[...,2]-7)/7,0,1); w=w*w*(3-2*w); k=np.clip(l[...,0]/45,0,1); l[...,1]+=(1.2+3.2*w)*k; l[...,2]+=(3.4+1.2*w)*k; wr(P+'onyxdore-7.webp',cv2.cvtColor(l,cv2.COLOR_LAB2RGB)); print('ok')
