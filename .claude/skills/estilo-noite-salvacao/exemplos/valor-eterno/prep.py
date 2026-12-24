import cv2,numpy as np,json,os
from scipy import ndimage as nd
os.makedirs('letras',exist_ok=True)
A=cv2.imread('arte4x.jpg').astype(np.float32); print(A.shape); K=A.shape[1]/1086
o=cv2.resize(A,(1086,1448),interpolation=cv2.INTER_AREA); print('dif media ampliada x original',np.abs(o-cv2.imread('arte.jpg')).mean())
# ---- letras
y0,y1,x0,x1=[int(v*K) for v in(450,680,270,820)]; T=A[y0:y1,x0:x1]; bg=cv2.GaussianBlur(cv2.resize(cv2.morphologyEx(cv2.resize(T,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),cv2.MORPH_OPEN,np.ones((21,21))),(T.shape[1],T.shape[0])),(0,0),12)
d=(T-bg).max(2); m=d>75; l,k=nd.label(m); ob=nd.find_objects(l); sz=nd.sum(m,l,range(1,k+1)); C=[]
for i in range(k):
    if sz[i]<150: continue
    y,x=ob[i]; C.append([x.start,x.stop,y.start,y.stop,[i+1]])
def linha(c): b=(c[3]+y0)/K; return 0 if b<513 else 1 if b<608 and (c[2]+y0)/K<560 else 2
L=[[],[],[]]
for c in C: L[linha(c)].append(c)
TX=['Qualovalordealgo','quenuncavai','acabar?']; out=[]
for n,g in enumerate(L):
    g.sort(key=lambda c:-(c[3]-c[2])*(c[1]-c[0])); R=[]
    for c in g:
        for e in R:
            ov=min(c[1],e[1])-max(c[0],e[0])
            if ov>.3*(c[1]-c[0]) and (c[1]-c[0])<22*K and (c[3]-c[2])<20*K and (e[1]-e[0])<48*K and (c[3]<=e[2]+30 or c[2]>=e[3]-90): e[4]+=c[4]; e[0]=min(e[0],c[0]);e[1]=max(e[1],c[1]);e[2]=min(e[2],c[2]);e[3]=max(e[3],c[3]); break
        else: R.append(c)
    R.sort(key=lambda c:c[0]); print(n,len(R),len(TX[n]),[(int(c[0]/K+270),int(c[1]/K+270)) for c in R]); L[n]=R
S=np.zeros((T.shape[0]*3//2+400,T.shape[1]*3//2,3),np.float32); X=0;Y=0
for n,R in enumerate(L):
    for i,c in enumerate(R):
        p=14; a,b,e,f=max(c[0]-p,0),min(c[1]+p,T.shape[1]),max(c[2]-p,0),min(c[3]+p,T.shape[0]); q=l[e:f,a:b]; me=np.isin(q,c[4]); ot=(q>0)&~me; me2=nd.binary_dilation(me,iterations=6)&~nd.binary_dilation(ot,iterations=3)
        v=cv2.GaussianBlur((T-bg)[e:f,a:b].max(2)*me2,(0,0),1.3); fg=np.percentile(d[e:f,a:b][me],70); t=np.clip((v/fg-.5)/.30+.5,0,1); al=t*t*(3-2*t)
        core=nd.binary_erosion(me,iterations=3); ii=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); col=cv2.GaussianBlur(T[e:f,a:b][ii[0],ii[1]],(0,0),2.5)
        nm=f'{n}{i:02d}'; cv2.imwrite(f'letras/{nm}.png',np.dstack([col,al*255]).clip(0,255).astype(np.uint8)); s=1080/1086
        out.append(dict(n=nm,l=n,x=((a+b)/2+x0)/K*s,y=((e+f)/2+y0)/K*s,q=s/K,x0=(c[0]+x0)/K*s,x1=(c[1]+x0)/K*s))
        h,w=al.shape
        if X+w>S.shape[1]: X=0;Y+=430
        if Y+h<S.shape[0]: S[Y:Y+h,X:X+w]=(40,20,10)*(1-al[...,None])+col*al[...,None]
        X+=w+6
json.dump(out,open('letras/letras.json','w')); cv2.imwrite('trabalho/l.jpg',cv2.resize(S,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
# ---- fundo limpo 2160x2880
B=cv2.resize(A,(2160,2880),interpolation=cv2.INTER_AREA); k2=2160/1086
def fill(B,box,pad,tex=0):
    x0,x1,y0,y1=[int(v*k2) for v in box]; P=int(pad*k2); w=B[y0-P:y1+P,x0-P:x1+P].copy(); q=8; h_,w_=w.shape[0]//q,w.shape[1]//q; sm=cv2.resize(w,(w_,h_),interpolation=cv2.INTER_AREA); mk=np.zeros((h_,w_),bool); pp=P//q; mk[pp:-pp,pp:-pp]=1; f=sm.copy()
    ii=nd.distance_transform_edt(mk,return_distances=False,return_indices=True); f=np.where(mk[...,None],cv2.GaussianBlur(sm[ii[0],ii[1]],(0,0),4),sm)
    for _ in range(9000):
        p=np.pad(f,((1,1),(1,1),(0,0)),'edge'); f=np.where(mk[...,None],(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4,f)
    F=cv2.resize(f,(w.shape[1],w.shape[0]),interpolation=cv2.INTER_CUBIC)
    if tex: s=int(tex*k2); src=B[y0-P:y1+P,x0-P-s:x1+P-s]; F=F+(src-cv2.GaussianBlur(src,(0,0),14))
    M=np.zeros(w.shape[:2],np.float32); M[P//2:-(P//2),P//2:-(P//2)]=1; M=cv2.GaussianBlur(M,(0,0),P/6)[...,None]; B[y0-P:y1+P,x0-P:x1+P]=w*(1-M)+F*M
fill(B,(262,826,448,682),30); fill(B,(378,712,1274,1374),26,-345 if 0 else 352)
np.save('letras/fundo.npy',B.astype(np.float16)); cv2.imwrite('trabalho/fundo.jpg',cv2.resize(B,(1080,1440)))
