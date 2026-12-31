# photo de l'îlot vert foncé : recadrée sur les tablettes et la pierre, éclaircie, bruit de couleur des zones sombres lissé. Rien n'est ajouté ni effacé.
from PIL import Image
import numpy as np, cv2
a=np.asarray(Image.open('/home/claude/work/photos_orig/vert-1.webp').convert('RGB')).astype(np.float32)/255
H,W=a.shape[:2]; b=a[int(.212*H):int(.985*H),0:int(.806*W)].copy()
lin=lambda x: np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x: np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,1)**(1/2.4)-.055)
l=lin(b); tl=lin(np.array([.8147,.7397,.6448])); k=(tl.mean()/tl)**.5; g=l*k
Y=(g*[.2126,.7152,.0722]).sum(2,keepdims=True); Yn=np.clip(Y,1e-5,1)**.70; Yn=Yn/Yn.max()*.92; Yn=np.maximum(Yn-.007,0)
o=g*(Yn/np.maximum(Y,1e-5)); s=np.clip(srgb(np.clip(o,0,1)),0,1).astype(np.float32)
lab=cv2.cvtColor(s,cv2.COLOR_RGB2LAB); L=lab[...,0]
for c in (1,2):
    ch=lab[...,c]; f=cv2.GaussianBlur(cv2.bilateralFilter(ch,0,6,9),(0,0),6); w=np.clip((48-L)/30,0,1); lab[...,c]=ch*(1-w)+f*w
s=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),0,1); im=Image.fromarray((s*255+.5).astype(np.uint8)); im.save('/home/claude/work/dist/photos/vert-2.webp',quality=88,method=6); print(im.size)
from PIL import ImageFilter
im=im.resize((1040,1247),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,85,3)); im.save('/home/claude/work/dist/photos/vert-2.webp',quality=87,method=6)
# la même vue dans le modèle : le bout arrondi de l'îlot, recadré dans l'image « Vue de face »
Image.open('/home/claude/work/dist/k/foret/r1.webp').convert('RGB').crop((290,300,834,980)).resize((960,1200),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,70,2)).save('/home/claude/work/dist/k/foret/r2.webp',quality=86,method=6)
