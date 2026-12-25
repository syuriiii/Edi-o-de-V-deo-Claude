from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2,os
FONT=os.environ.get("CAPTION_FONT",os.path.expanduser("~/projetos/video2/fonts/Jost.ttf"))
def alpha(txt,size=51,wt=400,track=3.2,y_top=1424):
    f=ImageFont.truetype(FONT,size); f.set_variation_by_axes([wt])
    W=sum(f.getlength(ch) for ch in txt)+track*(len(txt)-1)
    a=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(a); x=540-W/2
    # place so that ascender top of 'd'-like glyph sits at y_top: use font ascent metrics
    asc_off=f.getbbox("d")[1]
    for ch in txt: d.text((x,y_top-asc_off),ch,font=f,fill=255); x+=f.getlength(ch)+track
    return np.array(a).astype(np.float32)/255
def shadow(a,dx,dy,blur,op):
    M=np.float32([[1,0,dx],[0,1,dy]]); s=cv2.warpAffine(a,M,(1080,1920))
    if blur>0: s=cv2.GaussianBlur(s,(0,0),blur)
    return np.clip(s*op,0,1)
def draw(img,txt,params=None):
    p=params or {}
    a=alpha(txt,**{k:v for k,v in p.items() if k in("size","wt","track","y_top")})
    s=shadow(a,p.get("dx",0),p.get("dy",2),p.get("blur",3),p.get("op",0.5))
    out=img.astype(np.float32)*(1-s[...,None])
    out=out*(1-a[...,None])+255*a[...,None]
    return out
