# voz tratada -> um wav por bloco, com porteiro suave (abaixa o chiado nas pausas) e os respiros marcados em TIRA (quadros)
import json,soundfile as sf,numpy as np,os
TIRA={'v2':[(251,257)]}
B=json.load(open('final/blocos.json'));x,sr=sf.read('audio/voz_tratada.wav');S=json.load(open('final/seg.json'))['segmentos_detalhe'];N={};D={}
for s in S:N[s['bloco']]=N.get(s['bloco'],0)+s['q1']-s['q0']
os.makedirs('../remotion/public/voz',exist_ok=True)
h=240;r=np.array([np.sqrt((x[max(0,i-h):i+h]**2).mean()) for i in range(0,len(x),h)]);db=20*np.log10(r+1e-6);g=np.clip((db+37)/8,-1,0)*16
gm=np.maximum.reduce([np.roll(g,k) for k in range(-6,20)]);gm=np.convolve(gm,np.hanning(9)/np.hanning(9).sum(),'same');x=x*10**(np.interp(np.arange(len(x)),np.arange(len(gm))*h,gm)/20)
for b,(t0,_) in B.items():
    n=N[b];q=[i for i in range(n) if not any(a<=i<z for a,z in TIRA.get(b,[]))];i0=round(t0*30)*1600;y=x[i0:i0+n*1600]
    if b in TIRA:
        a,z=TIRA[b][0];u=y[:a*1600].copy();v=y[z*1600:].copy();k=np.linspace(0,1,480);u[-480:]*=k[::-1];v[:480]*=k;y=np.concatenate([u,v])
    k=np.linspace(0,1,192);y=y.copy();y[:192]*=k;y[-192:]*=k[::-1]
    sf.write(f'../remotion/public/voz/{b}.wav',y,48000,subtype='PCM_24');D[b]=dict(n=len(q),pula=TIRA.get(b,[]))
json.dump(D,open('../remotion/src/falas.json','w'));print({k:v['n'] for k,v in D.items()})
