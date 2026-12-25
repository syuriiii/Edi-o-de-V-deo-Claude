import subprocess,numpy as np,cv2,glob,sys
from scipy.ndimage import gaussian_filter1d
P='PROJETO_AQUI/'; S='/tmp/'
png=cv2.imread(glob.glob(P+'drive/*RETRO/*_IMG_5425.PNG')[0]); W,H=1920,1080
raw=subprocess.run(['ffmpeg','-v','error','-i',P+'ref/intro.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,478,848,3)
r=np.load(P+'ref/reg.npz')['h']
from scipy.signal import medfilt
h=np.stack([[gaussian_filter1d(medfilt(np.pad(r[:,i,j],9,'edge'),7),2)[9:-9] for j in range(3)] for i in range(2)]).transpose(2,0,1)
sx,sy=W/848,H/478
def T(A): # de sm(848x478)->frame  para png(px)->1920x1080
    pre=np.diag([848/png.shape[1],478/png.shape[0],1]); A3=np.vstack([A,[0,0,1]]); post=np.diag([sx,sy,1]); return (post@A3@pre)
# mascara: area do logo, no espaco da arte
mk=np.zeros(png.shape[:2],np.float32); q=png.shape[1]/848
cv2.rectangle(mk,(int(72*q),int(105*q)),(int(800*q),int(296*q)),1,-1); cv2.rectangle(mk,(int(405*q),int(240*q)),(int(735*q),int(352*q)),1,-1); mk=cv2.GaussianBlur(mk,(0,0),7)
b_=png.copy()
for _ in range(2): b_=cv2.bilateralFilter(b_,9,70,4)
png=cv2.addWeighted(png,.38,b_,.62,0)
tests=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None
out=None if tests else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','PROJETO_AQUI/rt/public/v/intro.mp4'],stdin=subprocess.PIPE)
res=[]
for i in (tests or range(len(F))):
    A=T(h[i]); up=cv2.resize(F[i],(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    w=cv2.warpPerspective(png,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    m=cv2.warpPerspective(mk,A,(W,H))
    lo=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
    # luz do video (baixa freq) aplicada na arte nitida; onde a luz/faisca difere, fica o video
    R=(lo(up,9)+14)/(lo(w,9)+14); y=w*np.clip(R,.3,3)+0
    df=lo(np.abs(lo(up,2.2)-lo(y,2.2)).max(2),3); a=m*np.clip(1-(df-16)/26,0,1)
    a=a[...,None]; us=np.clip(up+.7*(up-lo(up,2)),0,255); o=np.clip(us*(1-a)+y*a,0,255).astype(np.uint8)
    if tests: res.append(cv2.resize(np.hstack([up[250:850,300:1300],o[250:850,300:1300]]),None,fx=.9,fy=.9)); print(a.mean())
    else: out.stdin.write(o.tobytes())
if tests: cv2.imwrite(S+'intro.jpg',np.vstack(res))
else: out.stdin.close(); out.wait()
