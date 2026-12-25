import sys,json,os
sys.argv=["x"]
exec(open(""+__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"final.py")+"").read().split('if __name__=="__main__":')[0])
from PIL import Image,ImageDraw,ImageFont
FD=(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2"))+"/fonts/")
def line_alpha(txt,font,size,track,cy,scale=0.5):
    f=ImageFont.truetype(FD+font,int(size*scale))
    widths=[f.getlength(c) for c in txt]; W=sum(widths)+track*scale*(len(txt)-1)
    im=Image.new("L",(int(1080*scale),int(1920*scale)),0); d=ImageDraw.Draw(im)
    x=540*scale-W/2; bb=f.getbbox("x"); yoff=cy*scale-(bb[1]+bb[3])/2
    for c,w in zip(txt,widths): d.text((x,yoff),c,font=f,fill=255); x+=w+track*scale
    return np.array(im)>127
R=Reader(); res={}
HL={"h1":(3200,"Essa aprendizagem","mais significativa"),"h2":(4640,"Restaurante","da leitura"),"h3":(5130,"Restaurante","da matemática"),
    "h4":(6200,"Uma leitura fluida","com compreensão"),"h5":(7020,"Detetive","das palavras"),"h6":(8470,"Aprende e compreende","aplica e registra")}
for k,(i,t1,t2) in HL.items():
    E=next(ed_frames(i,1)).astype(np.float32); ps=PLAN.get(i)
    Cp=plate(R.get(segs[ps[0][1]]["f"],ps[0][2]),np.array(ps[0][3]))
    M=(E.min(2)>215)&((E.max(2)-E.min(2))<35)&(Cp.min(2)<200)
    M[:1000]=0; M[1700:]=0
    Ms=cv2.resize(M.astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA)>0
    ys=np.where(Ms.any(1))[0]
    def score(A,Mref): return (A&Mref).sum()-0.7*(A&~Mref).sum()
    best=None
    for font in ["PlayfairI700.ttf","PlayfairI800.ttf","PlayfairI900.ttf"]:
        for size in range(110,200,6):
            for tr in [-6,-3,0]:
                for cy in range(1240,1480,6):
                    A=line_alpha(t2,font,size,tr,cy); s=score(A,Ms)
                    if best is None or s>best[0]: best=(s,font,size,tr,cy)
    s,font,size,tr,cy=best
    # refine
    for size2 in range(size-5,size+6,1):
        for cy2 in range(cy-5,cy+6,1):
            for tr2 in [tr-1.5,tr,tr+1.5]:
                A=line_alpha(t2,font,size2,tr2,cy2); s2=score(A,Ms)
                if s2>best[0]: best=(s2,font,size2,tr2,cy2)
    A2=line_alpha(t2,*best[1:])
    Mr=Ms&~cv2.dilate(A2.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    bt=None
    for font in ["Arimo400.ttf","Arimo500.ttf","Arimo600.ttf"]:
        for size in range(40,110,3):
            for cy in range(1150,1420,4):
                A=line_alpha(t1,font,size,0,cy); s=score(A,Mr)
                if bt is None or s>bt[0]: bt=(s,font,size,0,cy)
    s,font,size,tr,cy=bt
    for size2 in range(size-2,size+3):
        for cy2 in range(cy-3,cy+4):
            for tr2 in [-2,-1,0,1,2]:
                A=line_alpha(t1,font,size2,tr2,cy2); s2=score(A,Mr)
                if s2>bt[0]: bt=(s2,font,size2,tr2,cy2)
    res[k]={"frame":i,"top":[t1]+list(bt[1:]),"bot":[t2]+list(best[1:]),"cover":float((A2|line_alpha(t1,*bt[1:]))[Ms].mean())}
    print(k,res[k],flush=True)
json.dump(res,open((os.environ.get("PROJ",os.path.expanduser("~/projetos/video2"))+"/txt/hl_fit.json"),"w"),ensure_ascii=False,default=float)
