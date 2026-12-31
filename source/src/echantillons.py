# échantillons de matières repris à la main : bois des poutres et lames de chêne d'Onyx, quartz noir (vraie photo du comptoir), marbre noir plus contrasté
import os,shutil,numpy as np,cv2
T='/home/claude/work/dist/k/t/'; O='/home/claude/work/k_orig/t2/'; os.makedirs(O,exist_ok=True)
def rd(f): return cv2.imread(f)[:,:,::-1].astype(np.float32)/255
def wr(f,a,q=88): cv2.imwrite(f,(np.clip(a,0,1)*255+.5).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
for n in('poutres_bois_fonce','s_poutres_bois_fonce','s_chene_ilot_vertical','s_quartz_noir_veine','s_marbre_noir_marquina'):
    if not os.path.exists(O+n+'.webp'): shutil.copy(T+n+'.webp',O+n+'.webp')
# 1. poutres : le grain du noyer, ramené à la teinte moyenne de l'ancienne texture (la lumière cuite reste juste)
n=rd(T+'noyer_etageres.webp'); old=rd(O+'poutres_bois_fonce.webp').reshape(-1,3).mean(0); L=n.mean(2,keepdims=True); d=(L-L.mean())
g=old*(1+d/L.mean()*.75); wr(T+'poutres_bois_fonce.webp',g); print('poutres',old,g.reshape(-1,3).mean(0))
s=cv2.resize(g[120:760,200:840],(640,640),interpolation=cv2.INTER_LANCZOS4); wr(T+'s_poutres_bois_fonce.webp',s*.82)
# 2. lames : des bandes de chêne arrondies, séparées par un joint creux
c=rd(T+'chene_placage.webp'); rng=np.random.default_rng(4); out=np.zeros((640,640,3),np.float32); w,j=92,14; x=-30
while x<640:
    o=rng.integers(0,1024-w); y=rng.integers(0,1024-640); b=c[y:y+640,o:o+w].copy(); b=b[:, ::(1 if rng.random()<.5 else -1)]; u=(np.arange(w)+.5)/w*2-1; k=(1-.34*np.abs(u)**3.2)*(1+.07*np.cos((u+.55)*2.2)); b=b*k[None,:,None]*(1+rng.uniform(-.05,.05))
    for i in range(w):
        if 0<=x+i<640: out[:,x+i]=b[:,i]
    for i in range(j):
        q=x+w+i
        if 0<=q<640: out[:,q]=np.array([.10,.065,.04])*(1+.9*abs(i/(j-1)*2-1)**2)
    x+=w+j
wr(T+'s_chene_ilot_vertical.webp',out*np.array([1.0,.97,.93]))
# 3. quartz noir : le comptoir photographié chez le client
p=rd('/home/claude/work/dist/photos/quartznoir-10.webp'); h,ww=p.shape[:2]; a=p[int(.70*h)+6:int(.70*h)+372,int(.36*ww)+46:int(.36*ww)+412]; a=cv2.resize(a,(640,640),interpolation=cv2.INTER_LANCZOS4); f=cv2.GaussianBlur(a,(0,0),2.2); wr(T+'s_quartz_noir_veine.webp',a+(a-f)*.7)
# 4. marbre noir : le même motif, pris là où les veines blanches sont nettes, fond plus noir
m=rd(T+'marbre_noir_marquina.webp')[640:1024,640:1024]; m=cv2.resize(m,(640,640),interpolation=cv2.INTER_LANCZOS4); v=m.mean(2,keepdims=True); wr(T+'s_marbre_noir_marquina.webp',np.clip((m-.075)*1.0,0,1)*(1+np.clip((v-.2)*4.2,0,2.6)))
print('ok')
