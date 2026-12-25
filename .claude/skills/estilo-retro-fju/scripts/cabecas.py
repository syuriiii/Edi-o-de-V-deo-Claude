# mede a cabeça no recorte (centro x, topo, largura de orelha a orelha), em px de 1280x720 : cabecas.py b:q ...
import sys,json,numpy as np
from PIL import Image
o={}
for a in sys.argv[1:]:
    b,q=a.split(':');A=np.array(Image.open(f'public/fala/{b}/{int(q):04d}.webp').convert('RGBA'))[...,3]>128
    L=json.load(open('src/centros.json'))[b];cx=int(L[min(int(q),len(L)-1)]) if L[0]>5 else int(L[int(q)]*1280)
    def larg(y):
        r=A[y]; 
        if not r[max(0,min(1279,cx))]:return 0
        i=cx
        while i>0 and r[i-1]:i-=1
        j=cx
        while j<1279 and r[j+1]:j+=1
        return j-i
    W=np.array([larg(y) for y in range(720)]);t=int(np.argmax(W>40));m=0;p=t
    for y in range(t,min(719,t+420)):
        if W[y]>m:m=W[y];p=y
        if y>p+30 and W[y]<m*.72:break
    o[a]=[cx,t,int(m)]
print(json.dumps(o))
