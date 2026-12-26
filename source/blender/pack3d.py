"""geo + anim + lightmaps -> dist/k/KEY/model.js (base64, gzips well) + lm_*.webp"""
import sys, os, re, json, base64, zlib, numpy as np, cv2
hs=lambda n: zlib.crc32(n.encode())
key=sys.argv[1]; I=f'/home/claude/work/b3d/k3d/{key}/'; O=f'/home/claude/work/dist/k/{key}/'; os.makedirs(O,exist_ok=True)
d=np.load(I+'geo.npz'); u=np.load(I+'uv2.npz'); m=json.load(open(I+'meta.json')); P,N,MAT,OBJ,UV2,PART=d['P'],d['N'],d['MAT'],d['OBJ'],u['UV2'],u['part']; NM=m['names']; MA=m['mats']
NET=re.compile(r'^(Eau_|Evac|Alim|Gaine|Boite_|Boitier|Vanne|Siphon|Tuyau|Cable|Prise_cable)',re.I)
# ---------- time: frames of the original film -> 0..1 of the scroll
BP={'noyer':([1,60,90,145,265,345,405,565],[0,.06,.13,.17,.40,.56,.67,.82]),
    'foret':([1,20,72,95,140,185,250],[0,.06,.20,.27,.46,.62,.82]),
    'std':([1,25,170,265,345,385,412],[0,.06,.24,.45,.63,.74,.82])}
bp=BP.get(key,BP['std'])
if key=='foret': bp=([1,20,72,95,140,185,250],[0,.05,.16,.24,.46,.62,.82])
T=lambda f: float(np.interp(f,bp[0],bp[1]))
objs=[]; fin=np.array([0,0,0,0,1,1,1.0])
# the onyx kitchen was only animated in light: its assembly follows the order used in the other files
def synth(n,c):
    x,y,z=c; o=[(r'^(Mur|Sol|Plafond|Poutre|Lambris|Cadre_Fen|Fenetre|Meneau)',None),(r'^(Plinthe|Caisson_Bas|Ilot_Caisson|Colonne|Frigo$|Etagere_Montant)',(.10,.26)),(r'^(Facade|Cadre\.|Cadre$|Poignee|Tiroir|Four)',(.26,.42)),(r'^(Ilot_Lame)',(.40,.50)),(r'^(Plan_|Quartz_Cascade|Quartz_Plateau|Plaque)',(.50,.60)),(r'^(Credence|Haut|Hotte|Etagere|Frigo_P)',(.58,.70)),(r'^(LED|Suspension|Ampoule)',(.74,.80)),(r'.',(.68,.80))]
    for r,w in o:
        if re.search(r,n): 
            if w is None: return None
            k=(x+1)/7; t=w[0]+(w[1]-w[0])*np.clip(.75*k+.25*(hs(n)%97)/97,0,1); return float(t),float(t+.035)
for i,(n,a) in enumerate(zip(NM,m['anim'])):
    R=np.array([r[1:] for r in a['k']],float); f=np.array([r[0] for r in a['k']],float); pv=m['pivots'][i]; net=1 if NET.match(n) else 0
    if key=='onyx':
        q=P[OBJ==i].reshape(-1,3); c=(q.min(0)+q.max(0))/2; s=synth(n,c); objs.append([*[round(float(v),4) for v in (c[0],c[1],q[:,2].min())],0,0,(0 if s is None else .45),0,1,1,(1 if s is None else .02),*( (0,0) if s is None else (round(s[0],4),round(s[1],4))),0]); continue
    S=R[0]
    if len(R)==1 or re.match(r'^(Mur|Sol_(?!marbre)|Plafond|Fenetre|Exterieur|Rail|Spot)',n):
        t=T(a['a']); objs.append([*[round(v,4) for v in pv],0,0,0,0,1,1,1,round(t if t>.01 else 0,4),round(t+.02 if t>.01 else 0,4),net]); continue
    D=fin-S; L=(D*D).sum()
    if L<1e-8: objs.append([*[round(v,4) for v in pv],0,0,0,0,1,1,1,0,0,net]); continue
    t=((R-S)@D)/L
    def cross(v,last=False):
        idx=range(len(t)-1); 
        if last: idx=reversed(range(len(t)-1))
        for j in idx:
            if (t[j]<v<=t[j+1]) : return f[j]+(v-t[j])/(t[j+1]-t[j])*(f[j+1]-f[j])
        return f[0] if not last else f[-1]
    f0,f1=max(cross(.015)-1,a['a']),cross(.985,True)+1
    S=S.copy(); rot=S[3]
    if re.match(r'^(Feuille|Eucalyptus|Plante_feuille|Spatule|Deco_spatule|Tabouret_\d_dossier)',n): S[3:]=[0,.02,.02,.02]
    if S[2]>.9: S[2]=.7                       # pieces waiting above the ceiling start just over their place
    door=1 if re.match(r'^Cafe_porte(_escam|_\d|$)',n) else 0
    if door: S=np.array([0,0,.45,0,1,1,.02])
    objs.append([*[round(v,4) for v in pv],*[round(float(v),4) for v in S],round(T(f0),4),round(max(T(f1),T(f0)+.012),4),net])
