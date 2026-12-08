# Vídeo 3 (Lídia): reconstrução sobre os brutos — fala espelhada, cartões ilustrados (originais + novos),
# papel rasgado do pacote da cliente, "combinar" suave entre cenas, textos novos.
import sys,os,json,glob,subprocess
os.environ.setdefault("RAWFPS","60"); os.environ.setdefault("NED","9071"); os.environ.setdefault("PROJ","/root/projetos/video3")
S="/home/user/Edi-o-de-V-deo-Claude/.claude/skills/edicao-reversa/scripts"; sys.path.insert(0,S)
from common import *
from planner2 import plate
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
P=os.environ["PROJ"]; NED=9071; LOGO=8768; W,H=1080,1920
FD=P+"/fonts/"
PLAN={}
for f in sorted(glob.glob(f"{P}/plan*.json")): PLAN.update({int(k):v for k,v in json.load(open(f)).items()})
EV=json.load(open(f"{P}/txt/events.json")) if os.path.exists(f"{P}/txt/events.json") else []
INFO={int(k):v for k,v in json.load(open(f"{P}/assets/cards.json")).items()}
R=None
# ---------------- cards ----------------
PURPLE=(121,91,191); TEAL=(9,111,104); MAROON=(163,59,97); BLUE=(29,87,184); PURP3=(104,65,126); GRAY=(63,49,56); VPURP=(96,58,132)
SN="c_Snigletwght800.ttf"
# (start, end, illustration, plate, lines)   line = (font, text, rgb)
CARDS=[
 (1200,1386,1788,7064,[("j","60 minutos com",GRAY),("s","objetivos claros",BLUE)]),        # novo
 (1578,1710,1578,1578,[("s","Aula em movimento",PURPLE)]),
 (1788,1880,1788,1788,[("s","Lousa e jogos",TEAL)]),
 (2127,2289,1578,2872,[("j","Aprender em",GRAY),("s","todo lugar",MAROON)]),                            # novo
 (2826,2933,2872,2872,[("s","Maravilhado!",MAROON)]),                                      # original, entra antes
 (3128,3233,3128,3128,[("b","Vínculo e acolhimento",VPURP)]),
 (3936,4265,5668,1788,[("j","Criar um caminho",GRAY),("s","cada vez mais leve",TEAL)]),     # novo
 (5031,5160,1578,5668,[("j","Pulando para a",GRAY),("s","matemática!",PURPLE)]),           # novo
 (5316,5522,1788,1578,[("j","Fomos para a",GRAY),("s","matemática",PURPLE)]),              # novo
 (5668,5830,5668,5668,[("j","Cada conquista",GRAY),("s","abre uma porta",PURPLE)]),
 (6108,6330,3128,3128,[("b","Acolhimento e humanização",VPURP)]),                          # novo
 (7064,7224,7064,7064,[("j","Parceria em",GRAY),("s","engrenagem",BLUE)]),
 (7620,7774,2872,8006,[("s","Tudo mais leve",PURP3)]),                                     # novo
 (8006,8158,8006,8006,[("s","Vontade de voltar",PURP3)]),
 (8244,8429,3128,7064,[("j","Pelo amor que",GRAY),("s","eu transmito",BLUE)]),             # novo
]
SIZE={1578:72,1788:98,2872:100,8006:73,5668:95,7064:105,3128:62}
_as={}
def asset(kind,a):
    k=(kind,a)
    if k not in _as:
        if kind=="plate": _as[k]=cv2.imread(f"{P}/assets/plate_{a}.png").astype(np.float32)
        else:
            z=np.load(f"{P}/assets/ill_{a}.npz"); _as[k]=(z["F"].astype(np.float32),z["A"].astype(np.float32)/255)
    return _as[k]
def font(name,size):
    if name=="j":
        f=ImageFont.truetype(FD+"Jost.ttf",size); f.set_variation_by_axes([400]); return f
    return ImageFont.truetype(FD+SN,size)
