# Feedback da mãe: insere fotos da Ana (cartão animado sobre fundo desfocado) em 4 momentos; legenda redesenhada por cima
import sys,os,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import photo
from PIL import Image,ImageDraw,ImageFont
P=os.path.expanduser("~/projetos/mae"); F=P+"/fotos/"
crop=cv2.imread(F+"f1_livro.jpg")[760:2286]; cv2.imwrite(F+"f1_cert_crop.jpg",crop)
# (início, fim, foto, rot0, zdir)  — foto totalmente na tela entre início e fim
INS=[(3996,4296,F+"f1_livro.jpg",-5,1),(5724,6090,F+"f3_certificado.jpg",-5,1),(6090,6414,F+"f2_medalha.jpg",5,-1),(7026,7260,F+"f1_cert_crop.jpg",5,1)]
MIX=18
GROUPS=[(3996,4296),(5724,6414),(7026,7260)]   # sequências contínuas de fotos (B->C troca foto com foto)
CAPS=[(3996,4038,"ela adora"),(4038,4068,"vir, tanto"),(4074,4092,"que o dia"),(4098,4158,"do reforço,"),(4158,4194,"um dia antes ela"),
      (4194,4218,"já fica"),(4218,4296,"toda ansiosa, toda"),
      (5724,5820,"O desenvolvimento dela,"),(5820,5880,"a autonomia que ela"),(5880,5946,"tem, a confiança"),(5994,6024,"tem nela"),(6024,6090,"mesma, hoje,"),
      (6108,6144,"dela poder"),(6144,6192,"ler, dela"),(6192,6264,"poder escolher"),(6264,6294,"um lanche,"),(6294,6324,"ela ver"),
      (6324,6378,"um cardápio,"),(6378,6414,"ela poder,"),
      (7026,7098,"que você tinha, eles"),(7104,7164,"foram atingidos?"),(7170,7260,"Foram, superou,")]
WIN=[(a-MIX,b+MIX) for a,b in GROUPS]
def edf_iter(a,b):
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{a/60:.5f}","-i",P+"/editado/editado.mp4","-frames:v",str(b-a),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    for i in range(a,b): yield i,np.frombuffer(p.stdout.read(1080*1920*3),np.uint8).reshape(1920,1080,3).astype(np.float32)
def photo_at(i):
    """photo layer for frame i (photo-to-photo crossfade inside a group), or None"""
    act=[x for x in INS if x[0]-MIX<=i<x[1]+MIX]
    if not act: return None
    def fr(x): a,b,p,rot,zd=x; n=b-a+MIX; return photo.frame(p,i-(a-MIX),n,rot0=rot,zdir=zd)
    if len(act)==1: return fr(act[0])
    x1,x2=sorted(act,key=lambda x:x[0])[:2]; c=x2[0]
    t=(i-(c-MIX)+0.5)/MIX; w=min(1,max(0,t)); w=w*w*(3-2*w)
    return slide(fr(x1),fr(x2),w)
def slide(under,over,w):
    """'over' entra pela direita empurrando 'under' para a esquerda (sem sobrepor imagens)"""
    if w<=0: return under
    if w>=1: return over
    dx=int(round(1080*(1-w))); out=np.empty_like(under)
    out[:, :dx]=under[:, 1080-dx:] if dx>0 else out[:, :0]
    out[:, dx:]=over[:, :1080-dx]
    return out
def weight(i):
    for a,b in GROUPS:
        if a-MIX<=i<a: x=(i-(a-MIX)+0.5)/MIX; return x*x*(3-2*x)
        if a<=i<b: return 1.0
        if b<=i<b+MIX: x=(i-b+0.5)/MIX; return 1-x*x*(3-2*x)
    return 0.0
CS=dict(size=58,wt=380,track=1.0,base=1488,dx=2,dy=3,blur=6,op=0.9)
_tc={}
def cap(t):
    if t not in _tc:
        f=ImageFont.truetype(P+"/sc/Jost.ttf",CS["size"]); f.set_variation_by_axes([CS["wt"]])
        im=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(im)
        ws=[f.getlength(c) for c in t]; W=sum(ws)+CS["track"]*(len(t)-1); x=540-W/2
        for c,w in zip(t,ws): d.text((x,CS["base"]),c,font=f,fill=255,anchor="ls"); x+=w+CS["track"]
        a=np.array(im).astype(np.float32)/255
        s=cv2.warpAffine(a,np.float32([[1,0,CS["dx"]],[0,1,CS["dy"]]]),(1080,1920)); s=np.clip(cv2.GaussianBlur(s,(0,0),CS["blur"])*CS["op"],0,1)
        _tc[t]=(a,s)
    return _tc[t]
def pop(al,sh,r,n=6):
    if r>=n: return al,sh
    p=(r+1)/n; s=1+2.2*(p-1)**3+1.2*(p-1)**2; s=0.86+0.14*s; f=min(1,p*1.7)
    M=cv2.getRotationMatrix2D((540,CS["base"]-15),0,s); return cv2.warpAffine(al,M,(1080,1920))*f,cv2.warpAffine(sh,M,(1080,1920))*f
def render(i,E):
    w=weight(i)
    if w<=0: return E
    ph=photo_at(i)
    entering=any(a-MIX<=i<a for a,b in GROUPS)
    img=slide(E,ph,w) if entering else slide(ph,E,1-w)
    if w>=1:
        for a,b,t in CAPS:
            if a<=i<b:
                al,sh=pop(*cap(t),i-a); img=img*(1-sh[...,None]); img=img*(1-al[...,None])+255*al[...,None]
    return img
if __name__=="__main__":
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if out=="frames":
        os.makedirs(P+"/t",exist_ok=True); st=int(os.environ.get("STEP","1"))
        for i,E in edf_iter(a,b):
            if (i-a)%st==0: cv2.imwrite(f"{P}/t/f_{i}.jpg",np.clip(render(i,E),0,255).astype(np.uint8))
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","60","-i","-","-c:v","libx264","-crf","12","-preset","slow","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    for i,E in edf_iter(a,b): p.stdin.write(np.clip(render(i,E),0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
