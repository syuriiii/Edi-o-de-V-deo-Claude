import json,numpy as np,subprocess,sys,glob,os,pyloudnorm as pyln
os.makedirs('PROJETO_AQUI/render',exist_ok=True)
from scipy.signal import butter,sosfilt,sosfiltfilt
P='PROJETO_AQUI/';R=48000;A=json.load(open(P+'audio.json'));N=int((A['dur'])*R)
def le(f,ini=0,dur=None):
    c=['ffmpeg','-v','error']+(['-ss',f'{ini:.5f}'] if ini else [])+(['-t',f'{dur:.5f}'] if dur else [])+['-i',f,'-f','f32le','-ac','2','-ar',str(R),'-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
db=lambda x:10**(x/20); met=pyln.Meter(R)
lufs=lambda x:met.integrated_loudness(x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'hp',fs=R,output='sos'),x,axis=0).astype('f4')
def eq(x,f0,g,q=.9):  # sino
    from scipy.signal import lfilter
    a=10**(g/40);w=2*np.pi*f0/R;al=np.sin(w)/(2*q);b=[1+al*a,-2*np.cos(w),1-al*a];c=[1+al/a,-2*np.cos(w),1-al/a]; return lfilter(b,c,x,axis=0).astype('f4')
def comp(x,lim=-22,raz=3,at=.006,re=.12):
    e=np.abs(x).max(1); n=48; m=len(e)//n; q=e[:m*n].reshape(m,n).max(1); o=np.zeros(m); v=0; ka,kr=np.exp(-n/R/at),np.exp(-n/R/re)
    for i,s in enumerate(q): v=s+(v-s)*(ka if s>v else kr); o[i]=v
    g=np.minimum(0,(lim-20*np.log10(o+1e-6))*(1-1/raz)); g=np.interp(np.arange(len(x)),np.arange(m)*n+n/2,g); return (x*db(g)[:,None]).astype('f4')
def porpartes(fn,x,T=60,pad=1):   # filtra em pedacos para caber na memoria
    o=np.empty_like(x); n=T*R; p=pad*R
    for i in range(0,len(x),n):
        a=max(0,i-p); b=min(len(x),i+n+p); y=fn(x[a:b]); j=min(len(x),i+n); o[i:j]=y[i-a:j-a]
    return o
def nivel(x,l): return x*db(l-lufs(x))
def poe(d,x,t,g=1):
    i=int(round(t*R)); k=0
    if i<0: k=-i; i=0
    n=min(len(x)-k,len(d)-i)
    if n>0: d[i:i+n]+=x[k:k+n]*g
def rampa(n,a,b): return (np.sin(np.linspace(0,np.pi/2,n)) if b>a else np.cos(np.linspace(0,np.pi/2,n)))[:,None]
voz=np.zeros((N,2),'f4'); mus=np.zeros((N,2),'f4'); fx=np.zeros((N,2),'f4'); atv=np.zeros(N,'f4')
VOZ=-15.; MB=json.load(open(P+'musica/blocos.json'))   # pronta=1: voz cantada ja escolhida; entra=dB a mais na entrada cantada
VID=[a for a in A['aud'] if 'video' in a]; A['aud']=[a for a in A['aud'] if 'video' not in a]
for a in A['aud']:
    if 'narr' in a: x=le(P+f"narr/{a['narr']:02d}.mp3"); x=comp(eq(hp(x,75),4200,1.5),-20,2.2)
    else:
        x=le(P+f"dep_t/{a['n']}.wav"); x=nivel(x,-20); x=eq(eq(hp(x,95),280,-2),3600,2.5); x=comp(x,-24,3.2); f=int(.02*R); x[:f]*=np.linspace(0,1,f)[:,None]; f=int(.05*R); x[-f:]*=np.linspace(1,0,f)[:,None]
    x=nivel(x,VOZ)
    if a.get('id')=='verso':   # voz do versiculo: grave e com sala grande
        from scipy.signal import fftconvolve
        rg=np.random.default_rng(5); k_=int(2.6*R); ir=(rg.normal(0,1,(k_,2))*np.exp(-np.arange(k_)/R/.62)[:,None]*np.minimum(1,np.arange(k_)/(.03*R))[:,None]).astype('f4'); y=eq(x,130,2.5); w=np.concatenate([y,np.zeros((k_,2),'f4')]); rv=np.stack([fftconvolve(w[:,c],ir[:,c])[:len(w)] for c in(0,1)],1).astype('f4'); rv=eq(hp(rv,220),4000,-5); rv=nivel(rv,lufs(y)-14.5); dry=len(x); w=w+rv; x=nivel(w[:dry],VOZ); w=w*(np.abs(x).max()/max(1e-6,np.abs(w[:dry]).max())); poe(voz,w,a['t']); i=int(a['t']*R); atv[i:i+dry]=1; a['fv']=a['t']+dry/R; continue
    poe(voz,x,a['t']); i=int(a['t']*R); atv[i:i+len(x)]=1
    a['fv']=a['t']+len(x)/R
