import cv2,numpy as np
from multiprocessing import Pool
def f(n):
    a=cv2.imread(f'q/{n:05d}.png',-1)[...,3];x=np.where(a.any(0))[0];y=np.where(a.any(1))[0];return n,x.min(),x.max(),y.min()

R=np.array(Pool(4).map(f,range(9039)))
# deslocamento (px na tela) para a mao caber: janela 504 = 720 px do original, folga 8
k=.7;lo=(450-352-R[:,1])*k;hi=(450+352-R[:,2])*k
mi=np.maximum(lo,0);ma=np.minimum(hi,0);d=np.where((mi>0)&(ma<0),(lo+hi)/2,mi+ma)
from scipy.ndimage import maximum_filter1d as M,minimum_filter1d as N,gaussian_filter1d as G
s=G(M(np.maximum(d,0),61)+N(np.minimum(d,0),61),11)
a=lo+4;b=hi-4;m=(a+b)/2;z=a>b;a[z]=m[z];b[z]=m[z]
for _ in range(400):s=np.clip(G(s,4),a,b)
s=G(s,2.5);np.save('desl.npy',s);print('vel max px/quadro',np.abs(np.diff(s)).max())
L=(R[:,1]-90)*k+s;Q=(810-R[:,2])*k+s*-1;print('desl max',s.min(),s.max(),'cortados',((L<0)|(Q<0)).sum(),'pior',L.min(),Q.min())

b=np.where((L<0)|(Q<0))[0];g=np.split(b,np.where(np.diff(b)>5)[0]+1);print([(int(x[0]),int(x[-1]),round(float(L[x].min())),round(float(Q[x].min()))) for x in g if len(x)])