TOPS=re.compile(r'^(Plafond|Poutre|Chevron|Rail|Spot|Suspension_patere)',re.I)
for o,n in zip(objs,NM): o.append(1 if TOPS.match(n) and not n.startswith('Plafonnier_x') else 0)
cnt=[(o[10],o[11]) for o in objs]
C0=np.array(m['centre'])
for i,n in enumerate(NM):
    s_=(OBJ==i)&(PART==4)
    if not s_.any(): continue
    q=P[s_].reshape(-1,3); a,b_=q.min(0),q.max(0); ax=int((b_-a).argmin()); 
    gl=[P[OBJ==j].reshape(-1,3) for j,k in enumerate(NM) if re.match(r'^(Fenetre_vitre|Fenetre_cadre|Cadre_Fenetre)',k)]
    if not gl: continue
    # the glass nearest to this backdrop
    best=min(gl,key=lambda w: np.abs((w.min(0)+w.max(0))/2-np.clip((w.min(0)+w.max(0))/2,a,b_)).sum()+ (0 if len(w) else 9)); allg=[w for w in gl if abs(((w.min(0)+w.max(0))/2-(best.min(0)+best.max(0))/2)[ax])<.2 and np.linalg.norm((w.min(0)+w.max(0))/2-(best.min(0)+best.max(0))/2)<1.6]; w=np.concatenate(allg); wa,wb=w.min(0)-.02,w.max(0)+.02; sgn=1 if (wa[ax]+wb[ax])/2>C0[ax] else -1; pos=(wb[ax] if sgn>0 else wa[ax])+sgn*.1
    o1,o2=[x for x in range(3) if x!=ax]; cr=[]; 
    for u_,v_ in((0,0),(1,0),(1,1),(0,1)):
        c=np.zeros(3); c[ax]=pos; c[o1]=[wa[o1],wb[o1]][u_]; c[o2]=[wa[o2],wb[o2]][v_]; cr.append(c)
    k=np.nonzero(s_)[0]; P[k]=0; P[k[0]]=np.array([cr[0],cr[1],cr[2]]); 
    if len(k)>1: P[k[1]]=np.array([cr[0],cr[2],cr[3]])
    P[k[2:]]=cr[0]
# ---------- tiny things (fruit, cups, screws) own less than a texel of the light map: they borrow the light of what they stand on
if os.path.exists(I+'lm_Fj.npy'):
    J=np.load(I+'lm_Fj.npy').astype(np.float32).max(2); nJ=J.shape[0]; ctr=UV2.mean(1); vv=J[(ctr[:,1]*nJ).astype(int).clip(0,nJ-1),(ctr[:,0]*nJ).astype(int).clip(0,nJ-1)]; fu=PART==2; ta=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; thr=.03*float(np.median(vv[fu&(vv>1e-4)])); good=fu&(vv>thr)&(ta>.004); gc=P[good].mean(1); gu=ctr[good]; k_=0
    for i in range(len(NM)):
        s=(OBJ==i)&fu
        if not s.any(): continue
        q=P[s].reshape(-1,3); a,b_=q.min(0),q.max(0)
        if (b_-a).max()>.34: continue
        ok=float(ta[s][vv[s]>thr].sum()/max(ta[s].sum(),1e-9))
        if ok>.45: continue
        c=(a+b_)/2; c[2]=a[2]; j=int((((gc-c)**2).sum(1)+ .02*(gc[:,2]>c[2]+.05)).argmin()); UV2[s]=gu[j]; k_+=1
    print('borrowed light:',k_)