def card_layout(c):
    """precompute: illustration placement, label glyph layers"""
    s,e,ill,pl,lines=c
    F,A=asset("ill",ill); sb=INFO[pl]["bb"]; sw,sh=sb[2]-sb[0],sb[3]-sb[1]
    k=min(sw*1.0/F.shape[1],sh*1.0/F.shape[0])
    if ill==pl: k=1.0
    cx,cy=(sb[0]+sb[2])/2,(sb[1]+sb[3])/2
    L={"k":k,"c":(cx,cy),"glyphs":[],"band":None}
    two=len(lines)==2
    for n,(fn,txt,col) in enumerate(lines):
        if fn=="j":
            size=round(78*(1 if pl!=7064 else 0.97)); top=1170
        elif fn=="b":
            size=SIZE[3128]; top=None
        else:
            size=SIZE[pl] if not two else (95 if pl!=7064 else 105)
            if two and pl in (1578,1788,5668,7064): size=min(size,100)
            top=1220 if not two else 1300
            if not two and pl in (1788,2872): top=1206
            if not two and pl==8006: top=1216
        f=font("s" if fn=="b" else fn,size); wd=f.getlength(txt)
        if wd>820: size=int(size*820/wd); f=font("s" if fn=="b" else fn,size); wd=f.getlength(txt)
        if fn=="b":
            bq=f.getbbox("Ab"); top=1254-(bq[3]-bq[1])//2
            hw=max(wd/2+40,407); L["band"]=(int(540-hw),1194,int(540+hw),1314)
        bbx=f.getbbox("Ab"); y=top-bbx[1]
        x=540-wd/2
        L.setdefault("lines",[]).append(dict(size=size,base=y+f.getmetrics()[0],xs=[],ws=[]))
        for ch in txt:
            cw=f.getlength(ch); L["lines"][-1]["xs"].append(round(x,2)); L["lines"][-1]["ws"].append(round(cw,2))
            if ch!=" ":
                im=Image.new("L",(int(cw+40),int(size*1.6)),0); ImageDraw.Draw(im).text((20,0),ch,font=f,fill=255)
                L["glyphs"].append((n,int(x)-20,int(y),np.array(im).astype(np.float32)/255,np.array(col[::-1],np.float32)))
            else: L["glyphs"].append((n,None,None,None,None))
            x+=cw
    return L
_lay={}
def ease_out(p): p=min(max(p,0),1); return 1-(1-p)**3
def ease_out_back(p,s=1.5): p=min(max(p,0),1); return 1+(s+1)*(p-1)**3+s*(p-1)**2
def card_frame_py(ci,i):
    c=CARDS[ci]; s,e,ill,pl,lines=c
    if ci not in _lay: _lay[ci]=card_layout(c)
    L=_lay[ci]; r=i-s
    img=asset("plate",pl).copy()
    # illustration: fade + scale-in (frames 4..16), then a very slow breathing zoom
    p=(r-4)/12.0
    if p>0:
        F,A=asset("ill",ill); sc=L["k"]*(0.9+0.1*ease_out_back(p,1.2))*(1+0.025*max(0,r-16)/max(1,e-s))
        al=min(1,p*1.6)
        cx,cy=L["c"]; h0,w0=F.shape[:2]
        M=np.float32([[sc,0,cx-w0*sc/2],[0,sc,cy-h0*sc/2]])
        fw=cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_CUBIC); aw=cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_LINEAR)*al
        img=img*(1-aw[...,None])+fw*aw[...,None]
    # label band (polaroid card): grows left->right
    t0=16
    if L["band"] is not None:
        x0,y0,x1,y1=L["band"]; pb=ease_out((r-12)/8)
        if pb>0:
            xe=int(x0+(x1-x0)*pb); img[y0:y1,x0:xe]=np.array((150,190,254),np.float32); t0=20
    # typed glyphs, 2 frames per char, each pops (3 frames)
    for g,(n,x,y,gl,col) in enumerate(L["glyphs"]):
        rr=r-t0-g*2.0-(6 if n==1 else 0)
        if rr<0: break
        if gl is None: continue
        a=min(1,(rr+1)/3); dy=int(round(6*(1-ease_out((rr+1)/4))))
        h_,w_=gl.shape; ys,xs=y+dy,x
        y0,y1=max(0,ys),min(H,ys+h_); x0,x1=max(0,xs),min(W,xs+w_)
        if y1<=y0 or x1<=x0: continue
        ga=gl[y0-ys:y1-ys,x0-xs:x1-xs][...,None]*a
        img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-ga)+col*ga
    return img
REMO=P+"/remotion/out/"
class _CR:
    def __init__(s,path,n): s.path=path; s.n=n; s.gen=None; s.pos=0; s.cache={}
    def _start(s,r):
        s.p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(r/60),"-i",s.path,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE); s.pos=r
    def get(s,r):
        r=min(max(r,0),s.n-1)
        if r in s.cache: return s.cache[r]
        if s.gen is None or r<s.pos or r>s.pos+90: s._start(r); s.gen=True
        last=None
        while s.pos<=r:
            b=s.p.stdout.read(W*H*3)
            if len(b)<W*H*3: s.n=s.pos; break
            s.cache[s.pos]=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); s.pos+=1
            if len(s.cache)>12:
                for k in sorted(s.cache)[:4]: del s.cache[k]
        return s.cache.get(r, s.cache[max(s.cache)] if s.cache else None)
