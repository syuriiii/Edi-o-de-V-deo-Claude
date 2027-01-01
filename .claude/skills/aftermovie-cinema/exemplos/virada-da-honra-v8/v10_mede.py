# mede cada bruto a 2 quadros/s: estouro, sombra, foco, tremida. grava npz com miniaturas
import sys,subprocess,json,numpy as np,cv2
f=sys.argv[1]; n=f.split('/')[-1].rsplit('.',1)[0]
i=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height:stream_side_data=rotation:format=duration','-of','json',f],capture_output=True,text=True).stdout); s=i['streams'][0]; r=[abs(int(x.get('rotation',0))) for x in s.get('side_data_list',[])] or [0]
w,h=(s['height'],s['width']) if r[0]%180 else (s['width'],s['height']); H=360 if w>h else 640; W=int(w*H/h)//2*2
p=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',f,'-vf',f'fps=4,scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; a=np.frombuffer(p,np.uint8).reshape(-1,H,W,3); R=[]
for k,q in enumerate(a):
    g=cv2.cvtColor(q,6); m=0
    if k: d=cv2.phaseCorrelate(np.float32(cv2.cvtColor(a[k-1],6)),np.float32(g),cv2.createHanningWindow((W,H),cv2.CV_32F))[0]; m=float(np.hypot(*d))/W*100
    R.append((k/4,(g>246).mean()*100,(g<14).mean()*100,float(np.median(g)),cv2.Laplacian(g,cv2.CV_64F).var(),m))
np.savez_compressed(f'/root/projetos/noite-da-honra/v9/med/{n}.npz',R=np.array(R),a=a[::2],w=w,h=h)
