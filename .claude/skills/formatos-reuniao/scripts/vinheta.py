# Baixa o Reel publico que tem a vinheta aprovada e grava modelos/vinheta.mp4 (com som em audio/vinheta.wav) e modelos/coracao.png.
# uso: python3 vinheta.py [link|arquivo.mp4] [inicio_em_segundos]
import sys,os,subprocess,cv2,numpy as np
L=sys.argv[1] if len(sys.argv)>1 else 'https://www.instagram.com/reel/DgxbR19huWo/'; I=sys.argv[2] if len(sys.argv)>2 else '10.17'
os.makedirs('modelos',exist_ok=True); os.makedirs('audio',exist_ok=True); b='modelos/_vinheta_origem.mp4' if L.startswith('http') else L
if not os.path.exists(b):
  subprocess.run(['yt-dlp','--no-warnings','-q','-f','mp4/bestvideo+bestaudio','--merge-output-format','mp4','-o',b,L])
  if not os.path.exists(b): sys.exit('Instagram nao deixou baixar agora (429 = muitos pedidos: espere uns minutos). Ou use o final de um dos 7 videos prontos: vinheta.py video.mp4 <segundo em que a vinheta comeca>')
subprocess.run(['ffmpeg','-v','error','-y','-ss',I,'-i',b,'-vf','scale=1080:1920:flags=lanczos,fps=30','-an','-c:v','libx264','-crf','12','-pix_fmt','yuv420p','modelos/vinheta.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss',I,'-i',b,'-vn','-ar','48000','-ac','2','audio/vinheta.wav'],check=True)
c=cv2.VideoCapture('modelos/vinheta.mp4'); n=int(c.get(7)); c.set(1,max(0,n-8)); f=c.read()[1].astype(int)
r=((f[...,2]-f[...,1]>70)&(f[...,2]-f[...,0]>50)).astype(np.uint8); k,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
achou=len(k)>0
if achou:
    k=max(k,key=cv2.contourArea); m=np.zeros(r.shape,np.uint8); cv2.drawContours(m,[k],-1,255,-1); x,y,w,h=cv2.boundingRect(k); q=slice(y-6,y+h+6),slice(x-6,x+w+6)
    cv2.imwrite('modelos/coracao.png',np.dstack([f[q].astype(np.uint8),cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),.8)[q]]))
print('vinheta',round(n/30,2),'s; confira modelos/vinheta.mp4 e modelos/coracao.png' if achou else 's; nao achei o coracao: peca o PNG oficial')