_cr={}
def card_frame_remo(ci,i):
    c=CARDS[ci]; p=REMO+f"card-{c[0]}.mp4"
    if not os.path.exists(p) or os.environ.get("NOREMO"): return card_frame_py(ci,i)
    if ci not in _cr:
        for k in list(_cr):
            if abs(k-ci)>1: _cr.pop(k)
        _cr[ci]=_CR(p,c[1]-c[0])
    return _cr[ci].get(i-c[0]).astype(np.float32)
def card_of(i):
    for n,c in enumerate(CARDS):
        if c[0]<=i<c[1]: return n
    return None
# ---------------- paper pack ----------------
TEAR_WHITE=[(802,833),(1880,1910),(3631,3653),(4265,4291),(5522,5546),(5986,6014),(6725,6767),(7774,7809),(8429,8473)]
PK="/root/projetos/video2/papel_dl/npy/"
PACK_INFO={"01":(23,29),"02":(24,34),"03":(31,37),"04":(26,31),"05":(24,29),"06":(24,32),"07":(21,28),"08":(23,31),"09":(23,37),"10":(26,29),"14":(23,31)}
PACK=[(n,)+PACK_INFO[n] for n in ["01","08","03","02","05","04","06","07","09"]]
TEARS=[]
for (s0,ew),(pk,to,te) in zip(TEAR_WHITE,PACK):
    r0=ew-23; we=r0+int(np.ceil((te-to+3)*2.5)); TEARS.append((s0,we,r0,pk,to,te))
_pk={}
def pack_frame(n,f):
    if n not in _pk: _pk[n]=np.load(PK+f"p{n}.npy",mmap_mode="r")
    A_=_pk[n]; f=min(max(f,0),len(A_)-1); i0=int(f); i1=min(i0+1,len(A_)-1); w=f-i0
    return A_[i0].astype(np.float32)*(1-w)+A_[i1].astype(np.float32)*w
def tear_of(i):
    for t in TEARS:
        if t[0]<=i<t[1]: return t
    return None
# ---------------- talking plates ----------------
def talk_desc(i):
    p=PLAN.get(i)
    if not p: return None
    e,si,k,A=p[0]; return (si,k-i,np.array(A))
def talk_frame(si,koff,A,i):
    k=i+koff; fr=None
    for d in (0,-1,1,-2,2,-3,3,-4,4,-6,6):
        fr=R.get(segs[si]["f"],k+d)
        if fr is not None: break
    if fr is None: return None
    return plate(fr,A)[:, ::-1].astype(np.float32)
def scene(i):
    if i>=LOGO: return ("logo",)
    c=card_of(i)
    if c is not None: return ("card",c)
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
# frames with no plan (paper, under original cards' edges): take the next talk scene (paper reveals it), else previous
for i in range(NED):
    if SC[i][0]=="none":
        j=i+1
        while j<NED and SC[j][0]=="none" and j-i<90: j+=1
        if j<NED and SC[j][0]=="talk" and tear_of(i): SC[i]=SC[j]; continue
        j=i-1
        while j>=0 and SC[j][0]=="none": j-=1
        if j>=0: SC[i]=SC[j]
runs=[]; s=0
for i in range(1,NED+1):
    if i==NED or not same(SC[i],SC[i-1]): runs.append((s,i)); s=i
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
MIXN=18
def in_tear(c): return any(s0-2<=c<=we+2 for s0,we,*_ in TEARS)
CUTS=[a for a,b in runs[1:] if not in_tear(a)]
GROUPS=[]
for c in CUTS:
    if GROUPS and c-GROUPS[-1][-1]<MIXN: GROUPS[-1].append(c)
    else: GROUPS.append([c])
MIXW=[(g[0]-MIXN//2,g[-1]+MIXN//2,g[0]-1,g[-1]) for g in GROUPS]
_logo={}
def logo_frame(i):
    if i not in _logo:
        if len(_logo)>4: _logo.pop(next(iter(_logo)))
        _logo[i]=next(ed_frames(i,1)).astype(np.float32)
    return _logo[i]
def base_of(sc,i):
    if sc[0]=="card": return card_frame_remo(sc[1],i)
    if sc[0]=="logo": return logo_frame(max(i,LOGO))
    if sc[0]=="talk": return talk_frame(sc[1],sc[2],sc[3],i)
    return None
def base(i):
    for a,b,l,r in MIXW:
        if a<=i<b:
            x=(i-a+0.5)/(b-a); w=x*x*(3-2*x)
            fl=base_of(SC[l],i); fr=base_of(SC[r],i)
            if fl is None: return fr
            if fr is None: return fl
            return fl*(1-w)+fr*w
    return base_of(SC[i],i)
# ---------------- text ----------------
CAP=json.load(open(f"{P}/txt/cap_style.json")) if os.path.exists(f"{P}/txt/cap_style.json") else dict(font="Jost.ttf",size=50,wt=400,track=0,cy=1560,lh=52,dx=2,dy=3,blur=6,op=0.9)
def _line(d,txt,f,track,cx,cy):
    ws=[f.getlength(c) for c in txt]; Wd=sum(ws)+track*(len(txt)-1); x=cx-Wd/2
    bb=f.getbbox("x"); y=cy-(bb[1]+bb[3])/2
    for c,w in zip(txt,ws): d.text((x,y),c,font=f,fill=255); x+=w+track
def shadow(a,dx,dy,blur,op):
    s=cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H)); return np.clip(cv2.GaussianBlur(s,(0,0),blur)*op,0,1)
