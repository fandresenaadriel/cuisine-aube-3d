import json, os, numpy as np
out={}; KD=json.load(open('/home/claude/work/src/kdata.json'))
for k,v in KD.items():
    p=f'/home/claude/work/b3d/k3d/{k}/lm_Se.npy'; w={g['id']:g.get('w',1) for g in v['groups']}; led=[x for i,x in w.items() if i!='jour']
    if os.path.exists(p): a=np.load(p).astype(float).mean(2); me=float(a[a>0].mean())
    else: me=4.0
    out[k]=dict(d=1,n=round(w.get('jour',.08)*1.1,3),l=round(min(.62,float(np.mean(led))*.86),3),xd=round(.72/me,4),xn=v['exp'],s=round(1.02*me,3))
O={'noyer':[-.22,.6],'quartz':[-.12,.62],'arche':[-.5,.36],'foret':[-.5,.36],'onyx':[-.55,.36],'chene':[-.78,.44],'clair':[-.72,.42],'ligne':[-.62,.4]}
for k in out: out[k]['o']=O[k]
out['foret']['xn']=round(out['foret']['xn']*1.3,3)   # dark lacquer and black marble: one more third of a stop
json.dump(out,open('/home/claude/work/src/looks.json','w')); print(out)