# ---------- vertices
fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); an=np.abs(fn); dom=an.argmax(1)
uv=np.empty((len(P),3,2),np.float32); X,Y,Z=P[:,:,0],P[:,:,1],P[:,:,2]
uv[:,:,0]=np.where((dom==0)[:,None],Y,X); uv[:,:,1]=np.where((dom==2)[:,None],Y,Z)
rng=np.random.RandomState(7); off=rng.rand(len(NM),2)*np.array([1.7,2.3])
wood=np.array([bool(re.search(r'(noyer|chene|chêne|bois|poutre|lambris|hetre|parquet)',(x['n'] or '').lower())) for x in MA]); floor=np.array([bool(re.search(r'(sol_|carrelage|parquet|marbre noir|metro|métro)',(x['n'] or '').lower())) for x in MA])
ext={}
for i in range(len(NM)):
    s=OBJ==i
    if not s.any(): continue
    q=P[s].reshape(-1,3); e=q.max(0)-q.min(0); ax=int(e.argmax()); mt=MAT[s][0]
    nn=NM[i].lower()
    if wood[mt] and not floor[mt] and ax!=2 and re.search(r'(poutre|chevron)',nn):   # grain along the beam
        uu=P[s][:,:,ax]; w=np.where((dom[s]==2)[:,None],P[s][:,:,1-ax],P[s][:,:,2]); uv[s]=np.stack([w,uu],-1)
    if not floor[mt]: uv[s]+=off[i]
lo=P.reshape(-1,3).min(0)-.001; hi=P.reshape(-1,3).max(0)+.001; sp=hi-lo
qp=np.round((P-lo)/sp*65535).astype(np.uint16).reshape(-1,3); qn=np.round(N*127).astype(np.int8).reshape(-1,3); qu=np.round(uv*1000).clip(-32767,32767).astype(np.int16).reshape(-1,2); q2=np.round(UV2.clip(0,1)*65535).astype(np.uint16).reshape(-1,2); qo=np.repeat(OBJ,3).astype(np.uint16)
rec=np.zeros(len(qp),dtype=[('p','<u2',3),('o','<u2'),('n','i1',3),('z','i1'),('u','<i2',2),('l','<u2',2)]); rec['p']=qp; rec['o']=qo; rec['n']=qn; rec['u']=qu; rec['l']=q2
order=np.lexsort((MAT,PART)); rec=rec.reshape(-1,3)[order].ravel(); mo,po=MAT[order],PART[order]
un,inv=np.unique(rec,return_inverse=True); 
# keep triangle order friendly to the vertex cache: vertices numbered by first use
first=np.full(len(un),1<<30); np.minimum.at(first,inv,np.arange(len(inv))); rk=np.argsort(first); rm=np.empty(len(un),int); rm[rk]=np.arange(len(un)); un=un[rk]; idx=rm[inv].astype(np.uint32)
groups=[]; s=0
keyp=po.astype(int)*1000+mo
for k in np.unique(keyp):
    w=np.nonzero(keyp==k)[0]; mt=MA[k%1000]; pt=k//1000; g={'n':mt['n'],'p':int(pt),'a':int(w[0]*3),'c':int(len(w)*3),'col':mt['c'],'r':mt['r'],'m':mt['m'],'coat':mt.get('coat',0)}
    if mt.get('e'): g['e']=mt['e']; g['ec']=mt.get('ec',[1,1,1])
    if 'tile' in mt: g['t']=mt['tile']; g['ts']=mt['ts']; g['rep']=int(bool(floor[k%1000]))
    if mt.get('rl') and mt['r']==.5: g['r']=.34 if mt['m']>.5 else .42
    groups.append(g)
    assert (np.diff(w)==1).all()
