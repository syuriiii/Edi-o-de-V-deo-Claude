import cv2,numpy as np,subprocess,os
P=os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")); A=P+"/assets/"
def frames(a,b,crop=None):
    vf=[] if crop is None else ["-vf","crop=%d:%d:%d:%d"%(crop[2],crop[3],crop[0],crop[1])]
    w,h=(1080,1920) if crop is None else (crop[2],crop[3])
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a/60),"-i",P+"/editado/editado.mp4","-frames:v",str(b-a)]+vf+["-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    out=[]
    for _ in range(b-a): out.append(np.frombuffer(p.stdout.read(w*h*3),np.uint8).reshape(h,w,3).copy())
    return np.array(out)
# inserts (opaque part only), inset 3px
np.save(A+"lista.npy",frames(6480,6522,(683,331,366,542)))
np.save(A+"bexiga.npy",frames(6553,6595,(113,168,344,566)))
# cards
for bg,fi,name in [(1038,1163,"sond"),(2006,2180,"fon"),(9114,9220,"av")]:
    B=cv2.imread(A+f"e{bg}.png").astype(np.float32); F=cv2.imread(A+f"e{fi}.png").astype(np.float32)
    D=np.abs(F-B).max(2); m=(D>14).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=cv2.dilate(m,np.ones((3,3),np.uint8))
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0)
    ill=a.copy(); ill[1104:]=0; und=a.copy(); und[:1104]=0; und[1145:]=0
    np.savez_compressed(A+f"card_{name}.npz",bg=B.astype(np.uint8),fg=F.astype(np.uint8),ill=ill,und=und)
# peach card: inpaint text
F=cv2.imread(A+"e8261.png"); g=F.astype(np.float32)
lum=g.mean(2); m=np.zeros(lum.shape,np.uint8); reg=slice(1150,1420)
sat=g.max(2)-g.min(2)
m[reg]=((lum[reg]<175)).astype(np.uint8)
m=cv2.dilate(m,np.ones((7,7),np.uint8))
clean=cv2.inpaint(F,m,9,cv2.INPAINT_TELEA)
cv2.imwrite(A+"card_peach_bg.png",clean)
cv2.imwrite("/tmp/claude-0/s/776122843472/scratchpad/t/peach.png",cv2.resize(np.hstack([F,clean]),(540,480)))
print("ok")
