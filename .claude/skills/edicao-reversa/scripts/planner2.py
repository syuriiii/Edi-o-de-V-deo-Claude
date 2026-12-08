import sys,json
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *
from render2 import seg_transforms,getA,lowerr,overlay_mask
from ecc import ecc_refine
import color as col
LUT=None; LUT256=None
SHARP=float(os.environ.get("SHARP","0.3"))   # nitidez leve para igualar a referência (CapCut/iPhone)
def _lut256():
    """65^3 -> 256^3 por interpolação trilinear (sem degraus de cor/manchas)."""
    global LUT256
    if LUT256 is None:
        c=f"{P}/lut256.npy"
        if os.path.exists(c): LUT256=np.load(c)
        else:
            L65=np.load(f"{P}/lut65.npy").astype(np.float32)
            g=np.arange(256,dtype=np.float32)*64/255; i0=np.minimum(np.floor(g).astype(int),63); fr=g-i0
            def ex(L,ax):
                sh=[1,1,1,1]; sh[ax]=256
                return np.take(L,i0,axis=ax)*(1-fr.reshape(sh))+np.take(L,i0+1,axis=ax)*fr.reshape(sh)
            LUT256=np.clip(np.round(ex(ex(ex(L65,0),1),2)),0,255).astype(np.uint8); np.save(c,LUT256)
    return LUT256
def apply_color(img):
    global LUT
    if LUT is None:
        p=f"{P}/lut65.npy"
        LUT=np.load(p) if os.path.exists(p) else False
    if LUT is False: return col.apply(img,np.load(f"{P}/colorC.npy"))
    q=(img.astype(np.uint16)*64+127)//255
    return LUT[q[...,0],q[...,1],q[...,2]]
def apply_color_hq(img):
    if not os.path.exists(f"{P}/lut65.npy"): return col.apply(img,np.load(f"{P}/colorC.npy")).astype(np.float32)
    L=_lut256(); return L[img[...,0],img[...,1],img[...,2]].astype(np.float32)
def plate(fr,A):
    w=cv2.warpAffine(fr,A,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    o=apply_color_hq(w)
    if SHARP>0: o=np.clip(o+SHARP*(o-cv2.GaussianBlur(o,(0,0),1.0)),0,255)
    return o
def plate_small_err(fr,A,E):
    # fast error at quarter res
    A4=A.copy(); A4[:, :]*=0.25
    w=cv2.warpAffine(cv2.resize(fr,(360,640),interpolation=cv2.INTER_AREA),np.hstack([A[:,:2],A[:,2:]*0.25]),(270,480),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    w=apply_color(w).astype(np.float32); e=cv2.resize(E,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)
    return float(np.median(np.abs(w-e).max(2)))
class Planner:
    def __init__(s,a2): s.T=seg_transforms(a2); s.R=Reader(); s.lastA={}
    def plates(s,i,E):
        t=i/60; res=[]
        for si,sg in enumerate(segs):
            if si not in s.T or not (sg["t0"]-0.55<=t<=sg["t1"]+0.55): continue
            A=getA(s.T,si,i); x=(t+sg["d"])*RF
            ks=sorted({int(np.floor(x))-1,int(np.floor(x)),int(np.ceil(x)),int(np.ceil(x))+1})
            best=None
            for k in ks:
                fr=s.R.get(sg["f"],k)
                if fr is None: continue
                # raw 1440 -> quarter 360 : A maps raw1440->ed1080; small: raw360->ed270 = A with same linear part, t/4
                e=plate_small_err(fr,A,E)
                if best is None or e<best[0]: best=(e,k,A)
            if best is None: continue
            e,k,A=best
            if e>5:
                fr=s.R.get(sg["f"],k)
                cands=[A]+([s.lastA[si]] if si in s.lastA else [])
                for A0 in cands:
                    A2,cc=ecc_refine(fr,E,A0,0.25,60)
                    if cc>0.6:
                        A3,cc3=ecc_refine(fr,E,A2,0.5,30)
                        e2=plate_small_err(fr,A3,E)
                        if e2<e: e,A=e2,A3
                    if e<5: break
                if e<5: s.lastA[si]=A
            if e<35: res.append((e,si,k,A))
        res.sort(key=lambda b:b[0])
        if res and res[0][0]<6: res=res[:1]
        return res[:2]
