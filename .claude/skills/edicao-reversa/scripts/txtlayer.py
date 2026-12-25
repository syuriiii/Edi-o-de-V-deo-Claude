# Recreated text layers (captions in Jost/Futura-like, highlights Arimo + Playfair Display Italic)
import json,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
P=os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")); FD=P+"/fonts/"
EV=json.load(open(P+"/txt/events.json"))
HLFIT=json.load(open(P+"/txt/hl_fit.json"))
HL_START={"Essa aprendizagem":3137,"Restaurante|da leitura":4586,"Restaurante|da matemática":5077,"Uma leitura fluida":6116,"Detetive":6967,"Aprende e compreende":8345}
CAP=dict(font="Jost.ttf",size=56,wt=380,track=0.5,cy=1453,lh=54,dx=2,dy=3,blur=6,op=0.9)
HLP=dict(dx=2,dy=4,blur=8,op=0.85,anim=9)
def _line(d,txt,f,track,cx,cy):
    ws=[f.getlength(c) for c in txt]; W=sum(ws)+track*(len(txt)-1); x=cx-W/2
    bb=f.getbbox("x"); y=cy-(bb[1]+bb[3])/2
    for c,w in zip(txt,ws): d.text((x,y),c,font=f,fill=255); x+=w+track
def cap_alpha(t):
    f=ImageFont.truetype(FD+CAP["font"],CAP["size"]); f.set_variation_by_axes([CAP["wt"]])
    im=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(im); L=t.split("|")
    y0=CAP["cy"]-CAP["lh"]*(len(L)-1)/2
    for n,l in enumerate(L): _line(d,l,f,CAP["track"],540,y0+n*CAP["lh"])
    return np.array(im).astype(np.float32)/255
def hl_alpha(t):
    t1,t2=t.split("|"); key=[k for k,v in HLFIT.items() if v["top"][0]==t1 and v["bot"][0]==t2][0]; h=HLFIT[key]
    top=ImageFont.truetype(FD+"Arimo500.ttf",h["top"][2]); bot=ImageFont.truetype(FD+"PlayfairI800.ttf",125)
    A=Image.new("L",(1080,1920),0); _line(ImageDraw.Draw(A),t1,top,h["top"][3],540,h["top"][4])
    B=Image.new("L",(1080,1920),0); _line(ImageDraw.Draw(B),t2,bot,-8,540,1328)
    return np.array(A).astype(np.float32)/255,np.array(B).astype(np.float32)/255
def shadow(a,dx,dy,blur,op):
    s=cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(1080,1920)); s=cv2.GaussianBlur(s,(0,0),blur); return np.clip(s*op,0,1)
_cache={}
def event_at(i):
    for s,e,t,k in EV:
        if k=="h":
            for kk,v in HL_START.items():
                if t.startswith(kk) or t==kk: s=min(s,v)
        if s<=i<e: return s,e,t,k
    return None
def layers(i):
    """returns (alpha, shadow, removal_mask) for edited frame i, or None"""
    ev=event_at(i)
    if not ev: return None
    s,e,t,k=ev
    if t not in _cache:
        if len(_cache)>3: _cache.pop(next(iter(_cache)))
        if k=="c":
            a=cap_alpha(t); sh=shadow(a,CAP["dx"],CAP["dy"],CAP["blur"],CAP["op"]); _cache[t]=(a,None,sh)
        else:
            A,B=hl_alpha(t); _cache[t]=(A,B,None)
    a,b,sh=_cache[t]
    if k=="c":
        rm=cv2.dilate((np.maximum(a,sh)>0.03).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
        return a,sh,rm
    # highlight with entry animation: fade + blur + rise
    p=min(1.0,(i-s+1)/HLP["anim"]); ease=1-(1-p)**3
    def anim(x,rise):
        if p>=1: return x
        x=cv2.warpAffine(x,np.float32([[1,0,0],[0,1,rise*(1-ease)]]),(1080,1920))
        bl=10*(1-ease)
        if bl>0.3: x=cv2.GaussianBlur(x,(0,0),bl)
        return x*ease
    A=anim(a,12); B=anim(b,28); al=np.maximum(A,B)
    sh=shadow(al,HLP["dx"],HLP["dy"],HLP["blur"],HLP["op"])
    full=np.maximum(a,b)
    rm=cv2.dilate((np.maximum(full,shadow(full,2,4,8,1))>0.03).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51)))
    if p<1: rm=cv2.dilate(rm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    return al,sh,rm
def draw(img,al,sh):
    out=img.astype(np.float32)*(1-sh[...,None]); return out*(1-al[...,None])+255*al[...,None]
def removal(i):
    m=None
    for j in (i-4,i,i+4):
        L=layers(j)
        if L is not None: m=L[2] if m is None else np.maximum(m,L[2])
    return m
# ---- caption pop animation (new): scale 0.86->1 (ease-out-back) + fade, 6 frames
def _pop(al,sh,r,cy):
    if r>=6: return al,sh
    p=(r+1)/6; s=1+2.2*(p-1)**3+1.2*(p-1)**2; s=0.86+0.14*s; f=min(1,p*1.7)
    M=cv2.getRotationMatrix2D((540,cy),0,s)
    return cv2.warpAffine(al,M,(1080,1920))*f, cv2.warpAffine(sh,M,(1080,1920))*f
def layers_anim(i):
    ev=event_at(i)
    if not ev: return None
    L=layers(i)
    if ev[3]=="c": al,sh=_pop(L[0],L[1],i-ev[0],CAP["cy"]); return al,sh,L[2]
    return L
_cc={}
def draw_caption(img,txt,r):
    if txt not in _cc:
        if len(_cc)>3: _cc.pop(next(iter(_cc)))
        a=cap_alpha(txt); _cc[txt]=(a,shadow(a,CAP["dx"],CAP["dy"],CAP["blur"],CAP["op"]))
    a,sh=_pop(*_cc[txt],r,CAP["cy"]); return draw(img,a,sh)
