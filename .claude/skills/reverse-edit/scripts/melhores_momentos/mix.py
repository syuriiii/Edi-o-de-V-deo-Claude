import subprocess,numpy as np,soundfile as sf
SR=48000
# voz: tira grave de vento, limpa o embolado, dá presença, comprime (nivela gravações de celular) e limita
subprocess.run(['ffmpeg','-v','error','-y','-i','voz_bruta.wav','-af','highpass=f=95,equalizer=f=280:t=q:w=1.1:g=-2.5,equalizer=f=3200:t=q:w=1:g=2.5,treble=g=1.5:f=8000,acompressor=threshold=-24dB:ratio=3:attack=8:release=140:makeup=1.6,deesser=i=0.25,alimiter=limit=0.7:level=false','-ar','48000','voz.wav'],check=True)
rd=lambda f:sf.read(f,dtype='float32')[0]
v,a,s,m=[rd(f) for f in('voz.wav','amb.wav','sfx.wav','mus.wav')]; n=min(map(len,(v,a,s,m))); v,a,s,m=[x[:n] for x in(v,a,s,m)]
def env(x,ms): h=480; r=np.sqrt(np.mean(x[:len(x)//h*h].reshape(-1,h)**2,1)); k=max(1,ms//10); return np.convolve(r,np.ones(k)/k,'same')
e=env(v,60); fala=np.convolve((e>10**(-38/20)).astype(float),np.ones(25),'same')>0
def duck(db,at=.10,rel=.35):  # reduz quando tem fala, com subida/descida suaves
    alvo=np.where(fala,10**(-db/20),1.0); g=np.empty_like(alvo); c=1.0
    for i,x in enumerate(alvo): c+=(x-c)*(.01/(at if x<c else rel)); g[i]=c
    return np.interp(np.arange(n),np.arange(len(g))*480,g).astype('f4')
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
masc=np.repeat(fala,480)[:n]; masc=np.pad(masc,(0,n-len(masc)))
import json
gg=np.ones(n,'f4')                                  # nivela frase por frase
for r in json.load(open('rel.json')):
    i,j=int(r['ini']*SR),int(r['fim']*SR); q=masc[i:j]; gg[i:j]=10**(np.clip(-14.2-db(v[i:j][q]),-9,9)/20)
v=(v*np.convolve(gg,np.ones(960)/960,'same')).astype('f4')
m=m*10**(4/20)*duck(7.5); s=s*10**(5/20)*duck(7); a=a*10**(5/20)*duck(3)
fundo=m+s+a; print('voz %.1f | musica sob a fala %.1f | musica livre %.1f | fundo sob a fala %.1f | DIFERENCA %.1f dB'%(db(v[masc]),db(m[masc]),db(m[~masc]),db(fundo[masc]),db(v[masc])-db(fundo[masc])))
for r in json.load(open('rel.json')):
    i,j=int(r['ini']*SR),int(r['fim']*SR); d=db(v[i:j])-db(fundo[i:j])
    if d<9 or abs(db(v[i:j])+14.6)>3: print('  olhar',r['ini'],'voz %.1f dif %.1f'%(db(v[i:j]),d),r['txt'][:40])
sf.write('mix.wav',v+fundo,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','mix.wav','-af','alimiter=limit=0.84:level=false,volume=2.3dB','-ar','48000','-ac','2','final.wav'],check=True)
