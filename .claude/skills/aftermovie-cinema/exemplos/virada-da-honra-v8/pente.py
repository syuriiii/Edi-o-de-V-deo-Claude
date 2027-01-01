# todos os takes: comeco, meio e fim + brilho (p50), estouro %, contraste, saturacao da pele/cena
import sys,cv2,numpy as np; sys.path.insert(0,'/root/projetos/noite-da-honra/motor8'); import plano as p
c=cv2.VideoCapture('/root/projetos/noite-da-honra/v8/base8.mp4'); R=[]; n=0; folha=[]
T=sorted([x for x in p.T if (x.get('tri') or x['a'].startswith(p.HR)) and not(51<x['t0']<84.5)],key=lambda x:x['t0']); ja=set()
for x in T:
    a,b=int(np.ceil(x['t0']*30)),int(x['t1']*30)-1
    if a in ja: continue
    ja.add(a); l=[]; m=[]
    for f in (a+(14 if x.get('tri') else 1),(a+b)//2,b-1):
        c.set(1,f); o,q=c.read()
        if not o: continue
        q=cv2.resize(q,(320,180),interpolation=cv2.INTER_AREA); g=cv2.cvtColor(q,6).astype(float); h=cv2.cvtColor(q,40)[...,1]; m.append((np.median(g),(g>248).mean()*100,g.std(),h.mean(),cv2.Laplacian(q,cv2.CV_64F).var())); l.append(q.copy())
    m=np.mean(m,0); nome='tri' if x.get('tri') else x['a'].split('_')[-1][:-4]; R.append((x['t0'],nome,*m))
    cv2.putText(l[0],f"{x['t0']:.1f} {nome}",(4,16),0,.5,(0,255,255),2); cv2.putText(l[0],f"L{m[0]:.0f} E{m[1]:.1f} C{m[2]:.0f} S{m[3]:.0f}",(4,174),0,.45,(0,255,0),1); folha.append(np.hstack(l))
for r in R: print(f'{r[0]:6.1f} {r[1]:8s} luz {r[2]:4.0f} estouro {r[3]:4.1f}% contraste {r[4]:3.0f} sat {r[5]:3.0f} nitidez {r[6]:5.0f}')
W=3; folha+=[folha[0]*0]*(-len(folha)%W); k=12*W//3*1
for i in range(0,len(folha),30): cv2.imwrite(f'/root/projetos/noite-da-honra/v9/p{i//30}.jpg',np.vstack([np.hstack(folha[j:j+W]) for j in range(i,min(i+30,len(folha)),W)]))
