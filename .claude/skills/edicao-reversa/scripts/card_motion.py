# per-card global similarity (relative to last frame) at 1/4 res
import numpy as np,cv2,json,subprocess,sys
cards=json.load(open('cards.json'))[:-1]
def frames(a,n,sc=4):
    W,H=1080//sc,1920//sc
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a/60),"-i","editado/editado.mp4","-frames:v",str(n),"-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
    out=[]
    while True:
        b=p.stdout.read(W*H)
        if len(b)<W*H: break
        out.append(np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32))
    return out
res={}
for a,b in cards:
    F=frames(a,b-a); ref=F[-1]; H,W=ref.shape
    mask=np.ones_like(ref,np.uint8); mask[int(1250/4):int(1650/4)]=0  # text band out
    out=[]; M=np.eye(2,3,dtype=np.float32)
    for j in range(len(F)-1,-1,-1):
        try:
            cc,M=cv2.findTransformECC(ref,F[j],M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,1e-5),mask,3)
        except cv2.error: cc=0
        out.append([a+j,float(cc)]+M.ravel().tolist())
    out=out[::-1]; res[a]=out
    s0=np.hypot(out[0][2],out[0][5]); print(a,b,"scale first->last",round(s0,4),"cc min",round(min(o[1] for o in out),3),"tx",round(out[0][4]*4,1),round(out[0][7]*4,1),flush=True)
json.dump(res,open('cardmo.json','w'))
