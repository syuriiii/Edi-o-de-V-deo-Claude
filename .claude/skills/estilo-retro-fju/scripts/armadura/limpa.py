# troca por blocos da armadura os restos de laranja que resto.py aponta (sombra do queixo, manga atras do braco)
import cv2,numpy as np,json,shutil,os
from multiprocessing import Pool
from resto import P,R,YY,XX,f
NAVY,VERM,BRAN=[np.array(c[::-1],np.float32) for c in ((30,46,112),(228,30,48),(240,240,248))]
def limpa(x):
    b,q=x;p=f'{P}{b}/{q:04d}.webp';a=cv2.imread(p,-1);x0,y0,nw=R[b][q][:3];H,S,V=cv2.split(cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV));u=(XX-x0)/nw;v=(YY-y0)/nw
    z=(v>-.02)|((np.abs(u)>.62)&(v>-.75));m=((a[...,3]>120)&(H>7)&(H<27)&(S>185)&(V>25)&z).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
    if m.sum()<120:return 0
    d=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1)[...,None];n=max(6,int(round(nw/16)));iu,iv=XX//n,YY//n;ID=iv*(1280//n+2)+iu
    ar=np.bincount(ID.ravel(),weights=m.ravel().astype(float));lu=np.bincount(ID.ravel(),weights=(V*m).ravel().astype(float))/np.maximum(ar,1);L=np.clip(lu/215,.22,1)[ID]
    au=np.abs((iu*n+n/2-x0)/nw);vv=(iv*n+n/2-y0)/nw;c=np.where((au>1.3)[...,None],BRAN,NAVY);c=np.where(((vv<-.05)&(au<.8))[...,None],VERM,c)*L[...,None]
    bo=((XX%n==0)|(YY%n==0));c=np.where(bo[...,None],c*.7,c);r=a.astype(np.float32);r[...,:3]=r[...,:3]*(1-d)+c*d;cv2.imwrite(p,r.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93]);return 1
if __name__=='__main__':
    L=[(b,q) for b,n in R.items() for q in range(266 if b=='y1' else 0,len(n))]
    with Pool(6) as p:
        r=p.map(f,L,chunksize=20);k=set()
        for b,q,t in r:
            if t>250:k|={(b,j) for j in range(q-3,q+4) if (b,j) in set(L[:0]) or 0<=j<len(R[b]) and (b!='y1' or j>=266)}
        print(len(k),'quadros',sum(p.map(limpa,sorted(k),chunksize=8)))