bl=[a for a in A['aud'] if 'narr' in a]; X=.45
TR=dict(cinthya=('e4YHKSVw1CQ',0),cristopher=('decidi',0),bianca=('e4YHKSVw1CQ',74),mateus=('muda',0),samuel=('decidi',90),elizabeth=('e4YHKSVw1CQ',74),renato=('muda',0),felipe=('decidi',46),thiago=('e4YHKSVw1CQ',96))
def cama(nome,ini,dur):  # fundo dos testemunhos: harmonia e baixo da musica, bateria bem baixa, sem voz
    d=P+f'musica/full/htdemucs/{nome}/'; x=le(d+'other.wav')+.9*le(d+'bass.wav')+.22*le(d+'drums.wav'); fim=len(x)
    # rabo longo da propria harmonia: segura a base quando a musica faz pausa seca
    from scipy.signal import fftconvolve
    rg=np.random.default_rng(3); k=int(2.8*R); ir=(rg.normal(0,1,(k,2))*np.exp(-np.arange(k)/R/1.1)[:,None]*np.minimum(1,np.arange(k)/(.06*R))[:,None]).astype('f4'); o_=le(d+'other.wav')
    r=np.stack([fftconvolve(o_[:,c],ir[:,c])[:len(o_)] for c in(0,1)],1).astype('f4'); r=eq(hp(r,160),3500,-4); r=nivel(r,lufs(x)-6); x=x+r[:len(x)]
    while fim>R and np.abs(x[fim-R:fim]).max()<.02: fim-=R//2
    fim-=int(4*R); x=x[:fim]; y=x[int(ini*R):]; n=int(dur*R); X_=int(1.5*R)
    while len(y)<n: z=x[int(8*R):].copy(); y=y.copy(); y[-X_:]*=rampa(X_,1,0); z[:X_]*=rampa(X_,0,1); q=np.zeros((len(y)+len(z)-X_,2),'f4'); q[:len(y)]+=y; q[len(y)-X_:]+=z; y=q
    y=y[:n].copy()
    # nivel constante ao longo do trecho (janela de 6 s)
    e=np.sqrt(np.convolve((y[::48]**2).mean(1),np.ones(6000)/6000,'same')+1e-9); g=np.clip(np.median(e)/e,.5,2.2); return (y*np.interp(np.arange(n),np.arange(len(g))*48,g)[:,None]).astype('f4')
