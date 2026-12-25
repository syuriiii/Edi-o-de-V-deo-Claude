"""Monta o vídeo final do estilo-uchoa (gancho + imagens atrás da pessoa + legenda), 1080x1920, 30 fps.
Uso: python3 montar.py <projeto> [--saida final/video.mp4] [--inicio s] [--dur s]
Precisa de: <projeto>/bruto.mp4, trabalho/{palavras.json,alpha.mp4,cabeca.json}, timeline.json, imgs/...
Modos da timeline (veja exemplos/timeline_exemplo.json):
  split    = gancho em tela dividida: imagem em cima (inteira, fundo dela desfocado), pessoa embaixo, legenda na linha do meio
  full     = imagem em tela cheia com zoom lento (gancho versão 1)
  full_cut = imagem em tela cheia + pessoa recortada no canto inferior esquerdo, escala 0,62 (gancho versão 1)
  box      = imagem num retângulo ATRÁS da pessoa (a cabeça passa na frente da borda de baixo)
  none     = só a pessoa e a legenda"""
import sys,os,json,glob,subprocess,argparse,numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from legendas import load_words,chunks
SKILL=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap=argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--saida"); ap.add_argument("--inicio",type=float,default=0); ap.add_argument("--dur")
A=ap.parse_args(); P=A.projeto
W,H,FPS=1080,1920,30
cfg=json.load(open(os.path.join(P,"timeline.json")))
def resolve(p):
    if p is None: return None
    q=os.path.join(P,p)
    if not os.path.exists(q):            # aceita "imgs/pasta/04_*" (índice da folha do buscar_cenas_tmdb)
        m=sorted(glob.glob(q)); q=m[0] if m else q
    return q
TL=[(e["t"],resolve(e.get("img")),e.get("modo","box"),e) for e in cfg["trocas"]]
HOOK_END=cfg.get("gancho_fim",3.45)
# ---------- valores aprovados (MANUAL §3-§5) ----------
BOX_W,BOX_MAXH,BOX_MAXA,BOX_TOP_MIN,BOX_SOBREPOE=705,640,4/3,30,110
CAP_FONT,CAP_SIZE,CAP_TRACK,CAP_Y,CAP_Y_SPLIT=os.path.join(SKILL,"fontes","CreatoDisplay-Bold.otf"),52,-0.02,1500,960
SH_BLUR,SH_OFF,SH_OPAC=7,3,0.6
def prep_box(p,o):
    im=Image.open(p).convert("RGB"); w,h=im.size
    if "crop" in o: l,t,r,b=o["crop"]; im=im.crop((int(l*w),int(t*h),int(r*w),int(b*h))); w,h=im.size
    a=w/h; MA=o.get("maxa",BOX_MAXA); fx=o.get("fx",0.5)
    if a>MA: nw=int(h*MA); x0=int(min(max(0,fx*w-nw/2),w-nw)); im=im.crop((x0,0,x0+nw,h)); a=MA
    bw=BOX_W; bh=int(bw/a)
    if bh>BOX_MAXH: bh=BOX_MAXH; bw=int(bh*a)
    return np.array(im.resize((bw,bh),Image.LANCZOS)).astype(np.float32)
def prep_full(p):
    im=Image.open(p).convert("RGB"); w,h=im.size; s=max(W/w,H/h)*1.08
    return np.array(im.resize((int(w*s),int(h*s)),Image.LANCZOS)).astype(np.float32)
FONT=ImageFont.truetype(CAP_FONT,CAP_SIZE); TRACK=CAP_TRACK*CAP_SIZE
def render_cap(t):
    pad=40; asc,desc=FONT.getmetrics(); tw=int(FONT.getlength(t)+TRACK*(len(t)-1))+2
    img=Image.new("L",(tw+2*pad,asc+desc+2*pad),0); d=ImageDraw.Draw(img)
    for i,ch in enumerate(t): d.text((pad+FONT.getlength(t[:i])+TRACK*i,pad),ch,font=FONT,fill=255)   # espaçamento -1
    txt=np.array(img).astype(np.float32)/255
    sh=np.roll(np.array(img.filter(ImageFilter.GaussianBlur(SH_BLUR))).astype(np.float32)/255,SH_OFF,axis=0)*SH_OPAC
    return txt,sh
CAPS=[(s,e,*render_cap(t)) for s,e,t in chunks(load_words(P))]
def draw_cap(fr,t,cy):
    for s,e,txt,sh in CAPS:
        if s<=t<e:
            h,w=txt.shape; x=(W-w)//2; y=cy-h//2-6; reg=fr[y:y+h,x:x+w]
            reg*=(1-sh)[...,None]; reg[:]=reg*(1-txt[...,None])+255*txt[...,None]; return
HT=json.load(open(os.path.join(P,"trabalho","cabeca.json")))
def seg_bottom(k):   # base do retângulo = topo da cabeça mais alto do trecho (p10) + 110 px de sobreposição
    s0=TL[k][0]; s1=TL[k+1][0] if k+1<len(TL) else 1e9
    v=HT[int(s0*FPS):int(min(s1,len(HT)/FPS)*FPS)] or [500]
    return int(np.percentile(v,10))+BOX_SOBREPOE
