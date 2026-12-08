import json,numpy as np,cv2,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
FD="fonts/"; mo=json.load(open('cardmo.json'))
EV=[e for e in json.load(open('txt/events.json')) if e[3]=="h"]
cards=json.load(open('cards.json'))
def frame(i):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(i/60),"-i","editado/editado.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(1920,1080,3)
def line_alpha(txt,font,size,track,cy,sc=0.5):
    f=ImageFont.truetype(FD+font,int(size*sc)); ws=[f.getlength(c) for c in txt]; W=sum(ws)+track*sc*(len(txt)-1)
    im=Image.new("L",(int(1080*sc),int(1920*sc)),0); d=ImageDraw.Draw(im); x=540*sc-W/2; bb=f.getbbox("x"); y=cy*sc-(bb[1]+bb[3])/2
    for c,w in zip(txt,ws): d.text((x,y),c,font=f,fill=255); x+=w+track*sc
    return np.array(im)>127
res={}
for a,b,t,k,ytop in EV:
    card=[c for c in cards if c[0]<=a<c[1]]
    if not card: continue
    c0=str(card[0][0]); i=min(b,card[0][1])-10
    E=frame(i).astype(np.int16)
    rec=mo[c0][i-int(c0)]; M=np.array(rec[2:],np.float32).reshape(2,3).copy(); M[:,2]*=4
    Pl=cv2.warpAffine(cv2.imread(f'cardsrc/plate_{c0}.png'),M,(1080,1920)).astype(np.int16)
    T=(E.min(2)>215)&((E.max(2)-E.min(2))<35); D=Pl.min(2)<190
    Ms=cv2.resize((T&D).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA)>0
    Ds=cv2.resize(D.astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA)>0
    sc=lambda A:(A&Ms).sum()-0.7*(A&~Ms&Ds).sum()
    t1,t2=t.split("|")
    best=None
    for font in ["PlayfairI700.ttf","PlayfairI800.ttf","PlayfairI900.ttf"]:
        for size in range(100,170,5):
            for tr in [-9,-6,-3]:
                for cy in range(ytop+30,ytop+110,4):
                    s=sc(line_alpha(t2,font,size,tr,cy))
                    if best is None or s>best[0]: best=(s,font,size,tr,cy)
    s,font,size,tr,cy=best
    for s2 in range(size-4,size+5):
        for c2 in range(cy-3,cy+4):
            for tr2 in (tr-1.5,tr,tr+1.5):
                v=sc(line_alpha(t2,font,s2,tr2,c2))
                if v>best[0]: best=(v,font,s2,tr2,c2)
    A2=line_alpha(t2,*best[1:]); Mr=Ms&~cv2.dilate(A2.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    bt=None
    for font in ["Arimo400.ttf","Arimo500.ttf","Arimo600.ttf"]:
        for size in range(50,85,2):
            for tr in (-2,0,2):
                for cy in range(ytop-12,ytop+13,3):
                    A=line_alpha(t1,font,size,tr,cy); v=(A&Mr).sum()-0.7*(A&~Mr&Ds).sum()
                    if bt is None or v>bt[0]: bt=(v,font,size,tr,cy)
    res[t]={"frame":i,"top":[t1]+list(bt[1:]),"bot":[t2]+list(best[1:])}
    print(t,res[t],flush=True)
json.dump(res,open('txt/hl_fit_cards.json','w'),ensure_ascii=False,default=float)
