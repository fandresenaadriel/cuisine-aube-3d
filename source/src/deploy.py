# prépare le dépôt Vercel à partir de dist : adresses propres, en-têtes de cache
import os, re, shutil, glob, json
D='/home/claude/work/dist/'; R=os.environ.get('OUT','/home/claude/cuisine-aube-3d/')
for f in os.listdir(R):
    if f in('.git','README.md'): continue
    p=R+f; shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
keep=lambda p: p.endswith('icone-180.png') or not re.search(r'(hero\.json|\.png)$',p)
# les fichiers des cuisines portent un numéro de version : une mise à jour s'affiche tout de suite
import hashlib
h=hashlib.md5()
for f in sorted(f for q in ('k','cine','relief') for f in glob.glob(D+q+'/**/*',recursive=True)):
    if os.path.isfile(f) and keep(f): h.update(os.path.relpath(f,D).encode()); h.update(open(f,'rb').read())
V=h.hexdigest()[:8]
n=0
for root,_,fs in os.walk(D):
    for f in fs:
        s=os.path.join(root,f); 
        if not keep(s): continue
        d=R+os.path.relpath(s,D); os.makedirs(os.path.dirname(d),exist_ok=True)
        if f.endswith('.html'):
            t=open(s,encoding='utf-8').read(); t=re.sub(r'href="index\.html"','href="/"',t); t=re.sub(r'href="((?:3d|realisations|methode|questions|contact)[a-z0-9-]*)\.html(#[^"]*)?"',lambda m:f'href="/{m.group(1)}{m.group(2) or ""}"',t); t=re.sub(r"'((?:realisations|methode|questions|contact))\.html",r"'/\1",t); t=re.sub(r'(?<![\w/.-])((?:k|cine|relief)/[\w/-]+\.(?:webp|js|mp4))(?!\?)',r'\1?v='+V,t); t=re.sub(r'<meta name="claude:search"[^>]*>\n','',t); t=t.replace('</title>','</title>\n<script>window.AUBE_V="'+V+'"</script>',1); open(d,'w',encoding='utf-8').write(t)
        else: shutil.copy(s,d)
        n+=1
json.dump({"cleanUrls":True,"trailingSlash":False,"headers":[{"source":"/(photos|tex|relief)/(.*)","headers":[{"key":"Cache-Control","value":"public, max-age=31536000, immutable"}]},{"source":"/(k|cine)/(.*)","headers":[{"key":"Cache-Control","value":"public, max-age=86400, stale-while-revalidate=2592000"}]}]},open(R+'vercel.json','w'),indent=1)
# le générateur et la chaîne Blender, gardés avec le site mais jamais servis
W='/home/claude/work/'; S=R+'source/'
for a,b,pat in((W+'src/','src/',r'\.(py|js|css|json|svg)$'),(W+'b3d/','blender/',r'\.(py|sh|json)$'),(W+'site/','film_v10/',r'^index\.html$')):
    os.makedirs(S+b,exist_ok=True)
    for f in sorted(os.listdir(a)):
        if os.path.isfile(a+f) and re.search(pat,f) and os.path.getsize(a+f)<2_500_000: shutil.copy(a+f,S+b+f)
open(R+'.vercelignore','w').write('source\nREADME.md\n')
open(R+'README.md','w',encoding='utf-8').write(open(W+'src/README.md',encoding='utf-8').read())
print(n,'fichiers',sum(os.path.getsize(os.path.join(a,f)) for a,_,c in os.walk(R) for f in c if '.git' not in a)//1048576,'Mo')
