# som da vinheta "Seja bem-vindo ao Encontro Jovem Retro" (15 s): intro da musica, fala, explosao no compasso e frase cantada
import numpy as np,soundfile as sf,subprocess,re,json
P='PROJETO_AQUI/'; src=open(P+'scripts/mix.py').read(); g={}
import pyloudnorm as pyln
R=48000; met=pyln.Meter(R); db=lambda x:10**(x/20); lufs=met.integrated_loudness
def le(f,af=None): 
    c=['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(R),'-']; return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,'f4').reshape(-1,2).astype(float).copy()
N=15*R; D=P+'musica/bv/dm/htdemucs/ini2/'; INI=3.603; BATE=4.034; FIM=12.1
v,_=sf.read(D+'vocals.wav'); m,_=sf.read(D+'no_vocals.wav'); t=np.arange(len(m))/R-INI
r=lambda a,b:np.clip((t-a)/(b-a),0,1)
voz_m=r(8.33,8.36)                       # canta so a partir de "somos a arte que voce ainda nao assistiu"
x=m+v*voz_m[:,None]; calmo=t<BATE-.02
gc=db(-15.5-lufs(x[(t>0)&calmo])); gf=db(-15.2-lufs(x[(t>BATE)&(t<FIM)])); x=x*np.where(calmo,gc,gf)[:,None]
fala=lambda a,b,q:1-(1-db(q))*r(a-.15,a)*(1-r(b,b+.08)); x*=fala(1.5,3.98,-9)[:,None]
x*=(1-r(FIM+.02,FIM+.12))[:,None]*r(0,.35)[:,None]; i0=int(INI*R); x=x[i0:i0+N]; x=np.vstack([x,np.zeros((max(0,N-len(x)),2))])
# cauda: o ultimo golpe ecoa numa sala grande
rng=np.random.default_rng(3); n=int(2.6*R); ir=rng.normal(size=(n,2))*np.exp(-np.arange(n)/R*2.4)[:,None]; from scipy.signal import fftconvolve,butter,sosfilt
ir=sosfilt(butter(2,[180,5200],'bp',fs=R,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
k=x.copy(); k[:int((FIM-.55)*R)]=0; x+=fftconvolve(k,ir,axes=0)[:N]*.55
# fala: 3 semitons acima com o timbre preservado, presenca e um pouco de sala
f=le(P+'narr/bemvindo.mp3','rubberband=pitch=1.19:formant=preserved:pitchq=quality,highpass=f=80,equalizer=f=3400:t=q:w=1.1:g=4,equalizer=f=8000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4dB'); f=f[:int(2.6*R)]
f*=db(-14-lufs(f)); s=fftconvolve(f,ir[:int(.9*R)],axes=0)*.10; o=np.zeros((N,2)); a=int(1.55*R); o[a:a+len(f)]+=f; o[a:a+len(s)]+=s[:N-a]
fx=np.zeros((N,2))
def ef(n,q,l,corta=None):
    y=le(P+f'sfx/{n}.mp3'); y=y[:int(corta*R)] if corta else y; pk=np.abs(y).max(); y*=db(l)/pk; i=int(q*R); e=min(len(y),N-i); fx[i:i+e]+=y[:e]
F=1/30
for a in [('click1',29*F,-7),('impacto2',29*F,-13,1.6),('whoosh2',34*F,-13),('ouro1',79*F,-15),*[('foto2' if i%2 else 'click2',(109+2.2*i+7)*F,-14) for i in range(5)],('impacto1',121*F,-6),('grave',121*F,-7),('ouro2',126*F,-14),('click2',(151+6)*F,-10),('impacto2',363*F,-7),('grave',363*F,-8)]: ef(*a)
y=x+o+fx; pk=db(-1.3); a_=np.abs(y); y=np.where(a_>pk*.8,np.sign(y)*(pk*.8+pk*.2*np.tanh((a_-pk*.8)/(pk*.2))),y)
y[-int(.25*R):]*=np.linspace(1,0,int(.25*R))[:,None]; sf.write(P+'render/bemvindo.wav',y,R,subtype='PCM_24'); sf.write('/tmp/bv_voz.wav',o,R); sf.write('/tmp/bv_mus.wav',x,R)
c=lambda y,a,b:round(lufs(y[int(a*R):int(b*R)]),1)
print('voz',c(o,1.5,4),'musica sob a voz',c(x,1.5,4),'explosao',c(y,4.03,8),'canto',c(y,8.3,12.1),'tudo',round(lufs(y),1),'pico',round(20*np.log10(np.abs(y).max()),2))
