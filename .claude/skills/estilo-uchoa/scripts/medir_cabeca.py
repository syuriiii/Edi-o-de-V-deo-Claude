"""Mede, quadro a quadro, a altura do topo da cabeça (px em 1920) pela máscara do recorte.
Usado para posicionar a imagem de trás e o enquadramento do gancho em tela dividida.
Uso: python3 medir_cabeca.py <projeto>  ->  <projeto>/trabalho/cabeca.json"""
import sys,os,json,subprocess,numpy as np
P=sys.argv[1]; W,H=270,480
p=subprocess.Popen(["ffmpeg","-v","error","-i",os.path.join(P,"trabalho","alpha.mp4"),"-vf",f"scale={W}:{H}",
    "-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
tops=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    a=np.frombuffer(b,np.uint8).reshape(H,W)[:,W//4:3*W//4]          # só o miolo (ignora mãos nas laterais)
    rows=np.where((a>128).sum(1)>8)[0]
    tops.append(int(rows[0]*4) if len(rows) else 1920)
json.dump(tops,open(os.path.join(P,"trabalho","cabeca.json"),"w"))
t=np.array(tops); print(len(t),"quadros; topo da cabeça p5/p50/p95:",np.percentile(t,[5,50,95]))