def seg_at(t):
    k=0
    for i,s in enumerate(TL):
        if s[0]<=t: k=i
    return k
out=A.saida or os.path.join(P,"final","video.mp4"); os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True)
src=os.path.join(P,"bruto.mp4"); ss=["-ss",str(A.inicio)]; tt=["-t",A.dur] if A.dur else []
dv=subprocess.Popen(["ffmpeg","-v","error"]+ss+["-i",src]+tt+["-vf",f"fps={FPS},scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
da=subprocess.Popen(["ffmpeg","-v","error"]+ss+["-i",os.path.join(P,"trabalho","alpha.mp4")]+tt+["-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-"]+ss+tt+["-i",src,
    "-map","0:v","-map","1:a","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
    "-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
cache={}; n=0
while True:
    b=dv.stdout.read(W*H*3); a=da.stdout.read(W*H)
    if len(b)<W*H*3 or len(a)<W*H: break
    t=A.inicio+n/FPS; n+=1
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    al=(np.frombuffer(a,np.uint8).reshape(H,W).astype(np.float32)/255)[...,None]
    k=seg_at(t); s0,p,mode,o=TL[k]; s1=TL[k+1][0] if k+1<len(TL) else 1e9
    cy=CAP_Y
    if mode=="box":
        if (p,"b") not in cache: cache[(p,"b")]=prep_box(p,o)
        im=cache[(p,"b")]; bh,bw=im.shape[:2]; bb=seg_bottom(k)
        if bb-bh<BOX_TOP_MIN:           # cabeça muito alta: diminui a imagem em vez de escondê-la
            key=(p,"s",bb)
            if key not in cache:
                sc=(bb-BOX_TOP_MIN)/bh; cache[key]=np.array(Image.fromarray(im.astype(np.uint8)).resize((int(bw*sc),bb-BOX_TOP_MIN),Image.LANCZOS)).astype(np.float32)
            im=cache[key]; bh,bw=im.shape[:2]
        x=(W-bw)//2; y=max(BOX_TOP_MIN,bb-bh)
        comp=fr.copy(); comp[y:y+bh,x:x+bw]=im
        fr=comp*(1-al)+fr*al            # pessoa por cima da imagem
    elif mode=="split":
        cy=CAP_Y_SPLIT
        if (p,"sp") not in cache:
            im=Image.open(p).convert("RGB"); w0,h0=im.size
            bg=im.resize((W,int(h0*W/w0)),Image.LANCZOS); y0=max(0,(bg.height-960)//2)
            bg=bg.crop((0,y0,W,y0+960)).filter(ImageFilter.GaussianBlur(28))
            bg=np.array(bg).astype(np.float32)*0.55             # fundo desfocado e escurecido
            v=HT[0:int(HOOK_END*FPS)]; cy0=int(np.clip(np.percentile(v,10)-140,0,960))   # metade de baixo: 140 px acima da cabeça
            cache[(p,"sp")]=(bg,im,cy0)
        bg,im,cy0=cache[(p,"sp")]
        z=1.0+0.05*min(1,t/HOOK_END)                               # zoom lento 1,00 -> 1,05
        fh=int(960*z); fw=int(im.width*fh/im.height)
        fg=np.array(im.resize((fw,fh),Image.BILINEAR)).astype(np.float32)
        top=bg.copy(); oy=(fh-960)//2; ox=(W-fw)//2
        if ox>=0: top[:,ox:ox+fw]=fg[oy:oy+960]
        else: top[:]=fg[oy:oy+960,-ox:-ox+W]
        o2=np.empty_like(fr); o2[:960]=top; o2[960:]=fr[cy0:cy0+960]; fr=o2
    elif mode in("full","full_cut"):
        if (p,"f") not in cache: cache[(p,"f")]=prep_full(p)
        big=cache[(p,"f")]; bh,bw=big.shape[:2]; fx,fy=o.get("foco",[0.5,0.5])
        sc=1.0+0.06*(t-s0)/max(0.1,s1-s0)                          # zoom lento 6%
        ww=min(bw,int(W*1.08/sc)); hh=min(bh,int(H*1.08/sc))
        x0=min(max(0,int(fx*bw)-ww//2),bw-ww); y0=min(max(0,int(fy*bh)-hh//2),bh-hh)
        bg=np.array(Image.fromarray(big[y0:y0+hh,x0:x0+ww].astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)
        if mode=="full_cut":
            S=0.62; pw,ph=int(W*S),int(H*S); x=-40; y=H-ph
            pf=np.array(Image.fromarray(fr.astype(np.uint8)).resize((pw,ph),Image.BILINEAR)).astype(np.float32)[:,-x:]
            pa=(np.array(Image.fromarray((al[...,0]*255).astype(np.uint8)).resize((pw,ph),Image.BILINEAR)).astype(np.float32)/255)[...,None][:,-x:]
            reg=bg[y:y+ph,0:x+pw]; reg[:]=reg*(1-pa)+pf*pa
        fr=bg
    draw_cap(fr,t,cy)
    enc.stdin.write(fr.clip(0,255).astype(np.uint8).tobytes())
    if n%300==0: print(n,"quadros",flush=True)
enc.stdin.close(); enc.wait(); print("pronto:",n,"quadros ->",out)
