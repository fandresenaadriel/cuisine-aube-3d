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
e=lambda s: html.escape(s.replace("'",'’'),quote=True)
def ty(s):   # typographie française : apostrophes courbes, espaces insécables
    N='\u00a0'; s=s.replace("'",'’')
    s=re.sub(r'[ \u00a0]([?!:;»])',N+r'\1',s); s=re.sub(r'«[ \u00a0]?','«'+N,s)
    s=re.sub(r'(\d)[ \u00a0](\d{3})\b',r'\1'+N+r'\2',s); s=re.sub(r'(\d)[ \u00a0](cm|m|mm|K|h|kW|pi|po|pieds|pouces|semaines|s)\b',r'\1'+N+r'\2',s)
    s=re.sub(r'(\d)[ \u00a0](à|×)[ \u00a0](\d)',r'\1'+N+r'\2'+N+r'\3',s)
    s=re.sub(r'(?<=[.!?:;] )(\w{1,2}) (?=\w)',r'\1'+N,s)   # un petit mot qui ouvre une phrase ne reste pas seul en bout de ligne
    return re.sub(r'(438)[ \u00a0](630)',r'\1'+N+r'\2',s)
PLAY='<svg viewBox="0 0 14 14" width="13" height="13" aria-hidden="true"><path d="M2.5 1v12L13 7z" fill="currentColor"/></svg>'
ARW='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 10h13M11 4.5 16.5 10 11 15.5"/></svg>'
NAV=[('realisations.html','Réalisations'),('3d.html','Cuisines en 3D'),('methode.html','Méthode'),('questions.html','Questions'),('contact.html','Contact')]
def btn(h,t,g=False,x=''): return f'<a class="btn{" ghost" if g else ""}" href="{h}" {x}>{t}{ARW if not g else ""}</a>'
BUS={"@type":["HomeAndConstructionBusiness","LocalBusiness"],"@id":BASE+"#business","name":"Cuisine Aube","alternateName":"Cuisine Aube Inc.","url":"https://www.cuisineaube.ca/fr/","telephone":"+1-438-630-0841","email":MAIL,"image":BASE+"photos/daniel-1.webp","description":"Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal : consultation gratuite, plan 3D avant les travaux, une seule équipe de la démolition à la finition.","slogan":"Cuisines haut de gamme sans complexité","founder":{"@type":"Person","name":"Jonathan Baldacchino","jobTitle":"Designer et cuisiniste"},"areaServed":[{"@type":"AdministrativeArea","name":"Grand Montréal, Québec, Canada"},*[{"@type":"Place","name":n} for n in ("Brossard","Pierrefonds","Saint-Lazare","Laurentides","Lanaudière","Montérégie")]],"address":{"@type":"PostalAddress","addressRegion":"QC","addressCountry":"CA"},"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"17:00"}],"knowsLanguage":["fr-CA","en-CA"],"hasOfferCatalog":{"@type":"OfferCatalog","name":"Services","itemListElement":[{"@type":"Offer","itemOffered":{"@type":"Service","name":n,"description":d}} for n,d in [("Consultation gratuite et soumission","Première rencontre gratuite et soumission sans engagement."),("Design de cuisine et plan 3D","Plan 3D de la cuisine, matériaux présentés au client, détails arrêtés avant les travaux."),("Armoires et comptoirs","Armoires en noyer, en chêne ou laquées, comptoirs et dosserets en quartz, pierre naturelle ou onyx."),("Coordination des travaux","Une même équipe et un seul interlocuteur, de la démolition à la finition.")]]},"makesOffer":{"@type":"Offer","name":"Consultation gratuite","price":"0","priceCurrency":"CAD"}}
SITE={"@type":"WebSite","@id":BASE+"#website","url":BASE,"name":"Cuisine Aube en 3D","inLanguage":"fr-CA","publisher":{"@id":BASE+"#business"},"creator":{"@type":"Organization","name":"Cherry Tech & Design","url":"https://cherrytd.com"}}
def clean(s): return BASE+('' if s=='index.html' else s.replace('.html',''))
def crumbs(*it): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":clean(u)} for i,(n,u) in enumerate([('Accueil','index.html'),*it])]}
def page(fn,title,desc,search,body,scripts=(),ld=(),cls='',og='photos/daniel-1.webp',extra=''):
    cur=fn; nav=''.join(f'<a href="{u}"{" aria-current=page" if u==cur or (u=="3d.html" and cur.startswith("3d-")) else ""}>{t}</a>' for u,t in NAV)
    menu=''.join(f'<a href="{u}" data-l>{t}</a>' for u,t in [('index.html','Accueil'),*NAV])
    g=json.dumps({"@context":"https://schema.org","@graph":[BUS,SITE,{"@type":"WebPage","@id":clean(fn)+"#page","url":clean(fn),"name":title,"description":desc,"inLanguage":"fr-CA","isPartOf":{"@id":BASE+"#website"},"about":{"@id":BASE+"#business"},"primaryImageOfPage":BASE+og},*ld]},ensure_ascii=False,separators=(',',':')).replace("'",'’')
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
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{clean(fn)}"><meta property="og:image" content="{BASE}og/{fn[:-5]}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E0A07">
<link rel="icon" href="favicon.ico" sizes="32x32"><link rel="icon" href="icone.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icone-180.png">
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
  <nav class="nav" aria-label="Navigation principale">{nav}<a class="nav-tel" href="tel:{TELH}">{TEL}</a><a class="btn" href="contact.html">Consultation gratuite</a></nav>
  <a class="call" href="tel:{TELH}">Appeler</a>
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
      <nav aria-label="Pied de page">{''.join(f'<a href="{u}">{t}</a>' for u,t in NAV)}<a href="tel:{TELH}">{TEL}</a><a href="mailto:{MAIL}">{MAIL}</a><a href="https://www.cuisineaube.ca/fr/">Voir aussi cuisineaube.ca</a></nav>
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
    rest=re.sub(r'((?:aria-label|alt|title)=")([^"]*)"',lambda m:m.group(1)+ty(m.group(2))+'"',rest); head=re.sub(r'(<title>)([^<]*)|(content=")([^"]*)',lambda m:m.group(1)+ty(m.group(2)) if m.group(1) else m.group(3)+m.group(4),head)
    # « L'îlot » en grands caractères : un peu d'air entre l'apostrophe et l'accent du î
    KN=lambda t: re.sub(r'(\w*)’([îÎ]\w*)',r'<span class="nb">\1’<i class="kn"></i>\2</span>',t)
    rest=re.sub(r'(<(h[1-3])\b[^>]*>)(.*?)(</\2>)',lambda m:m.group(1)+KN(m.group(3))+m.group(4),rest,flags=re.S); rest=re.sub(r'(<p class="say[^>]*>)(.*?)(</p>)',lambda m:m.group(1)+KN(m.group(2))+m.group(3),rest,flags=re.S)
    # « un îlot » en petits caractères : l'accent du î mangeait l'espace
    tk=re.split(r'(<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<[^>]+>)',rest,flags=re.S); rest=''.join(x if x.startswith('<') or (i and 'data-split' in tk[i-1]) else re.sub(r'(?<=[^\s>]) (?=[îÎ])',' <i class="kn2"></i>',x) for i,x in enumerate(tk))
    # la fente de lumière s'arrête au bord de l'image, pas sous la légende
    rest=re.sub(r'<figure class="slit(?: ([^"]*))?"([^>]*)><div class="slit-in"([^>]*)>((?:(?!<div).)*?)</div>\s*(?=<figcaption)',lambda m:'<figure'+(f' class="{m.group(1)}"' if m.group(1) else '')+m.group(2)+'><div class="slit"><div class="slit-in"'+m.group(3)+'>'+m.group(4)+'</div></div>',rest,flags=re.S)
    open(D+fn,'w',encoding='utf-8').write(head+'<body'+rest); print(fn,len(out)//1024,'k')
def img(src,alt,w=None,h=None,lazy=True,cls=''):
    if w is None: s=RS.get(src) or PS.get(re.sub(r'photos/(.*)\.webp','\\1',src)); w,h=s if s else (1600,900)
    return f'<img src="{src}" width="{w}" height="{h}" alt="{e(alt)}"{" loading=lazy" if lazy else ""} decoding="async"{f" class={cls}" if cls else ""}>'
pi=lambda v: round(v/.3048)
def pipo(v): n=round(v/.0254); return n//12,n%12
def idx(items=K3):
    li=''.join(f'''<li><span class="rule" aria-hidden="true"></span><a href="3d-{k['s']}.html" data-t="{k['w'].capitalize()}" data-img="k/{k['s']}/thumb.webp">
<img class="th" src="k/{k['s']}/thumb.webp" width="960" height="540" alt="" loading="lazy" decoding="async"><span class="no">{i+1:02d}</span><span class="nm" data-fx="lum" style="--st:38ms">{k['w'].capitalize()}</span><span class="ds" data-fx="rise">{k.get('ix',k['t'])}</span><span class="go" aria-hidden="true">{ARW.replace('<svg','<svg width="18" height="18"')}</span></a></li>''' for i,k in enumerate(items))
    return f'<ul class="idx">{li}</ul>'

# =================================================================== accueil
film=re.search(r'<section class="film" id="film".*?</section>',old,re.S).group(0); rail=re.search(r'<nav class="rail".*?</nav>',old,re.S).group(0)
FXC={'chA':'outline','chB':'stand','ch1':'lum','ch2':'glide','ch3':'doors','ch4':'deep','ch5':'lum'}
for k,v in FXC.items(): film=film.replace(f'id="{k}"',f'id="{k}" data-fxc="{v}"')
film=film.replace('href="#contact"','href="contact.html"')
OLDH='''<script>(function(h){var m={realisations:'realisations.html',cuisines:'realisations.html#cuisines',methode:'methode.html',faq:'questions.html',contact:'contact.html'},k=h.slice(1),u=m[k]||(/^proj-/.test(k)?'realisations.html'+h:'');if(u)location.replace(u)})(location.hash)</script>
'''
IMAP='''<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
'''
def avis():   # le mot d'une cliente, tel qu'elle l'a écrit ; Catherine et Luc, racontés d'après leur témoignage sur cuisineaube.ca
    q,n,v=AVIS
    return f'''<section class="sec"><div class="wrap av"><div><p class="eyebrow" data-fx="track">Ce qu'en disent nos clients</p><blockquote class="say" data-fx="fill">« {q} »</blockquote>
      <p class="av-n"><b>{n}</b>, {v}</p>
      <p class="av-2">Catherine et Luc, eux, avaient peur de rénover leur cuisine. Aujourd'hui, ils regrettent d'avoir attendu.</p>
      <p class="av-n"><a href="https://www.cuisineaube.ca/fr">Lire les témoignages au complet</a></p></div>
      <figure class="slit" style="--ar:4/5"><div class="slit-in">{img('photos/caroline-2.webp','La cuisine de Caroline : armoires blanches, chêne clair et quartz blanc veiné d’or')}</div><figcaption>La cuisine de {n}</figcaption></figure></div></section>'''
NEXTF='font-size:clamp(46px,9vw,176px);--st:34ms'
def fin(a,b):   # image de fin : a = photo en largeur (ordinateur), b = photo en hauteur (téléphone)
    return f'<picture><source media="(max-aspect-ratio: 1/1)" srcset="photos/{b}.webp">{img(f"photos/{a}.webp","")}</picture>'
NB=lambda t: f'<span class="btn">{t}{ARW}</span>'   # toute l'image est un lien ; le bouton le montre
home=film+'\n'+rail+f'''
<section class="sec">
  <div class="wrap who-g">
    <p class="eyebrow" data-fx="track">Qui nous sommes</p>
    <div><p class="say who" data-fx="fill">Refaire une cuisine, c'est beaucoup de choix et beaucoup de monde à coordonner. <em>Jonathan Baldacchino,</em> designer et cuisiniste, a fondé Cuisine Aube pour vous éviter ces complications : une seule équipe s'occupe de tout.</p>
    <p class="lede">Nous travaillons dans le Grand Montréal, les Laurentides, Lanaudière et la Montérégie.</p></div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><p class="eyebrow" data-fx="track">Réalisations</p><h2 class="d2" data-fx="stand">Des cuisines où nos clients <em>cuisinent</em> déjà.</h2><p class="lede">Ces trois cuisines ont été photographiées chez nos clients. Vous en trouverez cinq autres dans nos réalisations.</p></div>
    <div class="rg" data-stagger=".12">
      <figure class="slit w5" style="--ar:4/5"><div class="slit-in">{img('photos/daniel-1.webp','Îlot en noyer foncé à comptoir blanc, tabourets noirs et DEL au ras du plancher, chez Daniel')}</div><figcaption>Chez Daniel, noyer foncé et DEL au ras du plancher</figcaption></figure>
      <figure class="slit w4" style="--ar:9/16"><div class="slit-in">{img('photos/olivier-1.webp','Îlot en onyx rétroéclairé, chez Olivier, à Saint-Calixte')}</div><figcaption>Chez Olivier, à Saint-Calixte, îlot en onyx rétroéclairé</figcaption></figure>
      <figure class="slit w3" style="--ar:9/16"><div class="slit-in">{img('photos/onyxdore-1.webp','Comptoir de pierre beige veinée d’or qui descend jusqu’au plancher, armoires du bas en chêne')}</div><figcaption>Chêne et pierre veinée d'or</figcaption></figure>
    </div>
    <div class="ctas" style="margin-top:44px">{btn('realisations.html','Voir toutes nos réalisations')}</div>
  </div>
</section>
{avis()}
<section class="sec">
  <div class="wrap">
    <div class="head"><p class="eyebrow" data-fx="track">Méthode</p><h2 class="d2" data-fx="deep" style="--st:34ms">Votre cuisine se fait en trois étapes, avec <em>la même équipe</em>.</h2><p class="lede">En moyenne, un projet complet prend de 4 à 8 semaines, de la conception à l'installation.</p></div>
    <ol class="nums steps3" style="--cols:3" data-stagger=".14">{''.join(f'<li><span class="rule" aria-hidden="true"></span><div style="padding-top:26px"><b data-fx="lum" style="color:var(--brass-2)">{i+1}</b><h3 class="d3" style="margin-bottom:12px" data-fx="rise">{t}</h3><p style="max-width:24rem;font-size:16px">{d}</p></div></li>' for i,((t,_,_),d) in enumerate(zip(STEPS,STEPS0)))}</ol>
    <div class="ctas" style="margin-top:52px">{btn('methode.html','Voir la méthode',True)}</div>
  </div>
</section>
<section class="frm" aria-labelledby="h3d">
  <div class="frm-stage">
    <div class="frm-back">{img('k/arche/poster.webp','',1920,1080)}</div>
    <div class="frm-front">{img('k/arche/poster.webp','Cuisine 3D « Arche » : îlot de chêne, niche en arche éclairée, poutres de bois, vue de nuit DEL allumées',1920,1080)}</div>
    <span class="frm-line a"></span><span class="frm-line b"></span><div class="frm-shade"></div>
    <div class="frm-txt"><h2 class="d1" id="h3d" data-fx="lum" style="font-size:clamp(48px,9.6vw,186px)">Huit cuisines<br>en 3D</h2></div>
    <div class="frm-end"><p class="say" data-fx="rise" data-wait style="font-size:clamp(24px,2.9vw,48px);max-width:24ch">Allumez les lumières et faites le tour de chaque cuisine, sans sortir de chez vous.</p>{btn('3d.html','Voir les cuisines en 3D')}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><p class="eyebrow" data-fx="track">Les huit modèles</p><h2 class="d2" data-fx="slice">Quelle cuisine <span style="white-space:nowrap">voulez-vous</span> <em>visiter</em> ?</h2><p class="lede">Elle se monte sous vos yeux, puis vous en faites le tour à votre rythme.</p></div>
    {idx()}
  </div>
</section>
<a class="next" href="contact.html" data-t="Contact">{fin('quartznoir-9','marbre-1')}<div><p class="eyebrow" data-fx="track" data-wait>Consultation gratuite</p><p class="d1" data-fx="lum" data-wait style="{NEXTF}">Parlons de votre cuisine</p>{NB('Appeler ou écrire')}</div></a>
'''
page('index.html','Cuisine Aube — Cuisines haut de gamme sans complexité | Grand Montréal','Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal. Consultation gratuite, plan 3D avant les travaux, une seule équipe.',"Site 3D de Cuisine Aube, cuisiniste du Grand Montréal. L'accueil montre une cuisine qui passe du plan à la 3D puis s'allume au défilement, puis présente les cuisines réalisées en photo, le mot d'une cliente, la méthode, huit cuisines à visiter en 3D et le contact.",home,['src="film.js" type="module" onerror="document.body.classList.add(\'no-webgl\',\'no-film\')"'],cls='home',extra=OLDH+IMAP,og='k/arche/poster.webp',
 ld=[{"@type":"ItemList","name":"Cuisines à visiter en 3D","itemListElement":[{"@type":"ListItem","position":i+1,"url":clean(f"3d-{k['s']}.html"),"name":k['t']} for i,k in enumerate(K3)]}])

# =================================================================== les 3D
stk=''.join(f'''<div class="stack-txt"><p class="eyebrow" data-fx="track" data-wait>{k['st']}</p><h2 class="d3" data-fx="rise" data-wait style="--st:70ms">{k['t']}</h2><p class="lede" data-fx="rise" data-wait>{k['short']}</p>{btn(f"3d-{k['s']}.html",'Visiter cette cuisine',x=f'data-t="{k["w"].capitalize()}"')}</div>''' for k in K3)
b3=f'''
<section class="sec" style="min-height:100svh;display:grid;align-content:center;padding-block:120px 60px">
  <div class="wrap">
    <p class="eyebrow" data-fx="track">À visiter de chez vous</p>
    <div class="h3d"><h1 class="d1" data-fx="lum" style="--st:70ms;font-size:clamp(54px,8.6vw,168px)">Cuisines<br>en 3D</h1><nav class="wall" data-stagger=".11" aria-label="Accès direct aux huit cuisines 3D">{''.join(f'<a class="lamp" href="3d-{k["s"]}.html" data-t="{k["w"].capitalize()}"><img src="k/{k["s"]}/thumb.webp" width="960" height="540" alt="Cuisine 3D {k["w"].capitalize()}" decoding="async"><span>{k["w"].capitalize()}</span></a>' for k in K3)}</nav></div>
    <div class="head" style="margin:0"><p class="say" data-fx="rise" style="font-size:clamp(24px,2.6vw,44px);max-width:27ch">Choisissez une cuisine, allumez ses lumières et faites-en le tour.</p><p class="lede">Sept de ces huit cuisines s'inspirent de projets que nous avons réalisés, et vous en verrez les photos au bas de leur page. Seule la cuisine Ligne est une idée que nous n'avons pas réalisée.</p></div>
  </div>
</section>
<section class="stack" style="--n:{len(K3)}" data-keys="{','.join(k['s'] for k in K3)}" aria-label="Les huit cuisines 3D, une par écran">
  <div class="rl-stage"><img class="rl-fb" src="k/{K3[0]['s']}/poster.webp" alt="Cuisine 3D Arche, DEL allumées" width="1920" height="1080"><canvas aria-hidden="true"></canvas><div class="rl-shade"></div>
    <div class="stack-ui">{stk}<p class="stack-n" aria-hidden="true"><b>01</b> / 08</p></div><div class="stack-bar" aria-hidden="true"><i></i></div></div>
</section>
<a class="next" href="realisations.html" data-t="Réalisations">{fin('cathedrale-5','cathedrale-4')}<div><p class="eyebrow" data-fx="track" data-wait>En photo</p><p class="d1" data-fx="lum" data-wait style="{NEXTF}">Nos réalisations</p>{NB('Voir les photos')}</div></a>
'''
page('3d.html','Huit cuisines à visiter en 3D | Cuisine Aube, Grand Montréal',"Visitez huit cuisines en 3D, dont sept inspirées de projets réalisés par Cuisine Aube. Allumez les lumières et faites le tour de chaque cuisine.","Galerie des huit cuisines 3D du site de Cuisine Aube (Arche, Noyer, Onyx, Quartz, Forêt, Ligne, Chêne, Clair). Chaque carte s'agrandit en plein écran et s'allume au défilement, puis mène à la page de la cuisine avec son montage et sa visite libre.",b3,['src="relight.js" defer'],og='k/onyx/poster.webp',
 ld=[crumbs(('Cuisines en 3D','3d.html')),{"@type":"ItemList","name":"Cuisines à visiter en 3D","itemListElement":[{"@type":"ListItem","position":i+1,"url":clean(f"3d-{k['s']}.html"),"name":k['w'].capitalize()+', '+k['t'],"image":BASE+f"k/{k['s']}/poster.webp"} for i,k in enumerate(K3)]}])

# =================================================================== une page par cuisine 3D
data=json.load(open(SRC+'kdata.json'))
PH=json.load(open(SRC+'phases.json'))
ASK=f'''<section class="sec"><div class="wrap ask"><div><h2 class="d2" data-fx="rise">Vous aimeriez une cuisine <em>comme celle-ci</em> ?</h2><p class="lede">Parlez-nous de la vôtre : la grandeur de la pièce, vos idées, votre budget.</p></div><div class="ctas">{btn('contact.html','Consultation gratuite')}{btn(f'tel:{TELH}',f'Appeler le {TEL}',True)}</div></div></section>'''
# chaque rangée remplit la largeur : les vues d'une même rangée ont la même hauteur (numéros = r1.webp, r2.webp…). La vue du dessus de Ligne n'est pas montrée : ce modèle n'a pas encore d'évier ni de réfrigérateur
ROWS=dict(arche=[[2],[3,4],[1,5,6,7]],noyer=[[1],[2,3],[4,5]],quartz=[[2],[3,4],[5,1,6,7]],foret=[[1]],ligne=[[2,4],[1,5,6,7]],chene=[[2],[3,4,1],[5,6,7,8]],clair=[[2],[3,1,5,6]])
def dims(f):
    from PIL import Image
    return Image.open(D+f).size
def rgrid(k):
    s=k['s']; r=k['rend']
    if s=='onyx':
        pair=lambda a,b,t: f'<figure style="--ar:1.7778"><div class="pair slit-in" data-still>{img(f"k/onyx/r{b}.webp","Le même point de vue, onyx éteint")}{img(f"k/onyx/r{a}.webp","Îlot en onyx allumé",cls="b")}</div><figcaption>{t}</figcaption></figure>'
        return '<div class="jr"><div class="row">'+pair(1,2,"De face : déplacez la ligne pour allumer l'îlot")+pair(3,4,"L'angle de l'îlot : déplacez la ligne pour l'allumer")+'</div></div>'
    def fig(n):
        t=r[n-1][0]; f=f'k/{s}/r{n}.webp'; w,h=dims(f); m=img(f,f"Cuisine 3D {k['w'].capitalize()} : {t[0].lower()+t[1:]}",w,h)
        if t.startswith('La pièce, vue'): m=img(f'k/{s}/r3m.webp',f"Cuisine 3D {k['w'].capitalize()} : {t[0].lower()+t[1:]}",*dims(f'k/{s}/r3m.webp'))
        return f'<figure{" class=t" if w/h<.8 else ""} style="--ar:{w/h:.4f}"><div class="slit"><div class="slit-in">{m}</div></div><figcaption>{t}</figcaption></figure>'
    return '<div class="jr">'+''.join(f'<div class="row" data-stagger=".1">{"".join(fig(n) for n in q)}</div>' for q in ROWS[s])+'</div>'
# le résumé de chaque page dans Google : court, il ne sera pas coupé
MANQUE=dict(onyx="L'évier n'est pas montré",foret="La cuisinière n'est pas montrée",chene="Le réfrigérateur n'est pas montré",clair="Le réfrigérateur n'est pas montré")
# où sont les bandes lumineuses : relevé sur les modèles, le total compte exactement ces endroits
LEDT=dict(arche="de bandes lumineuses dans l'arche, les vitrines, la hotte et sous les armoires",noyer="de bandes lumineuses au ras du plancher, sous les armoires et dans le coin café",onyx="de bandes lumineuses sous les armoires",quartz="de bandes lumineuses au ras du plancher, sous les armoires et au-dessus de la fenêtre",foret="de bandes lumineuses sous les armoires du haut",ligne="de bandes lumineuses au ras du plancher, sous les armoires et dans le coin café",chene="de bandes lumineuses sous les armoires et dans le coin café",clair="de bandes lumineuses en tout, sous les armoires des deux côtés de la fenêtre")
META=dict(arche="Une niche en arche s'éclaire derrière un îlot de chêne de près de treize pieds.",noyer="Du noyer, des poignées de laiton et un coin café qui se cache derrière ses portes.",onyx="Un îlot en onyx éclairé de l'intérieur, sur le dessus et les deux côtés.",quartz="Le même quartz noir à grandes veines sur l'îlot, le comptoir et le dosseret.",foret="Des armoires vert forêt, un plancher de marbre noir et un îlot arrondi.",ligne="Sur un seul mur, des armoires sans poignées, blanches en haut et en noyer en bas, face à un îlot.",chene="Un coin café rangé dans un mur de chêne et un comptoir dont la pierre descend au plancher.",clair="Des armoires blanches en haut, du chêne clair en bas et un comptoir de quartz blanc.")
for i,k in enumerate(K3):
    s=k['s']; nx=K3[(i+1)%len(K3)]; G=data[s]['groups']; nm=k['w'].capitalize()
    sw=''.join(f'<li><button type="button" data-i="{j}" aria-pressed="{"false" if g.get("off") else "true"}"><i></i>{GLK.get((s,g["id"]),GL[g["id"]])}</button></li>' for j,g in enumerate(G))
    ph=''.join(f'<article><p class="no">{j+1:02d}</p><h3>{t}</h3><p>{d}</p></article>' for j,(p,t,d) in enumerate(PH[s]['text']))
    films=''; dur=dict(arche=17,noyer=30,onyx=10,quartz=17,foret=13,ligne=17,chene=17,clair=17)[s]
    if k['film']: films+=f'<div class="vid slit"><div class="slit-in"><video src="k/{s}/film.mp4" poster="k/{s}/film.webp" preload="none" playsinline width="720" height="1280"></video><button type="button"><span>{PLAY}Voir de l’intérieur · 27 s</span></button></div></div>'
    vid='allumage' if s=='onyx' else 'assemblage'; vw,vh_={'noyer':(1344,756),'foret':(960,540),'onyx':(1280,720)}.get(s,(720,1280))
    films+=f'<div class="vid slit"><div class="slit-in"><video src="k/{s}/{vid}.mp4" poster="k/{s}/{vid}.webp" preload="none" playsinline {"muted" if s in("noyer","foret","onyx") else ""} width="{vw}" height="{vh_}"></video><button type="button"><span>{PLAY}{"Voir l’îlot s’allumer" if s=="onyx" else "Voir du dessus" if k["film"] else "Voir la cuisine se monter"} · {dur} s</span></button></div></div>'
    real=''
    if k['real']:
        rid,rt,rp=k['real']; alts={**{p:a for pr in P for (p,_,_,a,_) in pr['ph']},**EXTRA_ALT}; done=any(pr['id']==rid for pr in P)
        ar=lambda f: max(.72,(lambda w,h: w/h)(*dims(f)))   # une photo tout en hauteur est à peine rognée, une photo en largeur reste entière
        fig=[f'<figure class="slit" style="--ar:{ar(f"photos/{p}.webp"):.4f}"><div class="slit-in">{img(f"photos/{p}.webp",alts[p])}</div>{"" if len(rp)>1 else "<figcaption>"+("La cuisine d’Olivier, en photo" if done else "Le vrai îlot, pendant les travaux")+"</figcaption>"}</figure>' for p in rp]
        if len(rp)<2: fig.append(f'<figure class="slit" style="--ar:{ar("k/foret/r2.webp" if s=="foret" else f"k/{s}/poster.webp"):.4f}"><div class="slit-in">{img("k/foret/r2.webp","Le bout arrondi de l’îlot et ses tablettes, dans le modèle 3D Forêt",960,1200) if s=="foret" else img(f"k/{s}/poster.webp",f"Le modèle 3D {nm}",1920,1080)}</div><figcaption>{"Le bout de l’îlot, dans le modèle 3D" if s=="foret" else "Pour comparer, le modèle 3D"}</figcaption></figure>')
        QUI=dict(arche="Nous avons réalisé cette cuisine en blanc et chêne sous un plafond cathédrale. Le modèle 3D s'en inspire, sans la copier au pouce près.",noyer="Nous avons réalisé cette cuisine pour Daniel. Le modèle 3D en reprend le noyer et le coin café.",onyx="Nous avons réalisé cette cuisine pour Olivier, à Saint-Calixte. Le modèle 3D en reprend l'idée, un îlot en onyx éclairé de l'intérieur, avec d'autres matériaux autour.",quartz="Nous avons réalisé cette cuisine aux armoires blanches. Le modèle 3D en reprend l'idée : un seul quartz noir pour l'îlot, le comptoir et le dosseret.",chene="Nous avons réalisé cette cuisine en chêne et en pierre beige veinée d'or. Le modèle 3D en reprend le mur de chêne, son coin café et le comptoir de pierre.",clair="Nous avons réalisé cette cuisine pour Caroline, à Saint-Jérôme. Le modèle 3D en reprend les armoires blanches en haut, le chêne clair en bas et l'étagère ouverte.",foret="Nous avons réalisé cet îlot aux tablettes arrondies, et le modèle 3D en reprend la forme.")
        real=f'''<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">En photo</p><h2 class="d2" data-fx="lum" style="--st:34ms">{"La cuisine qui a" if done else "L’îlot qui a"} <em>inspiré</em> ce modèle.</h2><p class="lede">{QUI[s]}</p></div><div class="duo" data-stagger=".14">{''.join(fig)}</div>{'<div class="ctas" style="margin-top:40px">'+btn(f'realisations.html#proj-{rid}','Voir cette cuisine dans les réalisations',x='data-t="Réalisations"')+'</div>' if done else ''}</div></section>'''
    ln=pipo(k['isl'][0]) if k['isl'] else None
    nums=[(f'<b><span data-fx="count">{pi(k["led"])}</span><small> pi</small></b>',LEDT[s]),(f'<b><span data-fx="count">{pi(k["room"][0])} × {pi(k["room"][1])}</span><small> pi</small></b>','la grandeur de la pièce, environ')]
    if s=='onyx': nums[0]=('<b><span data-fx="count">3</span></b>',"faces de l'îlot s'allument de l'intérieur : le dessus et les deux côtés")
    if ln: nums.insert(0,(f'<b><span data-fx="count">{ln[0]}</span><small> pi</small> <span data-fx="count">{ln[1]}</span><small> po</small></b>',"la longueur de l'îlot"))   # d'abord ce qu'on imagine le mieux
    nums=[nums[-1],nums[0]] if not ln else [nums[0],nums[2],nums[1]]
    b=f'''
<section class="rl" data-k="{s}" style="height:190vh">
  <div class="rl-stage"><img class="rl-fb" src="k/{s}/poster.webp" width="1920" height="1080" alt="Cuisine 3D {nm}, {k['t'].lower()} : vue de nuit, DEL allumées" fetchpriority="high"><canvas aria-hidden="true"></canvas><div class="rl-shade"></div>
    <div class="rl-ui"><div><p class="eyebrow" data-fx="track">{k['st']}</p><h1 class="d3" data-fx="rise" style="--st:80ms;--d:.5s"><span class="sr">{nm}, </span>{k['t']}</h1><p class="lede" data-fx="rise" style="--d:.8s">{k['short']}</p></div>
      <div class="sw up" style="--d:1.6s" role="group" aria-label="Allumer et éteindre les lumières"><p class="sw-t"><span>Allumez ou éteignez</span></p><ul>{sw}</ul><p class="sw-t"><label for="kel">Couleur de la lumière</label><output for="kel">Chaude</output></p><input id="kel" type="range" min="2700" max="6000" step="100" value="3000"></div></div>
  </div>
</section>
<section class="sec"><div class="wrap">
  <p class="say" data-fx="fill">{k['say']}</p>
  {'<p class="lede idee">Ce modèle est une idée, pas une cuisine que nous avons réalisée. Il montre le mur et l’îlot, sans évier ni réfrigérateur : dans votre projet, leur place se décide avec vous, sur le plan.</p>' if s=='ligne' else ''}
  <div class="nums" style="--cols:3;margin-top:clamp(56px,10vh,120px)" data-stagger=".1">{''.join(f'<div><span class="rule" aria-hidden="true"></span><div style="padding-top:22px">{a}<p>{t}</p></div></div>' for a,t in nums)}</div>
</div></section>
<section class="v3" id="montage" data-m="{s}" data-n="{k['n']}" aria-label="Montage de la cuisine {nm} en 3D au défilement, puis visite libre">
  <div class="v3-run"><div class="v3-stage">
    <canvas></canvas><div class="v3-shade"></div>
    <div class="v3-ph">{ph}</div>
    <p class="v3-load" role="status"><i aria-hidden="true"></i>Chargement du modèle</p>
    <p class="v3-tip" aria-hidden="true">Glissez pour tourner autour</p>
    <div class="v3-tools" role="group" aria-label="Visite libre"><button type="button" data-v="0" aria-pressed="true">Vue d'ensemble</button><button type="button" data-v="1">De face</button><button type="button" data-v="2">Dans la pièce</button><button type="button" data-v="3">Du dessus</button><hr aria-hidden="true"><button type="button" data-led aria-pressed="true"><span class="dot"></span>DEL</button><button type="button" data-day aria-pressed="false"><span class="dot"></span>Lumière du jour</button><button type="button" data-k aria-label="Changer la couleur de la lumière, chaude en ce moment"><span class="dot on"></span>Changer la couleur de la lumière</button><button type="button" data-re>Revoir le montage</button></div>
  </div></div>
</section>
<section class="sec"><div class="wrap{' mt2' if len(k['mats'])==2 else ''}"><div class="head"><p class="eyebrow" data-fx="track">De près</p><h2 class="d3" data-fx="slice">Les <em>matériaux</em> de cette cuisine.</h2></div><div class="mats n{len(k['mats'])}" data-stagger=".09">{''.join(f'<figure class="mat"><div class="slit"><div class="slit-in"><img src="k/t/s_{f}.webp" width="640" height="640" alt="{e(t)}" loading="lazy" decoding="async"></div></div><figcaption>{t}</figcaption></figure>' for f,t in k['mats'])}</div></div></section>
<section class="sec"><div class="wrap"><div class="head"><p class="eyebrow" data-fx="track">Le modèle en images</p><h2 class="d2" data-fx="deep" style="--st:30ms">{"L’îlot éteint, puis <em>allumé</em>." if s=="onyx" else "La cuisine terminée, <em>lumières allumées</em>." if s=="foret" else "La même cuisine, <em>sous tous ses angles</em>."}</h2>{f'<p class="lede">{MANQUE[s]} dans ce modèle : dans votre projet, sa place se décide avec vous, sur le plan.</p>' if s in MANQUE else ''}</div>{rgrid(k)}</div></section>
<section class="sec"><div class="wrap{' solo-g two' if vw<vh_ and k['film'] else ' solo-g' if vw<vh_ else ''}"><div class="head"><p class="eyebrow" data-fx="track">En vidéo</p><h2 class="d2" data-fx="stand">{"L’îlot s’allume <em>sous vos yeux</em>." if s=="onyx" else "La cuisine se monte sous vos yeux, <em>de l’intérieur</em> puis du dessus." if k["film"] else "La cuisine se monte sous vos yeux."}</h2></div><div class="films-w" style="max-width:{'800px' if vw<vh_ and k['film'] else '400px' if vw<vh_ else '1100px'}"><div class="films" data-stagger=".14">{films}</div>{'<p class="vid-n">Les boîtes bleues marquent l’emplacement des prises électriques.</p>' if s not in ('foret','onyx') else ''}</div></div></section>
{real}
{ASK}
<a class="next" href="3d-{nx['s']}.html" data-t="{nx['w'].capitalize()}">{img(f"k/{nx['s']}/poster.webp",'',1920,1080)}<div><p class="eyebrow" data-fx="track" data-wait>Cuisine suivante</p><p class="d1" data-fx="lum" data-wait>{nx['w'].capitalize()}</p>{NB('Visiter cette cuisine')}</div></a>
'''
    page(f'3d-{s}.html',f'{k["go"]}, à visiter en 3D | Cuisine Aube',f'{META[s]} Visitez ce modèle 3D{", inspiré d’un îlot réalisé par Cuisine Aube" if s=="foret" else ", inspiré d’une cuisine réalisée par Cuisine Aube" if k["real"] else " de Cuisine Aube"}.',f"Page de la cuisine 3D {nm} ({k['t'].lower()}) du site de Cuisine Aube : rendu dont on allume les lumières une à une, montage au défilement, visite libre, images et vidéos."+(" Inspirée d'un îlot réalisé par Cuisine Aube." if k['s']=='foret' else f" Inspirée de la cuisine réalisée « {k['real'][1]} »." if k['real'] else ''),b,['src="relight.js" defer','src="viewer.js" type="module"'],og=f'k/{s}/poster.webp',extra=''.join(f'<link rel="preload" as="image" href="k/{s}/{n}{q}.webp" media="({m}-aspect-ratio: 4/5)">' for q,m in (('','min'),('m','max')) for n in [*[f'g{i}' for i in range(len(G))],'z'])+'\n',
     ld=[crumbs(('Cuisines en 3D','3d.html'),(nm,f'3d-{s}.html')),{"@type":"CreativeWork","additionalType":"https://schema.org/3DModel","name":f'{nm}, {k["t"]}',"description":k['short'],"image":BASE+f'k/{s}/poster.webp',"creator":{"@type":"Organization","name":"Cherry Tech & Design","url":"https://cherrytd.com"},"about":{"@id":BASE+"#business"}}])

# =================================================================== réalisations
AR=('<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12.5 4 6.5 10l6 6"/></svg>','<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m7.5 4 6 6-6 6"/></svg>')
META2=lambda q: '<span class="sep"> · </span>'.join(f'<span class="nw">{x}</span>' for x in q)   # sur téléphone, une ligne chacun, sans le point
def proj(p):
    figs=''.join(f'<figure class="slit" style="--ar:{(PS[n][0]/PS[n][1]):.4f};--d:{min(i,3)*.12:.2f}s"><div class="slit-in">{img(f"photos/{n}.webp",a)}</div><figcaption class="cap"><b>{i+1:02d}</b>{c}</figcaption></figure>' for i,(n,w,h,a,c) in enumerate(p['ph']))
    ctl=f'<div class="g-ctrl"><button type="button" data-g="prev" aria-label="Photo précédente">{AR[0]}</button><button type="button" data-g="next" aria-label="Photo suivante">{AR[1]}</button></div>' if len(p['ph'])>1 else '<span></span>'
    k3=f'<p class="to3d">{btn("3d-"+p["k3"]+".html","Voir le modèle 3D inspiré de cette cuisine",True,"data-t="+chr(34)+KD[p["k3"]]["w"].capitalize()+chr(34))}</p>' if p['k3'] else ''
    q=f'<p class="av-n"><a href="https://www.cuisineaube.ca/fr">{p["av"]}</a></p>' if p.get('av') else ''
    if len(p['ph'])==1: return f'''<article class="proj solo" id="proj-{p['id']}"><div class="wrap"><span class="rule" aria-hidden="true" style="margin-bottom:34px"></span><div class="solo-g"><div class="proj-head"><div><p class="meta" data-fx="track">{META2(p['meta'])}</p><h2 class="d2" data-fx="slice" style="font-size:clamp(38px,5.2vw,92px)">{p['h']}</h2></div><div><p class="desc">{p['d']}</p>{q}{k3}</div></div>{figs.replace('<b>01</b>','')}</div></div></article>'''
    return f'''<article class="proj" id="proj-{p['id']}"><div class="wrap"><span class="rule" aria-hidden="true" style="margin-bottom:34px"></span><div class="proj-head"><div><p class="meta" data-fx="track">{META2(p['meta'])}</p><h2 class="d2" data-fx="slice" style="font-size:clamp(38px,5.2vw,92px)">{p['h']}</h2></div><div><p class="desc">{p['d']}</p>{q}{k3}</div>{ctl}</div></div><div class="gallery" tabindex="0" aria-label="Photos : {e(p['h'])}">{figs}</div></article>'''
cine=f'''<section class="cine" id="cuisines" style="--cine-n:{len(CINE)}" aria-label="Huit cuisines réalisées, une par écran, au défilement"><div class="cine-stage"><div class="cine-fb" style="background-image:url(cine/daniel.webp)"></div><canvas id="cine-gl" aria-hidden="true"></canvas><div class="cine-ui"><p class="cine-hint" id="cine-hint">Faites défiler</p><div class="cine-cap"><div class="cine-txts">{''.join(f'<div class="cine-txt" data-i="{i}"><p class="eyebrow">{META2(m.split(' · '))}</p><h2 class="cine-name" data-fx="deep" data-wait style="--st:26ms">{t}</h2><p class="cine-d">{d}</p><a class="btn ghost" href="#proj-{k}">{"Voir la photo" if next(len(q["ph"]) for q in P if q["id"]==k)==1 else "Voir les photos"}</a></div>' for i,(k,t,td,m,d,ph) in enumerate(CINE))}</div><div><p class="cine-idx"><b id="cine-cur">01</b> / 08</p><div class="cine-led" id="cine-led"></div></div></div></div></div></section>'''
br=f'''
<section class="sec" style="min-height:100svh;display:grid;align-content:center;padding-block:120px 60px"><div class="wrap">
  <p class="eyebrow" data-fx="track">Cuisine Aube, Grand Montréal</p>
  <div class="h3d"><h1 class="d1" data-fx="slice" style="font-size:clamp(54px,7.4vw,146px)">Nos<br>réalisations</h1><nav class="wall" data-stagger=".11" aria-label="Accès direct aux huit cuisines réalisées">{''.join(f'<a class="lamp" href="#proj-{p["id"]}"><img src="photos/v-{p["id"]}.webp" width="720" height="450" alt="{e(p["ph"][0][3])}" decoding="async"><span>{p["h"]}</span></a>' for p in P)}</nav></div>
  <div class="head" style="margin:0"><p class="say" data-fx="rise" style="font-size:clamp(24px,2.6vw,44px);max-width:27ch">Huit cuisines que nous avons réalisées, photographiées chez nos clients.</p><p class="lede">Faites défiler pour les voir une à une, puis parcourez toutes les photos. Vous pouvez aussi <a href="https://www.cuisineaube.ca/fr">lire les témoignages de nos clients</a>.</p></div>
</div></section>
{cine}
<section style="padding-bottom:clamp(80px,14vh,170px)">{''.join(proj(p) for p in P)}</section>
<a class="next" href="methode.html" data-t="Méthode">{fin('daniel-4','daniel-3')}<div><p class="eyebrow" data-fx="track" data-wait>Comment ça se passe</p><p class="d1" data-fx="lum" data-wait style="{NEXTF}">Votre projet<br>en trois étapes</p>{NB('Voir la méthode')}</div></a>
'''
page('realisations.html','Réalisations — Huit cuisines en photo | Cuisine Aube, Grand Montréal',"Huit cuisines réalisées par Cuisine Aube, photographiées chez ses clients : noyer et DEL au plancher, chêne clair, onyx rétroéclairé, quartz noir veiné.","Photos de huit cuisines réalisées par Cuisine Aube (chez Daniel, chez Caroline à Saint-Jérôme, chez Olivier à Saint-Calixte et cinq autres), avec une séquence plein écran au défilement et une galerie par cuisine.",br,['src="cinema.js" defer'],og='photos/olivier-1.webp',
 ld=[crumbs(('Réalisations','realisations.html')),*[{"@type":"ImageObject","contentUrl":BASE+f"photos/{n}.webp","name":c,"description":a,"creditText":"Cuisine Aube","about":p['h']} for p in P for (n,_,_,a,c) in p['ph']]])

# =================================================================== méthode
plan=open(SRC+'plan.svg',encoding='utf-8').read(); piece=open(SRC+'piece.svg',encoding='utf-8').read()   # planex.py : la pièce du modèle Noyer, vide puis meublée
vis=[f'<figure class="pl">{piece}<figcaption>La pièce de départ, avec ses mesures</figcaption></figure>',f'''<div class="two"><figure class="pl">{plan}<figcaption>La même pièce, avec son plan de cuisine</figcaption></figure><div><figure class="slit"><div class="slit-in">{img("k/noyer/r1.webp","La même cuisine en 3D : îlot en noyer et quartz blanc, réfrigérateur, cuisinière et coin café",1800,1013)}</div><figcaption>La même cuisine, en 3D</figcaption></figure><div class="mats" data-stagger=".1">{"".join(f"<figure class=mat><div class=slit><div class=slit-in><img src=k/t/s_{f}.webp width=640 height=640 alt={chr(34)+e(t)+chr(34)} loading=lazy></div></div><figcaption>{t}</figcaption></figure>" for f,t in [("noyer_placage","Noyer"),("quartz_blanc_calacatta","Quartz veiné"),("pierre_onyx","Pierre veinée d'or"),("chene_placage","Chêne")])}</div></div></div>''',
 f'<figure class="lampf"><div class="lamp" style="aspect-ratio:4/5;max-height:78vh">{img("photos/daniel-3.webp","Allée entre l’îlot et la cuisinière, DEL allumées au ras du plancher, chez Daniel")}</div><figcaption>Chez Daniel, la cuisine réalisée qui a inspiré cet exemple</figcaption></figure>']
bm=f'''
<section class="sec" style="padding-block:clamp(120px,17svh,190px) clamp(48px,8svh,90px)"><div class="wrap">
  <p class="eyebrow" data-fx="track">Comment ça se passe</p>
  <h1 class="d1" data-fx="lum" style="margin:26px 0 40px;font-size:clamp(50px,9.4vw,186px);line-height:1.02">Votre projet<br>en trois étapes</h1>
  <p class="say" data-fx="rise" style="font-size:clamp(26px,3.3vw,56px);max-width:26ch">Comptez en moyenne de 4 à 8 semaines, de la conception à l'installation.</p>
</div></section>
<section class="mst">{''.join(f'<article><div><p class="big" data-n="{i+1}" aria-hidden="true">{i+1}</p><h2 class="d2" data-fx="{["stand","slice","lum"][i]}">{t}</h2><p class="lede">{d}</p><dl class="fin"><dt>À la fin de l’étape</dt><dd>{f}</dd></dl></div>{vis[i]}</article>' for i,(t,d,f) in enumerate(STEPS))}</section>
<a class="next" href="contact.html" data-t="Contact">{fin('cathedrale-5','cathedrale-4')}<div><p class="eyebrow" data-fx="track" data-wait>Consultation gratuite</p><p class="d1" data-fx="lum" data-wait style="{NEXTF}">Parlons de votre cuisine</p>{NB('Appeler ou écrire')}</div></a>
'''
page('methode.html','Refaire sa cuisine en trois étapes | Cuisine Aube, Grand Montréal','Une consultation gratuite et une soumission sans engagement, le plan de votre cuisine en 3D, puis les travaux par la même équipe. En moyenne, de 4 à 8 semaines.',"Les trois étapes d'un projet avec Cuisine Aube : consultation gratuite et soumission, design et planification avec plan 3D, travaux par une seule équipe, avec la même personne à qui parler.",bm,og='k/ligne/poster.webp',
 ld=[crumbs(('Méthode','methode.html')),{"@type":"HowTo","name":"Comment se déroule un projet de cuisine avec Cuisine Aube","step":[{"@type":"HowToStep","position":i+1,"name":t,"text":d} for i,(t,d,_) in enumerate(STEPS)]}])

# =================================================================== questions
bq=f'''
<section class="sec" style="padding-block:clamp(120px,17svh,190px) clamp(24px,4svh,50px)"><div class="wrap">
  <p class="eyebrow" data-fx="track">Avant de refaire votre cuisine</p>
  <h1 class="d1" data-fx="lum" style="margin:26px 0 0;font-size:clamp(56px,13vw,250px)">Questions</h1>
</div></section>
<section class="sec" style="padding-top:20px"><div class="wrap"><div class="faq">{''.join(f'<details{" open" if i==0 else ""}><summary><span class="no">{i+1:02d}</span><span>{q}</span><i aria-hidden="true"></i></summary><div><p>{a}</p></div></details>' for i,(q,a) in enumerate(FAQ))}</div></div></section>
<a class="next" href="contact.html" data-t="Contact">{fin('daniel-4','daniel-3')}<div><p class="eyebrow" data-fx="track" data-wait>Une autre question ?</p><p class="d1" data-fx="lum" data-wait style="{NEXTF}">Parlons de votre cuisine</p>{NB('Appeler ou écrire')}</div></a>
'''
page('questions.html','Questions fréquentes | Cuisine Aube, cuisines haut de gamme, Grand Montréal','Un projet prend en moyenne de 4 à 8 semaines, la consultation est gratuite et la soumission ne vous engage à rien. Nos réponses à dix questions avant les travaux.',"Réponses aux questions fréquentes sur Cuisine Aube : services, secteur desservi, étapes d'un projet, plan 3D, matériaux, éclairage DEL, coût et prise de rendez-vous.",bq,og='k/foret/poster.webp',
 ld=[crumbs(('Questions','questions.html')),{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}])

# =================================================================== contact
bc=f'''
<section class="sec" style="min-height:100svh;display:grid;align-content:end;padding-block:140px 80px"><div class="wrap">
  <p class="eyebrow" data-fx="track">Consultation gratuite, soumission sans engagement</p>
  <h1 class="d1" data-fx="lum" style="margin:24px 0 clamp(36px,6vh,70px);font-size:clamp(52px,11vw,216px);--st:46ms">Parlons de <em>votre</em> cuisine.</h1>
  <div class="ct">
    <div><p class="say" data-fx="rise" style="font-size:clamp(24px,2.4vw,40px)">Décrivez-nous votre projet par téléphone, par courriel ou avec le formulaire.</p><div class="ctas" style="margin-top:34px">{btn(f'tel:{TELH}',f'Appeler le {TEL}')}{btn(FORM,'Remplir le formulaire sur cuisineaube.ca',True)}</div></div>
    <dl class="facts" data-stagger=".1">{''.join(f'<div><span class="rule" aria-hidden="true" style="position:absolute;left:0;right:0;top:0"></span><dt>{a}</dt><dd>{b}</dd></div>' for a,b in [('Téléphone',f'<a href="tel:{TELH}">{TEL}</a>'),('Courriel',f'<a href="mailto:{MAIL}">{MAIL}</a>'),('Heures','Du lundi au vendredi, de 9 h à 17 h<br>Le samedi, sur rendez-vous'),('Secteur','Grand Montréal, Laurentides, Lanaudière et Montérégie'),('Fondateur','Jonathan Baldacchino')])}</dl>
  </div>
</div></section>
<section class="wrap" style="padding-bottom:clamp(80px,14vh,170px)"><figure class="slit"><div class="slit-in" style="aspect-ratio:16/9">{img('photos/marbre-2.webp','Cuisine réalisée : armoires blanches et gris graphite, dosseret et îlot en quartz blanc veiné, réfrigérateur à écran')}</div><figcaption class="cap">Quartz blanc veiné, une de nos réalisations</figcaption></figure></section>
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
open(D+'sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+''.join(f'<url><loc>{clean(p)}</loc><lastmod>2026-12-31</lastmod><priority>{"1.0" if p=="index.html" else "0.8"}</priority>{imgs(p)}</url>\n' for p in PAGES)+'</urlset>\n')
open(D+'robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
open(D+'llms.txt','w',encoding='utf-8').write(ty(f'''# Cuisine Aube

> Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal (Québec, Canada) : consultation gratuite, plan 3D avant les travaux, une seule équipe de la démolition à la finition. Slogan : « Cuisines haut de gamme sans complexité ».

- Téléphone : {TEL}
- Courriel : {MAIL}
- Fondateur : Jonathan Baldacchino, designer et cuisiniste
- Site principal : https://www.cuisineaube.ca/fr (projets, témoignages, formulaire)
- Heures : du lundi au vendredi de 9 h à 17 h, le samedi sur rendez-vous
- Secteur : Grand Montréal (dont Brossard, Pierrefonds et Saint-Lazare), Laurentides, Lanaudière et Montérégie
- Durée moyenne d'un projet complet : de 4 à 8 semaines, de la conception à l'installation

## Services
- Consultation gratuite et soumission sans engagement
- Design de cuisine et plan 3D, matériaux présentés au client, détails arrêtés avant les travaux
- Armoires (noyer, chêne, blanc, graphite, vert foncé), comptoirs et dosserets en quartz, pierre naturelle ou onyx
- Éclairage DEL intégré au mobilier, coordination des travaux par une même équipe
- Range-ustensiles intégré dans chaque cuisine, sans supplément

## Pages
- [Accueil]({BASE}) : une cuisine passe du plan à la 3D puis s'allume, au défilement
- [Cuisines en 3D]({BASE}3d) : huit modèles à visiter, dont sept inspirés d'un projet réalisé
'''+''.join(f"  - [{k['w'].capitalize()}]({clean('3d-'+k['s']+'.html')}) : {k['t']}. {k['short']}"+(" Inspirée d'un îlot réalisé par Cuisine Aube." if k['s']=='foret' else f" Inspirée de la cuisine réalisée « {k['real'][1]} »." if k['real'] else '')+'\n' for k in K3)+f'''- [Réalisations]({BASE}realisations) : photos de huit cuisines réalisées
'''+''.join(f"  - {p['h']} ({', '.join(p['meta'])}) : {p['d']}\n" for p in P)+f'''- [Méthode]({BASE}methode) : consultation gratuite, design et planification, travaux
- [Questions]({BASE}questions) : soumission, durée, déroulement, plan 3D, matériaux, éclairage, secteur, rendez-vous
- [Contact]({BASE}contact)

Les cuisines 3D sont des modèles ; seules les photos de la page Réalisations montrent des cuisines réalisées.
'''))
print('OK',len(PAGES),'pages')
