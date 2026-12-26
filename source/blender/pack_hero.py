"""EXR light groups -> web textures: g0..gn.webp (gamma-coded, range in meta), z.webp (inverse depth), poster"""
import sys, os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import re, json, math, glob, numpy as np, cv2
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K
key=sys.argv[1]; D=f'/home/claude/work/b3d/hero/{key}_wide'; OUT=f'/home/claude/work/dist/k/{key}'; os.makedirs(OUT,exist_ok=True)
CAM=json.load(open('/home/claude/work/b3d/cams.json'))[key]
raw=np.load(D+'/raw.npz'); G=[g for g,_ in K[key]['groups']]; L={g:raw[g].astype(np.float32) for g in G}
H,W=L[G[0]].shape[:2]
tanv=(36/ CAM['f'])/2*H/W; asp=W/H
mist=raw['mist'].astype(np.float32)*12.0
yy,xx=np.mgrid[0:H,0:W]; X=((xx+.5)/W-.5)*2*tanv*asp; Y=(.5-(yy+.5)/H)*2*tanv
z=mist/np.sqrt(1+X*X+Y*Y); z=np.clip(z,.6,12)
if os.path.exists(D+'/z.npy'):
    zz=np.load(D+'/z.npy'); dif=np.abs(zz-z); print('z check: median diff',round(float(np.median(dif)),4)); z=np.clip(zz,.5,float(np.percentile(zz[zz<50],99.9))+.05)
# the hanging cables leave the picture: the shader draws them again as real lines in space
cab=[]; cm=np.zeros((H,W),np.uint8); GP='/home/claude/work/b3d/k3d/'+key+'/'
if os.path.exists(GP+'geo.npz'):
    gd=np.load(GP+'geo.npz'); gn=json.load(open(GP+'meta.json'))['names']; e_=np.array(CAM['p'],float); f_=np.array(CAM['t'],float)-e_; f_/=np.linalg.norm(f_); r_=np.cross(f_,[0,0,1]); r_/=np.linalg.norm(r_); u_=np.cross(r_,f_)
    for i,n in enumerate(gn):
        if not re.search(r'^Suspension_.*(cable|Fil)',n): continue
        q=gd['P'][gd['OBJ']==i].reshape(-1,3); a,b=q.min(0),q.max(0); c=(a+b)/2; rad=float((b-a)[:2].max()/2); pts=[np.array([c[0],c[1],zz])-e_ for zz in (a[2],b[2])]; cc=[[float(p@r_),float(p@u_),float(p@f_)] for p in pts]
        if min(cc[0][2],cc[1][2])<.3: continue
        cab.append([round(v,4) for v in cc[0]+cc[1]]+[round(rad,4)]); px=[((x/zz/(2*tanv*asp)+.5)*W,(.5-y/zz/(2*tanv))*H) for x,y,zz in cc]
        cv2.line(cm,tuple(int(round(v*16)) for v in px[0]),tuple(int(round(v*16)) for v in px[1]),255,max(3,int(round(2*rad/cc[0][2]/(2*tanv)*H))+4),cv2.LINE_8,4)
core=cv2.erode(cm,np.ones((3,3),np.uint8))
# crisp silhouettes: a pixel on an edge belongs to one side or the other, never in between
z32=z.astype(np.float32); mn=cv2.erode(z32,np.ones((3,3))); mx=cv2.dilate(z32,np.ones((3,3))); ed=(mx-mn)>.22; z=np.where(ed,np.where(z32-mn<mx-z32,mn,mx),z32)
# near things own their soft border too: no dark thread is left on the wall when they move
z=cv2.erode(z.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
if cab:
    big=cv2.dilate(z.astype(np.float32),np.ones((1,19),np.uint8)); z=np.where(cv2.dilate(cm,np.ones((3,3),np.uint8))>0,big,z)
nz,fz=float(np.percentile(z,.05))*0.97,float(z.max())
iz=(1/z-1/fz)/(1/nz-1/fz)
def webp(name,img,q): cv2.imwrite(f'{OUT}/{name}',img,[cv2.IMWRITE_WEBP_QUALITY,q])
info={'groups':[], 'cab':cab, 'near':round(nz,4),'far':round(fz,4),'tan':round(tanv,5),'asp':round(asp,5)}
fx=json.load(open('/home/claude/work/b3d/focus.json')).get(key,0.5) if os.path.exists('/home/claude/work/b3d/focus.json') else .5
mw=int(H*0.80); x0=int(np.clip(fx*W-mw/2,0,W-mw)); info['m']=[round(x0/W,5),round(mw/W,5)]
from PIL import Image
zi=(np.clip(iz,0,1)*255+.5).astype(np.uint8); Image.fromarray(np.repeat(zi[:,:,None],3,2)).save(OUT+'/z.webp','WEBP',lossless=True,quality=70,method=5)
Image.fromarray(np.repeat(zi[:,x0:x0+mw,None],3,2)).save(OUT+'/zm.webp','WEBP',lossless=True,quality=70,method=5)
for i,g in enumerate(G):
    a=np.maximum(L[g],0); R=float(np.clip(np.percentile(a,99.7)*1.15,.25,9.0)); e=(np.clip(a/R,0,1)**(1/2.2)*255+.5).astype(np.uint8)[:,:,::-1].copy()
    if cab: cg=[round(float(v),5) for v in a[core>0].mean(0)] if (core>0).any() else [0,0,0]; e=cv2.inpaint(e,cm,4,cv2.INPAINT_TELEA)
    webp(f'g{i}.webp',e,91); webp(f'g{i}m.webp',e[:,x0:x0+mw],88)
    info['groups'].append({'id':g,'r':round(R,3),'mean':round(float(a.mean()),4),**({'cg':cg} if cab else {})})
json.dump(info,open(OUT+'/hero.json','w'))
np.savez_compressed(f'{D}/lin.npz',**{g:L[g].astype(np.float16) for g in G},z=z.astype(np.float16))
print(key,info,{f:os.path.getsize(f'{OUT}/{f}')//1024 for f in sorted(os.listdir(OUT))})
