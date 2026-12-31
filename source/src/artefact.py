# l'accueil seul, pour l'aperçu Claude : les liens vers les autres pages ouvrent le site en ligne
import re,os,shutil
D='/home/claude/work/dist/'; O='/home/claude/work/apercu/'; BASE='https://cuisine-aube-3d.vercel.app/'
shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
t=open(D+'index.html',encoding='utf-8').read()
t=re.sub(r'href="index\.html"','href="#film"',t)
t=re.sub(r'href="((?:3d|realisations|methode|questions|contact)[a-z0-9-]*)\.html(#[^"]*)?"',lambda m:f'href="{BASE}{m.group(1)}{m.group(2) or ""}" target="_blank" rel="noopener"',t)
t=re.sub(r"'((?:realisations|methode|questions|contact))\.html",lambda m:"'"+BASE+m.group(1),t)
t=re.sub(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>','',t)   # l'aperçu Claude a sa propre icône
open(O+'index.html','w',encoding='utf-8').write(t)
F=set(re.findall(r'(?:src|srcset|href|poster|data-src|data-img)="((?:k|photos|tex|cine|relief)/[^"?]+|[a-z]+\.(?:js|css))',t))|{'k/data.js'}
F|={'tex/'+f for f in os.listdir(D+'tex')}
for f in open(D+'film.js',encoding='utf-8').read().split("'"):
    if re.match(r'^(photos|k|cine)/[\w/.-]+\.\w+$',f): F.add(f)
n=0
for f in sorted(F):
    if not os.path.exists(D+f): print('ABSENT',f); continue
    os.makedirs(os.path.dirname(O+f) or O,exist_ok=True); shutil.copy(D+f,O+f); n+=1
print(n+1,'fichiers',sum(os.path.getsize(os.path.join(a,f)) for a,_,c in os.walk(O) for f in c)//1024,'Ko'); print(sorted(F)); print('liens .html restants :',re.findall(r'[\w-]+\.html[^"]{0,20}',t)[:10])
