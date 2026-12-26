# fusionne les mesures des rendus et les réglages éditoriaux ; fabrique les affiches
import json, os, sys, numpy as np, cv2
sys.path.insert(0,'/home/claude/work/b3d'); sys.path.insert(0,'/home/claude/work/src')
from grade import agx; from kitchens import K; from content import K3
D='/home/claude/work/dist/k/'; FX=json.load(open('/home/claude/work/b3d/focus.json'))
#        texte : z = distance (m) du plan des lettres, w = largeur (part de l'image), x,y = centre ; poids des lumières ; exposition ; avancée de la caméra
S={
 'arche': dict(t=dict(z=5.35,w=.60,x=.50,y=.47,ym=.45),w=dict(cafe=.55,susp=1.5,haut=.5,jour=.07),exp=.62,dolly=.95),
 'noyer': dict(t=dict(z=4.5,w=.46,x=.585,y=.40,ym=.40),w=dict(sol=1.0,cafe=.55,haut=.55,susp=.55,jour=.10),exp=.62,dolly=.7),
 'onyx':  dict(t=dict(z=5.2,w=.52,x=.50,y=.46,ym=.44),w=dict(onyx=1.0,haut=.6,susp=.8,jour=.16),exp=.6,dolly=1.0,sat=.9),
 'quartz':dict(t=dict(z=5.2,w=.52,x=.49,y=.43,ym=.42),w=dict(sol=.9,susp=1.3,haut=.55,jour=.07),exp=.62,dolly=1.0),
 'foret': dict(t=dict(z=4.45,w=.58,x=.46,y=.42,ym=.41),w=dict(haut=.8,susp=.9,jour=.35),exp=.8,dolly=1.1),
 'ligne': dict(t=dict(z=4.65,w=.60,x=.49,y=.46,ym=.45),w=dict(sol=1.3,cafe=.75,susp=1.6,haut=.32,jour=.055),exp=.6,dolly=1.0),
 'chene': dict(t=dict(z=3.7,w=.5,x=.545,y=.435,ym=.42),w=dict(cafe=.8,gauche=.7,haut=.6,jour=.12),exp=.57,dolly=.6),
 'clair': dict(t=dict(z=3.9,w=.52,x=.42,y=.40,ym=.40),w=dict(gauche=.7,haut=.7,jour=.13),exp=.53,dolly=.6),
}
W={k['s']:k['w'] for k in K3}; out={}
for k in [x['s'] for x in K3]:
    s=S[k]; p=D+k+'/hero.json'; gid=[g for g,_ in K[k]['groups']]
    if os.path.exists(p):
        h=json.load(open(p)); 
        for g in h['groups']: g['w']=s['w'].get(g['id'],1); g.pop('mean',None)
        # du bas vers le haut : le sol d'abord, le jour en dernier (ordre des groupes = ordre d'allumage)
        out[k]=dict(word=W[k],t=s['t'],exp=s['exp'],dolly=s['dolly'],sat=s.get('sat',1),fx=.5,**h)
        L=np.load(f'/home/claude/work/b3d/hero/{k}_wide/raw.npz'); a=sum(L[g].astype(np.float32)*s['w'].get(g,1) for g in gid)
        cv2.imwrite(D+k+'/poster.webp',(agx(a,s['exp'],1.16,s.get('sat',1))*255+.5).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,86])
    else:
        os.makedirs(D+k,exist_ok=True); out[k]=dict(word=W[k],t=s['t'],exp=s['exp'],dolly=s['dolly'],groups=[dict(id=g,r=1,w=s['w'].get(g,1)) for g in gid],near=1,far=8,tan=.4,asp=1.7778,m=[.2,.45],todo=1)
        cv2.imwrite(D+k+'/poster.webp',cv2.resize(cv2.imread(f'/home/claude/work/b3d/hero/big_{k}.jpg'),(1920,1080)),[cv2.IMWRITE_WEBP_QUALITY,80])
for k in out: cv2.imwrite(D+k+'/thumb.webp',cv2.resize(cv2.imread(D+k+'/poster.webp'),(960,540),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
json.dump(out,open('/home/claude/work/src/kdata.json','w'),ensure_ascii=False); print({k:('todo' if 'todo' in v else 'ok') for k,v in out.items()})
