import numpy as np,subprocess,os,wave
os.chdir(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")))
SR=48000
def load(p,ch=2):
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    return a.reshape(-1,ch).astype(np.float64)
mix=load("editado_audio.wav"); mus=load("sep/htdemucs_ft/editado_audio/no_vocals.wav")
S=lambda t:int(round(t*SR))
def seg(x,a,b): return x[S(a):S(b)].copy()
def xfade(A,B,n):
    n=min(n,len(A),len(B)); w=np.linspace(0,1,n)[:,None]
    return np.concatenate([A[:-n],A[-n:]*(1-w)+B[:n]*w,B[n:]])
C1=9928/60; C2=10152/60; P2E=10440/60; P4S=10806/60
h=np.load("fir_voice.npy")
def voice(n,a,b,off):
    d=np.load(f"aud/d{n}.npy").astype(np.float64)
    y=np.convolve(d,h,mode="same")
    return y[S(a-off):S(b-off)]
v1=voice("3924",0.20,3.82,0.0); v2=voice("3926",18.86,21.75,18.4)
fade=lambda x,n: (x.__setitem__(slice(0,n),x[:n]*np.linspace(0,1,n)) , x.__setitem__(slice(len(x)-n,len(x)),x[-n:]*np.linspace(1,0,n)), x)[2]
v1=fade(v1,240); v2=fade(v2,240)
V=np.concatenate([v1,v2])
voc_old=seg(load("sep/htdemucs_ft/editado_audio/vocals.wav"),174.1,179.9).mean(1)
act=lambda y: (lambda e: y[e>np.percentile(e,50)])(np.convolve(np.abs(y),np.ones(2400)/2400,"same"))
g=np.sqrt((act(voc_old)**2).mean()/(act(V)**2).mean()); print("voice gain",g); V=V*g
# lookahead limiter to old vocal peak level
lim=np.percentile(np.abs(voc_old),99.95)
env=np.maximum(np.abs(V)/lim,1.0)
k=480; env=np.maximum.reduce([np.roll(env,s_) for s_ in range(-k,k+1,24)])
env=np.convolve(env,np.hanning(961)/np.hanning(961).sum(),"same"); env=np.maximum(env,1.0)
V=V/env
V=V[:,None].repeat(2,1)
L3=len(V); dur3=L3/SR; extra=dur3-(P4S-P2E)
m3=np.concatenate([seg(mus,P2E,P2E+3.62), seg(mus,P2E+3.62-extra,P4S)])
# fix length mismatch
if len(m3)<L3: m3=np.concatenate([m3,np.zeros((L3-len(m3),2))])
m3=m3[:L3]
# crossfade inside music jump
j=S(3.62); n=S(0.08); a=seg(mus,P2E,P2E+3.62+0.08); b=seg(mus,P2E+3.62-extra,P4S)
m3=xfade(a,b,n)[:L3]
P3=m3+V
P1=seg(mix,0,C1+0.03); P2=seg(mix,C2-0.03,P2E+0.015); P4=seg(mix,P4S-0.015,len(mix)/SR)
out=xfade(P1,P2,S(0.06)); out=xfade(out,np.concatenate([seg(mix,P2E,P2E+0.015)*0+P3[:S(0.015)],P3[S(0.015):]]) if False else P3,S(0.015)); out=xfade(out,P4,S(0.015))
print("dur",len(out)/SR,"dur3",dur3,"extra",extra)
pk=np.abs(out).max(); print("peak",pk)
lim2=0.98; e2=np.maximum(np.abs(out).max(1)/lim2,1.0)
k=480; e2=np.maximum.reduce([np.roll(e2,s_) for s_ in range(-k,k+1,24)])
e2=np.convolve(e2,np.hanning(961)/np.hanning(961).sum(),"same"); e2=np.maximum(e2,1.0)
out=np.clip(out/e2[:,None],-1,1)
with wave.open("final_audio.wav","wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
