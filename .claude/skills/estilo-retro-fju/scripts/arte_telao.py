# junta vários quadros do telão (mais nitidez que um só) e endireita a arte
import cv2,glob,numpy as np
from pathlib import Path
R=Path.home()/'projetos/retro-fju';fs=sorted(glob.glob(str(R/'tmp_v/g*.png')))[24:];K=4
ref=cv2.imread(fs[30]);rg=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY)
m=np.zeros_like(rg);m[205:465]=255
o=cv2.SIFT_create(4000);k0,d0=o.detectAndCompute(rg,m);S=np.diag([K,K,1.]);acc=np.zeros((ref.shape[0]*K,ref.shape[1]*K,3));w=np.zeros(acc.shape[:2]);n=0
for f in fs:
    i=cv2.imread(f);g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY);k,d=o.detectAndCompute(g,None)
    q=[a for a,b in cv2.BFMatcher().knnMatch(d,d0,k=2) if a.distance<.7*b.distance]
    H,_=cv2.findHomography(np.float32([k[a.queryIdx].pt for a in q]),np.float32([k0[a.trainIdx].pt for a in q]),cv2.RANSAC,1.0)
    if H is None:continue
    sh=cv2.Laplacian(g[200:460],cv2.CV_64F).var()
    A=cv2.warpPerspective(i,S@H,(acc.shape[1],acc.shape[0]),flags=cv2.INTER_CUBIC);M=cv2.warpPerspective(np.ones_like(g,float),S@H,(acc.shape[1],acc.shape[0]))*sh
    acc+=A*M[...,None];w+=M;n+=1
a=(acc/np.maximum(w,1e-6)[...,None]).clip(0,255).astype('uint8')
a=cv2.addWeighted(a,2.1,cv2.GaussianBlur(a,(0,0),3.2),-1.1,0)
p=np.float32([[4,197],[460,219],[460,471],[4,468]])*K;W,Hh=1600,900
o2=cv2.warpPerspective(a,cv2.getPerspectiveTransform(p,np.float32([[0,0],[W,0],[W,Hh],[0,Hh]])),(W,Hh),flags=cv2.INTER_CUBIC)
cv2.imwrite(str(R/'oficial/heranca_telao.png'),o2);print(n)
