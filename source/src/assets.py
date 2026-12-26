import os, subprocess, json
from PIL import Image, ImageOps
U="/mnt/user-data/uploads/Cuisine Aube 3D/"; D="/home/claude/work/dist/"
def im(src,dst,mx=1600,q=82):
    os.makedirs(os.path.dirname(D+dst),exist_ok=True); i=ImageOps.exif_transpose(Image.open(src)).convert('RGB'); i.thumbnail((mx,mx),Image.LANCZOS); i.save(D+dst,'WEBP',quality=q,method=5); return i.size
B={'chene':('Chene pierre','B'),'clair':('Chene quartz','C'),'arche':('Blanche shaker ilot','D'),'quartz':('Blanche quartz noir','E'),'ligne':('Noyer coin cafe','F')}
sizes={}
for k,(f,l) in B.items():
    d=f'{U}{f}/rendus/'; 
    for i,n in enumerate(sorted(x for x in os.listdir(d) if x.endswith('.png'))): sizes[f'k/{k}/r{i+1}.webp']=im(d+n,f'k/{k}/r{i+1}.webp',1800 if '02_' in n or '04_' in n or '05_vue_face' in n else 1500); print(k,i+1,n)
d=U+'Cuisine noyer ilot et coin cafe/rendus/'
for i,n in enumerate(['vue_ilot','vue_face','coin_cafe_ouvert','coin_cafe_ferme','detail_ilot']): sizes[f'k/noyer/r{i+1}.webp']=im(d+n+'.jpg',f'k/noyer/r{i+1}.webp',1800)
sizes['k/foret/r1.webp']=im(U+'Cuisine verte/cuisine_verte_vue_de_face.png','k/foret/r1.webp',1800)
for i,n in enumerate(['face_allume','face_eteint','angle_ilot_allume','angle_ilot_eteint']): sizes[f'k/onyx/r{i+1}.webp']=im(U+'Quartz lumineux/'+n+'.jpg',f'k/onyx/r{i+1}.webp',1800,88)
# the real photos again, from the originals, sharp enough for a full screen
P="/home/claude/work/photos_src/"; os.makedirs(D+'photos',exist_ok=True)
json.dump(sizes,open(D+'../src/sizes.json','w'))
print('images ok')
V=[]
for k,(f,l) in B.items():
    V.append((f'{U}{f}/animation/Cuisine_Aube_{l}_assemblage.mp4',f'k/{k}/assemblage.mp4','720:-2',26,1.6))
    r=f'{U}{f}/reel continu/'; 
    if os.path.isdir(r):
        n=next(x for x in sorted(os.listdir(r)) if 'realiste_continu' in x); V.append((r+n,f'k/{k}/film.mp4','720:-2',27,8))
V.append((U+'Cuisine noyer ilot et coin cafe/cuisine_noyer_animation.mp4','k/noyer/assemblage.mp4','1344:-2',25,26))
V.append((U+'Cuisine verte/cuisine_verte_animation_construction.mp4','k/foret/assemblage.mp4','960:-2',23,11))
V.append((U+'Quartz lumineux/quartz_allumage_apercu.mp4','k/onyx/allumage.mp4','1280:-2',24,8))
for s,d,sc,crf,t in V:
    o=D+d
    if os.path.exists(o): continue
    subprocess.run(['nice','-n','8','ffmpeg','-v','error','-y','-i',s,'-vf',f'scale={sc}:flags=lanczos','-c:v','libx264','-preset','medium','-crf',str(crf),'-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','112k',o],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',s,'-frames:v','1','-vf',f'scale={sc}',o.replace('.mp4','.png')],check=True); i=Image.open(o.replace('.mp4','.png')).convert('RGB'); i.save(o.replace('.mp4','.webp'),'WEBP',quality=80); os.remove(o.replace('.mp4','.png'))
    print(d,os.path.getsize(o)//1024,'k',i.size,flush=True)
print('ASSETS OK')
