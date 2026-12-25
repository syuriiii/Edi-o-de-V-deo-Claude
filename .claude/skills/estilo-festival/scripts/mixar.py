"""python3 mixar.py <pasta do projeto>  -> voz.wav (so voz) e mix0.wav (bruto, sem o volume final)"""
import json,os,subprocess,sys
import numpy as np,soundfile as sf
D=sys.argv[1];P=json.load(open(D+'/projeto.json'));A=P['audio'];MU=A['musica'];p_=lambda x:os.path.join(D,x)
SR=48000;T=P['fim'];N=int(T*SR);OFF=A['atraso'];FA=P.get('inicio_arte',T)
def ld(f,af='anull'):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float).copy()
db=lambda x:10**(x/20)
o=ld(p_(A['voz_original']));m=ld(p_(A['voz_limpa']))
# sincronia do limpo com o original
n=2**21;c=np.fft.irfft(np.fft.rfft(o,n)*np.conj(np.fft.rfft(m,n)),n);k=c.argmax();k=k if k<n//2 else k-n;print('atraso do limpador (amostras):',k)
m=np.roll(m,k)
cuts=P['cortes']
v=np.zeros(N);p=0
for a,b in cuts:
    L=int(round((b-a)*SR));i=int((a+OFF)*SR);s=m[i:i+L].copy();f=int(.012*SR);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);v[p:p+L]=s;p+=L
# nivela fala por fala
fr=A['frases']
g=np.ones(N);
def rms(x):
    h=960;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]);e=e[e>e.max()*.12];return 20*np.log10(np.sqrt((e**2).mean()))
for a,b in fr:
    i,j=int(a*SR),int(b*SR);q=np.clip(-19-rms(v[i:j]),-8,10);g[i:j]=db(q);print(f'{a}-{b}: ganho {q:.1f} dB')
for a,b in A.get('mudo',[]):g[int(a*SR):int(b*SR)]=0
for a,b,q in A.get('baixar',[]):g[int(a*SR):int(b*SR)]=db(q)
w=int(.02*SR);g=np.convolve(g,np.ones(w)/w,'same');sf.write(p_('v0.wav'),v*g,SR)
v=ld(p_('v0.wav'),'highpass=f=80,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2.5,treble=g=1.5:f=9000,deesser=i=0.25,acompressor=threshold=-20dB:ratio=3:attack=6:release=110:makeup=3dB,alimiter=limit=0.8:level=0')[:N]
v*=db(-17.5-rms(v))
# musica: so a parte forte, emendada na batida
mu=ld(p_(MU['arquivo']));S=int(MU['inicio']*SR);M=mu[S:].copy()
if MU.get('emenda'): # faixa curta: repete o trecho forte, voltando no salto (s) em que a batida mais se parece
    env=np.sqrt(np.convolve(mu**2,np.ones(480)/480,'same'))[::480];e=np.diff(env,prepend=0).clip(0);i0=int(round(MU['inicio']*100));ref=e[i0:i0+500];best=(-1,0)
    for d in range(int(MU['emenda'][0]*100),int(MU['emenda'][1]*100)):
        q=e[i0+d:i0+d+500]
        if len(q)==500:best=max(best,(np.corrcoef(ref,q)[0,1],d))
    print('emenda: correlacao %.2f, salto %.2f s'%(best[0],best[1]/100));L=best[1]*480;X=int(.03*SR)
    a=mu[S:S+L+X].copy();a[-X:]*=np.linspace(1,0,X);b=M;b[:X]*=np.linspace(0,1,X);M=np.zeros(L+len(b));M[:L+X]+=a;M[L:]+=b
if len(M)<N:print('ATENCAO: a musica acaba em %.1f s, antes do fim'%(len(M)/SR))
M=np.pad(M,(0,max(0,N-len(M))))[:N]
f=int(.9*SR);M[-f:]*=np.linspace(1,0,f)**1.5
M*=db(MU.get('alvo',-24)-rms(M[:int(FA)*SR]))
ev=np.convolve(np.abs(v),np.ones(4800)/4800,'same');du=1-np.clip(ev/ (ev.max()*.35),0,1)*(1-db(-2.5));du=np.convolve(du,np.ones(9600)/9600,'same')
up=np.interp(np.arange(N)/SR,*zip(*MU['volume']));M*=du*db(up)
# efeitos
fx=np.zeros(N)
def put(n,t,gd,pk=None):
    s=ld(p_(n));s/=abs(s).max();h=480;e=np.array([np.sqrt((s[i:i+h]**2).mean()) for i in range(0,len(s)-h,h)])
    i=int(t*SR)-(e.argmax()*480 if pk is None else int(pk*SR))
    if i<0:s=s[-i:];i=0
    s=s[:N-i];fx[i:i+len(s)]+=s*db(gd)
for n,t,q in A['efeitos']:put(A['sons'][n],t,q)
def r2(x,a,b):return rms(x[int(a*SR):int(b*SR)])
print('voz %.1f  musica sob a voz %.1f  musica na arte %.1f'%(r2(v,0,int(FA)),r2(M,0,int(FA)),r2(M,FA+.3,T-1.4) if FA<T-2 else float('nan')))
st=lambda x:np.stack([x,x],1)
mm=st(v+M*.9+fx);mm[:,0]+=.12*np.roll(M,400);mm[:,1]-=.12*np.roll(M,400)
sf.write(p_('mix0.wav'),mm*.7,SR);sf.write(p_('voz.wav'),v,SR)
