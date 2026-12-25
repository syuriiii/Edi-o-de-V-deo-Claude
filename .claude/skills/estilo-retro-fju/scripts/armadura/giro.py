# giro do corpo: compara o tanto de camisa a esquerda e a direita do V -> fatores gi (direita) e gl (esquerda)
from base import *
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter1d,median_filter
R=json.load(open('rastro.json'))
def f(a):
    cv2.setNumThreads(1);b,q=a;x,y,nw=R[b][q][:3];k,m=camisa(le(b,q));n,l,st,_=cv2.connectedComponentsWithStats(m);m=l==1+st[1:,4].argmax()
    r=m[min(700,int(y+.12*nw)):min(718,int(y+.35*nw)+1)].any(0);X=np.where(r)[0];return (x-X[0])/nw,(X[-1]-x)/nw
if __name__=='__main__':
    T=[(b,q) for b in R if b!='y1' for q in range(len(R[b]))]
    with Pool(4) as p:E=np.array(p.map(f,T,chunksize=20))
    i=0
    for b in R:
        if b=='y1':continue
        n=len(R[b]);e=E[i:i+n];i+=n;a=(e[:,0]-e[:,1])/(e.sum(1));a=gaussian_filter1d(median_filter(a,21,mode='nearest'),6,mode='nearest');a=np.clip(np.sign(a)*np.maximum(0,np.abs(a)-.09)*1.3,-.3,.3)
        for q in range(n):R[b][q][4]=round(1+float(a[q]),3);R[b][q][5]=round(1-float(a[q]),3)
        print(b,'giro',a.min().round(2),a.max().round(2),'quadros virados',int((np.abs(a)>.08).sum()),'de',n)
    json.dump(R,open('rastro.json','w'))
