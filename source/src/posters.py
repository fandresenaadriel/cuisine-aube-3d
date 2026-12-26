import subprocess, os
from PIL import Image
U="/mnt/user-data/uploads/Cuisine Aube 3D/"; D="/home/claude/work/dist/k/"
B={'chene':('Chene pierre','B'),'clair':('Chene quartz','C'),'arche':('Blanche shaker ilot','D'),'quartz':('Blanche quartz noir','E'),'ligne':('Noyer coin cafe','F')}
J=[]
for k,(f,l) in B.items():
    J.append((f'{U}{f}/animation/Cuisine_Aube_{l}_assemblage.mp4',f'{k}/assemblage.webp',15.6,720)); r=f'{U}{f}/reel continu/'
    if os.path.isdir(r): J.append((r+next(x for x in sorted(os.listdir(r)) if 'realiste_continu' in x),f'{k}/film.webp',25.5,720))
J+=[(U+'Cuisine noyer ilot et coin cafe/cuisine_noyer_animation.mp4','noyer/assemblage.webp',29.5,1344),(U+'Cuisine verte/cuisine_verte_animation_construction.mp4','foret/assemblage.webp',12.2,960),(U+'Quartz lumineux/quartz_allumage_apercu.mp4','onyx/allumage.webp',9.0,1280)]
for s,o,t,w in J:
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',s,'-frames:v','1','-vf',f'scale={w}:-2','/tmp/p.png'],check=True); Image.open('/tmp/p.png').convert('RGB').save(D+o,'WEBP',quality=82)
ims=[Image.open(D+o) for _,o,_,_ in J]; S=Image.new('RGB',(12*200,360))
for i,m in enumerate(ims): m.thumbnail((200,356)); S.paste(m,(i*200,0))
S.save('/home/claude/work/scratch/s/post.jpg',quality=85); print(len(J))
