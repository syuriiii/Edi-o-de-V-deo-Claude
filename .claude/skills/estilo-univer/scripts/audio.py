import json,wave,numpy as np,subprocess
from scipy.signal import butter,sosfiltfilt
P=json.load(open('trabalho/plano.json'));SR=48000;S=1600
def rd(n):
    w=wave.open(f'limpo/{n}.wav');return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
A={}
out=np.zeros(P['total']*S,np.float32)
def voz_rms(x):
    m=len(x)//960; r=np.sqrt((x[:m*960].reshape(m,960)**2).mean(1)); r=r[r>r.max()*.12]; return np.sqrt((r**2).mean())
for s in P['segs']:
    if 'ini' not in s: continue
    x=A.setdefault(s['src'],rd(s['src'])); a=int(s['vini']*SR); y=x[a:a+s['nf']*S].copy(); y=np.pad(y,(0,s['nf']*S-len(y)))
    # nivelamento fala por fala (envelope lento de 0,8 s limitado) -> -20 dBFS
    y=sosfiltfilt(butter(2,75,'hp',fs=SR,output='sos'),y).astype(np.float32)
    h=480;m=len(y)//h; e=np.sqrt((y[:m*h].reshape(m,h)**2).mean(1)+1e-12); g0=0.1/voz_rms(y)
    k=np.hanning(121);k/=k.sum(); act=(e>e.max()*.1).astype(float); num=np.convolve(e**2*act,k,'same');den=np.convolve(act,k,'same')+1e-3
    loc=np.sqrt(num/den); g=np.clip(0.1/np.maximum(loc,1e-4),g0*.45,g0*2.8); g=np.convolve(np.pad(g,30,'edge'),np.ones(61)/61,'valid')
    g=g[:m]; y[:]=y*np.interp(np.arange(len(y)),np.arange(len(g))*h+h/2,g)
    # silencia as folgas da transição; micro-fades
    H=int(s['h']*SR);T=len(y)-int(s['tl']*SR); f=int(.012*SR); env=np.ones(len(y),np.float32)
    env[:H]=0; env[H:H+f]=np.linspace(0,1,f); 
    ft=int(.06*SR) if s['tl'] else f
    env[T-0:]=0; env[T-ft:T]=np.linspace(1,0,ft)
    o=s['t0']*S; out[o:o+len(y)]+=y*env
w=wave.open('base/voz_nivel.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes());w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i','base/voz_nivel.wav','-af',
 # corpo, presença e ar (o isolador deixa a voz abafada), de-esser, compressão suave
 'equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2.5,highshelf=f=7500:g=5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=2.6:attack=8:release=140:makeup=1.6,alimiter=limit=0.8','-ar','48000','base/voz.wav'],check=True)
