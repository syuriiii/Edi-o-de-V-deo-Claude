# artes 16:9 que têm texto na borda viram 4:3 (tela da TV) com a própria textura estendida em cima e embaixo
import cv2,numpy as np
from pathlib import Path
R=Path.home()/'projetos/retro-fju';A=R/'remotion/public/arte'
def ext(i,mg=.05,alvo=932/725):
    h,w=i.shape[:2];x=int(w*mg);W=w+2*x;H=int(W/alvo);t=(H-h)//2;q=H-h-t
    o=cv2.copyMakeBorder(i,t,q,x,x,cv2.BORDER_REFLECT_101);b=cv2.GaussianBlur(o,(0,0),w/40)
    m=np.zeros((H,W),np.float32);m[t:t+h,x:x+w]=1;m=cv2.erode(m,np.ones((25,25)));m=cv2.GaussianBlur(m,(0,0),7)[...,None]
    return (o*m+b*(1-m)).astype('uint8')
from PIL import Image
rd=lambda p:cv2.cvtColor(np.array(Image.open(p).convert('RGB')),cv2.COLOR_RGB2BGR)
V=R/'oficial'
for s,d in((V/'v2/i/esp2_0.img','esporte'),(V/'v3/s/fju_evento-esportejovem.webp','esporte2')):cv2.imwrite(str(A/f'{d}.jpg'),ext(rd(s)),[1,94])
i=rd(V/'v3/s/q_4ca7d0.webp');cv2.imwrite(str(A/'encontro2.jpg'),i[:, 120:120+int(1125*932/725)],[1,94])
