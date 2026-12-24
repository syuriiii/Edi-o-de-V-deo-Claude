import sys,json
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *; from color import feats
a2=json.load(open(f"{P}/a2.json")); R=Reader()
X=[];Y=[]
for si,rec in a2.items():
    g=[r for r in rec if r["cc"]>0.985 and "A" in r][::4][:6]
    s=segs[int(si)]
    for r in g:
        E=next(ed_frames(r["i"],1)); fr=R.get(s["f"],r["k"])
        if fr is None: continue
        A=np.array(r["A"]); w=cv2.warpAffine(fr,A,(1080,1920),flags=cv2.INTER_CUBIC)
        valid=cv2.warpAffine(np.ones(fr.shape[:2],np.uint8),A,(1080,1920))>0
        hi=cv2.dilate(w,np.ones((5,5),np.uint8)); lo=cv2.erode(w,np.ones((5,5),np.uint8))
        flat=(hi.astype(int)-lo).max(2)<18
        ok=valid&flat
        idx=np.flatnonzero(ok.ravel()); idx=idx[::45]
        X.append(w.reshape(-1,3)[idx]); Y.append(E.reshape(-1,3)[idx])
X=np.concatenate(X).astype(np.float32); Y=np.concatenate(Y).astype(np.float32)
print("samples",len(X))
# robust poly first
keep=np.ones(len(X),bool)
for it in range(3):
    C=np.linalg.lstsq(feats(X[keep]/255),Y[keep]/255,rcond=None)[0]
    res=np.abs(feats(X/255)@C*255-Y).max(1); keep=res<max(10,np.percentile(res,85))
print("poly med",np.median(res))
# binned LUT residual on top of poly (only inliers within 40)
N=33; q=np.clip(np.round(X/255*(N-1)).astype(int),0,N-1)
lin=q[:,0]*N*N+q[:,1]*N+q[:,2]
pred=feats(X/255)@C*255; r=Y-pred
ok=np.abs(r).max(1)<40
cnt=np.bincount(lin[ok],minlength=N**3); acc=np.stack([np.bincount(lin[ok],weights=r[ok,c],minlength=N**3) for c in range(3)],1)
corr=np.where(cnt[:,None]>=15,acc/np.maximum(cnt[:,None],1),0).reshape(N,N,N,3)
w=np.minimum(cnt/15,1).reshape(N,N,N)
# smooth correction
def box(a):
    o=a.copy(); n=np.ones_like(a[...,0]) if a.ndim==4 else None
    for ax in range(3):
        p=np.pad(o,[(1,1) if i==ax else (0,0) for i in range(o.ndim)],mode="edge")
        sl=lambda k:tuple(slice(k,k+o.shape[ax]) if i==ax else slice(None) for i in range(o.ndim))
        o=(p[sl(0)]+p[sl(1)]+p[sl(2)])/3
    return o
cw=box(corr*w[...,None]); ww=box(w)[...,None]
corr_s=np.where(ww>0.05,cw/np.maximum(ww,1e-6),0)
g=np.linspace(0,255,N); G=np.stack(np.meshgrid(g,g,g,indexing="ij"),-1).reshape(-1,3)
T=(feats(G/255)@C*255).reshape(N,N,N,3)+corr_s
T=np.clip(T,0,255)
# upsample to 65 via linear
def up(T):
    for ax in range(3):
        a=np.moveaxis(T,ax,0); b=np.empty((2*a.shape[0]-1,)+a.shape[1:]); b[0::2]=a; b[1::2]=(a[:-1]+a[1:])/2; T=np.moveaxis(b,0,ax)
    return T
T65=up(T).astype(np.float32)
np.save(f"{P}/lut65.npy",T65)
qq=np.clip(np.round(X/255*64).astype(int),0,64); predL=T65[qq[:,0],qq[:,1],qq[:,2]]
res2=np.abs(predL-Y).max(1)
print("lut med",np.median(res2),"p90",np.percentile(res2,90))
sat=(X.max(1)-X.min(1))>80
print("saturated: poly",np.median(res[sat]),"lut",np.median(res2[sat]),sat.sum())
