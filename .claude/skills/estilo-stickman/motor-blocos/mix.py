import json,subprocess,glob,re,sys,numpy as np
J=json.load(open('motor/tempo.json'));SR=48000;N=int(round(J['dur']*SR));V=lambda t:t+J['lead']+sum(d for p,d in J['pausas'] if t>p)
db=lambda d:10**(d/20)
def L(f,ss=0,af=None):
    c=['ffmpeg','-v','error','-ss',str(ss),'-i',f]+(['-af',af] if af else [])+['-ar',str(SR),'-ac','2','-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def ff(a,x):return subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-',*a],input=x.astype(np.float32).tobytes(),capture_output=True)
lufs=lambda x:float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ff(['-af','ebur128','-f','null','-'],x).stderr.decode())[-1])
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
voz=L('voz.wav',af='highpass=f=70,equalizer=f=220:t=q:w=1:g=-1.2,equalizer=f=3600:t=q:w=1.1:g=1.5,acompressor=threshold=0.12:ratio=2.2:attack=12:release=160:makeup=1.3')
voz=np.vstack([voz,np.zeros((N,2),np.float32)])[:N];voz*=db(-16-lufs(voz))
h=480;e=np.sqrt((voz[:N//h*h].reshape(-1,h*2)**2).mean(1));g=np.zeros_like(e);s=0.
for i,v in enumerate(e>.012):s+=((1. if v else 0.)-s)*(.22 if v else .035);g[i]=s
duck=np.interp(np.arange(N),np.arange(len(g))*h,g)
# música: tensão -> esperança
A=L(glob.glob('trilha/*/silent_descent_614.mp3')[0],26);B0=L(glob.glob('trilha/*/a_new_life_543.mp3')[0])
m=B0[:,0];w=int(.05*SR);en=np.array([np.sqrt((m[i:i+w]**2).mean()) for i in range(0,len(m)-w,w)]);k0=int(22/.05);on=(k0+int(np.argmax(np.diff(np.log(en[k0:k0+80]+1e-4)))))*.05+.05;print('entrada da 2a música em',round(on,2))
TURN=V(42.42)-.35
def nivela(x,alvo,forca):# aproxima o volume dos trechos sem matar a dinâmica
    n=SR//2;r=np.array([rms(x[i:i+n]) for i in range(0,len(x),n)]);r=np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid');gn=np.clip((alvo-r)*forca,-14,18);return x*db(np.interp(np.arange(len(x)),np.arange(len(gn))*n+n/2,gn))[:,None]
a=np.zeros((N,2),np.float32);na=int((TURN+.5)*SR);a[:na]=nivela(A[:na],-20,.85);f=int(1.3*SR);a[na-f:na]*=(np.linspace(1,0,f)**1.3)[:,None];f=int(.25*SR);a[:f]*=np.linspace(0,1,f)[:,None]
pre=2.6;st=int((TURN-pre)*SR);seg=B0[int((on-pre)*SR):][:N-st];b=np.zeros((N,2),np.float32);seg=seg.copy();q=int(pre*SR);seg[q:]=nivela(seg[q:],-19,.7);seg[:q]*=db(6);b[st:st+len(seg)]=seg;f=int(2.2*SR);b[-f:]*=(np.cos(np.linspace(0,np.pi/2,f))**1.4)[:,None]
a*=db(-17-lufs(a[:na]));b*=db(-16.2-lufs(b[int(TURN*SR):]));mus=a+b
ABX=float(sys.argv[1]) if len(sys.argv)>1 else 8.5
fala=duck>.7;mus*=db(-3*duck)[:,None];mus*=db(rms(voz[fala])-ABX-rms(mus[fala]))
fx=np.zeros((N+8*SR,2),np.float32);X={}
def som(n,t,pk,ini=0,dur=None,fin=.08,fout=.15,af=None):# pk = pico em dBFS
    if (n,af) not in X:X[n,af]=L(f'audio/sfx/{n}.mp3',af=af)
    x=X[n,af];x=x*(db(pk)/np.abs(x).max());x=x[int(ini*SR):][:int(dur*SR) if dur else None].copy();a1=min(len(x)//2,int(fin*SR));b1=min(len(x)//2,int(fout*SR))
    if a1:x[:a1]*=np.linspace(0,1,a1)[:,None]
    if b1:x[-b1:]*=np.linspace(1,0,b1)[:,None]
    i=max(0,int(t*SR));fx[i:i+len(x)]+=x[:len(fx)-i]
def cama(n,t0,t1,pk,fi=.5,fo=.6):
    x=L(f'audio/sfx/{n}.mp3');x*=db(pk)/np.abs(x).max();d=int((t1-t0)*SR);c=SR//2;y=x.copy();r=np.linspace(0,1,c)[:,None]
    while len(y)<d:y=np.concatenate([y[:-c],y[-c:]*(1-r)+x[:c]*r,x[c:]])
    y=y[:d];p,q=int(fi*SR),int(fo*SR);y[:p]*=np.linspace(0,1,p)[:,None];y[-q:]*=np.linspace(1,0,q)[:,None];i=int(t0*SR);fx[i:i+d]+=y[:len(fx)-i]
cama('passaros',0,V(6.3),-21,.05);cama('passaros',V(13.5),V(16.2),-22,.2,1);cama('passaros',V(33.72),V(35.42),-22,.1,.2);cama('passaros',V(50.9),J['dur']-.2,-19,1,1.5)
cama('vento',V(16.5),V(24.6),-20,1.5,.25);cama('vento',V(38.05),V(47.9),-21,.6,.8)
som('bola',.95,-9);som('bola',2.75,-15,af='asetrate=44100*0.9,aresample=48000')
som('passos',V(4.4),-20);som('trinca',V(6.75),-11);
for i,q in enumerate([9.7,10.16,10.52,10.92]):som(['gota1','gota2'][i%2],V(q),-10 if i<3 else -12,fin=.003)
for i,q in enumerate([38.6,39.7,40.75,41.75]):som(['gota1','gota2'][i%2],V(q),-15,fin=.003)
som('envelhece',V(15.7),-10,ini=.5,dur=V(18.95)-V(15.7)+.3,fout=.6);som('grave',V(17.7),-14,fin=.02)
som('blocos',V(22.2)-.05,-13);som('grave',V(22.25),-17,fin=.02)
som('alarme',V(27.9),-26,dur=.85,fout=.03);som('alarme',V(28.78),-19,dur=V(29.36)-V(28.78),fout=.03);som('alarme',V(29.79),-17,dur=V(30.12)-V(29.79),fout=.03)
for q in (29.36,30.12):som('livro',V(q)-.03,-16,ini=1.07,dur=.25,fin=.004,af='asetrate=44100*1.5,aresample=48000')
som('vibra',V(31.42),-21);som('livro',V(33.2)-1.1,-11)
rg=np.random.default_rng(3)
for q in range(3):# passagem dos dias: sopro grave e suave
    d=int(.8*SR);n=np.cumsum(rg.standard_normal(d));n=n-np.convolve(n,np.ones(400)/400,'same');n*=np.sin(np.linspace(0,np.pi,d))**2;n=n/np.abs(n).max()*db(-19);i=int((V(35.42)+(V(38.05)-V(35.42))*(q+.5)/3-.4)*SR);fx[i:i+d]+=n[:,None]
som('grave',V(39.3),-19,fin=.02);som('blocos',V(42.75)-.05,-15)
som('passos',V(45.55),-15);som('janela',V(47.78)-.95,-9);som('pano',V(49.02),-14,dur=1.4);som('constroi',V(50.32),-12,dur=2.1,fout=.5)
som('janela',V(53.92)-.95,-11);som('brilho',V(57.36)-1.15,-10)
fx=fx[:N];mix=voz+mus+fx;mix*=db(-14-lufs(mix));ff(['-y','-af','alimiter=limit=0.84:attack=3:release=80:level=0','-c:a','pcm_s16le','mix.wav'],mix)
print('mix',lufs(L('mix.wav')),'LUFS | música',round(rms(voz[fala])-rms(mus[fala]),1),'dB abaixo da voz | pico efeitos',round(20*np.log10(np.abs(fx).max()),1))
for t0 in range(0,60,6):
    s=slice(t0*SR,(t0+6)*SR);print(t0,'voz',round(rms(voz[s])),'mus',round(rms(mus[s])),'fx',round(rms(fx[s])),end=' | ')