b=lambda a: base64.b64encode(a.tobytes()).decode()
# planes, struct-of-arrays, delta-friendly for gzip
V={'p':b(un['p'].T.copy()),'o':b(un['o']),'n':b(un['n'].T.copy()),'u':b(un['u'].T.copy()),'l':b(un['l'].T.copy()),'i':b(idx.astype('<u2' if len(un)<65536 else '<u4'))}
lm={}
sys.path.insert(0,'/home/claude/work/b3d')
from lmtools import smooth, fill
LABS=np.load(I+'labels.npz') if os.path.exists(I+'labels.npz') else None
E=2.4
for nm in ('Sj','Sl','Se','Fj','Fl'):
    p=f'{I}dn_{nm}.npy'
    if not os.path.exists(p): p=f'{I}lm_{nm}.npy'
    if not os.path.exists(p): continue
    a=np.load(p).astype(np.float32)   # row 0 is the bottom of the image
    if LABS is not None and f'{nm[0]}{a.shape[0]}' in LABS: L_=LABS[f'{nm[0]}{a.shape[0]}']; a=fill(smooth(a,L_,2 if nm[0]=='F' else 1),L_<=0)
    # deep shadows hold only a few 8-bit steps: their tint is noise (it turned parquet red), so it goes towards neutral there
    Y=(a@np.array([.2126,.7152,.0722],np.float32))[:,:,None]; md=float(np.median(Y[Y>1e-5])); k=np.clip(Y/max(.35*md,1e-4),.12,1); k=k*k*(3-2*k); a=Y+(a-Y)*k
    R=float(np.clip(np.percentile(a.max(2)[a.max(2)>0],99.6)*1.1,.3,8.0)); 
    q=os.environ.get('Q','90'); im=(np.clip(a/R,0,1)**(1/E)*255+.5).astype(np.uint8)[::-1,:,::-1]
    cv2.imwrite(O+f'lm_{nm}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,int(q)]); lm[nm]=round(R,4)
# footprint of every piece of furniture: the plan drawn on the floor before anything lands
plan=[]
for i,n in enumerate(NM):
    if objs[i][12] or objs[i][11]==0: continue
    q=P[OBJ==i].reshape(-1,3)
    if not len(q): continue
    a,b_=q.min(0),q.max(0); e=b_-a
    if e[0]*e[1]>.09 and a[2]<1.05: plan.append([round(float(v),3) for v in (a[0],a[1],b_[0],b_[1])])
uniq=[]; 
for r in sorted(plan,key=lambda r:-(r[2]-r[0])*(r[3]-r[1])):
    if not any(max(abs(r[j]-q[j]) for j in range(4))<.06 for q in uniq): uniq.append(r)
mv=np.isin(OBJ,[i for i,o in enumerate(objs) if o[11]>0 and not o[12]])&(PART==2); fb=P[mv].reshape(-1,3); box=[*[round(float(v),3) for v in fb.min(0)],*[round(float(v),3) for v in fb.max(0)]]
centre=m['centre']; out={'key':key,'nv':int(len(un)),'ni':int(len(idx)),'lo':[round(float(x),5) for x in lo],'sp':[round(float(x),5) for x in sp],'big':int(len(un)>=65536),'objs':objs,'g':groups,'lm':lm,'floor':[*[round(x,3) for x in m['lo'][:2]],*[round(x,3) for x in m['hi'][:2]]],'plan':uniq[:60],'box':box,'V':V}
s='window.AUBE_M='+json.dumps(out,separators=(',',':'))+';'; open(O+'model.js','w').write(s)
print(key,'verts',len(un),'tris',len(idx)//3,'groups',len(groups),'raw',len(s)//1024,'k gz',len(zlib.compress(s.encode(),9))//1024,'k lm',lm,{f:os.path.getsize(O+f)//1024 for f in os.listdir(O) if f.startswith('lm_')},'moving',sum(1 for o in objs if o[11]>0))
