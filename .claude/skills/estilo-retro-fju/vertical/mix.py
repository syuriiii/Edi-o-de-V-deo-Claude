import numpy as np,soundfile as sf,subprocess,json,sys
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;T=int(26*SR);db=lambda v:10**(v/20);DUCK=float(sys.argv[1]) if len(sys.argv)>1 else -9
def le(p):
    x,s=sf.read(p,always_2d=True)
    if s!=SR:
        g=np.gcd(SR,s);x=resample_poly(x,SR//g,s//g,axis=0)
    return np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
def rms(x):return 10*np.log10((x**2).mean()+1e-12)
v=le('audio/voz_df.wav');v=v[:T];voz=np.zeros((T,2));voz[:len(v)]=v;k=int(.02*SR);voz[len(v)-k:len(v)]*=np.linspace(1,0,k)[:,None]
voz=sosfilt(butter(2,90,'high',fs=SR,output='sos'),voz,axis=0);voz+=.2*sosfilt(butter(1,[2500,6000],'band',fs=SR,output='sos'),voz,axis=0)
e=np.sqrt(np.convolve(voz[:,0]**2,np.ones(1920)/1920,'same'))+1e-6;at=e>e.max()*.08;voz*=db(-16-rms(voz[at]));L=20*np.log10(e)+(-16-rms(voz[at]))
e=np.sqrt(np.convolve(voz[:,0]**2,np.ones(1920)/1920,'same'))+1e-6;g=-np.maximum(0,20*np.log10(e)+15)*.4;voz*=db(np.convolve(g,np.ones(960)/960,'same')+1.5)[:,None]
at=20*np.log10(e)>-32
O=int(3.1*SR);ins=le('musica/dm/htdemucs/5gb/no_vocals.wav')[O:O+T];voc=le('musica/dm/htdemucs/5gb/vocals.wav')[O:O+T]
t=np.arange(T)/SR;ref=rms(ins);ins*=db(-17-ref);voc*=db(-17-ref)
d=np.interp(t,[0,.12,.26,21.15,21.7,26],[0,0,1,1,0,0]);
o=np.zeros(T);FAL=[(.26,2.2),(2.5,7.95),(8.12,12.4),(12.88,14.05),(14.1,16.4),(16.5,19.05),(19.8,21.15)]
y=np.zeros(T)
for a,b in FAL:y=np.maximum(y,np.interp(t,[a-.12,a,b,b+.35],[0,1,1,0]))
mus=(ins*db(DUCK*y)[:,None]+voc*np.interp(t,[21.65,21.9],[0,1])[:,None]*1.0)*np.interp(t,[0,.03,25.6,26],[0,1,1,0])[:,None]
FX=[(0,'liga',.5),(.6,'impacto',.4),(1.82,'escolhe',.35),(2.36,'passa',.5),(3.06,'bloco',.45),(4.0,'encaixa',.6),(4.56,'tecla',.6),(4.66,'tecla',.6),(4.76,'tecla',.6),(4.86,'real_ficha',.35),(5.4,'passa',.4),(6.3,'impacto',.6),(7.12,'encaixa',.55),(7.4,'bloco',.45),(7.95,'passa',.45),(8.25,'real_tv',.3)]+[(a,'escolhe',.38) for a in(9.09,9.29,9.5,9.72,9.94)]+[(10.05,'passa',.45),(10.55,'impacto',.35)]+[(a,'bloco',.5) for a in(11.03,11.21,11.41,11.57,11.7)]+[(12.6,'zoom',.0),(12.75,'chiado',.35)]+[(12.75+a,'tecla',.7) for a in(.12,.25,.38,.5,.62,.74)]+[(13.13,'impacto',.4),(13.9,'passa',.4),(14.51,'encaixa',.55),(15.3,'tecla',.6),(15.4,'tecla',.6),(15.5,'tecla',.6),(15.6,'real_ficha',.35),(16.3,'passa',.45),(16.58,'escolhe',.3),(17.25,'encaixa',.6),(17.97,'impacto',.5),(19.62,'passa',.5),(20.39,'fase',.4),(22.1,'passa',.6),(22.35,'encaixa',.5),(22.65,'impacto',.55),(23.1,'bloco',.7),(23.37,'escolhe',.55)]
sfx=np.zeros((T,2));C={}
for a,n,v_ in FX:
    if n not in C:C[n]=le(f'rt/public/sfx/{n}.wav')
    i=int(a*SR);x=C[n][:min(int(2.2*SR),T-i)].copy();q=min(len(x),2400);x[-q:]*=np.linspace(1,0,q)[:,None];sfx[i:i+len(x)]+=x*v_*(.36 if y[i]>.5 else .55)
m=voz+mus+sfx;sf.write('audio/m.wav',m*.5,SR,subtype='FLOAT')
r=subprocess.run(['ffmpeg','-hide_banner','-i','audio/m.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;i=float(json.loads(r[r.rindex('{'):])['input_i'])
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/m.wav','-af',f'volume={-14-i}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=80:level=0,aresample=48000','audio/mix.wav'],check=True)
for a,b in FAL:
    s=slice(int(a*SR),int(b*SR));q=at[s];print(f'{a:5.1f} voz {rms(voz[s][q]):.1f} mus {rms(mus[s][q]):.1f} sfx {rms(sfx[s][q]):.1f} -> +{rms(voz[s][q])-rms((mus+sfx)[s][q]):.1f} dB')
print('final música %.1f'%rms(mus[int(22.5*SR):int(25*SR)]))
vv=le('musica/dm/htdemucs/5gb/vocals.wav')[int(23.1*SR):];print('vocal a partir de 20s:',[(round(20+j*.2,1),round(rms(vv[int(j*.2*SR):int((j+1)*.2*SR)]))) for j in range(31)])
