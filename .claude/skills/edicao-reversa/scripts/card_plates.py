# clean card plates (ref = last frame coords, scale 1.0) without any text
import numpy as np,cv2,json,subprocess,sys,glob
mo=json.load(open('cardmo.json'))
ocr={}
for f in glob.glob('ocr/o_*.json'): ocr.update({int(k):v for k,v in json.load(open(f)).items()})
def frames(a,n):
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a/60),"-i","editado/editado.mp4","-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b=p.stdout.read(1080*1920*3)
        if len(b)<1080*1920*3: break
        yield np.frombuffer(b,np.uint8).reshape(1920,1080,3)
EV=json.load(open('txt/events.json'))
def tmask(i,shape=(1920,1080)):
    m=np.zeros(shape,np.uint8)
    for e in EV:
        if e[3]=="h" and e[0]-6<=i<e[1]+6: m[e[4]-60:e[4]+170]=1
    for t,sc,box in ocr.get(i,[]):
        cv2.fillPoly(m,[np.array(box,np.int32)],1)
    return cv2.dilate(m,np.ones((31,31),np.uint8))
only=sys.argv[1:] 
for a,o in mo.items():
    if only and a not in only: continue
    a0=o[0][0]; n=len(o)
    # ocr frames inside card
    idx=[r[0] for r in o if r[0]%6==0]
    # the frame nearest to end that is OCR'd
    best=np.zeros((1920,1080,3),np.uint8); have=np.zeros((1920,1080),bool); allm=np.ones((1920,1080),bool)
    fr={}
    for j,F in enumerate(frames(a0,n)):
        i=a0+j
        if i%6 and j!=n-1: continue
        fr[i]=F.copy()
    order=sorted(fr,reverse=True)
    for i in order:
        rec=o[i-a0]; M=np.array(rec[2:],np.float32).reshape(2,3).copy(); M[:,2]*=4
        al=cv2.warpAffine(fr[i],M,(1080,1920),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        ii=i if i%6==0 else i-(i%6)
        m=tmask(ii); 
        if i%6: m=np.maximum(m,tmask(ii+6))
        mal=cv2.warpAffine(m,M,(1080,1920),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_NEAREST)>0
        take=(~mal)&(~have)
        best[take]=al[take]; have|=take
    last=fr[max(fr)]
    band=np.zeros((1920,1080),bool); band[1540:1700]=True
    for e in EV:
        if e[3]=="h" and e[0]<a0+n and e[1]>a0: band[e[4]-60:e[4]+170]=True
    fb=(~have)&(~band); best[fb]=last[fb]; have|=fb
    hole=(~have).astype(np.uint8)
    print(a,"hole px",int(hole.sum()),flush=True)
    if hole.any(): best=cv2.inpaint(best,hole,7,cv2.INPAINT_TELEA)
    cv2.imwrite(f'cardsrc/plate_{a}.png',best); cv2.imwrite(f'cardsrc/hole_{a}.png',hole*255)