_tc={}
def cap_layers(t):
    if t not in _tc:
        if len(_tc)>6: _tc.pop(next(iter(_tc)))
        f=ImageFont.truetype(FD+CAP["font"],CAP["size"]); f.set_variation_by_axes([CAP["wt"]])
        im=Image.new("L",(W,H),0); d=ImageDraw.Draw(im); Ls=t.split("|"); y0=CAP["cy"]-CAP["lh"]*(len(Ls)-1)/2
        for n,l in enumerate(Ls): _line(d,l,f,CAP["track"],540,y0+n*CAP["lh"])
        a=np.array(im).astype(np.float32)/255; _tc[t]=(a,shadow(a,CAP["dx"],CAP["dy"],CAP["blur"],CAP["op"]))
    return _tc[t]
HLS=dict(top=("Arimo500.ttf",104,-1,3),bot=("PlayfairI800.ttf",90,-5.3,83))
HL_MAXW=900
def hl_layers(t,ytop):
    key=(t,ytop)
    if key not in _tc:
        if len(_tc)>6: _tc.pop(next(iter(_tc)))
        t1,t2=t.split("|")
        def width(fn,sz,tr,txt):
            f=ImageFont.truetype(FD+fn,sz); return sum(f.getlength(c) for c in txt)+tr*(len(txt)-1)
        wmax=max(width(*HLS["top"][:3],t1),width(*HLS["bot"][:3],t2)); k=min(1.0,HL_MAXW/wmax)
        out=[]; cy1=ytop+HLS["top"][3]+(1-k)*40
        for txt,(fn,sz,tr,dy),cy in ((t1,HLS["top"],cy1),(t2,HLS["bot"],cy1+(HLS["bot"][3]-HLS["top"][3])*k)):
            f=ImageFont.truetype(FD+fn,max(8,round(sz*k))); im=Image.new("L",(W,H),0); _line(ImageDraw.Draw(im),txt,f,tr*k,540,cy)
            out.append(np.array(im).astype(np.float32)/255)
        _tc[key]=tuple(out)
    return _tc[key]
def pop(al,sh,r,cy,n=6):
    if r>=n: return al,sh
    p=(r+1)/n; s=1+2.2*(p-1)**3+1.2*(p-1)**2; s=0.86+0.14*s; f=min(1,p*1.7)
    M=cv2.getRotationMatrix2D((540,cy),0,s); return cv2.warpAffine(al,M,(W,H))*f,cv2.warpAffine(sh,M,(W,H))*f
def draw(img,al,sh): out=img*(1-sh[...,None]); return out*(1-al[...,None])+255*al[...,None]
def text_ok(i):
    if i>=LOGO or card_of(i) is not None: return False
    t=tear_of(i)
    if t:
        s0,we,r0,pk,to,te=t; f=to+(i-r0)*24/60
        return f>=to+0.6*(te-to)
    return True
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
                x=cv2.warpAffine(x,np.float32([[1,0,0],[0,1,rise*(1-ease)]]),(W,H)); bl=10*(1-ease)
                if bl>0.3: x=cv2.GaussianBlur(x,(0,0),bl)
                return x*ease
            al=np.maximum(an(A,12),an(B,28)); img=draw(img,al,shadow(al,2,4,8,0.85))
    return img
# ---------------- frame ----------------
def render(i):
    img=base(i)
    if img is None: img=np.full((H,W,3),255,np.float32)
    t=tear_of(i)
    if t:
        s0,we,r0,pk,to,te=t; f=to+(i-r0)*24/60
        fr=pack_frame(pk,f); a=np.clip((fr-55)/95.0,0,1)**0.8
        img=img*(1-a[...,None])+fr[...,None]*a[...,None]
    if text_ok(i): img=add_text(i,img)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    R=Reader()
    if out=="info": print(len(CUTS),CUTS); print(MIXW); print(TEARS); sys.exit()
    if out.endswith(".png") or out=="frames":
        for i in range(a,b,max(1,int(os.environ.get("STEP","1")))):
            cv2.imwrite(f"{P}/t/f_{i}.jpg",render(i))
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    for i in range(a,b):
        p.stdin.write(render(i).tobytes())
        if i%300==0: print(i,flush=True)
    p.stdin.close(); p.wait()
