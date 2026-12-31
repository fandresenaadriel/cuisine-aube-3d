# -*- coding: utf-8 -*-
"""Retouches des modèles 3D de la visite (les fichiers Blender ne sont pas touchés) :
pierres raccordables (pierres.py), appareil flottant retiré (Clair), coin de quartz complété (Quartz), tuyaux sans évier cachés (Ligne)."""
import json,base64,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
MARGE=dict(arche=2.6)   # marge en texels de la carte de lumière, 1 ailleurs ; les portes à cadre d'Arche sont très étroites sur la carte
O='/home/claude/work/k_orig/'; D='/home/claude/work/dist/k/'
TS=dict(quartz_blanc_veine=2.0,quartz_noir_veine=2.0,quartz_blanc=2.4,pierre_onyx=1.9)
def b64(a): return base64.b64encode(a.tobytes()).decode()
for k in ('arche','noyer','onyx','quartz','foret','ligne','chene','clair'):
    s=open(O+k+'/model.js',encoding='utf8').read(); a,b=s.index('{'),s.rindex('}')+1; M=json.loads(s[a:b]); n=M['nv']; note=[]
    for g in M['g']:
        if g.get('t') in TS: g['rep']=1; g['ts']=TS[g['t']]; note.append(g['t'])
    def cache(i): M['objs'][i][10]=9; M['objs'][i][11]=10
    if k=='clair': cache(132); note.append('appareil caché')
    if k=='ligne':
        for i in range(131,145): cache(i)
        note.append('tuyaux cachés')
    if k=='onyx':                                                # la vitre passe devant les planches du mur
        p=np.frombuffer(base64.b64decode(M['V']['p']),np.uint16).reshape(3,n).copy(); o=np.frombuffer(base64.b64decode(M['V']['o']),np.uint16); p[1,o==86]=round((-.026-M['lo'][1])/M['sp'][1]*65535); M['V']['p']=b64(p); note.append('vitre avancée')
    if k=='quartz':
        p=np.frombuffer(base64.b64decode(M['V']['p']),np.uint16).reshape(3,n).copy(); o=np.frombuffer(base64.b64decode(M['V']['o']),np.uint16); u=np.frombuffer(base64.b64decode(M['V']['u']),np.int16).reshape(2,n).copy(); nn=np.frombuffer(base64.b64decode(M['V']['n']),np.int8).reshape(3,n); lo,sp=np.array(M['lo']),np.array(M['sp']); P=lo[:,None]+p/65535*sp[:,None]
        def allonge(ob,y0,y1):
            v=o==ob; e=v&(np.abs(P[1]-y0)<.004); print(ob,int(v.sum()),int(e.sum()))
            for f in range(3):                                   # chaque face garde l'échelle de sa pierre
                for sg in (-1,1):
                    q=v&(np.abs(nn[f])>100)&(np.sign(nn[f])==sg)
                    if f==1 or q.sum()<3: continue
                    for c in (0,1):
                        A=np.c_[P[:,q].T,np.ones(q.sum())]; w=np.linalg.lstsq(A,u[c,q].astype(float),rcond=None)[0]; m=q&e; u[c,m]=np.round(u[c,m]+w[1]*(y1-y0)).astype(np.int16)
            p[1,e]=round((y1-lo[1])/sp[1]*65535)
        allonge(119,4.38,4.98); allonge(318,4.375,5.0); M['V']['p']=b64(p); M['V']['u']=b64(u); note.append('coin complété')
    if k=='noyer':                                               # la suspension s'efface avec le plafond, sinon elle flotte
        M['floor']=[0,-.6,5.2,5.0]                                # la pièce entre ses murs : vu de dehors, rien ne dépasse
        for i in range(379,383): M['objs'][i][13]=1
        note.append('suspension liée au plafond')
    # chaque face garde un demi-texel de marge dans la carte de lumière : elle ne prend plus l'ombre de sa voisine
    l=np.frombuffer(base64.b64decode(M['V']['l']),np.uint16).reshape(2,n).astype(np.float64); ix=np.frombuffer(base64.b64decode(M['V']['i']),np.uint32 if M.get('big') else np.uint16).reshape(-1,3); f=np.concatenate([ix[g['a']//3:(g['a']+g['c'])//3] for g in M['g'] if g['p']==2]); T=65535/1280
    C=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)); _,lab=connected_components(C,directed=False); used=np.zeros(n,bool); used[f.ravel()]=1
    for c in (0,1):
        lo=np.full(lab.max()+1,1e9); hi=np.full(lab.max()+1,-1e9); np.minimum.at(lo,lab[used],l[c,used]); np.maximum.at(hi,lab[used],l[c,used]); w=(hi-lo)[lab]; ins=np.minimum(MARGE.get(k,1.)*T,.34*w); m=used&(w>0); l[c,m]=lo[lab][m]+ins[m]+(l[c,m]-lo[lab][m])*(w[m]-2*ins[m])/w[m]
    M['V']['l']=b64(np.clip(np.round(l),0,65535).astype(np.uint16))
    # le mur qui dépasse d'un toit en pente n'est pas dessiné (Arche, Quartz)
    p=np.frombuffer(base64.b64decode(M['V']['p']),np.uint16).reshape(3,n); P=np.array(M['lo'])[:,None]+p/65535*np.array(M['sp'])[:,None]; R=set()
    for g in M['g']:
        if g['p']==1 and 'plafond' in (g.get('n') or '').lower():
            for t in ix[g['a']//3:(g['a']+g['c'])//3]:
                q=np.cross(P[:,t[1]]-P[:,t[0]],P[:,t[2]]-P[:,t[0]]); h=np.linalg.norm(q)
                if h>1e-9: q=q/h*(1 if q[2]>0 else -1); R.add((round(float(q[0]),3)+0.,round(float(q[1]),3)+0.,round(float(q[2]),3),round(float(-q@P[:,t[0]]),2)))
    R=[r for r in R if r[2]<.995]
    if R: M['roof']=[list(r) for r in R]; note.append(f'toit {R}')
    open(D+k+'/model.js','w',encoding='utf8').write(s[:a]+json.dumps(M,ensure_ascii=False,separators=(',',':'))+s[b:]); print(k,note)
from PIL import Image
for n in ('pierre_onyx','quartz_noir_veine','quartz_blanc'):       # les échantillons « Les matériaux de cette cuisine »
    im=Image.open(D+f't/{n}.webp').convert('RGB'); x,y={'pierre_onyx':(300,120),'quartz_noir_veine':(20,20),'quartz_blanc':(200,0)}[n]; im.crop((x,y,x+640,y+640)).save(D+f't/s_{n}.webp',quality=86,method=6)
