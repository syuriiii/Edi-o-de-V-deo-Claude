import numpy as np,subprocess,json
W,H=90,160
p=subprocess.Popen(["ffmpeg","-v","error","-i","editado/editado.mp4","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
prev=None;out=[];fr=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.int16)
    white=float(((a.min(2)>235)).mean())
    d=float(np.abs(a-prev).mean()) if prev is not None else 0
    out.append([d,white]); fr.append(a.astype(np.uint8)); prev=a
np.save("ed_low.npy",np.array(fr)); json.dump(out,open("scan.json","w"))
