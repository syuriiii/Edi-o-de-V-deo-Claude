import numpy as np,subprocess
W,H=270,480
p=subprocess.Popen(["ffmpeg","-v","error","-i","editado/editado.mp4","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
prev=None;out=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    a=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.int16)
    wc=(a[345:385]>238).mean(); wh=(a[265:315]>238).mean()   # caption band ~1380-1540, highlight ~1060-1260
    dc=float(np.abs(a[345:385]-prev[345:385]).mean()) if prev is not None else 0
    dh=float(np.abs(a[265:315]-prev[265:315]).mean()) if prev is not None else 0
    out.append([wc,wh,dc,dh]); prev=a
np.save("bands.npy",np.array(out))
