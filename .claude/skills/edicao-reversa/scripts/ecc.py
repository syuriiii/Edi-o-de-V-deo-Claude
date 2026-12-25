import sys,json,time
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *; from color import *
def ecc_refine(raw,E,A0,scale=0.5,iters=60):
    # raw full 1440x2560, E 1080x1920, A0 full-res affine raw->E
    S=np.diag([scale,scale,1.0])
    rs=cv2.resize(raw,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); es=cv2.resize(E,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    rg=cv2.cvtColor(rs,cv2.COLOR_BGR2GRAY).astype(np.float32); eg=cv2.cvtColor(es,cv2.COLOR_BGR2GRAY).astype(np.float32)
    # ECC finds warp W such that  template(x) ~ input(W x); template=E, input=raw -> W maps E coords to raw coords (inverse of A)
    A3=np.vstack([A0,[0,0,1]]); Ai=np.linalg.inv(S@A3@np.linalg.inv(S))[:2].astype(np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,iters,1e-5)
    try:
        cc,W=cv2.findTransformECC(eg,rg,Ai,cv2.MOTION_AFFINE,crit,None,5)
    except cv2.error: return A0,0
    W3=np.vstack([W,[0,0,1]]); A=np.linalg.inv(S)@np.linalg.inv(W3)@S
    return A[:2],cc
if __name__=="__main__":
    pass
    for r in an[::40]:
        c=[]
        if not c: continue
        c=c[0]; s=segs[c["s"]]; E=next(ed_frames(r["i"],1)); fr=R.get(s["f"],c["k"])
        t=time.time(); A,cc=ecc_refine(fr,E,warpM(c["M"]),0.5); A2,cc2=ecc_refine(fr,E,A,1.0,30); dt=time.time()-t
        print(r["i"],"%.2fs"%dt,"cc %.4f %.4f"%(cc,cc2),"scale %.5f tx %.2f ty %.2f"%(np.hypot(A2[0,0],A2[1,0]),A2[0,2],A2[1,2]))
