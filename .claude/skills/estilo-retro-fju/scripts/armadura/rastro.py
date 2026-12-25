# rastro da camisa: movimento do tecido (fluxo) + correcao pelo V da gola -> rastro.json [x,y,larg_pescoco,ang] por quadro
from base import *
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter1d,median_filter
CT=json.load(open('../remotion/src/centros.json'));SEG={}
for s in json.load(open('../fala/final/seg.json'))['segmentos_detalhe']:SEG.setdefault(s['bloco'],[]).append(s['q1']-s['q0'])
B=['y1','y3','y5','y5b','y7','y9','y11']
def bloco(a):
    cv2.setNumThreads(1);b,q0,n=a;M=np.full((n,6),np.nan);T=np.tile(np.array([1.,0,0,0]),(n,1));pg=pm=None   # T: s*cos,s*sen,tx,ty
    for i in range(n):
        im=le(b,q0+i);k,m=camisa(im);r=marcos(m,CT[b][q0+i])
        if r and r[1]<708:M[i]=r
        g=cv2.resize(im[...,1].clip(0,255).astype(np.uint8),(640,360),interpolation=cv2.INTER_AREA);g=cv2.createCLAHE(4,(8,8)).apply(g);mm=cv2.erode(cv2.resize(m,(640,360),interpolation=cv2.INTER_NEAREST),np.ones((5,5),np.uint8))
        if pg is not None:
            p=cv2.goodFeaturesToTrack(pg,260,.004,5,mask=pm)
            if p is not None and len(p)>12:
                q,s,_=cv2.calcOpticalFlowPyrLK(pg,g,p,None,winSize=(25,25),maxLevel=3);v=s.ravel()==1;q2,s2,_=cv2.calcOpticalFlowPyrLK(g,pg,q,None,winSize=(25,25),maxLevel=3);v&=np.abs(q2-p).max((1,2))<.6
                if v.sum()>10:
                    A,_=cv2.estimateAffinePartial2D(p[v]*2,q[v]*2,ransacReprojThreshold=2.5)
                    if A is not None and .9<np.hypot(A[0,0],A[1,0])<1.1:T[i]=[A[0,0],A[1,0],A[0,2],A[1,2]]
        pg,pm=g,mm
    return b,q0,M,T
def integra(M,T):
    n=len(M);ok=np.isfinite(M[:,0]);nw=np.hypot(M[:,4]-M[:,2],M[:,5]-M[:,3]);an=np.degrees(np.arctan2(M[:,5]-M[:,3],M[:,4]-M[:,2]))*.6
    med=np.median(nw[ok]);
    def corre(ordem,inv,ini):
        P=np.full((n,4),np.nan);p=np.array(ini,float);prev=None
        for i in ordem:
            if prev is not None:
                a,c,x,y=T[i] if not inv else T[prev]
                if inv:
                    A=np.linalg.inv(np.array([[a,-c,x],[c,a,y],[0,0,1]]));a,c,x,y=A[0,0],A[1,0],A[0,2],A[1,2]
                p[:2]=a*p[0]-c*p[1]+x,c*p[0]+a*p[1]+y;s=np.hypot(a,c);p[2]*=s;p[3]+=np.degrees(np.arctan2(c,a))*.7
            if ok[i]:
                d=M[i,:2]-p[:2];g=.12 if np.hypot(*d)<45 else .02;p[:2]+=g*d
                if .7*med<nw[i]<1.5*med:p[2]+=.03*(nw[i]-p[2])
                p[3]+=.03*(np.clip(an[i],-9,9)-p[3])
            p[3]=np.clip(p[3],-10,10);P[i]=p;prev=i
        return P
    I=np.where(ok)[0];w=min(len(I),9);best=min(range(len(I)-w+1),key=lambda j:np.ptp(M[I[j:j+w],1])+np.ptp(M[I[j:j+w],0])+abs(np.median(nw[I[j:j+w]])-med)+3*(I[j+w-1]-I[j]));c=I[best+w//2]
    ini=[*np.median(M[I[best:best+w],:2],0),np.median(nw[I[best:best+w]]),np.clip(np.median(an[I[best:best+w]]),-9,9)]
    F=corre(range(c,n),False,ini);F[:c+1]=corre(range(c,-1,-1),True,ini)[:c+1]
    # ida e volta: tira o atraso da correcao
    G=corre(range(n),False,F[0]);H=corre(range(n-1,-1,-1),True,G[-1]);k=np.linspace(0,1,n)[:,None];P=(G+H)/2
    P=gaussian_filter1d(P,1.1,axis=0,mode='nearest');return np.hstack([P,np.ones((n,2))])
# 1a fala: a gola sai do quadro; posicoes-chave medidas na imagem, movimento entre elas pelo tecido
CH=[(186,320,725,235,0,1,1),(200,360,785,240,0,1,1),(215,430,775,245,0,1,1),(230,455,790,245,0,1,1),(250,475,795,245,0,1,1),(270,360,742,245,-4,1,1),(290,255,770,245,0,1,1),(310,455,812,250,0,1,1),(330,436,808,268,3,1.05,.95),(345,450,748,285,4,1.2,.84),(348,425,735,290,5,1.22,.82),(355,325,712,305,5,1.2,.786),(366,300,712,305,6,1.3,.76)]
def chaves(T):
    P=np.zeros((len(T),6))
    for a,z in zip(CH,CH[1:]):
        p=np.array(a[1:3],float);L=[p.copy()]
        for i in range(a[0]+1,z[0]+1):
            c,s,x,y=T[i];p=np.array([c*p[0]-s*p[1]+x,s*p[0]+c*p[1]+y]);L.append(p.copy())
        L=np.array(L);e=np.array(z[1:3])-L[-1];n=len(L);w=np.linspace(0,1,n)[:,None];print('chave',a[0],z[0],'deriva',e.round());L+=w*e
        P[a[0]:z[0]+1,:2]=L;P[a[0]:z[0]+1,2:]=np.array(a[3:])*(1-w)+np.array(z[3:])*w
    P[:186]=P[186];return gaussian_filter1d(P,1.6,axis=0,mode='nearest')
if __name__=='__main__':
    import pickle,os
    if not os.path.exists('bruto.pkl'):
        J=[]
        for b in B:
            q=0
            for n in SEG[b]:
                J+= [(b,q,n)];q+=n
        J.sort(key=lambda j:-j[2])
        with Pool(4) as p:pickle.dump(p.map(bloco,J,chunksize=1),open('bruto.pkl','wb'))
    O={}
    for b,q0,M,T in sorted(pickle.load(open('bruto.pkl','rb')),key=lambda r:(B.index(r[0]),r[1])):
        if b=='y1':P=chaves(T)
        else:P=integra(M,T);O.setdefault(b,[]).extend(P.round(2).tolist());ok=np.isfinite(M[:,0]);e=np.hypot(*(P[ok,:2]-M[ok,:2]).T)
        O.setdefault(b,[]) if b!='y1' else O.update({b:P.round(2).tolist()});ok=np.isfinite(M[:,0]);e=np.hypot(*(P[ok,:2]-M[ok,:2]).T)
        print(b,q0,len(P),'V ok %d%%'%(ok.mean()*100),'erro ao V: med %.1f p95 %.1f'%(np.median(e),np.percentile(e,95)),'nw',P[:,2].min().round(),P[:,2].max().round(),'ang',P[:,3].min().round(1),P[:,3].max().round(1),'tremor',np.abs(np.diff(P[:,:2],2,axis=0)).max().round(1),'sem fluxo',int((T[1:]==[1,0,0,0]).all(1).sum()))
    json.dump(O,open('rastro.json','w'))
