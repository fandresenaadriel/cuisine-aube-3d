# le plan d'exemple de la page Méthode : la pièce vide (piece.svg) puis la même pièce meublée (plan.svg), tracées d'après le modèle Noyer.
# mesures en mètres dans le modèle, en pieds et pouces sur le dessin
import json
s=open('/home/claude/work/dist/k/noyer/model.js',encoding='utf8').read(); P=json.loads(s[s.index('{'):s.rindex('}')+1])['plan']
X0,Y0,X1,Y1=0,-.6,5.2,5.0; S=130; L,T=84,62; W=round((X1-X0)*S)+L+26; H=round((Y1-Y0)*S)+T+26; e=18   # e : épaisseur du mur
x=lambda v:round(L+(v-X0)*S,1); y=lambda v:round(T+(Y1-v)*S,1); INK,BR='#F2EEE7','#E3CDA6'; n=0; out=[]
def pp(v): t=round(v/.0254); return f'{t//12} pi {t%12} po'
def add(s): global n; n+=1; out.append(s.replace('<',f'<',1).replace(' ',f' style="--i:{n}" ',1))
def line(a,b,c,d,col=INK,w=1.4,k=''): add(f'<line pathLength="1" x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{col}" stroke-width="{w}"{k}/>')
def rect(q,col=INK,w=1.4,r=0): a,b,c,d=q; add(f'<rect pathLength="1" x="{x(a)}" y="{y(d)}" width="{round((c-a)*S,1)}" height="{round((d-b)*S,1)}" fill="none" stroke="{col}" stroke-width="{w}"{f" rx={chr(34)}{r}{chr(34)}" if r else ""}/>')
def path(d,col=BR,w=1.4): add(f'<path pathLength="1" d="{d}" fill="none" stroke="{col}" stroke-width="{w}"/>')
def circ(cx,cy,r,col=BR,w=1): add(f'<circle pathLength="1" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}"/>')
def text(a,b,t,cls='cote',rot=0,anc='middle',col=BR): add(f'<text class="{cls}" x="{a}" y="{b}" text-anchor="{anc}" font-size="21" font-family="Plus Jakarta Sans, Arial, sans-serif" fill="{col}"{f" transform={chr(34)}rotate({rot} {a} {b}){chr(34)}" if rot else ""}>{t}</text>')
DOOR=(.62,1.42); WIN=(3.5,4.42)          # porte dans le mur du fond, fenêtre dans le mur de droite, au-dessus de l'évier
def room():
    A,B,C,D=x(X0),y(Y1),x(X1),y(Y0)
    for o,w in((e,2.4),(0,1.4)):
        a,b,c,d=A-o,B-o,C+o,D+o; line(a,b,x(DOOR[0]),b,w=w); line(x(DOOR[1]),b,c,b,w=w); line(c,b,c,y(WIN[1]),w=w); line(c,y(WIN[0]),c,d,w=w); line(c,d,a,d,w=w); line(a,d,a,b,w=w)
    for v in DOOR: line(x(v),B-e,x(v),B)
    for v in WIN: line(C,y(v),C+e,y(v))
    line(C+6,y(WIN[1]),C+6,y(WIN[0]),BR,1.2); line(C+12,y(WIN[1]),C+12,y(WIN[0]),BR,1.2)
    r=(DOOR[1]-DOOR[0])*S; line(x(DOOR[0]),B,x(DOOR[0]),round(B+r,1),BR,1.6); path(f'M{x(DOOR[0])} {round(B+r,1)}A{r:.1f} {r:.1f} 0 0 0 {x(DOOR[1])} {B}','rgba(227,205,166,.55)',1)
    k=T-e-14; line(A,k,C,k,BR,1); [line(v,k-6,v,k+6,BR,1) for v in(A,C)]; text((A+C)/2,k-10,pp(X1-X0)); k=L-e-14; line(k,B,k,D,BR,1); [line(k-6,v,k+6,v,BR,1) for v in(B,D)]; text(k-10,(B+D)/2,pp(Y1-Y0),rot=-90)
def svg(lab): return f'<svg class="plan draw" viewBox="0 0 {W} {H}" role="img" aria-label="{lab}">'+''.join(out)+'</svg>'
room(); open('piece.svg','w',encoding='utf8').write(svg(f'La pièce vide, vue du dessus : quatre murs, une porte, une fenêtre, {pp(X1-X0)} sur {pp(Y1-Y0)}'))
n=0; out=[]; room()
rect((1.68,4.3,2.67,5.0)); line(x(2.175),y(5.0),x(2.175),y(4.3),w=1)                                             # réfrigérateur
rect((2.7,4.38,3.15,5.0)); rect((3.91,4.38,4.6,5.0)); rect((4.6,4.38,5.2,5.0)); rect((4.6,3.54,5.2,4.38))        # comptoir du fond, coin, évier
rect((4.6,2.92,5.2,3.54)); rect((4.6,2.32,5.2,2.92)); rect((4.6,1.7,5.2,2.32))                                   # mur de droite
rect((3.15,4.34,3.91,5.0),BR,1.6); [circ(x(a),y(b),12) for a in(3.36,3.7) for b in(4.54,4.8)]                    # cuisinière
rect((4.7,3.66,5.08,4.26),BR,1.4,8); circ(x(4.89),y(3.96),4.5); line(x(5.14),y(3.96),x(4.96),y(3.96),BR,2)       # cuve et robinet
rect((0,.72,.62,2.9)); line(x(0),y(1.67),x(.62),y(1.67)); rect((.12,.86,.45,1.2),BR,1)                           # coin café
rect((2.3,.96,3.3,3.34),INK,2); line(x(2.68),y(.96),x(2.68),y(3.34),w=1); [line(x(2.68),y(v),x(3.3),y(v),w=1) for v in(1.62,2.2,2.7)]   # îlot et ses tiroirs
for v in(1.45,2.15,2.85): rect((1.78,v-.22,2.2,v+.22),BR,1.2,6)                                                   # tabourets
text(x(2.175),y(4.06),'Réfrigérateur','nom',col=INK); text(x(3.53),y(4.06),'Cuisinière','nom',col=INK); text(x(4.52),y(3.66),'Évier','nom',anc='end',col=INK); text(x(.37),y(2.3),'Coin café','nom',rot=-90,col=INK); text(x(2.8),y(3.5),'Îlot','nom',col=INK)
k=x(3.52); line(k,y(.96),k,y(3.34),BR,1); [line(k-6,y(v),k+6,y(v),BR,1) for v in(.96,3.34)]; text(k+24,y(2.15),pp(2.38),rot=-90)
open('plan.svg','w',encoding='utf8').write(svg(f'Exemple de plan, vu du dessus : réfrigérateur, cuisinière et évier en L, coin café sur le mur de gauche, îlot de {pp(2.38)} avec trois places'))
print(W,H,pp(X1-X0),pp(Y1-Y0),pp(2.38))
