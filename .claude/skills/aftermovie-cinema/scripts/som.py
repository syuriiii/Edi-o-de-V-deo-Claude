import json,sys,numpy as np,soundfile as sf,subprocess
from scipy.signal import fftconvolve
import os; sys.path.insert(0,os.environ.get('PROJETO',os.getcwd())); import plano as p
SR=48000; N=int(p.FIM*SR); P=p.P; db=lambda x:10**(x/20)
def rd(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).copy()
def niv(x): h=2400; e=np.array([np.sqrt((x[i:i+h]**2).mean())+1e-9 for i in range(0,max(len(x)-h,1),h)]); return 20*np.log10(np.percentile(e,75))
voz=np.zeros((N+SR*3,2),np.float32); mask=np.zeros(N,np.float32); rng=np.random.default_rng(4)
def ir(s,cor): 
    n=int(s*SR); x=rng.normal(0,1,(n,2))*np.exp(-6.9*np.arange(n)/n)[:,None]; k=np.ones(cor)/cor; x=np.stack([np.convolve(x[:,c],k,'same') for c in (0,1)],1); return x/np.sqrt((x**2).sum(0))
SALA=dict(n=(ir(1.1,10),-19),p=(ir(1.6,8),-17),e=(ir(.9,14),-20))
for t,f,a,b,q in p.F:
    x=rd(f)[int(a*SR):int(b*SR)]
    if q=='n':   # narrador: corpo e brilho de locucao
        sf.write('/tmp/n.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/n.wav','-af','rubberband=tempo=0.96,highpass=f=70,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2,treble=g=2:f=9000,acompressor=threshold=-20dB:ratio=3:attack=6:release=120','/tmp/n2.wav'],check=True); x=rd('/tmp/n2.wav')
    x*=db(-17-niv(x)); r=int(.015*SR); x[:r]*=np.linspace(0,1,r); r=int(.05*SR); x[-r:]*=np.linspace(1,0,r)
    h,g=SALA[q]; w=np.stack([fftconvolve(x,h[:,c]) for c in (0,1)],1)*db(g); i=int(t*SR); voz[i:i+len(x)]+=x[:,None]; voz[i:i+len(w)]+=w[:len(voz)-i]; mask[i:i+len(x)]=1; print(q,round(t,2),round(t+len(x)/SR,2),f.split('/')[-1][:24])
voz=voz[:N]; sf.write(P+'som/voz.wav',np.clip(voz,-.98,.98),SR)
# --- musica: uma faixa so, tres pedacos dela; baixa e sobe devagar sob a fala
M,_=sf.read(P+'trilha/598.wav',dtype='float32'); mus=np.zeros((N+SR*8,2),np.float32)
def por(de,ini,fim,g,entra,sai):
    x=M[int(de*SR):int((de+fim-ini)*SR)].copy(); a=int(entra*SR); b=int(sai*SR); x[:a]*=np.linspace(0,1,a)[:,None]**1.5; x[-b:]*=np.linspace(1,0,b)[:,None]**2
    G=g if np.isscalar(g) else np.interp(np.arange(len(x))/SR+ini,*zip(*g)); x*=np.atleast_1d(db(np.asarray(G,float)))[:,None]; i=int(ini*SR); mus[i:i+len(x)]+=x
D=p.D; G=p.G
por(43.62,0,28.4,[(0,3),(8,4),(9.3,1),(9.36,4),(28.5,4)],.6,.42)
por(9.6,43.3,56.12,[(43.3,4),(50,0),(56,-1)],2.2,.06)
por(183.87,D,D+35*G+.1,[(D,3.5),(D+21*G,3.5),(D+24*G,0),(D+36*G,0)],.004,.1)
por(183.87+36*G,D+36*G,p.FIM,0,.004,3.6)
# duck: comeca a baixar 0,45 s antes da fala, volta em 0,9 s; pausa curta entre frases nao sobe
al=np.zeros(N,np.float32); idx=np.flatnonzero(np.diff(np.r_[0,mask,0])); pares=[list(x) for x in zip(idx[::2],idx[1::2])]; j=[]
for a,b in pares:
    if j and a-j[-1][1]<1.0*SR: j[-1][1]=b
    else: j.append([a,b])
for a,b in j:
    a0,b1=int(a-.45*SR),int(b+.9*SR); e=np.interp(np.arange(max(a0,0),min(b1,N)),[a0,a,b,b1],[0,1,1,0]); e=e*e*(3-2*e); al[max(a0,0):min(b1,N)]=np.maximum(al[max(a0,0):min(b1,N)],e)
