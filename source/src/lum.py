# -*- coding: utf-8 -*-
"""Outils pour lire les modèles exportés (model.js) et leurs cartes de lumière."""
import json,base64,numpy as np,cv2
D='/home/claude/work/dist/k/'
def lire(k):
    s=open(D+k+'/model.js',encoding='utf8').read(); a,b=s.index('{'),s.rindex('}')+1; M=json.loads(s[a:b]); n=M['nv']; V=M['V']; dec=lambda q,t: np.frombuffer(base64.b64decode(V[q]),t)
    p=dec('p',np.uint16).reshape(3,n); o=dec('o',np.uint16); l=dec('l',np.uint16).reshape(2,n); nn=dec('n',np.int8).reshape(3,n); ix=dec('i',np.uint32 if M.get('big') else np.uint16).reshape(-1,3); P=np.array(M['lo'])[:,None]+p/65535*np.array(M['sp'])[:,None]
    return M,P,o,l/65535.,nn/127.,ix,(s[:a],s[b:])
