# compoe tudo quadro a quadro: compor.py mestre.mp4 ini fim saida.mp4
import sys,subprocess,numpy as np,cv2
V,i,f,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];cv2.setNumThreads(1)
FU=cv2.imread('m/fundo.png')[...,:3];fd=FU[64:786,1398:1902].astype(np.float32);H,W=fd.shape[:2];L,A=630,700;SH=np.load('desl.npy');k=np.ones((3,3),np.float32)
def cola(b,p):a=p[...,3:].astype(np.float32)/255;return (b*(1-a)+p[...,:3]*a+.5).astype(np.uint8)
T=[l.rstrip('\n').split('|') for l in open('leg.txt')];B0=FU[810:1080];VZ=cola(B0,cv2.imread('m/cx.png',-1)[810:1080]);LG=[None]*9100
for j,(a,b,_) in enumerate(T):
    for n in range(round(float(a)*30),min(9100,round(float(b)*30))):LG[n]=j
C={}
d=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,(i-.5)/30):.5f}','-i',V,'-frames:v',str(f-i),'-vf','scale=1344:756:flags=lanczos:in_color_matrix=bt709:in_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
Q=FU.copy()
for n in range(i,f):
    b=d.stdout.read(1344*756*3);assert len(b)==1344*756*3,n
    Q[24:780,24:1368]=np.frombuffer(b,np.uint8).reshape(756,1344,3)
    a=cv2.imread(f'q/{n:05d}.png',-1);al=a[...,3];op=(al==255).astype(np.float32);m=(al>0)&(al<255);c=a[...,:3].astype(np.float32)
    s=cv2.filter2D(c*op[...,None],-1,k);q=cv2.filter2D(op,-1,k);z=m&(q>0);c[z]=s[z]/q[z][:,None];c[m&(q==0)]=40
    g=al.astype(np.float32)/255;pm=cv2.resize(np.dstack([c*g[...,None],g]),(L,A),interpolation=cv2.INTER_AREA)
    s=cv2.warpAffine(pm,np.float32([[1,0,-(L-W)/2+SH[n]],[0,1,0]]),(W,A));r=fd.copy();r[H-A:]=r[H-A:]*(1-s[...,3:])+s[...,:3];Q[64:786,1398:1902]=np.clip(r+.5,0,255)
    j=LG[n]
    if j not in C:C={j:VZ if j is None else cola(B0,cv2.imread(f'm/l{j}.png',-1))}
    Q[810:1080]=C[j];e.stdin.write(Q.tobytes())
e.stdin.close();e.wait();d.kill();print('ok',i,f)
