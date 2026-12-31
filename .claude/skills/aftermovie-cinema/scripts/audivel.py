# cada som se ouve? compara o efeito com musica+cama e com a voz, no instante dele (faixa 150 Hz-8 kHz)
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
import os; P=os.environ.get('PROJETO',os.getcwd()).rstrip('/')+'/som/'; so=butter(2,[150,8000],'bandpass',fs=48000,output='sos'); L=lambda f:sosfilt(so,sf.read(f,dtype='float32')[0].mean(1))
e,f,v=L(P+'som/efeitos.wav'),L(P+'som/fundo.wav'),L(P+'voz.wav'); n=lambda x,t,d=.05:max(10*np.log10((x[int(max(0,t+k*.05)*48000):int((max(0,t+k*.05)+d)*48000)]**2).mean()+1e-9) for k in range(-2,8))
for s in sorted(json.load(open(P+'cinema.json'))['sons'],key=lambda s:s['t']): t=s['t']; a,b,c=n(e,t),n(f,t),n(v,t); print(f"{t:6.2f} {s['som'].split('/')[-1][:26]:26s} efeito {a:4.0f} fundo {b:4.0f} voz {c:4.0f}  {'FRACO' if a<b-8 else 'cobre voz' if c>-40 and a>c-3 else ''}")
