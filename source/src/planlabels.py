# -*- coding: utf-8 -*-
"""Refait les étiquettes des cinq plans vus de dessus : accents, pieds et pouces, police du site.
Les rendus d'origine portent du texte sans accents, en partie caché par les suspensions ; on l'efface puis on réécrit.
Lit k/<s>/r3.webp (ou r3c.webp, corrigé par repare.py) dans ORIG et écrit dans dist.
Sur téléphone, une deuxième version : les mots en grand sur le plancher, un trait vers chaque meuble."""
import cv2, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
ORIG=os.environ.get('ORIG','/home/claude/work/plans_orig/'); D='/home/claude/work/dist/'; F=lambda w,s: ImageFont.truetype(f'/home/claude/work/scratch/pjs{w}.ttf',s)
CREAM=(244,239,230); INK=(38,30,22); BRASS=(214,182,128)
# effacer : boîtes (x0,y0,x1,y1) ; écrire : (texte, x, y, couleur, rotation, taille)
P={
 'arche':dict(wall=19,clone=[((512,140,618,179),(394,140,500,179),0)],rub=[(640,236,724,272),(940,150,1036,188),(1204,150,1264,188),(700,606,800,644)],
   txt=[('Niche en arche',443,150,CREAM,0,20),('Coin café',681,254,INK,0,20),('Cuisinière',987,168,CREAM,0,20),('Réfrigérateur',1233,196,CREAM,0,18),('Îlot',750,625,INK,0,20)],
   box=(92,124,1408,1043),dim=('28 pi 3 po','19 pi 8 po')),
 'quartz':dict(rub=[(506,192,586,226),(200,724,236,794),(1276,472,1306,596),(1276,800,1306,910),(634,684,668,816)],
   txt=[('Évier',546,209,INK,0,24),('Réfrigérateur',212,758,CREAM,90,22),('Cuisinière',1322,534,CREAM,90,22),('Rangement',1268,855,INK,90,22),('Îlot',590,770,INK,90,24)],
   box=(135,136,1365,1364),dim=('16 pi 5 po','16 pi 5 po')),
 'ligne':dict(clone=[('lamp',558,792,702,792,46)],rub=[(908,280,1036,320),(630,766,784,822)],
   txt=[('Cuisinière',972,298,CREAM,0,24),('Coin café',232,298,CREAM,0,22),('Îlot',700,850,INK,0,24)],
   box=(131,226,1368,1274),dim=('17 pi 1 po','14 pi 5 po')),
 'chene':dict(ring=(915,546,41),fin=[(906,488,942,503),(937,523,944,540),(908,588,934,600)],rub=[(370,224,444,260),(676,224,808,262),(860,226,912,250),(918,226,984,250),(906,392,942,596),(196,944,232,1064)],
   txt=[('Évier',406,262,INK,0,24),('Cuisinière',742,240,CREAM,0,24),('Coin café',214,1004,CREAM,90,24),('Péninsule',884,430,INK,90,24)],
   box=(140,165,1360,1335),dim=('15 pi 9 po','15 pi 1 po')),
 'clair':dict(dark=(924,520,66),fin=[(908,452,940,470),(912,562,938,582),(902,574,934,594)],rub=[(524,222,600,262),(200,536,232,662),(906,392,942,596)],
   txt=[('Évier',560,262,INK,0,24),('Cuisinière',186,598,CREAM,90,24),('Péninsule',925,392,INK,90,24)],
   box=(140,165,1360,1335),dim=('15 pi 9 po','15 pi 1 po')),
}
# téléphone : (texte, x, y, trait vers (x, y) ou rien)
M={
 'arche':[('Niche en arche',420,300,(443,186)),('Coin café',690,376,(681,206)),('Cuisinière',980,308,(987,238)),('Réfrigérateur',1206,376,(1233,240)),('Îlot',750,650,None)],
 'quartz':[('Évier',546,356,(546,268)),('Cuisinière',980,532,(1196,532)),('Rangement',980,860,(1212,860)),('Réfrigérateur',400,1050,(236,880)),('Îlot',652,1050,None)],
 'ligne':[('Coin café',262,480,(244,378)),('Cuisinière',970,480,(970,398)),('Îlot',700,972,None)],
 'chene':[('Évier',406,400,(406,316)),('Cuisinière',690,424,(738,352)),('Péninsule',684,640,(836,640)),('Coin café',446,850,(296,850))],
 'clair':[('Évier',560,400,(560,316)),('Cuisinière',462,556,(312,556)),('Péninsule',684,672,(836,672))],
}
def run(s,q,mob=False):
    src=f'{ORIG}k/{s}/r3c.webp'; src=src if os.path.exists(src) else f'{ORIG}k/{s}/r3.webp'
    im=cv2.cvtColor(np.array(Image.open(src).convert('RGB')),cv2.COLOR_RGB2BGR); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); H,W=g.shape
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in q['rub']: m[y0:y1,x0:x1]=(bh[y0:y1,x0:x1]>9).astype(np.uint8)*255
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    if 'ring' in q:   # le tour de l'objet posé sur la péninsule reste intact
        cx,cy,r=q['ring']; R=r+8; o=im[cy-R:cy+R,cx-R:cx+R].copy(); rt=np.rot90(o).copy(); yy,xx=np.mgrid[-R:R,-R:R]; dd=np.hypot(xx,yy); w=(np.clip((22-np.abs(xx-8))/4,0,1)*np.clip((R-2-dd)/3,0,1)*np.clip((dd-14)/5,0,1))[...,None]; im[cy-R:cy+R,cx-R:cx+R]=(rt*w+o*(1-w)).astype(np.uint8); m[cy-R:cy+R,cx-R:cx+R][dd<R]=0; k=im[cy-16:cy+16,cx-10:cx+28]; mk=(cv2.cvtColor(k,cv2.COLOR_BGR2GRAY)<34).astype(np.uint8)*255; im[cy-16:cy+16,cx-10:cx+28]=cv2.inpaint(k,cv2.dilate(mk,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA)
    if 'dark' in q:   # sur la plante, seuls les traits noirs du texte partent
        cx,cy,r=q['dark']; yy,xx=np.mgrid[0:H,0:W]; dd=np.hypot(xx-cx,yy-cy)<r; tx=np.zeros((H,W),np.uint8)
        for a0,b0,a1,b1 in q['rub']: tx[b0:b1,a0:a1]=(g[b0:b1,a0:a1]<q.get('lim',52)).astype(np.uint8)*255
        tx=cv2.dilate(tx,np.ones((3,3),np.uint8)); m[dd]=tx[dd]
    im=cv2.inpaint(im,m,6,cv2.INPAINT_TELEA)
    if 'fin' in q:
        z=np.zeros((H,W),np.uint8)
        for a0,b0,a1,b1 in q['fin']: z[b0:b1,a0:a1]=255
        im=cv2.inpaint(im,z,5,cv2.INPAINT_TELEA)
    for c in q.get('clone',[]):
        if c[0]=='lamp':
            _,ax,ay,bx,by,r=c; best=(1e18,0,0); src=im[ay-r:ay+r,ax-r:ax+r].copy(); yy,xx=np.mgrid[-r:r,-r:r]; w=np.clip((r-3-np.hypot(xx,yy))/5,0,1)[...,None]; ring=(np.hypot(xx,yy)<r-4)&(np.hypot(xx,yy)>r-26)
            for dy in range(-6,7):
                for dx in range(-6,7):
                    t=im[by+dy-r:by+dy+r,bx+dx-r:bx+dx+r]; e=np.abs(t.astype(float)-src)[ring].mean()
                    if e<best[0]: best=(e,dx,dy)
            _,dx,dy=best; t=im[by+dy-r:by+dy+r,bx+dx-r:bx+dx+r]; im[by+dy-r:by+dy+r,bx+dx-r:bx+dx+r]=(src*w+t*(1-w)).astype(np.uint8)
        else:
            (a0,b0,a1,b1),(c0,d0,c1,d1),_=c; src=im[b0:b1,a0:a1].astype(float); t=im[d0:d1,c0:c1].astype(float); n=c1-c0; w=np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/10,0,1)[None,:,None]; im[d0:d1,c0:c1]=(src*w+t*(1-w)).astype(np.uint8)
    # les cotes, hors des murs : fond uni, puis lignes et chiffres lisibles
    x0,y0,x1,y1=q['box']; wall=q.get('wall',30); bg=np.median(im[4:20,4:200].reshape(-1,3),0)
    L=max(0,x0-wall-2); out=im.astype(np.float32)
    band=np.zeros((H,W),bool); band[:, :L]=True; band[min(H,y1+wall+2):, :]=True
    d=np.abs(out-bg).max(2)>5; mm=(band&d).astype(np.uint8)*255; mm=cv2.dilate(mm,np.ones((5,5),np.uint8)); mm[~band]=0; im=cv2.inpaint(im,mm,5,cv2.INPAINT_TELEA)
    p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)); dr=ImageDraw.Draw(p)
    def put(t,x,y,c,rot,sz,w=600):
        f=F(w,sz); bb=dr.textbbox((0,0),t,font=f); tw,th=bb[2]-bb[0]+8,bb[3]-bb[1]+8; T=Image.new('RGBA',(tw,th),c+(0,)); ImageDraw.Draw(T).text((4-bb[0],4-bb[1]),t,font=f,fill=c+(255,)); T=T.rotate(rot,expand=True,resample=Image.BICUBIC); p.paste(T,(round(x-T.width/2),round(y-T.height/2)),T)
    if mob:
        for t,x,y,to in M[s]:
            if to: a=(to[0],to[1]); b=(min(max(to[0],x-40),x+40),y-30) if abs(to[1]-y)>60 else (x+(1 if to[0]>x else -1)*(dr.textlength(t,font=F(600,50))/2+14),y); b=b if abs(to[1]-y)>60 else (b[0],to[1]); dr.line((a,b),fill=INK,width=4); dr.ellipse((a[0]-8,a[1]-8,a[0]+8,a[1]+8),fill=INK)
            put(t,x,y,INK,0,50)
    else:
        for t in q['txt']: put(*t)
    yb=min(H-46,y1+wall+22); xl=max(40,x0-wall-22)
    for a,b in(((x0,yb),(x1,yb)),((xl,y0),(xl,y1))): dr.line((a,b),fill=BRASS,width=2)
    for x in(x0,x1): dr.line(((x,yb-9),(x,yb+9)),fill=BRASS,width=2)
    for y in(y0,y1): dr.line(((xl-9,y),(xl+9,y)),fill=BRASS,width=2)
    def onl(t,x,y,rot):   # le chiffre posé sur la ligne, ligne interrompue
        z=48 if mob else 24; f=F(600,z); bb=dr.textbbox((0,0),t,font=f); w=bb[2]-bb[0]+28; c=tuple(int(v) for v in bg[::-1]); (dr.rectangle((x-w/2,y-4,x+w/2,y+4),fill=c) if not rot else dr.rectangle((x-4,y-w/2,x+4,y+w/2),fill=c)); put(t,x,y,CREAM,rot,z)
    onl(q['dim'][0],(x0+x1)/2,yb,0); onl(q['dim'][1],xl,(y0+y1)/2,90)
    p.resize((1100,round(1100*H/W)),Image.LANCZOS).save(f'{D}k/{s}/r3m.webp',quality=84,method=6) if mob else p.save(f'{D}k/{s}/r3.webp',quality=88,method=6); return p
if __name__=='__main__':
    S=Image.new('RGB',(1840,1860),(255,255,255)); pos={'arche':(0,0,900),'quartz':(920,0,900),'ligne':(0,930,600),'chene':(620,930,600),'clair':(1240,930,600)}
    for s,q in P.items():
        run(s,q); p=run(s,q,True); x,y,w=pos[s]; S.paste(p.resize((w,round(w*p.height/p.width)),Image.LANCZOS),(x,y))
    S.save('/home/claude/work/scratch/plans2.png'); print('ok')
