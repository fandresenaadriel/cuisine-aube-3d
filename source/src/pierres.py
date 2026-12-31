# -*- coding: utf-8 -*-
"""Pierres de la visite 3D, raccordables et sans effet miroir : les textures d'origine se répétaient en miroir et dessinaient des ornements."""
import numpy as np
from PIL import Image
N=1024
def noise(p,seed):
    """bruit de gradient périodique, p cellules par côté"""
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,(p,p)); g=np.stack([np.cos(a),np.sin(a)],-1); u=np.arange(N)/N*p; i=u.astype(int); f=u-i; X,Y=np.meshgrid(f,f); ix,iy=np.meshgrid(i,i); s=lambda t:t*t*t*(t*(t*6-15)+10)
    def d(ox,oy): G=g[(iy+oy)%p,(ix+ox)%p]; return G[...,0]*(X-ox)+G[...,1]*(Y-oy)
    sx,sy=s(X),s(Y); return ((d(0,0)*(1-sx)+d(1,0)*sx)*(1-sy)+(d(0,1)*(1-sx)+d(1,1)*sx)*sy)*1.5
def fbm(p,seed,o=5,g=.5): 
    t=0;a=1;z=0
    for k in range(o): t=t+a*noise(p*2**k,seed+k*17); z+=a; a*=g
    return t/z*1.6
x,y=np.meshgrid(np.arange(N)/N,np.arange(N)/N)
def veins(a,b,ph,warp,w,seed,cut=.0,sharp=1.3):
    """une famille de veines : lignes de phase (a, b entiers pour se raccorder), tordues par du bruit ; w = demi-largeur en pixels"""
    t=warp[0]*fbm(2,seed,3)+warp[1]*fbm(6,seed+5,5,.56); f=a*x+b*y+ph+t; gy,gx=np.gradient(np.pad(t,1,mode='wrap')); g=np.hypot(gx[1:-1,1:-1]+a/N,gy[1:-1,1:-1]+b/N)*np.pi; d=np.abs(np.sin(np.pi*f))/np.maximum(g,2e-3)
    m=np.clip(fbm(3,seed+9,3)*1.5+.55-cut,0,1.25); return np.exp(-(d/np.maximum(w*(.35+m),.4))**sharp)*np.clip(m*1.5,0,1)
def save(n,c,q=86): Image.fromarray(np.clip(c+.5,0,255).astype(np.uint8)).save(f'/home/claude/work/dist/k/t/{n}.webp',quality=q,method=6)
col=lambda *c: np.array(c,np.float32)[None,None]
mix=lambda a,b,k: a*(1-k[...,None])+b*k[...,None]
def blanc():   # quartz blanc à veines grises (Noyer)
    c=col(242,241,238)+fbm(3,3,4)[...,None]*4; h=veins(1,1,.12,(.27,.055),26,11,.1,1.1); c=mix(c,col(208,206,202),h*.55); v=veins(1,1,.12,(.27,.055),4.2,11,.05); c=mix(c,col(148,143,137),v*.85)
    v=veins(2,-1,.4,(.3,.08),1.7,31,.18); c=mix(c,col(172,167,160),v*.75); v=veins(1,-2,.71,(.3,.1),1.1,47,.25); return mix(c,col(184,178,170),v*.6)
def noir():    # quartz noir à grandes veines blanches (Quartz)
    c=col(10,10,11)+fbm(3,5,4)[...,None]*2; v=veins(1,1,.3,(.3,.085),3.0,19,.02,1.5); c=mix(c,col(226,224,218),v*.95); h=veins(1,1,.3,(.3,.085),12,19,.15,1.2); c=c+h[...,None]*10
    v=veins(2,-1,.05,(.32,.11),1.3,59,.2,1.5); c=mix(c,col(190,187,180),v*.8); v=veins(1,-3,.5,(.32,.12),.9,71,.3,1.5); return mix(c,col(150,148,143),v*.6)
def doux():    # quartz blanc à veines beiges, très calme (Arche, Ligne, Clair)
    c=col(240,238,234)+fbm(4,7,5)[...,None]*3.5; h=veins(1,1,.55,(.27,.05),34,83,.12,1.1); c=mix(c,col(228,224,216),h*.6); v=veins(1,1,.55,(.27,.05),2.0,83,.1); c=mix(c,col(204,196,184),v*.7); v=veins(2,-1,.2,(.3,.08),1.0,97,.3); return mix(c,col(212,205,194),v*.55)
def doree():   # pierre beige à veines d'or (Chêne)
    k=np.clip(fbm(3,13,5)*.8+.5,0,1); c=mix(col(222,211,194),col(200,186,166),k); k=np.clip(fbm(7,17,5)*.9+.2,0,1); c=mix(c,col(232,224,212),k*.6)
    v=veins(1,2,.2,(.32,.1),2.6,23,.05,1.2); c=mix(c,col(196,146,84),v*.8); h=veins(1,2,.2,(.32,.1),14,23,.1,1.1); c=mix(c,col(214,184,140),h*.35); v=veins(2,-1,.6,(.34,.12),1.4,29,.15,1.2); c=mix(c,col(206,160,102),v*.7); v=veins(1,-2,.33,(.34,.13),1.2,37,.1,1.2); return mix(c,col(242,236,226),v*.7)
if __name__=='__main__':
    T=dict(quartz_blanc_veine=blanc(),quartz_noir_veine=noir(),quartz_blanc=doux(),pierre_onyx=doree())
    W=Image.new('RGB',(1640,1640),(255,255,255))
    for i,(n,c) in enumerate(T.items()): save(n,c); im=Image.fromarray(np.clip(np.tile(c,(2,2,1)),0,255).astype(np.uint8)).resize((800,800),Image.LANCZOS); W.paste(im,((i%2)*820,(i//2)*820))
    W.save('/tmp/pierres.png'); print('ok')
