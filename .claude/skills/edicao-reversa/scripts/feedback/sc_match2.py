import numpy as np,cv2,subprocess,json
RAW=np.load("raw_low.npy"); RF=24000/1001
def edf(i):
    p=subprocess.run(["ffmpeg","-v","error","-ss",f"{i/60:.5f}","-i","editado/editado.mp4","-frames:v","1","-vf","scale=270:480","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(480,270,3)
orb=cv2.ORB_create(4000)
def affine(E,Rf):
    g1=cv2.cvtColor(Rf,cv2.COLOR_BGR2GRAY); g2=cv2.cvtColor(E,cv2.COLOR_BGR2GRAY)
    k1,d1=orb.detectAndCompute(g1,None); k2,d2=orb.detectAndCompute(g2,None)
    m=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True).match(d1,d2)
    a=np.float32([k1[x.queryIdx].pt for x in m]); b=np.float32([k2[x.trainIdx].pt for x in m])
    A,inl=cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=2)
    return A,int(inl.sum())
SHOTS=[(0,93,37.0),(117,229,37.0),(229,286,37.0),(286,372,37.0),(372,431,37.0),(455,487,37.0),(488,625,45.0),(711,895,45.0),(5766,5933,-15.5),(6080,6139,-15.5),(6139,6295,-15.5)]
res=[]
for a,b,off in SHOTS:
    mids=[a+(b-a)//4, (a+b)//2, b-(b-a)//4]
    Es=[edf(i) for i in mids]
    # mask: lower part only (avoid top b-roll band and captions)
    best=None
    for d in np.arange(-4,4.01,1/RF):
        ks=[int(round((i/60+off+d)*RF)) for i in mids]
        if min(ks)<0 or max(ks)>=len(RAW): continue
        if best is None or True: pass
    # affine from mid frame vs raw at guess
    k0=int(round((mids[1]/60+off)*RF)); A,n=affine(Es[1],RAW[min(max(k0,0),len(RAW)-1)])
    sc=[]
    for d in np.arange(-5,5.01,1/RF):
        err=0
        for i,E in zip(mids,Es):
            k=int(round((i/60+off+d)*RF))
            if not 0<=k<len(RAW): err=1e9;break
            W=cv2.warpAffine(RAW[k],A,(270,480),borderMode=cv2.BORDER_REPLICATE)
            m=np.zeros((480,270),bool); m[200:330]=1; m[350:]=1
            err+=np.abs(W.astype(np.float32)-E)[m].mean()
        sc.append((err,d))
    err,d=min(sc)
    # refine affine at best k, iterate once
    k=int(round((mids[1]/60+off+d)*RF)); A,n=affine(Es[1],RAW[k])
    s=np.hypot(A[0,0],A[1,0])
    print(a,b,"off",round(off+d,3),"err",round(err/3,1),"scale",round(s,3),"t",A[:,2].round(1),"inl",n,flush=True)
    res.append([a,b,off+d,A.tolist()])
json.dump(res,open("shots.json","w"))
