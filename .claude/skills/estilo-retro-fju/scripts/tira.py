# tira.py saida bloco quadro quadro ... -> recorte sobre roxo, para olhar as mãos
import cv2,sys,numpy as np
P='/root/projetos/retro-fju/remotion/public/fala/';o=[];L=[]
for t in sys.argv[2:]:
    b,q=t.split(':')
    for i in q.split(','):
        w=cv2.imread(P+f'{b}/{int(i):04d}.webp',-1);m=w[...,3:]/255;c=(w[...,:3]*m+np.array([90,40,60])*(1-m)).astype(np.uint8);c=cv2.resize(c,(400,225));cv2.putText(c,f'{b} {i}',(6,20),0,.6,(0,255,255),2);L.append(c)
while len(L)%6:L.append(np.zeros((225,400,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i:i+6]) for i in range(0,len(L),6)]))
