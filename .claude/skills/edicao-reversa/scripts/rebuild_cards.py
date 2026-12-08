# Reconstrução "Minha história": takes espelhados + cartões limpos (zoom) + textos novos + combinar suave
import sys,os,json,glob,subprocess,math
os.environ.setdefault("RAWFPS","60"); os.environ.setdefault("NED","10121")
S="/home/user/Edi-o-de-V-deo-Claude/.claude/skills/edicao-reversa/scripts"; sys.path.insert(0,S)
from common import *
from planner2 import plate
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
P=os.environ["PROJ"]; NED=10121; LOGO=9818
CARDS=[tuple(c) for c in json.load(open(f"{P}/cards.json"))[:-1]]
MO=json.load(open(f"{P}/cardmo.json"))
PLAN={}
for f in sorted(glob.glob(f"{P}/plan*.json")): PLAN.update({int(k):v for k,v in json.load(open(f)).items()})
EV=json.load(open(f"{P}/txt/events.json"))
R=Reader()
# ---------- card transforms: linear fit of scale/translation per card ----------
CT={}
for a,b in CARDS:
    o=MO[str(a)]; I=np.array([r[0] for r in o]); Ms=np.array([r[2:] for r in o])
    co=[np.polyfit(I,Ms[:,j],1) for j in range(6)]; CT[a]=co
def card_M(a,i):
    co=CT[a]; M=np.array([np.polyval(c,i) for c in co],np.float32).reshape(2,3); M[:,2]*=4; return M
_pl={}
def card_plate(a):
    if a not in _pl:
        if len(_pl)>2: _pl.pop(next(iter(_pl)))
        p=f"{P}/cardsrc/plate_{a}_new.png"
        if not os.path.exists(p): p=f"{P}/cardsrc/plate_{a}.png"
        _pl[a]=cv2.imread(p)
    return _pl[a]
def card_frame(a,i):
    return cv2.warpAffine(card_plate(a),card_M(a,i),(1080,1920),flags=cv2.INTER_CUBIC,borderValue=(255,255,255)).astype(np.float32)
def card_of(i):
    for a,b in CARDS:
        if a<=i<b: return a
    return None
# ---------- talking plates ----------
def best_plan(i):
    p=PLAN.get(i)
    return p[0] if p else None
_last={}
def talk_desc(i):
    p=best_plan(i)
    if p is None: return None
    e,si,k,A=p; return (si,k-i,np.array(A))
def talk_frame(si,koff,A,i):
    k=i+koff; fr=None
    for d in (0,-1,1,-2,2,-3,3):
        fr=R.get(segs[si]["f"],k+d)
        if fr is not None: break
    if fr is None: return None
    return plate(fr,A)[:, ::-1].astype(np.float32)
# scene descriptor per frame (for cut detection)
def scene(i):
    if i>=LOGO: return ("logo",)
    a=card_of(i)
    if a is not None: return ("card",a)
    d=talk_desc(i)
    if d is None: return ("none",)
    return ("talk",d[0],d[1],d[2])
def same(s1,s2):
    if s1[0]!=s2[0]: return False
    if s1[0]=="card": return s1[1]==s2[1]
    if s1[0]=="talk":
        if s1[1]!=s2[1] or abs(s1[2]-s2[2])>4: return False
        sc1=np.hypot(*s1[3][:,0]); sc2=np.hypot(*s2[3][:,0])
        return abs(sc1-sc2)<0.02 and np.abs(s1[3][:,2]-s2[3][:,2]).max()<25
    return True
SC=[scene(i) for i in range(NED)]
for i in range(NED):
    if SC[i][0]=="none":
        j=i-1
        while j>=0 and SC[j][0]=="none": j-=1
        if j>=0 and SC[j][0]=="talk": SC[i]=SC[j]
runs=[]; s=0
for i in range(1,NED+1):
    if i==NED or not same(SC[i],SC[i-1]): runs.append((s,i)); s=i
# merge tiny runs (planner noise) into neighbours
def _merge(runs):
    out=[]
    for a,b in runs:
        if out and b-a<4 and SC[a][0]=="talk" and SC[out[-1][0]][0]=="talk":
            for j in range(a,b): SC[j]=SC[out[-1][1]-1]
            out[-1]=(out[-1][0],b)
        else: out.append((a,b))
    return out
