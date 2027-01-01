import sys; sys.path.insert(0,'/root/projetos/noite-da-honra/motor8'); import plano as p,cv2,numpy as np
k=int(sys.argv[1]); T=[x for x in p.T if x['a'].startswith(p.HR) and not 51<x['t0']<84][k::3]; T=[x for x in T if len(sys.argv)<3 or x["t0"]>84]; c=cv2.VideoCapture('/root/projetos/noite-da-honra/v8/base8.mp4'); hn=cv2.createHanningWindow((480,270),cv2.CV_32F)
for x in T:
    a,b=int(np.ceil((x['t0']+x.get('fus',0))*30)),int(x['t1']*30)-1; c.set(1,a); g0=None; D=[]; N=[]
    for i in range(a,b):
        o,q=c.read(); g=np.float32(cv2.cvtColor(cv2.resize(q,(480,270),interpolation=cv2.INTER_AREA),6)); N.append(cv2.Laplacian(g,cv2.CV_32F).var())
        if g0 is not None: D.append(cv2.phaseCorrelate(g0,g,hn)[0])
        g0=g
    if len(D)<4: continue
    D=np.array(D); J=np.abs(np.diff(D,axis=0)).max(1)*4; print(f"{x['t0']:6.1f} {x['a'][-10:-4]} solavanco med {J.mean():4.1f} pico {J.max():5.1f}px | nitidez min/med {min(N)/np.median(N):.2f}")
