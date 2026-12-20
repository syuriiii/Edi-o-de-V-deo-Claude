import numpy as np, wave, json, subprocess
sr=48000; rng=np.random.default_rng(1)
dur=40.0; x=np.zeros(int(dur*sr)); palavras=[]
def silaba(t,d,f0,amp):
    n=int(d*sr); tt=np.arange(n)/sr
    s=sum(np.sin(2*np.pi*f0*k*tt)/k for k in range(1,8))*np.hanning(n)*amp
    a=int(t*sr); x[a:a+n]+=s
t=0.5; texto=("eu nasci numa cidade pequena e minha vida era muito difícil . calma aí tô falando com ela . "
 "eu morei na rua por dois anos . eu morei na rua por dois anos . até que um dia tudo mudou . "
 "hoje eu tenho uma família e sou feliz .").split()
k=0
for w in texto:
    if w==".": t+=0.9; continue
    outro = 11<=k<=16  # "calma aí tô falando com ela" = outra voz
    f0,amp=(230,0.08) if outro else (118,0.3)
    d=0.12+0.04*len(w)
    silaba(t,d,f0,amp)
    palavras.append({"w":w,"ini":round(t+0.02,3),"fim":round(t+d-0.05,3),"prob":0.9})  # whisper "encurta" as bordas
    t+=d+0.08; k+=1
palavras[-1]["w"]+="."
x+=rng.normal(0,0.002,len(x))
def gw(n,y):
    with wave.open(n,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
gw("a0.wav",x)
off=2.345; y=x[int(off*sr):]*0.5+rng.normal(0,0.01,len(x)-int(off*sr))
gw("a1.wav",y)
json.dump({"palavras":palavras},open("palavras.json","w"),ensure_ascii=False)
print(t)
