import sys; sys.path.insert(0,'/root/projetos/noite-da-honra/motor8'); import motor as N,plano as p,cv2,numpy as np
i,n=int(sys.argv[1]),3; T=[x for x in p.T if not x.get('tri') and x['a'].startswith(p.HR) and not 82<x['t0']<85]; import json,os; J=json.load(open('/root/projetos/noite-da-honra/v9/prumo.json')); N5=[('5499',4.3),('5504',6.9),('235803',197.8),('221218',2.3)]; T=[x for x in T if any(a in x['a'] and abs(x['i']-b)<1e-6 for a,b in N5)][i::n] if os.environ.get('NOVOS') else T[i::n]; L=[]
for x in T:
    N.cache(x); q=cv2.resize(N.take(x,(x['t0']+x['t1'])/2),(640,360),interpolation=cv2.INTER_AREA)
    for k in range(1,4): cv2.line(q,(0,90*k),(640,90*k),(0,255,0),1); cv2.line(q,(160*k,0),(160*k,360),(0,255,0),1)
    cv2.putText(q,f"{x['t0']:.1f} {x['a'][-10:-4]}@{x['i']}",(6,22),0,.7,(0,255,255),2); L.append((x['t0'],q)); np.save(f'../v9/niv{i}.npy',np.array([(a) for a,_ in L])); cv2.imwrite(f'../v9/nv_{x["t0"]:06.2f}.png',q)
