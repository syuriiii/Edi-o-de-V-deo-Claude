# mede restos de laranja onde devia haver armadura (peito, ombro, manga), fora do pescoco
import cv2,numpy as np,sys,json
from multiprocessing import Pool
P='/root/projetos/retro-fju/remotion/public/fala/';R=json.load(open('rastro.json'))
YY,XX=np.mgrid[0:720,0:1280]
def f(x):
    b,q=x;a=cv2.imread(f'{P}{b}/{q:04d}.webp',-1);x0,y0,nw=R[b][q][:3];H,S,V=cv2.split(cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV));u=(XX-x0)/nw;v=(YY-y0)/nw
    z=(v>-.02)|((np.abs(u)>.62)&(v>-.75))
    m=((a[...,3]>120)&(H>7)&(H<26)&(S>195)&(V>35)&z).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));return b,q,int(m.sum())
if __name__=='__main__':
    L=[(b,q) for b,n in R.items() for q in range(266 if b=='y1' else 0,len(n))]
    with Pool(6) as p:r=p.map(f,L,chunksize=20)
    for b in R:
        k=[(q,t) for bb,q,t in r if bb==b and t>250];g=[]
        for q,t in k:
            if g and q-g[-1][1]<=2:g[-1][1]=q;g[-1][2]=max(g[-1][2],t)
            else:g.append([q,q,t])
        print(b,g)
