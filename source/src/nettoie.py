# -*- coding: utf-8 -*-
"""Retire d'une photo de cuisine les objets laissés là le jour de la prise (robot, linge, fil, dessins d'enfant).
La cuisine, elle, ne change pas. Modèle LaMa (OpenCV Zoo), fenêtre par fenêtre, à la définition de la photo."""
import numpy as np, cv2, onnxruntime as ort, sys
from PIL import Image, ImageDraw
o=ort.SessionOptions(); o.log_severity_level=4; S=ort.InferenceSession('/home/claude/work/scratch/lama.onnx',o,providers=['CPUExecutionProvider'])
def lama(im,mk):
    x=im.astype(np.float32).transpose(2,0,1)[None]/255; m=(mk>0).astype(np.float32)[None,None]; r=S.run(None,{'image':x,'mask':m})[0][0].transpose(1,2,0); return np.clip(r if r.max()>2 else r*255,0,255).astype(np.uint8)
def clean(im,polys,grow=5,ctx=2.3):
    H,W=im.shape[:2]; out=im.copy(); rng=np.random.default_rng(3)
    for P in polys:
        M=Image.new('L',(W,H),0); ImageDraw.Draw(M).polygon([tuple(p) for p in P],fill=255); m=cv2.dilate(np.array(M),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(grow*2+1,)*2))
        ys,xs=np.where(m>0); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; s=int(min(min(H,W),max(512,ctx*max(np.ptp(xs),np.ptp(ys))))); x0=int(np.clip(cx-s/2,0,W-s)); y0=int(np.clip(cy-s/2,0,H-s))
        w=out[y0:y0+s,x0:x0+s]; mw=m[y0:y0+s,x0:x0+s]; r=lama(cv2.resize(w,(512,512),interpolation=cv2.INTER_AREA),cv2.resize(mw,(512,512),interpolation=cv2.INTER_NEAREST)); r=cv2.resize(r,(s,s),interpolation=cv2.INTER_CUBIC).astype(np.float32)
        hp=w.astype(np.float32)-cv2.GaussianBlur(w,(0,0),1.6); sd=float(np.std(hp[(mw==0)&(cv2.dilate(mw,np.ones((41,41),np.uint8))>0)])) ; r+=cv2.GaussianBlur(rng.normal(0,1,(s,s,1)).astype(np.float32),(0,0),.7)[...,None]*min(sd,2.2)*1.2
        a=cv2.GaussianBlur((mw>0).astype(np.float32),(0,0),2.2)[...,None]; a=np.maximum(a,(cv2.erode(mw,np.ones((5,5),np.uint8))>0)[...,None].astype(np.float32)); out[y0:y0+s,x0:x0+s]=np.clip(r*a+w*(1-a),0,255).astype(np.uint8)
    return out
R='/home/claude/cuisine-aube-3d/'
def full(poly): return [(x/.75,y/.75+940) for x,y in poly]
A=[full(p) for p in (
 [(676,379),(694,377),(716,404),(740,440),(727,452),(704,430),(692,398)],
 [(550,838),(580,824),(640,806),(700,800),(730,824),(732,880),(690,912),(640,920),(590,910),(554,884)],
 [(240,824),(352,794),(444,946),(316,992)],
 [(642,284),(668,268),(730,256),(795,260),(808,284),(830,292),(830,318),(740,334),(646,326)],
 [(764,236),(792,222),(808,236),(806,268),(766,268)],
 [(840,212),(880,218),(914,248),(968,248),(970,264),(920,280),(842,286)],
 [(406,314),(510,310),(522,348),(416,354)],[(394,290),(482,288),(486,308),(398,306)],[(368,276),(390,276),(390,304),(370,304)],
 [(946,72),(1000,74),(1002,250),(936,252),(936,196),(946,194)],
 [(0,204),(58,202),(62,190),(130,182),(170,178),(198,162),(236,182),(234,234),(180,240),(40,242),(0,234)],[(0,146),(14,148),(12,206),(0,206)],
 [(554,182),(614,182),(614,210),(554,210)],[(662,144),(750,148),(750,210),(662,210)],
 [(378,90),(414,92),(414,132),(382,132)],[(1280,178),(1297,178),(1312,260),(1296,264)],[(1330,366),(1354,366),(1354,440),(1332,444)])]
A.append([(1325,0),(1410,0),(1410,96),(1332,96)])
if __name__=='__main__':
    im=np.array(Image.open(R+'cine/arche.webp').convert('RGB')); r=clean(im,A); Image.fromarray(r).save('/home/claude/work/scratch/arche_big.png')
    Image.fromarray(np.hstack([im[900:2560],r[900:2560]])).resize((1920,830)).save('/home/claude/work/scratch/cmp1.png'); print('ok')