for k,a in enumerate(bl):
    L=a['fim']-a['ini']; ult=k==len(bl)-1; s0=a['c']-(a['ref']-a['ini']); pre=min(X,max(0,s0)) if a['id']!='ide' else X; pos=X if not ult else 0; d=P+f"musica/dm/htdemucs/{a['id']}/"
    if a['id']=='algo' and VID: L=VID[0]['t']-a['ini']+.25
    if a['id']!='ide': I=le(d+'no_vocals.wav',max(0,s0-pre),L+pre+pos); V=le(d+'vocals.wav',max(0,s0-pre),L+pre+pos)
    else:   # abertura do bloco: a faixa cheia; depois cada testemunho com o seu fundo
        dp=[x for x in A['aud'] if 'n' in x]; I=np.zeros((int((L+pre+pos)*R),2),'f4'); org=a['ini']-pre; V=I.copy(); F=le(d+'no_vocals.wav'); q=.761+21*240/129; w=dp[0]['t']-org+.4; z=F[int(q*R):int((q+w)*R)].copy(); z=nivel(z,-19); m=int(.8*R); z[-m:]*=rampa(m,1,0); I[:len(z)]+=z
        for i,x in enumerate(dp):
            t0=x['t']-.5; t1=dp[i+1]['t']-.1 if i+1<len(dp) else a['fim']+pos; y=nivel(cama(*TR[x['n']],t1-t0),-19); m=int(.45*R); y[:m]*=rampa(m,0,1); y[-m:]*=rampa(m,1,0); poe(I,y,t0-org)
    n=min(len(I),len(V)); I,V=I[:n],V[:n]; falta=(L+pre+pos)-n/R
    if falta>.05: print('MUSICA CURTA',a['id'],round(falta,2))
    ref=lufs((I+V)[int((a['ref']-a['ini']+pre)*R):] if a['id']!='ide' else I); 
    g=np.ones(n)
    if a['id']=='ide': g[:]=0
    else:
        t=np.arange(n)/R+a['ini']-pre; g=np.clip((t-(max(a['fv'],a['ref']-.9,)))/.25,0,1) if a['fv']<a['ref']-.1 else np.clip((t-a['ref'])/.1+1,0,1)
    if MB.get(a['id'],{}).get('pronta'): g=np.ones(n)   # musica do cliente: a voz ja vem so nos trechos certos
    if a['id']=='vigilia': g=np.clip((np.arange(n)/R+a['ini']-pre-a['ref']+.62)/.12,0,1)
    if a['id']=='verso':
        g[:]=0; t=np.arange(n)/R+a['ini']-pre; ab=np.clip((t-(a['t']+13.9))/1.4,0,1)[:,None]; lp=sosfilt(butter(2,620,'lp',fs=R,output='sos'),I,axis=0); I=(I*ab+lp*1.25*(1-ab)).astype('f4'); V=V*0; ref=lufs(I)
    x=I+V*g[:,None]; x=x*db(-15.5-ref)
    if a['id']=='ide': x=I*db(.5)
    if MB.get(a['id'],{}).get('entra'): t=np.arange(n)/R+a['ini']-pre; x=x*db(MB[a['id']]['entra']*np.clip((a['t']+.1-t)/.3,0,1))[:,None]   # entrada cantada no mesmo volume do refrao
    if pre: m=int(pre*R); x[:m]*=rampa(m,0,1) if a['id']!='verso' else np.linspace(0,1,m)[:,None]
    if pos: m=int(min(X,.45)*R); x[-m:]*=rampa(m,1,0) if a['id']!='passou' else np.linspace(1,0,m)[:,None]
    if a['id']=='verso': m=int(2.4*R); x[-m:]*=np.linspace(1,0,m)[:,None]**1.5   # termina em silencio: a pagina ficou limpa
    if ult: m=int(3.2*R); x[-m:]*=np.linspace(1,0,m)[:,None]**1.6
    poe(mus,x.astype('f4'),a['ini']-pre)
amb=np.zeros((N,2),'f4')
for v in VID:
    y=le(P+'algo_som.wav'); n_=int((v['fim']-v['t']+.45)*R); y=y[:n_]; y=hp(y,45); y=comp(y,-22,2.2); y=nivel(y,-15.5); m=int(.25*R); y[:m]*=rampa(m,0,1); m=int(.6*R); y[-m:]*=rampa(m,1,0); poe(amb,y,v['t']-.05); v['y']=len(y)/R
# abaixa sob a voz: suave, com volta rapida para o refrao
S=max(1,int(.02*R)); m=N//S; q=atv[:m*S].reshape(m,S).max(1); e=np.zeros(m); v=0
fut=np.array([q[i:i+int(.18/.02)].max() for i in range(m)])
for i in range(m): alvo=fut[i]; v+=(alvo-v)*(.22 if alvo>v else .09); e[i]=v
DUCK=float(os.environ.get('DUCK',-8.5)); g=np.interp(np.arange(N),np.arange(m)*S,e)*DUCK
mus*=db(g).astype('f4')[:,None]
# abre espaco para a voz nos medios
med=porpartes(lambda x:sosfiltfilt(butter(1,[900,4200],'bp',fs=R,output='sos'),x,axis=0).astype('f4'),mus); mus-=med*(np.interp(np.arange(N),np.arange(m)*S,e)*.3)[:,None]
# musica sempre ~10 dB abaixo da voz, trecho por trecho
cg=np.zeros(N,'f4')
for a in A['aud']:
    i,j=int((a['t']-.1)*R),int((a['fv']+.1)*R); cg[i:j]=np.clip(-25.0-lufs(mus[i:j]),-4,11)
