# passagens pre-calculadas: queima de filme (light leak) e feixe dourado, em webp com alpha 960x540
import numpy as np,cv2
from PIL import Image
O='PROJETO_AQUI/rt/public/a/'; W,H=960,540; r=np.random.default_rng(3); yy,xx=np.mgrid[0:H,0:W].astype('f4')
def ruido(s): a=cv2.GaussianBlur(r.normal(0,1,(H+400,W+400)).astype('f4'),(0,0),s); return a/a.std()
A,B,C=ruido(90),ruido(45),ruido(14)
def rampa(v): # intensidade 0..2 -> cor
    v=v[...,None]; c=np.concatenate([np.clip(v*2.1,0,1),np.clip(v*1.25-.18,0,1),np.clip(v*1.1-.62,0,1)],2); return c
N=20
for i in range(N):
    p=i/(N-1); e=np.sin(np.pi*p)**1.1; k=int(p*170)
    n=.62*A[k:k+H,k:k+W]+.22*B[200-k:200-k+H,k:k+W]
    borda=((xx-W*(1.15-1.3*p))/W)**2*1.6
    v=np.clip(e*2.5-.75-borda*1.1+n*.42*(.4+e),0,2.2); c=rampa(v); a=np.clip(v*1.25,0,1)
    Image.fromarray((np.dstack([c,a])*255).astype('u1'),'RGBA').save(O+f'q{i:02d}.webp',quality=88)
# brilho radial e feixe
d=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)); a=np.clip(1-d,0,1)**2.2
Image.fromarray((np.dstack([np.ones((H,W,3)),a])*255).astype('u1'),'RGBA').save(O+'glow.png')
f=np.exp(-((yy-H/2)/5)**2)+.35*np.exp(-((yy-H/2)/26)**2); f*=np.clip(1-np.abs(xx-W/2)/(W/2),0,1)**1.4; f=np.clip(f,0,1)
Image.fromarray((np.dstack([np.ones((H,W)),np.full((H,W),.86),np.full((H,W),.55),f])*255).astype('u1'),'RGBA').save(O+'feixe.png')
