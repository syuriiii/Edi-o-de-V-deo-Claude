# de cada bruto deitado: trechos de 2,5 s com menos tremida e melhor foco, sem repetir; folha com 3 quadros de cada
import numpy as np,glob,cv2,sys
L=[];K=[]
for f in sorted(glob.glob('v9/med/*.npz')):
    d=np.load(f); R=d['R']; a=d['a']; h=d['w']>d['h']; n=f.split('/')[-1][:-4].replace('IMG_','').replace('20261231_','').replace('20270101_','')
    if (sys.argv[1]=='h')!=bool(h): continue
    w=10; 
    if len(R)<w+1: continue
    S=[]
    for i in range(1,len(R)-w+1,2): q=R[i:i+w]; S.append((q[:,5].mean()*1.0+q[:,5].max()*.5+q[:,1].mean()*.10-np.log(q[:,4].min()+1)*1.1,i))
    S.sort(); ok=[]; mx=min(7,max(1,int(len(R)/4/7)))
    for s,i in S:
        if all(abs(i-j)>=16 for _,j in ok): ok.append((s,i))
        if len(ok)>=mx: break
    for s,i in sorted(ok,key=lambda x:x[1]):
        q=R[i:i+w]; r=[cv2.resize(a[min(k,len(a)-1)],(256,144) if h else (150,266),interpolation=cv2.INTER_AREA) for k in (i//2,i//2+w//4,i//2+w//2-1)]; r=np.hstack(r); cv2.putText(r,f"{n}@{q[0,0]:.1f} E{q[:,1].mean():.0f} T{q[:,5].mean():.1f} F{q[:,4].mean():.0f}",(4,15),0,.5,(0,255,255),2); L.append(r)
C=3 if sys.argv[1]=='h' else 5; print(len(L)); N=C*12 if C==3 else C*6
for p in range(0,len(L),N):
    b=L[p:p+N]; b+=[b[0]*0]*(-len(b)%C); cv2.imwrite(f'v9/mel_{sys.argv[1]}{p//N}.jpg',np.vstack([np.hstack(b[i:i+C]) for i in range(0,len(b),C)]))