from scipy.ndimage import uniform_filter1d as uf
mus*=db(uf(uf(cg,int(.35*R)),int(.35*R)))[:,None]
# intro original do cliente
if os.path.exists(P+'ref/intro.mp4'): it=le(P+'ref/intro.mp4'); it=nivel(it[:int(9.9*R)],-14.5); f=int(.35*R); it[-f:]*=np.linspace(1,0,f)[:,None]; poe(mus,it,0)
C={}; alt={}
for f in glob.glob(P+'sfx/*.mp3'):
    x=le(f); i=np.argmax(np.abs(x).max(1)>.02*np.abs(x).max()); x=x[max(0,i-48):]; C[os.path.basename(f)[:-4]]=x/np.abs(x).max()
V_={'whoosh':3,'impacto':2,'click':2,'foto':2,'ouro':2}
ult_={}
for t,n,g_ in A['sfx']:
    base=n
    if n in V_: alt[n]=alt.get(n,-1)+1; n=f'{n}{alt[n]%V_[n]+1}'
    if n not in C: print('sem som',n); continue
    x=C[n]; 
    if t-ult_.get(base,-9)<.05: continue
    ult_[base]=t; t0=t
    if base.startswith('whoosh'): t0=t+.12-np.argmax(np.abs(x).max(1))/R   # pico do vento na troca
    if base=='riser': t0=t+2.9-np.argmax(np.abs(x).max(1))/R
    i=int(np.clip(t,0,A['dur']-.1)*R); cob=atv[i:i+2400].max(); poe(fx,x,t0,db(g_-(3 if cob else 0)))
fx=porpartes(lambda x:hp(x,32),fx)
if A.get('vin'): y=le(P+'musica/vinheta.wav',.5); y=y[:int((A['dur']-A['vin']-.35)*R)]; y=nivel(y,-17); m=int(.12*R); y[:m]*=rampa(m,0,1); m=int(.3*R); y[-m:]*=rampa(m,1,0); poe(mus,y,A['vin']+.5)
o=voz+mus+amb+fx*db(-1.5)
o=nivel(o,-14)
# limitador com antecipacao, 4x
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import resample_poly
pk=np.zeros(N); 

for i in range(0,N,30*R):
    a_=max(0,i-480); b_=min(N,i+30*R+480); j=min(N,i+30*R)
    for c in(0,1): u=np.abs(resample_poly(o[a_:b_,c],4,1)).reshape(-1,4).max(1); pk[i:j]=np.maximum(pk[i:j],u[i-a_:j-a_])
lim=db(-1.3); g=np.minimum(1,lim/np.maximum(pk,1e-6)); g=-maximum_filter1d(-g,int(.006*R)); g=uniform_filter1d(g,int(.004*R)); 
gr=20*np.log10(g.min()); o=(o*g[:,None]).astype('f4')
import soundfile as sf
sf.write(P+'render/mix.wav',o,R,subtype='PCM_24'); np.savez('/tmp/stems.npz',atv=atv[::480]); sf.write('/tmp/voz.wav',voz,R); sf.write('/tmp/mus.wav',mus,R); sf.write('/tmp/amb.wav',amb,R)
print('limitador >3 dB em',round((20*np.log10(g)<-3).mean()*100,2),'% do tempo; piores',[round(x/R,1) for x in np.argsort(g[::4800])[:6]*4800]);print('LUFS',round(lufs(o),1),'pico',round(20*np.log10(np.abs(o).max()),2),'reducao max',round(gr,1))
for a in A['aud']:
    i,j=int(a['t']*R),int(a['fv']*R); r=''
    if 'narr' in a and a['id']!='ide': z=slice(int(a['ref']*R),int((a['fim']-(3 if a['id'] in('final','vidanova') else 0))*R)); r=f"refrao {lufs(o[z]):.1f}"
    print(a.get('id',a.get('n')),'voz',round(lufs(voz[i:j]),1),'musica',round(lufs(mus[i:j]),1),'fx',round(lufs(fx[i:j]),1),r)