runs=_merge(runs)
from scipy.ndimage import median_filter,gaussian_filter1d
for a,b in runs:
    if SC[a][0]=="talk":
        A=np.array([SC[j][3] for j in range(a,b)]).reshape(b-a,6)
        if b-a>=5: A=median_filter(A,size=(min(15,(b-a)//2*2+1),1),mode="nearest")
        A=gaussian_filter1d(A,sigma=4,axis=0,mode="nearest") if b-a>=9 else np.repeat(np.median(A,0,keepdims=True),b-a,0)
        ko=int(np.median([SC[j][2] for j in range(a,b)]))
        for n,j in enumerate(range(a,b)): SC[j]=("talk",SC[a][1],ko,A[n].reshape(2,3))
CUTS=[a for a,b in runs[1:]]
MIXN=18
def base_of(sc,i):
    if sc[0]=="card": return card_frame(sc[1],i)
    if sc[0]=="logo": return logo_frame(max(i,LOGO))
    if sc[0]=="talk":
        f=talk_frame(sc[1],sc[2],sc[3],i)
        return f
    return None
_logo={}
def logo_frame(i):
    if i not in _logo:
        if len(_logo)>4: _logo.pop(next(iter(_logo)))
        _logo[i]=next(ed_frames(i,1)).astype(np.float32)
    return _logo[i]
GROUPS=[]
for c in CUTS:
    if GROUPS and c-GROUPS[-1][-1]<MIXN: GROUPS[-1].append(c)
    else: GROUPS.append([c])
MIXW=[]
for g in GROUPS:
    a=g[0]-MIXN//2; b=g[-1]+MIXN//2; MIXW.append((a,b,g[0]-1,g[-1]))
def base(i):
    for a,b,l,r in MIXW:
        if a<=i<b:
            L=SC[l]; Rr=SC[r]; x=(i-a+0.5)/(b-a); w=x*x*(3-2*x)
            fl=base_of(L,i); fr=base_of(Rr,i)
            if fl is None: return fr
            if fr is None: return fl
            return fl*(1-w)+fr*w
    return base_of(SC[i],i)
# ---------- text ----------
FD=P+"/fonts/"
CAP=dict(font="Jost.ttf",size=55,wt=400,track=0,cy=1615,lh=54,dx=2,dy=3,blur=6,op=0.9)
def _line(d,txt,f,track,cx,cy):
    ws=[f.getlength(c) for c in txt]; W=sum(ws)+track*(len(txt)-1); x=cx-W/2
    bb=f.getbbox("x"); y=cy-(bb[1]+bb[3])/2
    for c,w in zip(txt,ws): d.text((x,y),c,font=f,fill=255); x+=w+track
def shadow(a,dx,dy,blur,op):
    s=cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(1080,1920)); return np.clip(cv2.GaussianBlur(s,(0,0),blur)*op,0,1)
_tc={}
def cap_layers(t):
    if t not in _tc:
        if len(_tc)>6: _tc.pop(next(iter(_tc)))
        f=ImageFont.truetype(FD+CAP["font"],CAP["size"]); f.set_variation_by_axes([CAP["wt"]])
        im=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(im); L=t.split("|"); y0=CAP["cy"]-CAP["lh"]*(len(L)-1)/2
        for n,l in enumerate(L): _line(d,l,f,CAP["track"],540,y0+n*CAP["lh"])
        a=np.array(im).astype(np.float32)/255; _tc[t]=(a,shadow(a,CAP["dx"],CAP["dy"],CAP["blur"],CAP["op"]))
    return _tc[t]
HLS=dict(top=("Arimo500.ttf",66,-2,3),bot=("PlayfairI800.ttf",128,-7.5,67))
HL_MAXW=900   # largura máxima do conjunto (margem >= 90 px de cada lado)
def hl_layers(t,ytop):
    key=(t,ytop)
    if key not in _tc:
        if len(_tc)>6: _tc.pop(next(iter(_tc)))
        t1,t2=t.split("|")
        def width(fn,sz,tr,txt):
            f=ImageFont.truetype(FD+fn,sz); return sum(f.getlength(c) for c in txt)+tr*(len(txt)-1)
        wmax=max(width(*HLS["top"][:3],t1),width(*HLS["bot"][:3],t2)); k=min(1.0,HL_MAXW/wmax)
        out=[]; cy1=ytop+HLS["top"][3]+(1-k)*30
        for txt,(fn,sz,tr,dy),cy in ((t1,HLS["top"],cy1),(t2,HLS["bot"],cy1+(HLS["bot"][3]-HLS["top"][3])*k)):
            f=ImageFont.truetype(FD+fn,max(8,round(sz*k))); im=Image.new("L",(1080,1920),0); _line(ImageDraw.Draw(im),txt,f,tr*k,540,cy)
            out.append(np.array(im).astype(np.float32)/255)
        _tc[key]=tuple(out)
    return _tc[key]
def pop(al,sh,r,cy,n=6):
    if r>=n: return al,sh
    p=(r+1)/n; s=1+2.2*(p-1)**3+1.2*(p-1)**2; s=0.86+0.14*s; f=min(1,p*1.7)
    M=cv2.getRotationMatrix2D((540,cy),0,s); return cv2.warpAffine(al,M,(1080,1920))*f,cv2.warpAffine(sh,M,(1080,1920))*f
def draw(img,al,sh): out=img*(1-sh[...,None]); return out*(1-al[...,None])+255*al[...,None]
def add_text(i,img):
    for e in EV:
        a,b,t,k=e[:4]
        if not (a<=i<b): continue
        if k=="c":
            al,sh=cap_layers(t); al,sh=pop(al,sh,i-a,CAP["cy"]); img=draw(img,al,sh)
        else:
            A,B=hl_layers(t,e[4]); p=min(1.0,(i-a+1)/9); ease=1-(1-p)**3
            def an(x,rise):
                if p>=1: return x
                x=cv2.warpAffine(x,np.float32([[1,0,0],[0,1,rise*(1-ease)]]),(1080,1920)); bl=10*(1-ease)
                if bl>0.3: x=cv2.GaussianBlur(x,(0,0),bl)
                return x*ease
            al=np.maximum(an(A,12),an(B,28)); img=draw(img,al,shadow(al,2,4,8,0.85))
    return img
def render(i):
    img=base(i)
    if img is None: img=np.full((1920,1080,3),255,np.float32)
    if i<LOGO: img=add_text(i,img)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if a<0: print(len(CUTS),CUTS); print(MIXW); sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    for i in range(a,b):
        p.stdin.write(render(i).tobytes())
        if i%300==0: print(i,flush=True)
    p.stdin.close(); p.wait()
