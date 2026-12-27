# junta boneco + fundo do painel (corrige a borda clara). uso: painel.py ini fim saida
import sys,subprocess,numpy as np,cv2,json
i,f,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];cv2.setNumThreads(1)
fd=cv2.imread('m/fundo.png')[64:786,1398:1902]
H,W=fd.shape[:2];L=630;A=700;OY=H-A;SH=np.load('desl.npy')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv444p',o],stdin=subprocess.PIPE)
k=np.ones((3,3),np.float32)
for n in range(i,f):
    a=cv2.imread(f'q/{n:05d}.png',-1);al=a[...,3];op=(al==255).astype(np.float32)
    
    m=(al>0)&(al<255);c=a[...,:3].astype(np.float32)
    s=cv2.filter2D(c*op[...,None],-1,k);q=cv2.filter2D(op,-1,k);z=m&(q>0);c[z]=s[z]/q[z][:,None];c[m&(q==0)]=40
    g=al.astype(np.float32)/255
    pm=cv2.resize(np.dstack([c*g[...,None],g]),(L,A),interpolation=cv2.INTER_AREA)
    r=fd.astype(np.float32).copy();s=cv2.warpAffine(pm,np.float32([[1,0,-(L-W)/2+SH[n]],[0,1,0]]),(W,A),flags=cv2.INTER_LINEAR);y0,y1=OY,H
    r[y0:y1]=r[y0:y1]*(1-s[...,3:])+s[...,:3]
    p.stdin.write(np.clip(r+.5,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
