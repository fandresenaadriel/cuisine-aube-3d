# le plan de la cuisine LIGNE, relevé dans le modèle : un trait par meuble, dessiné au défilement
import numpy as np, json, re
d=np.load('/home/claude/work/b3d/k3d/ligne/geo.npz'); m=json.load(open('/home/claude/work/b3d/k3d/ligne/meta.json')); P,O=d['P'],d['OBJ']; N=m['names']; G={}
for i,n in enumerate(N):
    k=re.match(r'^(Bas_\d+|Ilot_k\d+|Colonne_(?:cafe|\d+)|Haut_\d+|Ilot_plan|Ilot_cascade_[gd]|Plan_\w+|Suspension_\d+_abat|Cuisiniere)',n)
    if not k or 'LED' in n: continue
    p=P[O==i].reshape(-1,3)[:,:2]; a,b=G.get(k.group(1),(np.array([9e9]*2),np.array([-9e9]*2))); G[k.group(1)]=(np.minimum(a,p.min(0)),np.maximum(b,p.max(0)))
S=150; W,H=5.2,4.4; ox,oy=90,70; X=lambda x:ox+x*S; Y=lambda y:oy+(H-y)*S; o=[]; i=0
def rect(a,b,c='#F2EEE7',w=1.4,x='',f='none'):
    global i; i+=1; return f'<rect style="--i:{i}" pathLength="1" x="{X(a[0]):.1f}" y="{Y(b[1]):.1f}" width="{(b[0]-a[0])*S:.1f}" height="{(b[1]-a[1])*S:.1f}" fill="{f}" stroke="{c}" stroke-width="{w}" {x}/>'
o.append(rect((-.12,-.12),(W+.12,H+.12),'#F2EEE7',2.4)); o.append(rect((0,0),(W,H),'#F2EEE7',1.2))
for k in sorted(G):
    a,b=G[k]
    if k.startswith('Haut'): o.append(rect(a,b,'rgba(242,238,231,.42)',1))
    elif k.startswith('Suspension'): i+=1; o.append(f'<circle style="--i:{i}" pathLength="1" cx="{X((a[0]+b[0])/2):.1f}" cy="{Y((a[1]+b[1])/2):.1f}" r="{(b[0]-a[0])/2*S:.1f}" fill="none" stroke="#FFD9A8" stroke-width="1.6"/>')
    elif k=='Ilot_plan': o.append(rect(a,b,'#FFD9A8',2))
    elif k=='Cuisiniere':
        o.append(rect(a,b,'#E3CDA6',1.6)); c=((a+b)/2)
        for dx,dy in((-.16,-.13),(.16,-.13),(-.16,.13),(.16,.13)): i+=1; o.append(f'<circle style="--i:{i}" pathLength="1" cx="{X(c[0]+dx):.1f}" cy="{Y(c[1]+dy):.1f}" r="13" fill="none" stroke="#E3CDA6" stroke-width="1"/>')
    else: o.append(rect(a,b))
def cote(x1,y1,x2,y2,t,v=False):
    global i; i+=1; tx,ty=(x1+x2)/2,(y1+y2)/2
    r=f' transform="rotate(-90 {tx-10:.0f} {ty:.0f})"' if v else ''
    return f'<line style="--i:{i}" pathLength="1" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#BC9865" stroke-width="1"/><text style="--i:{i}" x="{tx-10 if v else tx:.0f}" y="{ty if v else ty-9:.0f}" text-anchor="middle" font-size="21" font-family="Plus Jakarta Sans, Arial, sans-serif" fill="#E3CDA6"{r}>{t}</text>'
a,b=G['Ilot_plan']; o.append(cote(X(0),34,X(W),34,'17 pi 1 po')); o.append(cote(48,Y(0),48,Y(H),'14 pi 5 po',True)); o.append(cote(round(X(a[0])),round(Y(a[1])+34),round(X(b[0])),round(Y(a[1])+34),'7 pi 7 po'))
open('/home/claude/work/src/plan.svg','w').write(f'<svg class="plan draw" viewBox="0 0 {W*S+ox+60:.0f} {H*S+oy+50:.0f}" role="img" aria-label="Plan de la cuisine Ligne vu de dessus : un mur d’armoires de 17 pi 1 po et un îlot de 7 pi 7 po">{"".join(o)}</svg>'); print(len(o),sorted(G))
