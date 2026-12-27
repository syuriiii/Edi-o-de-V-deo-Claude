# le os dois videos inteiros (sem busca) e acha, em cada quadro com movimento, o deslocamento que melhor casa
import subprocess,numpy as np
def le(v):return subprocess.Popen(['ffmpeg','-v','error','-i',v,'-vf','scale=160:90:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
a=le('Retrospectiva_FJU_2026_LIBRAS_v2.mp4');b=le('/root/projetos/retro-fju/Retrospectiva_FJU_2026_v4.mp4')
from concurrent.futures import ThreadPoolExecutor as P
A,B=[np.frombuffer(x,np.uint8).reshape(-1,90,160)[:,:50,35:].astype(np.float32) for x in P(2).map(lambda p:p.stdout.read(),(a,b))]
print(len(A),len(B));n=len(A)
D=np.stack([np.abs(A[2:n-2]-B[2+k:n-2+k]).mean((1,2)) for k in(-2,-1,0,1,2)],1)
m=np.sort(D,1);ok=m[:,1]>m[:,0]+.8;o=D.argmin(1)-2
print('com movimento',ok.sum(),{k:int((o[ok]==k).sum()) for k in range(-2,3)});print('fora',(np.where(ok&(o!=0))[0]+2)[:80].tolist())
print('erro no zero: media',D[:,2].mean(),'max',np.sort(D[:,2])[-8:],(np.argsort(D[:,2])[-8:]+2).tolist());print('nivel',(A-B).mean())
