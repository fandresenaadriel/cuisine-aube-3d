import glob, os, shutil, numpy as np, json
from PIL import Image, ImageOps
D='/home/claude/work/dist/'; S='/home/claude/work/site/photos/'; O='/home/claude/work/photos_src/'
os.makedirs(D+'photos',exist_ok=True); os.makedirs(D+'cine',exist_ok=True)
def sig(im): a=np.asarray(im.convert('L').resize((40,40),Image.BILINEAR),float); a-=a.mean(); return a/(a.std()+1e-6)
src={f:ImageOps.exif_transpose(Image.open(f)).convert('RGB') for f in glob.glob(O+'*.jpg')}; sg={f:(sig(i),i.width/i.height) for f,i in src.items()}
mp={}
for f in sorted(glob.glob(S+'*.webp')):
    n=os.path.basename(f)[:-5]; im=Image.open(f).convert('RGB'); a=sig(im); r=im.width/im.height
    b=sorted(((float((a*s).mean()),g) for g,(s,q) in sg.items() if abs(q-r)<.03),reverse=True)[:1]; mp[n]=b[0] if b else None
    print(n,im.size,None if not b else (round(b[0][0],3),os.path.basename(b[0][1]),src[b[0][1]].size))
def out(n,g,mx,q,sub='photos/'):
    i=src[g].copy(); i.thumbnail((mx,mx),Image.LANCZOS); i.save(D+sub+n+'.webp','WEBP',quality=q,method=5); return i.size
sizes={}
for n,b in mp.items():
    m={'arche-3':'onyxdore-5'}.get(n,n)
    if b and b[0]>.97: sizes[m]=out(m,b[1],1700,80)
    else: shutil.copy(S+n+'.webp',D+'photos/'+m+'.webp'); sizes[m]=Image.open(S+n+'.webp').size
sizes['vert-1']=out('vert-1',O+'vert_9a060423.jpg',2000,82)
for k,n in dict(daniel='daniel-1',caroline='caroline-1',olivier='olivier-1',marbre='marbre-1',onyxdore='onyxdore-1',arche='cathedrale-1',quartznoir='quartznoir-3',noyerblanc='noyerblanc-2').items():
    b=mp[n]; print('cine',k,out(k,b[1],2560,80,'cine/') if b and b[0]>.97 else 'keep', os.path.getsize(D+'cine/'+k+'.webp')//1024 if b and b[0]>.97 else '')
json.dump(sizes,open('/home/claude/work/src/photo_sizes.json','w')); print(len(sizes),sum(os.path.getsize(f) for f in glob.glob(D+'photos/*'))//1024,'k')
