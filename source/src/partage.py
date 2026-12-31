# -*- coding: utf-8 -*-
"""Icône de l'onglet et images de partage (Facebook, Messenger, LinkedIn…) : une image JPEG 1200 × 630 par page, dans og/.
Icône : les quatre lettres du logo, sans le petit mot « CUISINE », illisible à cette taille."""
import re, os, subprocess, json
from PIL import Image
D='/home/claude/work/dist/'; W='/home/claude/work/'
os.makedirs(D+'og',exist_ok=True)
SRC=dict(index=('photos/daniel-4',.5),realisations=('photos/cathedrale-5',.55),methode=('photos/quartznoir-9',.8),questions=('photos/marbre-2',.5),contact=('photos/daniel-4',.5),**{'3d':('k/onyx/poster',.6)},**{f'3d-{k}':(f'k/{k}/poster',.5) for k in ('arche','noyer','onyx','quartz','foret','ligne','chene','clair')})
for p,(f,cy) in SRC.items():
    a=Image.open(D+f+'.webp').convert('RGB'); w,h=a.size; r=1200/630; cw,ch=(w,w/r) if w/h<r else (h*r,h); x=(w-cw)/2; y=(h-ch)*cy
    a.crop((round(x),round(y),round(x+cw),round(y+ch))).resize((1200,630),Image.LANCZOS).save(D+f'og/{p}.jpg',quality=84,optimize=True,progressive=True)
t=open(W+'site/index.html',encoding='utf-8').read(); s=re.search(r'<symbol id="logo".*?</symbol>',t,re.S).group(0)
P=re.findall(r'<path[^>]*\sd="([^"]+)"',s); box=lambda d: (lambda n: (min(n[0::2]),min(n[1::2]),max(n[0::2]),max(n[1::2])))([float(v) for v in re.findall(r'-?\d+\.\d+|-?\d+',re.sub(r'[HV] [^A-Z]+','',d))])
G=[d for d in P if (lambda b:(b[2]-b[0])*(b[3]-b[1]))(box(d))>12000]; print(len(P),'tracés,',len(G),'gardés')
B=[box(d) for d in G]; x0,y0,x1,y1=min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B); c=max(x1-x0,y1-y0); m=c*.14; X=(x0+x1)/2-c/2-m; Y=(y0+y1)/2-c/2-m; S=c+2*m
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X:.0f} {Y:.0f} {S:.0f} {S:.0f}"><rect x="{X:.0f}" y="{Y:.0f}" width="{S:.0f}" height="{S:.0f}" fill="#0E0A07"/><g fill="#F2EEE7">'+''.join(f'<path d="{re.sub(chr(92)+"d+"+chr(92)+"."+chr(92)+"d+",lambda q:str(round(float(q.group(0)),1)),d)}"/>' for d in G)+'</g></svg>'
open(D+'icone.svg','w').write(svg)
js="""import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs'; const b=await chromium.launch(); const s=process.argv[2]; for (const n of [16,32,48,180]) { const p=await b.newPage({viewport:{width:n,height:n},deviceScaleFactor:n<100?4:1}); await p.setContent('<style>*{margin:0}svg{display:block;width:100vw;height:100vh}</style>'+s); await p.screenshot({path:`/tmp/ic-${n}.png`}); await p.close(); } await b.close();"""
open('/tmp/ic.mjs','w').write(js); subprocess.run(['node','/tmp/ic.mjs',svg],check=True)
I=[Image.open(f'/tmp/ic-{n}.png').convert('RGB').resize((n,n),Image.LANCZOS) for n in (16,32,48)]; I[2].save(D+'favicon.ico',sizes=[(16,16),(32,32),(48,48)],append_images=I[:2]); Image.open('/tmp/ic-180.png').convert('RGB').save(D+'icone-180.png',optimize=True)
print({f:os.path.getsize(D+f) for f in ('icone.svg','favicon.ico','icone-180.png')},'og',sum(os.path.getsize(D+'og/'+f) for f in os.listdir(D+'og'))//1024,'Ko')
