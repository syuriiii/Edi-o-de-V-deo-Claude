#!/usr/bin/env python3
"""Endireita take torto: mede as linhas verticais do cenário (porta, janela, parede) e gira/corrige a perspectiva quadro a quadro, com movimento suave.
Uso: reto.py entrada.mp4 saida.mp4 [--de 0 --ate 12] [--so-medir]   (precisa de opencv: ~/.venvs/boca)"""
import argparse,subprocess,json,numpy as np,cv2
cv2.setNumThreads(1)
a=argparse.ArgumentParser();a.add_argument("e");a.add_argument("s");a.add_argument("--de",type=float,default=0);a.add_argument("--ate",type=float,default=1e9);a.add_argument("--so-medir",action="store_true");a=a.parse_args()
c=cv2.VideoCapture(a.e);fps=c.get(5);W,H=int(c.get(3)),int(c.get(4));N=int(c.get(7));k=540/W;L=cv2.createLineSegmentDetector();T,R=[],[]
def mede(f):
    g=cv2.cvtColor(cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY);l=L.detect(g)[0]
    if l is None:return None
    l=l.reshape(-1,4);d=l[:,2:]-l[:,:2];n=np.hypot(d[:,0],d[:,1]);s=np.where(d[:,1]<0,-1,1);an=np.degrees(np.arctan2(d[:,0]*s,abs(d[:,1])));o=(n>70)&(abs(an)<14)
    if o.sum()<4:return None
    x=((l[:,0]+l[:,2])/2/540-.5)[o];an,n=an[o],n[o];w=n**1.5   # ajuste robusto: ângulo = a + b*x
    A=np.c_[np.ones(len(x)),x];q=w.copy()
    for _ in range(12):
        M=A.T*q;p=np.linalg.solve(M@A+np.diag([0,w.sum()*.01]),M@an);r=abs(A@p-an);q=w/(1+(r/1.2)**2)
    return p
i=0;P=int(max(1,round(fps/5)))
while True:
    ok=c.grab()
    if not ok:break
    if i%P==0 and a.de-.5<=i/fps<=a.ate+.5:
        p=mede(c.retrieve()[1])
        if p is not None:T.append(i);R.append(p)
    i+=1
N=i;R=np.array(R);T=np.array(T)
med=lambda v,n:np.array([np.median(v[max(0,j-n):j+n+1]) for j in range(len(v))])
def liso(v):
    v=np.interp(np.arange(N),T,med(v,3));s=fps*.45;h=np.arange(-int(3*s),int(3*s)+1);g=np.exp(-h**2/2/s**2);return np.convolve(np.pad(v,len(h)//2,mode="edge"),g/g.sum(),"valid")
r,b=liso(R[:,0]),liso(R[:,1]);u=slice(int(a.de*fps),min(N,int(a.ate*fps)))
print(a.e.split("/")[-1],"giro",[round(float(x),1) for x in r[u][::int(fps)]],"persp",[round(float(x),1) for x in b[u][::int(fps)]],flush=True)
if a.so_medir:raise SystemExit
def mat(gr,pe):
    # gira em torno do centro e abre a perspectiva: vertical em x tem ângulo a+b*x
    cx,cy=W/2,H/2;t=np.radians(gr);Rm=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]);h=np.radians(pe*.75)/W   # linhas convergentes: x' = x/(1+h*y)
    Pm=np.array([[1,0,0],[0,1,0],[0,h,1]]);M=Pm@Rm@np.array([[1,0,-cx],[0,1,-cy],[0,0,1.]]);return M
def zoom(M):
    # menor zoom que cobre o quadro: cantos da saída têm que cair dentro da entrada
    lo,hi=1,1.6;C=np.array([[-W/2,-H/2,1],[W/2,-H/2,1],[-W/2,H/2,1],[W/2,H/2,1]]).T
    for _ in range(18):
        z=(lo+hi)/2;q=np.linalg.inv(np.diag([z,z,1])@M)@C;q=q[:2]/q[2];ok=q[0].min()>=0 and q[1].min()>=0 and q[0].max()<=W and q[1].max()<=H
        lo,hi=(lo,z) if ok else (z,hi)
    return hi
Z=max(zoom(mat(r[j],b[j])) for j in range(u.start,u.stop,5));print("zoom",round(Z,3),flush=True)
c=cv2.VideoCapture(a.e);cor=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","json",a.e],capture_output=True,text=True).stdout)["streams"][0]["r_frame_rate"]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",cor,"-i","-","-i",a.e,"-map","0:v","-map","1:a?","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","veryfast","-crf","13","-threads","2","-c:a","copy",a.s],stdin=subprocess.PIPE)
F=np.array([[1,0,W/2],[0,1,H/2],[0,0,1.]])
for j in range(N):
    ok,f=c.read()
    if not ok:break
    if u.start-15<=j<=u.stop+15:f=cv2.warpPerspective(f,F@np.diag([Z,Z,1])@mat(r[j],b[j]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    p.stdin.write(f.tobytes())
p.stdin.close();p.wait()
