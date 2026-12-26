# -*- coding: utf-8 -*-
"""Génère le site multipage. python3 build.py vercel|artifact  ->  ../dist (liens .html, valables partout)"""
import json, os, re, sys, html, shutil
from content import *
D='/home/claude/work/dist/'; SRC='/home/claude/work/src/'; OLD='/home/claude/work/site/index.html'
BASE='https://cuisine-aube-3d.vercel.app/'
old=open(OLD,encoding='utf-8').read()
LOGO=re.search(r'<symbol id="logo".*?</symbol>',old,re.S).group(0)
PS=json.load(open(SRC+'photo_sizes.json')); RS=json.load(open(SRC+'sizes.json'))
KD={k['s']:k for k in K3}
e=lambda s: html.escape(s,quote=True)
def ty(s):   # typographie française : espaces insécables
    s=re.sub(r' ([?!:;»])',' \\1',s); s=s.replace('« ','« '); s=re.sub(r'(\d) (\d{3})\b','\\1 \\2',s); s=re.sub(r'(\d) (cm|m|K|h|kW)\b','\\1 \\2',s); return s
ARW='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 10h13M11 4.5 16.5 10 11 15.5"/></svg>'
NAV=[('3d.html','Les 3D'),('realisations.html','Réalisations'),('methode.html','Méthode'),('questions.html','Questions'),('contact.html','Contact')]
def btn(h,t,g=False,x=''): return f'<a class="btn{" ghost" if g else ""}" href="{h}" {x}>{t}{ARW if not g else ""}</a>'
BUS={"@type":["HomeAndConstructionBusiness","LocalBusiness"],"@id":BASE+"#business","name":"Cuisine Aube","alternateName":"Cuisine Aube Inc.","url":"https://www.cuisineaube.ca/fr/","telephone":"+1-438-630-0841","email":MAIL,"image":BASE+"photos/daniel-1.webp","description":"Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal : consultation gratuite, plan 3D avant les travaux, une seule équipe de la démolition à la finition.","slogan":"Cuisines haut de gamme sans complexité","areaServed":[{"@type":"AdministrativeArea","name":"Grand Montréal, Québec, Canada"},{"@type":"City","name":"Saint-Jérôme"},{"@type":"City","name":"Saint-Calixte"}],"address":{"@type":"PostalAddress","addressRegion":"QC","addressCountry":"CA"},"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"17:00"}],"knowsLanguage":["fr-CA","en-CA"],"hasOfferCatalog":{"@type":"OfferCatalog","name":"Services","itemListElement":[{"@type":"Offer","itemOffered":{"@type":"Service","name":n,"description":d}} for n,d in [("Consultation gratuite et soumission","Première rencontre gratuite et soumission sans engagement."),("Design de cuisine et plan 3D","Plan 3D de la cuisine, matériaux présentés sur place, détails arrêtés avant les travaux."),("Armoires et comptoirs","Armoires en noyer, en chêne ou laquées, comptoirs et dosserets en quartz, pierre naturelle ou onyx."),("Coordination des travaux","Une même équipe et un seul interlocuteur, de la démolition à la finition.")]]},"makesOffer":{"@type":"Offer","name":"Consultation gratuite","price":"0","priceCurrency":"CAD"}}
SITE={"@type":"WebSite","@id":BASE+"#website","url":BASE,"name":"Cuisine Aube en 3D","inLanguage":"fr-CA","publisher":{"@id":BASE+"#business"},"creator":{"@type":"Organization","name":"Cherry Tech & Design","url":"https://cherrytd.com"}}
def clean(s): return BASE+('' if s=='index.html' else s.replace('.html',''))
def crumbs(*it): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":clean(u)} for i,(n,u) in enumerate([('Accueil','index.html'),*it])]}
def page(fn,title,desc,search,body,scripts=(),ld=(),cls='',og='photos/daniel-1.webp',extra=''):
    cur=fn; nav=''.join(f'<a href="{u}"{" aria-current=page" if u==cur or (u=="3d.html" and cur.startswith("3d-")) else ""}>{t}</a>' for u,t in NAV)
    menu=''.join(f'<a href="{u}" data-l>{t}</a>' for u,t in [('index.html','Accueil'),*NAV])
    g=json.dumps({"@context":"https://schema.org","@graph":[BUS,SITE,{"@type":"WebPage","@id":clean(fn)+"#page","url":clean(fn),"name":title,"description":desc,"inLanguage":"fr-CA","isPartOf":{"@id":BASE+"#website"},"about":{"@id":BASE+"#business"},"primaryImageOfPage":BASE+og},*ld]},ensure_ascii=False,separators=(',',':'))
    out=f'''<!DOCTYPE html>
<html lang="fr-CA" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="{e(search)}">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{clean(fn)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:locale" content="fr_CA"><meta property="og:site_name" content="Cuisine Aube">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{clean(fn)}"><meta property="og:image" content="{BASE+og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E0A07">
<script>(function(h){{h.className='js';if(!matchMedia('(prefers-reduced-motion: reduce)').matches)h.classList.add('pt-shut');setTimeout(function(){{if(!h.classList.contains('fx-ready'))h.className='no-js'}},7000)}})(document.documentElement)</script>
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="site.css">
{extra}<script type="application/ld+json">{g}</script>
</head>
<body class="{cls}">
<div class="pt" aria-hidden="true"><i></i><i></i><b></b><span></span></div>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{LOGO}</svg>
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="top">
  <a class="brand" href="index.html" data-t="Accueil" aria-label="Cuisine Aube, accueil"><svg aria-hidden="true"><use href="#logo"/></svg><b>Cuisine Aube</b></a>
  <nav class="nav" aria-label="Navigation principale">{nav}<a class="btn" href="contact.html">Consultation gratuite</a></nav>
  <button class="burger" type="button" aria-expanded="false" aria-controls="menu"><i></i><i></i><span class="sr">Menu</span></button>
</header>
<nav class="menu" id="menu" aria-label="Menu">{menu}<p><a href="tel:{TELH}">{TEL}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p></nav>
<main id="contenu">
{body}
</main>
<footer>
  <div class="wrap">
    <p class="word" data-fx="lum" data-still aria-label="Cuisine Aube">Cuisine Aube</p>
    <div class="f-grid">
      <span>© 2026 Cuisine Aube Inc.</span>
      <nav aria-label="Pied de page">{''.join(f'<a href="{u}">{t}</a>' for u,t in NAV)}<a href="https://www.cuisineaube.ca/fr/">cuisineaube.ca</a></nav>
      <span class="by">Site conçu et réalisé par <a href="https://cherrytd.com" target="_blank" rel="noopener">Cherry Tech &amp; Design</a></span>
    </div>
  </div>
</footer>
{''.join(f'<script {s}></script>' for s in ['src="k/data.js" defer','src="site.js" defer',*scripts])}
</body>
</html>
'''
    out=re.sub(r'>([^<>]+)<',lambda m:'>'+ty(m.group(1))+'<',out.split('<body',1)[0].join(['','']) or '') if False else out
    head,rest=out.split('<body',1); rest=re.sub(r'(<script.*?</script>|<style.*?</style>)|>([^<>]+)(?=<)',lambda m:m.group(1) if m.group(1) else '>'+ty(m.group(2)),rest,flags=re.S)
    open(D+fn,'w',encoding='utf-8').write(head+'<body'+rest); print(fn,len(out)//1024,'k')
def img(src,alt,w=None,h=None,lazy=True,cls=''):
    if w is None: s=RS.get(src) or PS.get(re.sub(r'photos/(.*)\.webp','\\1',src)); w,h=s if s else (1600,900)
    return f'<img src="{src}" width="{w}" height="{h}" alt="{e(alt)}"{" loading=lazy" if lazy else ""} decoding="async"{f" class={cls}" if cls else ""}>'
m1=lambda v: f'{v:.1f}'.replace('.',',')
m2=lambda v: f'{v:.2f}'.replace('.',',')
def idx(items=K3):
    li=''.join(f'''<li><span class="rule" aria-hidden="true"></span><a href="3d-{k['s']}.html" data-t="{k['w'].capitalize()}" data-img="k/{k['s']}/thumb.webp">
<img class="th" src="k/{k['s']}/thumb.webp" width="960" height="540" alt="" loading="lazy" decoding="async"><span class="no">{i+1:02d}</span><span class="nm" data-fx="lum" style="--st:38ms">{k['w'].capitalize()}</span><span class="ds" data-fx="rise">{k['t']}</span><span class="go" aria-hidden="true">{ARW.replace('<svg','<svg width="18" height="18"')}</span></a></li>''' for i,k in enumerate(items))
    return f'<ul class="idx">{li}</ul>'

# =================================================================== accueil
film=re.search(r'<section class="film" id="film".*?</section>',old,re.S).group(0); rail=re.search(r'<nav class="rail".*?</nav>',old,re.S).group(0)
FXC={'chA':'outline','chB':'stand','ch1':'lum','ch2':'glide','ch3':'doors','ch4':'deep','ch5':'lum'}
for k,v in FXC.items(): film=film.replace(f'id="{k}"',f'id="{k}" data-fxc="{v}"')
film=film.replace('href="#contact"','href="contact.html"').replace('href="#realisations">Voir les vraies cuisines','href="3d.html">Voir les huit cuisines 3D').replace(' le long des armoires, des DEL intégrées au mobilier dessinent',' le long des armoires, des DEL intégrées au mobilier dessinent')
OLDH='''<script>(function(h){var m={realisations:'realisations.html',cuisines:'realisations.html#cuisines',methode:'methode.html',faq:'questions.html',contact:'contact.html'},k=h.slice(1),u=m[k]||(/^proj-/.test(k)?'realisations.html'+h:'');if(u)location.replace(u)})(location.hash)</script>
'''
IMAP='''<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
'''
home=film+'\n'+rail+f'''
<section class="sec">
  <div class="wrap">
    <p class="eyebrow" data-fx="track">Cuisines haut de gamme sans complexité</p>
    <p class="say" data-fx="fill" style="margin-top:34px">Un plan, puis des volumes, puis la lumière. Vous découvrez <em>votre cuisine</em> en 3D avant que les travaux commencent.</p>
  </div>
</section>
<section class="frm" aria-labelledby="h3d">
  <div class="frm-stage">
    <div class="frm-back">{img('k/arche/poster.webp','',1920,1080)}</div>
    <div class="frm-front">{img('k/arche/poster.webp','Cuisine 3D « Arche » : îlot de chêne, niche en arche éclairée, poutres de bois, vue de nuit DEL allumées',1920,1080)}</div>
    <span class="frm-line a"></span><span class="frm-line b"></span><div class="frm-shade"></div>
    <div class="frm-txt"><h2 class="d1" id="h3d" data-fx="lum">Les 3D</h2></div>
    <div class="frm-end"><p class="say" data-fx="rise" data-wait style="font-size:clamp(24px,2.9vw,48px);max-width:24ch">Huit cuisines montées pièce par pièce. Allumez-les, tournez autour.</p>{btn('3d.html','Entrer dans les 3D')}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><p class="eyebrow" data-fx="track">Huit modèles, {sum(k['n'] for k in K3):,} pièces</p><h2 class="d2" data-fx="slice">Choisissez une cuisine, <em>entrez dedans</em>.</h2><p class="lede">Chacune a sa page : le rendu dont vous allumez les lumières, le montage au défilement, puis la visite libre.</p></div>
    {idx()}
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><p class="eyebrow" data-fx="track">Réalisations</p><h2 class="d2" data-fx="stand">Et les <em>vraies</em>, en photo.</h2><p class="lede">Huit cuisines réalisées par Cuisine Aube, du noyer foncé à l'onyx rétroéclairé.</p></div>
    <div class="rg" data-stagger=".12">
      <figure class="slit w5" style="--ar:4/5"><div class="slit-in">{img('photos/daniel-1.webp','Îlot blanc à base de noyer, tabourets noirs et DEL au plancher, projet Daniel')}</div><figcaption>Projet Daniel</figcaption></figure>
      <figure class="slit w4" style="--ar:9/16"><div class="slit-in">{img('photos/olivier-1.webp','Îlot en onyx rétroéclairé, projet Olivier à Saint-Calixte')}</div><figcaption>Projet Olivier, Saint-Calixte</figcaption></figure>
      <figure class="slit w3" style="--ar:9/16"><div class="slit-in">{img('photos/onyxdore-1.webp','Comptoir en cascade en pierre dorée et bas en chêne')}</div><figcaption>Chêne et pierre dorée</figcaption></figure>
    </div>
    <div class="ctas" style="margin-top:44px">{btn('realisations.html','Voir les huit cuisines')}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><p class="eyebrow" data-fx="track">Méthode</p><h2 class="d2" data-fx="deep" style="--st:34ms">Trois étapes, <em>une seule</em> équipe.</h2><p class="lede">De la première rencontre à la dernière finition.</p></div>
    <ol class="nums steps3" style="--cols:3" data-stagger=".14">{''.join(f'<li><span class="rule" aria-hidden="true"></span><div style="padding-top:26px"><b data-fx="lum" style="color:var(--brass-2)">{i+1:02d}</b><h3 class="d3" style="margin-bottom:12px" data-fx="rise">{t}</h3><p style="max-width:24rem;font-size:16px">{d}</p></div></li>' for i,(t,d) in enumerate(STEPS))}</ol>
    <div class="ctas" style="margin-top:52px">{btn('methode.html','Voir la méthode',True)}</div>
  </div>
</section>
<a class="next" href="contact.html" data-t="Contact">{img('k/noyer/poster.webp','',1920,1080)}<div><p class="eyebrow" data-fx="track" data-wait>Consultation gratuite</p><p class="d1" data-fx="lum" data-wait style="--st:45ms">Parlons-en</p></div></a>
'''.replace(f"{sum(k['n'] for k in K3):,}",'2 650')
page('index.html','Cuisine Aube — Cuisines haut de gamme sans complexité | Grand Montréal','Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal : consultation gratuite, plan 3D avant les travaux, une seule équipe. Visite 3D, huit cuisines modélisées et huit réalisations en photo.',"Site 3D de Cuisine Aube, cuisiniste du Grand Montréal. L'accueil montre une cuisine qui passe du plan à la 3D puis s'allume au défilement, et mène aux huit cuisines modélisées dans Blender, aux réalisations en photo, à la méthode et au contact.",home,['src="film.js" type="module"'],cls='home',extra=OLDH+IMAP,og='k/arche/poster.webp',
 ld=[{"@type":"ItemList","name":"Cuisines modélisées en 3D","itemListElement":[{"@type":"ListItem","position":i+1,"url":clean(f"3d-{k['s']}.html"),"name":k['t']} for i,k in enumerate(K3)]}])

# =================================================================== les 3D
stk=''.join(f'''<div class="stack-txt"><p class="eyebrow" data-fx="track" data-wait>{k['st']} · {k['n']} pièces</p><h2 class="d3" data-fx="rise" data-wait style="--st:70ms">{k['t']}</h2><p class="lede" data-fx="rise" data-wait>{k['short']}</p>{btn(f"3d-{k['s']}.html",'Entrer dans la cuisine',x=f'data-t="{k["w"].capitalize()}"')}</div>''' for k in K3)
b3=f'''
<section class="sec" style="min-height:100svh;display:grid;align-content:center;padding-block:120px 60px">
  <div class="wrap">
    <p class="eyebrow" data-fx="track">Modélisées dans Blender, pièce par pièce</p>
    <div class="h3d"><h1 class="d1" data-fx="lum" style="--st:80ms">Les 3D</h1><nav class="wall" data-stagger=".11" aria-label="Accès direct aux huit cuisines 3D">{''.join(f'<a class="lamp" href="3d-{k["s"]}.html" data-t="{k["w"].capitalize()}"><img src="k/{k["s"]}/thumb.webp" width="960" height="540" alt="Cuisine 3D {k["w"].capitalize()}" decoding="async"><span>{k["w"].capitalize()}</span></a>' for k in K3)}</nav></div>
    <div class="head" style="margin:0"><p class="say" data-fx="rise" style="font-size:clamp(24px,2.6vw,44px);max-width:27ch">Huit cuisines que l'on monte, que l'on allume et que l'on visite.</p><p class="lede">Des modèles construits par Cherry Tech &amp; Design. Sept s'inspirent d'une cuisine réalisée par Cuisine Aube, à retrouver en photo.</p></div>
    <div class="nums" style="--cols:3;margin-top:clamp(26px,4.4vh,54px)" data-stagger=".12">
      <div><span class="rule" aria-hidden="true"></span><b data-fx="count" style="margin-top:22px">8</b><p>cuisines à visiter</p></div>
      <div><span class="rule" aria-hidden="true"></span><b data-fx="count" style="margin-top:22px">2650</b><p>pièces modélisées, des caissons aux poignées</p></div>
      <div><span class="rule" aria-hidden="true"></span><b style="margin-top:22px"><span data-fx="count">77</span><small>m</small></b><p>de rubans DEL, que vous allumez vous-même</p></div>
    </div>
  </div>
</section>
<section class="stack" style="--n:{len(K3)}" data-keys="{','.join(k['s'] for k in K3)}" aria-label="Les huit cuisines 3D, une par écran">
  <div class="rl-stage"><img class="rl-fb" src="k/{K3[0]['s']}/poster.webp" alt="Cuisine 3D Arche, DEL allumées" width="1920" height="1080"><canvas aria-hidden="true"></canvas><div class="rl-shade"></div>
    <div class="stack-ui">{stk}<p class="stack-n" aria-hidden="true"><b>01</b> / 08</p></div><div class="stack-bar" aria-hidden="true"><i></i></div></div>
</section>
<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">Toutes les cuisines 3D</p><h2 class="d2" data-fx="slice">Entrez par <em>la porte</em> que vous voulez.</h2></div>{idx()}</div></section>
<a class="next" href="realisations.html" data-t="Réalisations">{img('photos/arche-1.webp','')}<div><p class="eyebrow" data-fx="track" data-wait>En photo</p><p class="d1" data-fx="lum" data-wait style="--st:45ms">Les vraies</p></div></a>
'''
page('3d.html','Les 3D — Huit cuisines modélisées à visiter | Cuisine Aube','Huit cuisines modélisées dans Blender à partir des styles et des réalisations de Cuisine Aube : allumez les DEL une à une, regardez-les se monter pièce par pièce, tournez autour.',"Galerie des huit cuisines 3D du site de Cuisine Aube (Arche, Noyer, Onyx, Quartz, Forêt, Ligne, Chêne, Clair). Chaque carte s'agrandit en plein écran et s'allume au défilement, puis mène à la page de la cuisine avec son montage et sa visite libre.",b3,['src="relight.js" defer'],og='k/onyx/poster.webp',
 ld=[crumbs(('Les 3D','3d.html')),{"@type":"ItemList","name":"Cuisines modélisées en 3D","itemListElement":[{"@type":"ListItem","position":i+1,"url":clean(f"3d-{k['s']}.html"),"name":k['w'].capitalize()+', '+k['t'],"image":BASE+f"k/{k['s']}/poster.webp"} for i,k in enumerate(K3)]}])

# =================================================================== une page par cuisine 3D
data=json.load(open(SRC+'kdata.json'))
PH=json.load(open(SRC+'phases.json'))
def rgrid(k):
    s=k['s']; o=[]; r=k['rend']
    if s=='onyx':
        pair=lambda a,b,c,ar: f'<figure class="{c}"><div class="pair slit-in" data-still style="aspect-ratio:{ar}">{img(f"k/onyx/r{b}.webp","Le même point de vue, onyx éteint")}{img(f"k/onyx/r{a}.webp","Îlot en onyx allumé",cls="b")}</div><figcaption><b>{(a+1)//2:02d}</b>{"De face" if a==1 else "L’angle de l’îlot"} : passez de l’éteint à l’allumé</figcaption></figure>'
        return '<div class="rg">'+pair(1,2,'w12','16/9')+pair(3,4,'w8','16/9')+'</div>'
    for i,(t,ar) in enumerate(r):
        L=16/9; tall=ar<.8; cls='w12' if i==1 and not tall and s!='noyer' else ('w12' if s in('foret',) or (s=='noyer' and i==0) else ('w4' if tall else ('w6' if ar==L else 'w8' if False else 'w6'))); a=f'{ar:.4f}'
        o.append((tall,f'<figure class="slit {cls}" style="--ar:{a}"><div class="slit-in">{img(f"k/{s}/r{i+1}.webp",f"Rendu 3D de la cuisine {k["w"].capitalize()} : {t[0].lower()+t[1:]}")}</div><figcaption><b>{i+1:02d}</b>{t}</figcaption></figure>'))
    # paysage d'abord, puis les vues en hauteur par trois
    wide=[x for tl,x in o if not tl]; tall=[x for tl,x in o if tl]; seq=[re.sub(r'<b>\d\d</b>',f'<b>{n+1:02d}</b>',x) for n,x in enumerate(wide+tall)]; wide,tall=seq[:len(wide)],seq[len(wide):]
    if len(tall)%3==1 and len(tall)>1: pass
    return f'<div class="rg" data-stagger=".1">{"".join(wide)}{"".join(tall)}</div>'
for i,k in enumerate(K3):
    s=k['s']; nx=K3[(i+1)%len(K3)]; G=data[s]['groups']; nm=k['w'].capitalize()
    sw=''.join(f'<li><button type="button" data-i="{j}" aria-pressed="{"false" if g.get("off") else "true"}"><i></i>{GLK.get((s,g["id"]),GL[g["id"]])}</button></li>' for j,g in enumerate(G))
    dims=f'{m2(k["room"][0])} × {m2(k["room"][1])}'
    ph=''.join(f'<article><p class="no">{j+1:02d}</p><h3>{t}</h3><p>{d}</p></article>' for j,(p,t,d) in enumerate(PH[s]['text']))
    films=''
    if k['film']: films+=f'<div class="vid slit"><div class="slit-in"><video src="k/{s}/film.mp4" poster="k/{s}/film.webp" preload="none" playsinline width="720" height="1280"></video><button type="button" aria-label="Lire le film de la cuisine {nm}"><span>Lire le film · 27 s</span></button></div></div>'
    vid='allumage' if s=='onyx' else 'assemblage'; vw,vh_={'noyer':(1344,756),'foret':(960,540),'onyx':(1280,720)}.get(s,(720,1280))
    films+=f'<div class="vid slit"><div class="slit-in"><video src="k/{s}/{vid}.mp4" poster="k/{s}/{vid}.webp" preload="none" playsinline {"muted" if s in("noyer","foret","onyx") else ""} width="{vw}" height="{vh_}"></video><button type="button" aria-label="Lire {"l’allumage" if s=="onyx" else "le montage"} rendu dans Blender"><span>{"L’allumage" if s=="onyx" else "Le montage"}, rendu dans Blender</span></button></div></div>'
    real=''
    if k['real']:
        rid,rt,rp=k['real']; alts={**{p:a for pr in P for (p,_,_,a,_) in pr['ph']},**EXTRA_ALT}; done=any(pr['id']==rid for pr in P)
        fig=[f'<figure class="slit"><div class="slit-in">{img(f"photos/{p}.webp",alts[p])}</div></figure>' for p in rp]
        if len(fig)<2: fig.insert(0,f'<figure class="slit"><div class="slit-in">{img(f"k/{s}/poster.webp",f"Le modèle 3D {nm}",1920,1080)}</div></figure>')
        real=f'''<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">La vraie cuisine</p><h2 class="d2" data-fx="lum" style="--st:34ms">Celle qui a <em>inspiré</em> le modèle.</h2><p class="lede">{rt+", une cuisine réalisée par Cuisine Aube. Le modèle 3D en reprend l'esprit et les matières ; les proportions peuvent différer." if done else "À gauche le modèle, à droite l'îlot réel, photographié avant les dernières finitions. Les proportions peuvent différer."}</p></div><div class="duo" data-stagger=".14">{''.join(fig)}</div>{'<div class="ctas" style="margin-top:40px">'+btn(f'realisations.html#proj-{rid}','Voir toutes ses photos',x='data-t="Réalisations"')+'</div>' if done else ''}</div></section>'''
    nums=[(f'<b data-fx="count">{k["n"]}</b>','pièces modélisées'),(f'<b><span data-fx="count">{m1(k["led"])}</span><small>m</small></b>','de rubans DEL dans les meubles'),(f'<b data-fx="count">{dims}</b>','la pièce, en mètres')]
    if k['isl']: nums.append((f'<b data-fx="count">{m2(k["isl"][0])} × {m2(k["isl"][1])}</b>',"l'îlot, en mètres"))
    b=f'''
<section class="rl" data-k="{s}" style="height:190vh">
  <div class="rl-stage"><img class="rl-fb" src="k/{s}/poster.webp" width="1920" height="1080" alt="Cuisine 3D {nm}, {k['t'].lower()} : vue de nuit, DEL allumées" fetchpriority="high"><canvas aria-hidden="true"></canvas><div class="rl-shade"></div>
    <div class="rl-ui"><div><p class="eyebrow" data-fx="track">{k['st']}</p><h1 class="d3" data-fx="rise" style="--st:80ms;--d:.5s"><span class="sr">{nm}, </span>{k['t']}</h1><p class="lede" data-fx="rise" style="--d:.8s">{k['short']}</p></div>
      <div class="sw up" style="--d:1.6s" role="group" aria-label="Allumer et éteindre les lumières"><p class="sw-t"><span>Allumez vous-même</span></p><ul>{sw}</ul><p class="sw-t"><label for="kel">Température des DEL</label><output for="kel">3 000 K</output></p><input id="kel" type="range" min="2700" max="6000" step="100" value="3000"></div></div>
  </div>
</section>
<section class="sec"><div class="wrap">
  <p class="say" data-fx="fill">{k['say']}</p>
  <div class="nums {'dim' if len(nums)==4 else 'dim3'}" style="margin-top:clamp(56px,10vh,120px)" data-stagger=".1">{''.join(f'<div><span class="rule" aria-hidden="true"></span><div style="padding-top:22px">{a}<p>{t}</p></div></div>' for a,t in nums)}</div>
</div></section>
<section class="v3" id="montage" data-m="{s}" data-n="{k['n']}" aria-label="Montage de la cuisine {nm} en 3D au défilement, puis visite libre">
  <div class="v3-run"><div class="v3-stage">
    <canvas></canvas><div class="v3-shade"></div>
    <div class="v3-ph">{ph}</div>
    <div class="v3-meter" aria-hidden="true"><b>0</b><span>pièces posées</span></div>
    <p class="v3-load" role="status"><i aria-hidden="true"></i>Chargement du modèle</p>
    <p class="v3-tip" aria-hidden="true">Glissez pour tourner autour</p>
    <div class="v3-tools" role="group" aria-label="Visite libre"><button type="button" data-v="0" aria-pressed="true">Ensemble</button><button type="button" data-v="1">De face</button><button type="button" data-v="2">Dans la pièce</button><button type="button" data-v="3">Du dessus</button><hr aria-hidden="true"><button type="button" data-led aria-pressed="true"><span class="dot"></span>DEL</button><button type="button" data-day aria-pressed="false"><span class="dot"></span>Jour</button><button type="button" data-k>3 000 K</button><button type="button" data-re>Remonter</button></div>
  </div></div>
</section>
<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">Matières du modèle</p><h2 class="d3" data-fx="slice">Ce que la lumière <em>touche</em>.</h2></div><div class="mats" data-stagger=".09">{''.join(f'<figure class="mat"><div class="slit"><div class="slit-in"><img src="k/t/s_{f}.webp" width="640" height="640" alt="{e(t)}" loading="lazy" decoding="async"></div></div><figcaption>{t}</figcaption></figure>' for f,t in k['mats'])}</div></div></section>
<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">Les rendus</p><h2 class="d2" data-fx="deep" style="--st:30ms">{"Éteint, puis <em>allumé</em>." if s=="onyx" else "La même cuisine, <em>sous tous ses angles</em>."}</h2></div>{rgrid(k)}</div></section>
<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">En mouvement</p><h2 class="d2" data-fx="stand">{"Les films." if k["film"] else ("L’allumage." if s=="onyx" else "Le montage.")}</h2></div><div class="films" style="max-width:{'800px' if vw<vh_ and k['film'] else '400px' if vw<vh_ else '1100px'}" data-stagger=".14">{films}</div></div></section>
{real}
<a class="next" href="3d-{nx['s']}.html" data-t="{nx['w'].capitalize()}">{img(f"k/{nx['s']}/poster.webp",'',1920,1080)}<div><p class="eyebrow" data-fx="track" data-wait>Cuisine suivante</p><p class="d1" data-fx="lum" data-wait>{nx['w'].capitalize()}</p></div></a>
'''
    page(f'3d-{s}.html',f'{nm} — {k["t"]}, cuisine 3D | Cuisine Aube',f'{k["short"]} Modèle 3D de {k["n"]} pièces à allumer, à monter au défilement et à visiter, inspiré du travail de Cuisine Aube.',f"Page de la cuisine 3D {nm} ({k['t'].lower()}) du site de Cuisine Aube : rendu dont on allume les lumières une à une, montage des {k['n']} pièces au défilement, visite libre, rendus et films."+(f" Inspirée de la cuisine réalisée « {k['real'][1]} »." if k['real'] else ''),b,['src="relight.js" defer','src="viewer.js" type="module"'],og=f'k/{s}/poster.webp',extra=''.join(f'<link rel="preload" as="image" href="k/{s}/{n}{q}.webp" media="({m}-aspect-ratio: 4/5)">' for q,m in (('','min'),('m','max')) for n in [*[f'g{i}' for i in range(len(G))],'z'])+'\n',
     ld=[crumbs(('Les 3D','3d.html'),(nm,f'3d-{s}.html')),{"@type":"CreativeWork","additionalType":"https://schema.org/3DModel","name":f'{nm}, {k["t"]}',"description":k['short'],"image":BASE+f'k/{s}/poster.webp',"creator":{"@type":"Organization","name":"Cherry Tech & Design","url":"https://cherrytd.com"},"about":{"@id":BASE+"#business"}}])

# =================================================================== réalisations
AR=('<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12.5 4 6.5 10l6 6"/></svg>','<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m7.5 4 6 6-6 6"/></svg>')
def proj(p):
    figs=''.join(f'<figure class="slit" style="--ar:{(PS[n][0]/PS[n][1]):.4f};--d:{min(i,3)*.12:.2f}s"><div class="slit-in">{img(f"photos/{n}.webp",a)}</div><figcaption class="cap"><b>{i+1:02d}</b>{c}</figcaption></figure>' for i,(n,w,h,a,c) in enumerate(p['ph']))
    ctl=f'<div class="g-ctrl"><button type="button" data-g="prev" aria-label="Photo précédente">{AR[0]}</button><button type="button" data-g="next" aria-label="Photo suivante">{AR[1]}</button></div>' if len(p['ph'])>2 else '<span></span>'
    k3=f'<p class="to3d">{btn("3d-"+p["k3"]+".html","Voir son modèle 3D",True,"data-t="+chr(34)+KD[p["k3"]]["w"].capitalize()+chr(34))}</p>' if p['k3'] else ''
    return f'''<article class="proj" id="proj-{p['id']}"><div class="wrap"><span class="rule" aria-hidden="true" style="margin-bottom:34px"></span><div class="proj-head"><div><p class="meta" data-fx="track">{' · '.join(p['meta'])}</p><h2 class="d2" data-fx="slice" style="font-size:clamp(38px,5.2vw,92px)">{p['h']}</h2></div><div><p class="desc">{p['d']}</p>{k3}</div>{ctl}</div></div><div class="gallery" tabindex="0" aria-label="Photos : {e(p['h'])}">{figs}</div></article>'''
cine=f'''<section class="cine" id="cuisines" style="--cine-n:{len(CINE)}" aria-label="Huit cuisines réalisées, en relief, au défilement"><div class="cine-stage"><div class="cine-fb" style="background-image:url(cine/daniel.webp)"></div><canvas id="cine-gl" aria-hidden="true"></canvas><div class="cine-ui"><p class="cine-hint" id="cine-hint">Défilez</p><div class="cine-cap"><div>{''.join(f'<div class="cine-txt" data-i="{i}"><p class="eyebrow">{m}</p><p>{d}</p><a class="btn ghost" href="#proj-{k}">Voir les photos</a></div>' for i,(k,t,td,m,d,ph) in enumerate(CINE))}</div><div class="cine-idx"><b id="cine-cur">01</b> / 08</div></div><div class="cine-led" id="cine-led"></div></div>{''.join(f'<h2 class="cine-name">{t}, {m}</h2>' for k,t,td,m,d,ph in CINE)}</div></section>'''
br=f'''
<section class="sec" style="min-height:92svh;display:grid;align-content:end;padding-block:140px 70px"><div class="wrap">
  <p class="eyebrow" data-fx="track">Réalisations de Cuisine Aube</p>
  <h1 class="d1" data-fx="slice" style="margin:26px 0 40px;font-size:clamp(56px,11.4vw,224px)">Les vraies cuisines</h1>
  <div class="head" style="margin:0"><p class="say" data-fx="rise" style="font-size:clamp(26px,3.3vw,56px)">Huit cuisines réalisées, du premier au dernier détail.</p><p class="lede">D'abord en relief, une par écran, puis toutes les photos. Quatre projets sont aussi racontés, avec les témoignages des clients, sur <a href="https://www.cuisineaube.ca/fr/">cuisineaube.ca</a>.</p></div>
</div></section>
{cine}
<section style="padding-bottom:clamp(80px,14vh,170px)">{''.join(proj(p) for p in P)}</section>
<a class="next" href="methode.html" data-t="Méthode">{img('photos/daniel-3.webp','')}<div><p class="eyebrow" data-fx="track" data-wait>Et ensuite</p><p class="d1" data-fx="lum" data-wait style="--st:45ms">La méthode</p></div></a>
'''
page('realisations.html','Réalisations — Huit cuisines en photo | Cuisine Aube, Grand Montréal',"Photos des cuisines réalisées par Cuisine Aube : noyer et DEL au plancher, chêne clair et quartz, onyx rétroéclairé, quartz noir veiné, niche en arche sous un plafond cathédrale.","Photos de huit cuisines réalisées par Cuisine Aube (projets Daniel, Caroline à Saint-Jérôme, Olivier à Saint-Calixte et cinq autres), avec une séquence en relief au défilement et une galerie par cuisine.",br,['src="cinema.js" defer'],og='photos/olivier-1.webp',
 ld=[crumbs(('Réalisations','realisations.html')),*[{"@type":"ImageObject","contentUrl":BASE+f"photos/{n}.webp","name":c,"description":a,"creditText":"Cuisine Aube","about":p['h']} for p in P for (n,_,_,a,c) in p['ph']]])

# =================================================================== méthode
plan=open(SRC+'plan.svg',encoding='utf-8').read() if os.path.exists(SRC+'plan.svg') else ''
vis=[f'<div class="mats" data-stagger=".1" >{"".join(f"<figure class=mat><div class=slit><div class=slit-in><img src=k/t/s_{f}.webp width=640 height=640 alt={chr(34)+e(t)+chr(34)} loading=lazy></div></div><figcaption>{t}</figcaption></figure>" for f,t in [("noyer_placage","Noyer"),("quartz_blanc_veine","Quartz veiné"),("pierre_onyx","Pierre dorée"),("chene_placage","Chêne")])}</div>',
 plan,f'<div class="lamp" style="aspect-ratio:4/5;max-height:78vh">{img("photos/daniel-3.webp","Allée entre l’îlot et la cuisinière, DEL allumées au plancher, projet Daniel")}</div>']
bm=f'''
<section class="sec" style="min-height:92svh;display:grid;align-content:end;padding-block:140px 70px"><div class="wrap">
  <p class="eyebrow" data-fx="track">Du premier appel à la dernière finition</p>
  <h1 class="d1" data-fx="lum" style="margin:26px 0 40px;font-size:clamp(56px,11.4vw,224px)">La méthode</h1>
  <p class="say" data-fx="rise" style="font-size:clamp(26px,3.3vw,56px);max-width:26ch">Trois étapes, une seule équipe, un seul interlocuteur.</p>
</div></section>
<section class="mst">{''.join(f'<article><div><p class="big" data-n="{i+1}" aria-hidden="true">{i+1}</p><h2 class="d2" data-fx="{["stand","slice","lum"][i]}">{t}</h2><p class="lede">{d}</p></div>{vis[i]}</article>' for i,(t,d) in enumerate(STEPS))}</section>
<a class="next" href="contact.html" data-t="Contact">{img('k/ligne/poster.webp','',1920,1080)}<div><p class="eyebrow" data-fx="track" data-wait>Étape 1</p><p class="d1" data-fx="lum" data-wait style="--st:45ms">On commence</p></div></a>
'''
page('methode.html','La méthode en trois étapes | Cuisine Aube, Grand Montréal','Consultation gratuite et soumission sans engagement, design et plan 3D, puis réalisation par une même équipe, de la démolition à la finition.',"Les trois étapes d'un projet avec Cuisine Aube : consultation gratuite et soumission, design et planification avec plan 3D, réalisation par une seule équipe avec un seul interlocuteur.",bm,og='k/ligne/poster.webp',
 ld=[crumbs(('Méthode','methode.html')),{"@type":"HowTo","name":"Comment se déroule un projet de cuisine avec Cuisine Aube","step":[{"@type":"HowToStep","position":i+1,"name":t,"text":d} for i,(t,d) in enumerate(STEPS)]}])

# =================================================================== questions
bq=f'''
<section class="sec" style="min-height:70svh;display:grid;align-content:end;padding-block:140px 60px"><div class="wrap">
  <p class="eyebrow" data-fx="track">Les réponses courtes</p>
  <h1 class="d1" data-fx="lum" style="margin:26px 0 0;font-size:clamp(56px,13vw,250px)">Questions</h1>
</div></section>
<section class="sec" style="padding-top:20px"><div class="wrap"><div class="faq">{''.join(f'<details{" open" if i==0 else ""}><summary><span class="no">{i+1:02d}</span><span>{q}</span><i aria-hidden="true"></i></summary><div><p>{a}</p></div></details>' for i,(q,a) in enumerate(FAQ))}</div></div></section>
<a class="next" href="contact.html" data-t="Contact">{img('k/foret/poster.webp','',1920,1080)}<div><p class="eyebrow" data-fx="track" data-wait>Une autre question</p><p class="d1" data-fx="lum" data-wait style="--st:45ms">Parlons-en</p></div></a>
'''
page('questions.html','Questions fréquentes | Cuisine Aube, cuisines haut de gamme, Grand Montréal','Secteur, déroulement, plan 3D, matériaux, DEL intégrées, coût et rendez-vous : les réponses courtes de Cuisine Aube.',"Réponses aux questions fréquentes sur Cuisine Aube : services, secteur desservi, étapes d'un projet, plan 3D, matériaux, éclairage DEL, coût et prise de rendez-vous.",bq,og='k/foret/poster.webp',
 ld=[crumbs(('Questions','questions.html')),{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}])

# =================================================================== contact
bc=f'''
<section class="sec" style="min-height:100svh;display:grid;align-content:end;padding-block:140px 80px"><div class="wrap">
  <p class="eyebrow" data-fx="track">Consultation gratuite, soumission sans engagement</p>
  <h1 class="d1" data-fx="lum" style="margin:26px 0 clamp(40px,8vh,90px);font-size:clamp(52px,11vw,216px);--st:46ms">Parlons de <em>votre</em> cuisine.</h1>
  <div class="ct">
    <div><p class="say" data-fx="rise" style="font-size:clamp(24px,2.6vw,44px)">Décrivez votre projet par téléphone, par courriel ou avec le formulaire.</p><div class="ctas" style="margin-top:34px">{btn(f'tel:{TELH}',f'Appeler le {TEL}')}{btn('https://www.cuisineaube.ca/fr/','Demander une soumission',True)}</div></div>
    <dl class="facts" data-stagger=".1">{''.join(f'<div><span class="rule" aria-hidden="true" style="position:absolute;left:0;right:0;top:0"></span><dt>{a}</dt><dd>{b}</dd></div>' for a,b in [('Téléphone',f'<a href="tel:{TELH}">{TEL}</a>'),('Courriel',f'<a href="mailto:{MAIL}">{MAIL}</a>'),('Heures','Du lundi au vendredi, de 9 h à 17 h. Le samedi sur rendez-vous.'),('Secteur','Grand Montréal')])}</dl>
  </div>
</div></section>
<section class="wrap" style="padding-bottom:clamp(80px,14vh,170px)"><figure class="slit"><div class="slit-in" style="aspect-ratio:16/9">{img('k/onyx/poster.webp','Cuisine 3D « Onyx » : îlot rétroéclairé, poutres foncées et tabourets de bois',1920,1080)}</div></figure></section>
'''
page('contact.html','Contact — Consultation gratuite | Cuisine Aube, Grand Montréal',f'Cuisine Aube : {TEL}, {MAIL}. Consultation gratuite et soumission sans engagement, du lundi au vendredi de 9 h à 17 h, le samedi sur rendez-vous.',f"Coordonnées de Cuisine Aube : téléphone {TEL}, courriel {MAIL}, heures d'ouverture et lien vers le formulaire de soumission. Consultation gratuite dans le Grand Montréal.",bc,og='k/onyx/poster.webp',ld=[crumbs(('Contact','contact.html')),{"@type":"ContactPage","url":clean('contact.html'),"mainEntity":{"@id":BASE+"#business"}}])

# =================================================================== fichiers partagés
for f in ('fonts.css','site.css','site.js','relight.js','viewer.js','cinema.js','film.js'):
    if os.path.exists(SRC+f): shutil.copy(SRC+f,D+f)
import math
CJ=json.load(open('/home/claude/work/b3d/cams.json')); LK=json.load(open(SRC+'looks.json')); js=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
cams={k:{'p':c['p'],'t':c['t'],'f':round(math.degrees(2*math.atan(18/c['f']*9/16)),2)} for k,c in CJ.items() if k in KD}
open(D+'k/data.js','w',encoding='utf-8').write('window.AUBE_K='+js(data)+';window.AUBE_P='+js({k:[q[0] for q in v['text']] for k,v in PH.items()})+';window.AUBE_C='+js(cams)+';window.AUBE_L='+js(LK)+';')
PAGES=['index.html','3d.html',*[f"3d-{k['s']}.html" for k in K3],'realisations.html','methode.html','questions.html','contact.html']
def imgs(p): return ''.join(f'<image:image><image:loc>{BASE}{s}</image:loc></image:image>' for s in sorted(set(re.findall(r'src="((?:photos|k)/[^"]+\.webp)"',open(D+p,encoding='utf-8').read())))[:60])
open(D+'sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+''.join(f'<url><loc>{clean(p)}</loc><lastmod>2026-12-26</lastmod><priority>{"1.0" if p=="index.html" else "0.8"}</priority>{imgs(p)}</url>\n' for p in PAGES)+'</urlset>\n')
open(D+'robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
open(D+'llms.txt','w',encoding='utf-8').write(f'''# Cuisine Aube

> Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal (Québec, Canada) : consultation gratuite, plan 3D avant les travaux, une seule équipe de la démolition à la finition. Slogan : « Cuisines haut de gamme sans complexité ».

- Téléphone : {TEL}
- Courriel : {MAIL}
- Site principal : https://www.cuisineaube.ca/fr/ (projets détaillés, témoignages, formulaire de soumission)
- Heures : du lundi au vendredi de 9 h à 17 h, le samedi sur rendez-vous
- Secteur : Grand Montréal ; des projets ont aussi été réalisés à Saint-Jérôme et à Saint-Calixte

## Services
- Consultation gratuite et soumission sans engagement
- Design de cuisine et plan 3D, matériaux présentés sur place, détails arrêtés avant les travaux
- Armoires (noyer, chêne, blanc, graphite, vert foncé), comptoirs et dosserets en quartz, pierre naturelle ou onyx
- Éclairage DEL intégré au mobilier, coordination des travaux par une même équipe

## Pages
- [Accueil]({BASE}) : une cuisine passe du plan à la 3D puis s'allume, au défilement
- [Les 3D]({BASE}3d) : huit cuisines modélisées dans Blender par Cherry Tech & Design
'''+''.join(f"  - [{k['w'].capitalize()}]({clean('3d-'+k['s']+'.html')}) : {k['t']}. {k['short']}"+(f" Inspirée de la cuisine réalisée « {k['real'][1]} »." if k['real'] else '')+'\n' for k in K3)+f'''- [Réalisations]({BASE}realisations) : photos de huit cuisines réalisées
'''+''.join(f"  - {p['h']} ({', '.join(p['meta'])}) : {p['d']}\n" for p in P)+f'''- [Méthode]({BASE}methode) : consultation gratuite, design et planification, réalisation
- [Questions]({BASE}questions) : secteur, déroulement, plan 3D, matériaux, DEL, coût, rendez-vous
- [Contact]({BASE}contact)

Les cuisines 3D sont des modèles ; seules les photos de la page Réalisations montrent les vraies cuisines.
''')
print('OK',len(PAGES),'pages')
