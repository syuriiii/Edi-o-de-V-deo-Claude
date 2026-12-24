# limpa o recorte: tira pedacinho solto que não encosta na borda de baixo; e, nos trechos APAGA, tira a mão solta à direita da camisa.  uso: maos.py bloco...
import cv2,sys,glob,numpy as np
from concurrent.futures import ProcessPoolExecutor
P='/root/projetos/retro-fju/remotion/public/fala/'
APAGA={'y3':[(204,214)],'y5':[(562,571)],'y9':[(458,466)]}
def f(a):
    b,p=a;i=int(p[-9:-5]);w=cv2.imread(p,-1);A=w[...,3];m=(A>60).astype(np.uint8);n,l,s,c=cv2.connectedComponentsWithStats(m);k=1+int(np.argmax(s[1:,4]));mud=0
    for j in range(1,n):
        x,y,ww,h,ar=s[j]
        if j!=k and ar>30 and (y+h<700):A[cv2.dilate((l==j).astype(np.uint8),np.ones((9,9)))>0]=0;mud=1
    if any(u<=i<=v for u,v in APAGA.get(b,[])):
        hsv=cv2.cvtColor(w[...,:3],cv2.COLOR_BGR2HSV);am=(hsv[...,0]>14)&(hsv[...,0]<30)&(hsv[...,1]>150)&(A>200);xs=np.where(am[660:].sum(0)>12)[0].max()+7;A[:,xs:]=0;A[(l!=k)]=0;mud=1
    if mud:w[...,3]=A;cv2.imwrite(p,w,[cv2.IMWRITE_WEBP_QUALITY,92])
    return mud
if __name__=='__main__':
  with ProcessPoolExecutor(2) as e:
    for b in sys.argv[1:]:print(b,sum(e.map(f,[(b,p) for p in sorted(glob.glob(P+b+'/[0-9]*.webp'))],chunksize=20)))
