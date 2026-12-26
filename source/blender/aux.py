import sys, os, numpy as np, cv2, glob
sys.path.insert(0,'/home/claude/work/b3d')
from lmtools import smooth, fill, same as sm_
for key in sys.argv[1:]:
    I=f'/home/claude/work/b3d/k3d/{key}/'; d=np.load(I+'geo.npz'); u=np.load(I+'uv2.npz'); P,OBJ,UV,PART=d['P'],d['OBJ'],u['UV2'],u['part']; fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9); rng=np.random.RandomState(3); col=.15+.8*rng.rand(OBJ.max()+1,3); out={}; lab={}
    for part,pid in (('S',1),('F',2)):
        for n in sorted({np.load(f,mmap_mode='r').shape[0] for f in glob.glob(I+f'lm_{part}?.npy')}):
            N=np.zeros((n,n,3),np.float32); A=np.zeros((n,n,3),np.float32); LB=np.zeros((n,n),np.float32); axc=np.abs(fn).argmax(1)*2+(fn[np.arange(len(fn)),np.abs(fn).argmax(1)]>0); ix=np.nonzero(PART==pid)[0]; T=np.round(UV[ix]*n*16-8).astype(np.int32)
            for k,i in enumerate(ix):
                cv2.fillConvexPoly(N,T[k],fn[i].tolist(),cv2.LINE_8,4); cv2.fillConvexPoly(A,T[k],col[OBJ[i]].tolist(),cv2.LINE_8,4); cv2.fillConvexPoly(LB,T[k],float(OBJ[i]*8+axc[i]+1),cv2.LINE_8,4)
            # grow islands by a few texels so that the margin of the bake is guided too
            m=(A.sum(2)>0).astype(np.uint8)
            for _ in range(5):
                g=cv2.dilate(m,np.ones((3,3),np.uint8)); e=(g>0)&(m==0); A[e]=cv2.dilate(A,np.ones((3,3)))[e]; mx=cv2.dilate(N,np.ones((3,3))); mi=cv2.erode(N,np.ones((3,3))); N[e]=np.where(np.abs(mx)>np.abs(mi),mx,mi)[e]; m=g
            lab[f'{part}{n}']=LB
            out[f'{part}{n}_n']=N.astype(np.float16); out[f'{part}{n}_a']=A.astype(np.float16)
    np.savez(I+'aux.npz',**out); np.savez(I+'labels.npz',**lab)
    # faces covered by another piece receive nothing: they must not darken the visible texel beside them
    for part in 'SF':
        j=I+f'lm_{part}j.npy'
        if not os.path.exists(j): continue
        J=np.load(j).astype(np.float32).max(2); B=cv2.blur(J,(3,3)); n=J.shape[0]; cov=out[f'{part}{n}_a'].sum(2)>0; thr=.022*float(np.median(J[cov&(J>1e-4)])); hid=(B<thr)|~cov
        for nm in ('j','l','e'):
            f=I+f'lm_{part}{nm}.npy'
            if not os.path.exists(f): continue
            a=np.load(f).astype(np.float32); h=hid if a.shape[0]==n else cv2.resize(hid.astype(np.uint8),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_NEAREST)>0
            if part=='S' and nm=='e': h=~(out[f'S{a.shape[0]}_a'].sum(2)>0)
            _,lb=cv2.distanceTransformWithLabels(h.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); vy,vx=np.nonzero(~h); mp=np.zeros((lb.max()+1,2),np.int32); mp[lb[vy,vx]]=np.stack([vy,vx],1); a=a[mp[lb][:,:,0],mp[lb][:,:,1]]
            LB=lab.get(f'{part}{a.shape[0]}')
            if LB is not None and part=='F':
                # strips only a few texels wide keep their noise in the denoiser: smooth them along their own face
                k=np.ones((3,3)); w=(LB>0).astype(np.float32); same=[(np.roll(LB,(dy,dx),(0,1))==LB)&(LB>0) for dy in(-1,0,1) for dx in(-1,0,1)]; er=np.ones_like(LB,bool); cur=LB>0; depth=np.zeros_like(LB)
                full=np.all(same,0); depth=cur.astype(np.float32); m=cur&full
                for q in range(1,8):
                    depth+=m; m=m&np.all([np.roll(m,(dy,dx),(0,1)) for dy in(-1,0,1) for dx in(-1,0,1)],0)
                # the depth of the island at its heart, spread back to its border
                D=depth.copy()
                for _ in range(8): D=np.max([np.where(sm,np.roll(D,(dy,dx),(0,1)),0) for sm,(dy,dx) in zip(same,[(dy,dx) for dy in(-1,0,1) for dx in(-1,0,1)])],0)
                thin=(D<7)&(LB>0); cnt=np.sum(same,0).astype(np.float32); b=a.copy()
                for _ in range(16 if nm!='l' else 11):
                    acc=np.zeros_like(b)
                    for sm,(dy,dx) in zip(same,[(dy,dx) for dy in(-1,0,1) for dx in(-1,0,1)]): acc+=np.roll(b,(dy,dx),(0,1))*sm[:,:,None]
                    b=np.where(thin[:,:,None],acc/np.maximum(cnt,1)[:,:,None],b)
                a=b; u_=LB<=0; _,lb=cv2.distanceTransformWithLabels(u_.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); vy,vx=np.nonzero(~u_); mp=np.zeros((lb.max()+1,2),np.int32); mp[lb[vy,vx]]=np.stack([vy,vx],1); a=a[mp[lb][:,:,0],mp[lb][:,:,1]]
            np.save(I+f'pre_{part}{nm}.npy',a.astype(np.float16))
        print('  hidden',part,round(float((hid&cov).sum()/cov.sum()),3)); print('AUX',key,list(out))