prof=np.where(np.arange(N)/SR<28.6,11,np.where(np.arange(N)/SR<56.4,4,15)); mus=mus[:N]*db(-al*prof)[:,None]
# espaco para a voz: tira 1-4 kHz do meio da musica so enquanto ha fala
from scipy.signal import butter,sosfiltfilt
bp=sosfiltfilt(butter(2,[900,4200],'bandpass',fs=SR,output='sos'),mus,axis=0).astype(np.float32); mus-=bp*(al*.42)[:,None]
mus*=db(-3.5); sf.write(P+'som/musica.wav',np.clip(mus,-.99,.99),SR)
nb=.78; bt=lambda n:round(D+n*G,3)
TK='clocktick_insj_clock_07_ticking_single_0'
g=[dict(t=9.36,tam='grande',corpo='cht2_cinematic_hit_096',grave='sub_drop_2',brilho='6_big_metal_hit',subida='swell_mixed_002',subida_dur=1.6,vazio=.28,porque='o aro de cobre passa pela camera e a igreja aparece'),
 dict(t=28.08,tam='grande',corpo='bzbc0224_impact_003',grave='downer_049',brilho='long_metal_005',vazio=.34,porque='parada seca: tela preta antes da historia'),
 dict(t=37.78,tam='pequeno',corpo='boom_036',porque='o recado de Deus comeca'),
 dict(t=D,tam='grande',corpo=['cht2_cinematic_hit_214','bzbc0238_impact_002'],grave='boom_091',brilho='3_fast_hit_trailer_dry',subida='112_stringssectionriser',subida_dur=1.5,vazio=.5,porque='1100 a.C. chega em 2026: a palavra HONRAR ocupa a tela'),
 dict(t=bt(24),tam='medio',corpo='boom_040',brilho='glow_med_c_002',vazio=.12,porque='as horas somem e a promessa aparece no ceu'),
 dict(t=bt(36),tam='grande',corpo='bzbc0237_impact_017',grave='downer_049',brilho='long_metal_005',subida='riser_9',subida_dur=3.0,vazio=.30,porque='CLIMAX: a contagem zera e 2027 estoura')]
g+=[dict(t=bt(30+k),tam='pequeno',corpo=['boom_036','boom_040','bzbc0224_impact_003','bzbc0238_impact_002','boom_091'][k],db=[0,1,-3,-4,-2][k],porque=f'contagem: {5-k}') for k in range(5)]
s=[dict(t=round((6+k)*nb,3),som=TK,db=-14+k*1.0,sala=1.2,porque='o ano passando, um segundo por imagem') for k in range(6)]
s+=[dict(t=17.16,som='metal_passa_1',db=-13,marca='pico',porque='ponteiro varre a tela'),dict(t=bt(8.1),som='metal_passa_2',db=-15,marca='pico',porque='ponteiro varre a tela de volta'),
 dict(t=28.95,som='ping_010',db=-15,sala=2.5,porque='SILO aparece'),dict(t=31.05,som='porta_abre_1',db=-19,dur=2.2,porque='Eli entra pela porta'),
 dict(t=53.0,som='riser_078',db=-22,marca='inicio',dur=2.9,porque='anos correndo pelo tunel de aros'),
 dict(t=bt(21)+.05,som='airy_whoosh_wind_gust_11',db=-14,marca='pico',porque='as 12 fotos voam para o lugar das horas'),
 dict(t=bt(36)+.5,som='fogos_1',db=-17,marca='inicio',dur=4.5,porque='fogos na tela'),dict(t=bt(36)+.15,som='torcida_1',db=-20,marca='inicio',dur=4.,porque='o povo comemora a virada'),
 dict(t=87.6,som='glow_med_l_to_r_002',db=-15,marca='inicio',porque='brilho passa no logo')]
s+=[dict(t=bt(n),som=TK,db=-9,sala=1.0,porque='o anel de fotos anda uma hora') for n in (22,23)]+[dict(t=bt(30+k),som=TK,db=-8+k,sala=1.0,porque='ponteiro completa a volta') for k in range(5)]
c=[dict(som='vento_1',ini=0,fim=4.7,db=-25,entra=1.0),dict(som='bzbc0238_rumble_004',ini=4.4,fim=9.2,db=-23),dict(som='pessoas_1',ini=9.4,fim=17,db=-26,entra=.05),
 dict(som='vento_1',ini=28.4,fim=31.3,db=-22,entra=.4),dict(som='drone_007_a',ini=28.6,fim=44.5,db=-20,entra=1.2,sai=2.5),dict(som='fogo_1',ini=43.6,fim=46.2,db=-27),dict(som='vento_1',ini=47.2,fim=52.4,db=-29),
 dict(som='pessoas_1',ini=D,fim=bt(8),db=-28,entra=.05)]
json.dump(dict(video=P+'mudo3.mp4',voz='voz.wav',musica=[dict(arq='musica.wav',ini=0,fim=p.FIM,como_esta=True)],camas=c,golpes=g,sons=s,golpes_db=-1),open(P+'som/cinema3.json','w'),ensure_ascii=False,indent=1)
