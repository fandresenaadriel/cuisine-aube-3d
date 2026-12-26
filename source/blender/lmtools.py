import numpy as np, cv2
OFF=[(dy,dx) for dy in(-1,0,1) for dx in(-1,0,1)]
def same(LB): return [(np.roll(LB,(dy,dx),(0,1))==LB)&(LB>0) for dy,dx in OFF]
def smooth(a,LB,it,where=None,S=None):
    """average inside one face only: light never leaks from a piece to its neighbour"""
    S=S or same(LB); cnt=np.maximum(np.sum(S,0).astype(np.float32),1)[:,:,None]; b=a.astype(np.float32).copy(); w=(LB>0) if where is None else where
    for _ in range(it):
        acc=np.zeros_like(b)
        for sm,(dy,dx) in zip(S,OFF): acc+=np.roll(b,(dy,dx),(0,1))*sm[:,:,None]
        b=np.where(w[:,:,None],acc/cnt,b)
    return b
def fill(a,empty):
    _,lb=cv2.distanceTransformWithLabels(empty.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); vy,vx=np.nonzero(~empty); mp=np.zeros((lb.max()+1,2),np.int32); mp[lb[vy,vx]]=np.stack([vy,vx],1); return a[mp[lb][:,:,0],mp[lb][:,:,1]]
