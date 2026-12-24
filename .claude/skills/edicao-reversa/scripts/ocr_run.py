import sys,subprocess,numpy as np,json,os
os.environ["OMP_NUM_THREADS"]="2"
from rapidocr_onnxruntime import RapidOCR
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
e=RapidOCR()
W,H,Y0=1080,int(os.environ.get("OCR_H","560")),int(os.environ.get("OCR_Y0","1050"))
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(a/60),"-i",(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2"))+"/editado/editado.mp4"),"-frames:v",str(b-a),"-vf",f"crop={W}:{H}:0:{Y0}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
res={}
for i in range(a,b):
    buf=p.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    if (i%6): continue
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3)
    r,_=e(f)
    res[i]=[[x[1],float(x[2]),[[int(v[0]),int(v[1])+Y0] for v in x[0]]] for x in (r or [])]
json.dump(res,open(out,"w"),ensure_ascii=False)
