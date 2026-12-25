# Tira de recortes da boca (1 por quadro) + forma de onda, para conferir sincronia a olho.
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
vid=sys.argv[1]; aud=sys.argv[2]; ST=float(sys.argv[3]); outp=sys.argv[4]; ev=[(float(x.split(':')[0]),x.split(':')[1]) for x in sys.argv[5].split(',')]
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='models/face_landmarker.task')))
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',aud,'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
rows=[]
cap=cv2.VideoCapture(vid)
for t0,lab in ev:
    tiles=[]
    for k in range(-8,6):
        t=t0+k/30; n=int(round((t-ST)*30)); cap.set(cv2.CAP_PROP_POS_FRAMES,n); ok,f=cap.read()
        r=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)))
        h,w=f.shape[:2]
        if r.face_landmarks:
            L=r.face_landmarks[0]; cx,cy=int(L[13].x*w),int((L[13].y+L[14].y)/2*h); s=int(abs(L[10].y-L[152].y)*h*0.28)
            c=f[max(0,cy-s):cy+s, max(0,cx-int(s*1.4)):cx+int(s*1.4)]
        else: c=np.zeros((80,110,3),np.uint8)
        c=cv2.resize(c,(110,80)); 
        if k==0: cv2.rectangle(c,(0,0),(109,79),(0,255,255),2)
        cv2.putText(c,f"{k:+d}",(2,12),0,0.4,(0,255,0),1); tiles.append(c)
    strip=np.hstack(tiles)
    wv=np.zeros((60,strip.shape[1],3),np.uint8)
    for x in range(strip.shape[1]):
        t=t0+(-8+x/110)/30 - 0.5/30; i=int(t*16000); seg=a[max(0,i):i+int(16000/30/110)+1]
        v=int(min(29,np.abs(seg).max()*60)) if len(seg) else 0; cv2.line(wv,(x,30-v),(x,30+v),(200,200,200),1)
    cv2.putText(wv,f"{lab} @ {t0:.2f}",(4,56),0,0.45,(0,255,255),1)
    rows.append(np.vstack([strip,wv]))
cv2.imwrite(outp,np.vstack(rows))
