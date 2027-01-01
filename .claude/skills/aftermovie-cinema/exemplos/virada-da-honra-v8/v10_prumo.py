# inclinacao real do take = mediana (pelo comprimento) das linhas quase verticais perto do centro
import cv2,glob,json,numpy as np
R={}
for f in sorted(glob.glob('/root/projetos/noite-da-honra/v9/nv_*.png')):
    q=cv2.imread(f); g=cv2.cvtColor(q,6); q2=q.copy()
    verde=(q[...,1]>200)&(q[...,0]<90)&(q[...,2]<90); g=cv2.inpaint(g,verde.astype(np.uint8)*255,2,cv2.INPAINT_TELEA)
    L=cv2.createLineSegmentDetector().detect(g)[0][:,0]; d=L[:,2:]-L[:,:2]; c=np.hypot(*d.T)
    a=np.degrees(np.arctan2(d[:,0],d[:,1])); a=(a+90)%180-90; h=np.degrees(np.arctan2(d[:,1],d[:,0])); h=(h+90)%180-90
    def med(x,o):
        if o.sum()<2: return None
        i=np.argsort(x[o]); w=np.cumsum(c[o][i]); return x[o][i][np.searchsorted(w,w[-1]/2)]
    v=(abs(a)<12)&(c>22); z=(abs(h)<12)&(c>28); x=((L[:,0]+L[:,2])/2-320)/320
    def reta(y,o):      # camera inclinada para cima abre as verticais em leque: o giro de verdade e o valor no centro da tela
        w=c[o]; k=np.ones(o.sum()); X=np.c_[np.ones(o.sum()),x[o]]
        for _ in range(25):
            W=(w*k)[:,None]; b=np.linalg.solve(X.T@(X*W)+np.diag([1e-3,w.sum()*.02]),X.T@(y[o]*W[:,0])); k=1/(1+((y[o]-X@b)/.8)**2)**2
        return b,(w*k).sum()
    if v.sum()<6: print(f[-10:-4],'poucas linhas'); continue
    b,p=reta(a,v); t0=float(f[-10:-4]); R[f'{t0:.2f}']=(round(float(b[0]),2),round(float(p)))
    print(f[-10:-4],f'giro {b[0]:+.2f} leque {b[1]:+.1f} apoio {p:.0f}px')
json.dump(R,open('/root/projetos/noite-da-honra/v9/giro.json','w'))
