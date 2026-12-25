# centro da cabeça por quadro (suavizado), para a figurinha não passear pela tela
import cv2,glob,json,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
def f(p):
    a=cv2.imread(p,-1)[::2,::2,3]>120;y=np.where(a.any(1))[0]
    if not len(y):return None
    n,l,st,ce=cv2.connectedComponentsWithStats(a.astype(np.uint8));k=1+np.argmax(st[1:,4]);a=l==k;t=np.where(a.any(1))[0].min();c=a[t+25:t+130].sum(0);return float((c*np.arange(len(c))).sum()/max(1,c.sum())*2)
if __name__=='__main__':
    O='../remotion/public/fala/';Q=json.load(open(O+'quadros.json'));R={}
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 3) as e:
        for b in Q:
            P=sorted(glob.glob(f'{O}{b}/[0-9]*.webp'))
            if len(P)<Q[b]:print('falta',b);R[b]=[585]*Q[b];continue
            v=list(e.map(f,P[::2],chunksize=20));v=[585 if x is None else x for x in v];x=np.interp(np.arange(len(P)),np.arange(0,len(P),2),v)
            for s in(5,9):
                k=np.exp(-.5*(np.arange(-40,41)/s)**2);k/=k.sum();x=np.convolve(np.pad(x,40,'edge'),k,'valid')
            R[b]=[round(float(q)) for q in x];print(b,min(R[b]),max(R[b]))
    json.dump(R,open('../remotion/src/centros.json','w'))
