import json,sys,numpy as np,soundfile as sf,subprocess
from scipy.signal import fftconvolve
import plano as p
from falas import F as FALAS
SR=48000; N=int(p.FIM*SR); P=p.P; db=lambda x:10**(x/20)
def rd(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).copy()
def niv(x): h=2400; e=np.array([np.sqrt((x[i:i+h]**2).mean())+1e-9 for i in range(0,max(len(x)-h,1),h)]); return 20*np.log10(np.percentile(e,75))
voz=np.zeros((N+SR*3,2),np.float32); mask=np.zeros(N,np.float32); rng=np.random.default_rng(4)
def ir(s,cor): 
    n=int(s*SR); x=rng.normal(0,1,(n,2))*np.exp(-6.9*np.arange(n)/n)[:,None]; k=np.ones(cor)/cor; x=np.stack([np.convolve(x[:,c],k,'same') for c in (0,1)],1); return x/np.sqrt((x**2).sum(0))
SALA=dict(n=(ir(1.1,10),-19),p=(ir(1.6,8),-20),e=(ir(.9,14),-20))
EQ=dict(n='highpass=f=55,equalizer=f=110:t=q:w=1:g=1.5,equalizer=f=300:t=q:w=1:g=-1.5,acompressor=threshold=-20dB:ratio=2:attack=10:release=160',   # Gemini ja vem de estudio: so corpo e um aperto leve
 p='highpass=f=75,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=10:release=180')
for t,f,a,b,q in FALAS:
    x=rd(f)[int(a*SR):int(b*SR)]; sf.write('/tmp/n.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/n.wav','-af',EQ[q],'/tmp/n2.wav'],check=True); x=rd('/tmp/n2.wav')
    if q=='p':   # um ganho por bloco de fala: palavra solta ('Mas', 'tendo') nao pode saltar
        bl=lambda z:sum(z>=c for c in (22,38,90,105,113,135)); viz=[y for y in FALAS if y[4]=='p' and bl(y[0])==bl(t)]; x*=db(-17-niv(np.concatenate([rd(y[1])[int(y[2]*SR):int(y[3]*SR)] for y in viz]))+niv(rd('/tmp/n.wav'))-niv(x))
    else: x*=db(-17-niv(x))
    r=int(.004*SR); x[:r]*=np.linspace(0,1,r); r=int(.04*SR); x[-r:]*=np.linspace(1,0,r)
    if abs(t-60.18-p.DS)<.01: x*=db(2.5)   # 'a escolha e a mesma' cai em cima da subida da musica
    h,g=SALA[q]; w=np.stack([fftconvolve(x,h[:,c]) for c in (0,1)],1)*db(g); i=int(t*SR); voz[i:i+len(x)]+=x[:,None]; w=w[:len(voz)-i]; voz[i:i+len(w)]+=w; mask[i:i+len(x)]=1; print(q,round(t,2),round(t+len(x)/SR,2),f.split('/')[-1][:24])
voz=voz[:N]; 
sf.write(P+'som8/voz.wav',np.clip(voz,-.98,.98),SR)
# --- musica: oito momentos, como na referencia: piano, abertura, cinzas (historia escura), esperanca, auge, respiro, contagem, virada e acorde final
# "Passage Of Time" + "Ashes Of A Fallen Year" (Scott Buckley, CC BY 4.0: credito no post), as duas em si menor/re maior. A 1a foi levada de 80 para 77 bpm: a batida dela e a batida dos cortes
D=p.D; G=p.G; RT=.96216; PT,_=sf.read(P+'trilha/passagem.wav',dtype='float32'); CZ,_=sf.read(P+'trilha/cinzas.wav',dtype='float32'); mus=np.zeros((N+SR*8,2),np.float32)
def eco(x,s=2.2,g=-9): h=ir(s,14); n=len(x); return np.stack([fftconvolve(x[:,c],h[:,c])[:n+int(s*SR)] for c in (0,1)],1)*db(g)
def por(M,de,ini,fim,alvo,entra=.012,sai=.30,rabo=0,cresce=0):   # de = segundo da faixa ja no andamento do video; alvo = forca media (dB); rabo = a sala continua soando depois do corte
    a0=int(entra*SR); i=int(round(ini*SR)); n=int(round((fim-ini)*SR)); b=int(sai*SR); z=int(round(de*SR)); x=M[z:z+n+b].copy(); q=20*np.log10(np.sqrt((x[:n]**2).mean())+1e-9)
    x*=db(alvo-q+np.linspace(-cresce/2,cresce/2,len(x)))[:,None]; x[:a0]*=np.linspace(0,1,a0)[:,None]; x[-b:]*=(np.cos(np.linspace(0,np.pi/2,b))**2)[:,None]; mus[i:i+len(x)]+=x
    if rabo:
        y=x[max(0,n-int(1.2*SR)):n].copy(); y[:SR//10]*=np.linspace(0,1,SR//10)[:,None]; e=eco(y,rabo); o=i+n-len(y); e[:len(y)]*=np.linspace(0,1,len(y))[:,None]**2; e=e[:len(mus)-o]; mus[o:o+len(e)]+=e
pt=lambda o:o/RT; Z=p.DL2; HIT=p.HIT; DS=p.DS; W0=56.7+p.DR   # W0 = origem da contagem de batidas depois da oracao
por(PT,pt(28.5),0,9.36,-22,entra=.5,sai=.12,cresce=5)                       # piano: a pergunta
por(PT,pt(109.5),9.36,22.95,-15.5,sai=.5,rabo=1.8,cresce=2)                 # a casa enchendo: cordas abertas
VB=1552/30; VA=p.VOLTA[0]
por(CZ,55,22.95,VB-.25,-18,entra=.5,sai=.5,rabo=2.0,cresce=5)            # a pregacao: sobe devagar e carrega a volta no tempo ate Silo
ES=46.57+DS
por(CZ,30.2-(39.75-28.6),28.6+DS,ES,-22,entra=1.2,sai=2.2,cresce=3)         # Eli: cordas escuras
por(PT,pt(157.5)-(D+8*G-ES-(12.47+8*G)),ES,D+8*G,-15.5,entra=.05,sai=.5,rabo=2.0)   # o menino escolheu ouvir: sobe pelo tunel e abre no HONRAR
por(PT,pt(78),D+8*G,p.RS,-17.5,entra=.3,sai=.4,rabo=1.6,cresce=5)           # a oracao: comeca quente e quieta, cresce ate "honrar a Deus"
por(PT,pt(145.5)+(p.RS-D-8*G)%3.117,p.RS,W0+24*G+Z,-18,entra=.3,sai=.25,rabo=2.4)   # a roda de fotos
por(PT,pt(133.5),W0+24*G+Z,W0+30*G+Z,-21,sai=.12)                           # o versiculo
por(PT,pt(165),W0+30*G+Z,HIT,-19,sai=.03,cresce=7)                          # contagem
por(PT,pt(217.5),HIT,p.LV+p.DF,-12.5,entra=.004,sai=.8)                       # 2027
por(PT,pt(241.5),p.LV+p.DF,p.FIM-.2,-15,entra=.06,sai=.2)                     # a logo
f0=int((p.FIM-2.2)*SR); mus[f0:N]*=np.linspace(1,0,N-f0)[:,None]**1.5
# duck: comeca a baixar 0,45 s antes da fala, volta em 0,9 s; pausa curta entre frases nao sobe
al=np.zeros(N,np.float32); idx=np.flatnonzero(np.diff(np.r_[0,mask,0])); pares=[list(x) for x in zip(idx[::2],idx[1::2])]; j=[]
for a,b in pares:
    if j and a-j[-1][1]<1.0*SR: j[-1][1]=b
    else: j.append([a,b])
for a,b in j:
    a0,b1=int(a-.45*SR),int(b+.9*SR); e=np.interp(np.arange(max(a0,0),min(b1,N)),[a0,a,b,b1],[0,1,1,0]); e=e*e*(3-2*e); al[max(a0,0):min(b1,N)]=np.maximum(al[max(a0,0):min(b1,N)],e)
mus=mus[:N]; prof=np.zeros(N,np.float32)   # quanto baixar: o que falta para a musica ficar perto de -25 dB sob a fala (~10 dB abaixo da voz). Trecho ja baixo quase nao mexe, trecho cheio abre espaco
for a,b in j: m=20*np.log10(np.sqrt((mus[a:b]**2).mean())+1e-9); prof[max(0,a-SR):b+SR]=np.clip(m+24.5,0,17)
mus=mus[:N]*db(-al*prof)[:,None]
# espaco para a voz: tira 1-4 kHz do meio da musica so enquanto ha fala
from scipy.signal import butter,sosfiltfilt
bp=sosfiltfilt(butter(2,[900,4200],'bandpass',fs=SR,output='sos'),mus,axis=0).astype(np.float32); mus-=bp*(al*.42)[:,None]
sf.write(P+'som8/musica.wav',np.clip(mus,-.99,.99),SR)
nb=.78; bt=lambda n:round(D+n*G if n<20 else W0+n*G+(Z if n>=24 else 0),3); O=lambda t:t+p.DL1+DS if t<62.75 else t+p.DR+(Z if t>75.3 else 0); TK='clocktick_insj_clock_07_ticking_single_0'; SP='/root/.cache/sons-pro/'
import os; os.makedirs(P+'som8/feito',exist_ok=True); BB='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/efeitos-sonoros/biblioteca/'
def lo(n,a=0,b=None): x,_=sf.read((SP+n+'.flac') if os.path.exists(SP+n+'.flac') else n,dtype='float32',always_2d=True); x=x if x.shape[1]==2 else np.repeat(x,2,1); return x[int(a*SR):int(b*SR) if b else None].copy()
def pre(x,g=0,s=.03): x=x/ (np.abs(x).max()+1e-9)*db(g); n=int(s*SR); x[-n:]*=np.linspace(1,0,n)[:,None]; return x
def tom(x,k): return np.stack([np.interp(np.arange(0,len(x)-1,k),np.arange(len(x)),x[:,c]) for c in(0,1)],1).astype(np.float32)
def pista(nome,evs,dur):       # evs=[(t,som)] vira um arquivo so, com cada batida no instante da letra
    y=np.zeros((int(dur*SR),2),np.float32)
    for t,x in evs: i=int(t*SR); x=x[:max(0,len(y)-i)]; y[i:i+len(x)]+=x
    f=P+f'som8/feito/{nome}.wav'; sf.write(f,y/max(1,np.abs(y).max()/.97),SR); return f
OL=lo('maq_olivetti'); AT=[.65,5.58,6.19,6.79,7.87,8.2,8.62,8.88,9.23,9.69,10.11,11.28,12.39,13.61]; TC=[pre(OL[int((a-.012)*SR):int((a+.17)*SR)],-1,.06) for a in AT]
def digita(nome,texto,passo,g=0): return pista(nome,[(k*passo,pre(TC[(k*5+len(texto))%len(TC)].copy(),g-2.5*((k*7)%3)/2)) for k,c in enumerate(texto) if c!=' '],len(texto)*passo+.4)
# a data: cada algarismo e uma alavanca de metal que bate; os quatro de 2026 pesam mais
AL=lo('alavanca',.47,.9); BM=lo('boom_036'); ME=lo('bzbc0238_impact_002'); a0=np.abs(BM).max(1).argmax(); BM=BM[max(0,a0-400):a0+int(.5*SR)]
def bate(k): 
    f=k>=6; x=np.zeros((int(.75*SR),2),np.float32)
    for y,g in((tom(TC[k%len(TC)],.72),0),(tom(AL,.8 if f else 1.05),-5),(BM,-3 if f else -12)): y=pre(y.copy(),g,.05)[:len(x)]; x[:len(y)]+=y
    return x*db(0 if f else -3)
data=pista('data',[(k*.112,bate(k)) for k in range(10)],2.2)
t1=digita('ninguem','Ninguém sabe',.062); t2=digita('amanha','o dia de amanhã',.058); t3=digita('nesteano','E, neste ano,',.058); t4=digita('ano1100','1100 a.C.',.07)
# tunel: um aro passa pela camera, um estalo de relogio com o ar; os tempos saem da mesma conta da animacao
aro=[O(52.6)+4.1*((34+13*i)/250)**(1/2.3) for i in range(17)]; aro=[t for k,t in enumerate(aro) if k<9 or k%2]; W1=lo('whoosh_short_06'); pk=np.abs(W1).max(1).argmax(); W1=W1[max(0,pk-int(.12*SR)):pk+int(.16*SR)]; T1=lo(TK); T1=T1[max(0,np.abs(T1).max(1).argmax()-200):][:int(.12*SR)]
tun=pista('tunel',[(t-O(52.6)-.12,pre(tom(W1,.8+.03*k),-6+.4*k,.08)) for k,t in enumerate(aro)]+[(t-O(52.6),pre(tom(T1,.7+.02*k),-3+.2*k)) for k,t in enumerate(aro)],4.6)
# volta: o mesmo relogio do tunel ao contrario; um estalo por hora que o ponteiro desanda, na conta da animacao (sm(v) em 1,75 s)
_x=np.linspace(0,1,4000); _v=_x**3*(_x*(6*_x-15)+10); vt=[float(.35+1.75*np.interp(h,_v,_x)) for h in np.linspace(.03,.97,17)]
vol=pista('volta',[(t,pre(tom(T1,.98-.025*k),-3+.15*k)) for k,t in enumerate(vt)]+[(max(0,t-.12),pre(tom(W1,1.1-.03*k),-9,.08)) for k,t in enumerate(vt) if k%3==1],2.9)
# mostrador: trava de metal + tique grave a cada passo
TR=lo('trinco',.08,.6); passo=lambda k:pista(f'passo{k}',[(0,pre(tom(T1,.50),-1)),(G/2,pre(tom(T1,.62),-9)),(.0,pre(tom(BM.copy(),.85),-4+k,.12))],.9)
g=[dict(t=9.36,tam='grande',corpo='cht2_cinematic_hit_096',grave='sub_drop_2',brilho='glow_med_c_002',subida='swell_mixed_002',subida_dur=1.8,vazio=.16,porque='o aro de cobre abre e a igreja cheia aparece'),
 dict(t=round(VB,3),tam='pequeno',corpo='boom_036',db=-3,porque='a camera atravessa o aro e pousa em Silo'),
 dict(t=39.72+DS,tam='pequeno',corpo='boom_036',porque='o recado de Deus comeca'),
 dict(t=D,tam='grande',corpo=['cht2_cinematic_hit_214','bzbc0238_impact_002'],grave='boom_091',brilho='glow_med_c_002',subida='112_stringssectionriser',subida_dur=1.9,vazio=.22,porque='1100 a.C. chega em 2026: HONRAR de metal bate na tela'),
 dict(t=O(75.65)-Z,tam='medio',corpo='bzbc0238_impact_002',grave='boom_091',vazio=.0,db=-2,porque='HONRAR de metal chega no centro das fotos'),
 dict(t=bt(24),tam='medio',corpo='boom_040',brilho='glow_med_c_002',vazio=.2,porque='a luz toma as fotos e a promessa acende no ceu'),
 dict(t=bt(36),tam='grande',corpo='cht2_cinematic_hit_096',grave='sub_drop_2',brilho='glow_med_c_002',subida='112_stringssectionriser',subida_dur=2.6,vazio=.26,porque='CLIMAX: o ano vira, a luz abre no 2027'),
 dict(t=round(p.LV+p.DF,3),tam='medio',corpo='boom_091',grave='boom_036',brilho='glow_med_l_to_r_002',subida='swell_mixed_002',subida_dur=1.1,vazio=.0,db=-1,porque='o aro abre da rua da igreja e a logo oficial assenta no centro')]
g+=[dict(t=bt(n),tam='pequeno',corpo=c,db=d,porque=f'a frase projetada troca de parede: {w}') for n,c,d,w in((2,'boom_036',-2,'ouvir'),(3,'boom_040',-4,'buscar'),(4,'boom_036',-3,'entregar'),(5,'boom_040',-4,'adorar'),(6,'boom_091',0,'Deus primeiro'))]
S=lambda t,som,d,q,**k:dict(t=round(t,3),som=som,db=d,porque=q,**k)
s=[S(.12,data,4,'cada algarismo da data bate como tipo de metal',marca='inicio',sala=1.6),S(1.98,t1,-21,'a frase e digitada letra por letra',marca='inicio',sala=.5),S(3.02,t2,-18,'a frase e digitada letra por letra',marca='inicio',sala=.5),
 S(4.62,'whoosh_low_07',-8,'a camera entra pelo zero de 2026',marca='pico'),S(4.98,t3,-19,'a frase e digitada letra por letra',marca='inicio',sala=.4),
 S(5.48,TK,-8,'close no relogio de pulso',sala=.6),S(5.72,TK,-10,'close no relogio de pulso',sala=.6),S(6.27,'notas',-13,'mao contando dinheiro',marca='inicio'),
 S(9.20,'w_a_p_epic_whoosh_8',-6,'o aro passa pela camera',marca='pico'),S(22.95,'whoosh_transition_049',1,'ponteiro varre a tela',marca='pico'),
 S(VA+.45,'whoosh_low_07',-6,'a igreja recua para dentro do aro do relogio',marca='pico'),S(VA,vol,-7,'o ponteiro anda para tras: 2026 ate 1100 a.C.',marca='inicio',sala=1.2),S(VB-.14,'w_a_p_epic_whoosh_8',-8,'a camera entra no aro e sai em Silo',marca='pico'),
 S(28.95+DS,t4,-21,'a data da historia e digitada',marca='inicio',sala=.8),S(32.0+DS,'porta_abre_1',-19,'Eli entra pela porta',dur=2.2,marca='inicio'),
 S(39.27+DS,'fogo_3',-18,'queima de filme entre as cenas',marca='inicio'),S(46.55+DS,'fogo_3',-10,'queima de filme entre as cenas',marca='inicio'),
 S(O(52.6),tun,-2.5,'cada aro do tunel passa pela camera',marca='inicio',sala=1.0),S(O(56.50),'whoosh_low_07',-3,'o 2026 de metal passa por cima da camera',marca='pico'),S(O(56.68),'w_a_p_epic_whoosh_8',-6,'a camera atravessa o ultimo aro',marca='pico'),
 S(O(58.2),'whoosh_low_07',5,'a camera entra pelo O de HONRAR',marca='pico'),
 S(O(73.08),'foto_clique',-7,'o take congela e vira fotografia',sala=.5),S(O(75.38),'whoosh_low_07',-4,'a camera entra no aro das fotos e sai no ceu',marca='pico'),S(O(79.95),'airy_whoosh_wind_gust_11',-15,'o mostrador vem chegando pelo ceu',marca='pico'),S(O(73.42),'airy_whoosh_wind_gust_11',-9,'as fotos voam para a roda',marca='pico'),
 S(bt(40)-.04,'whoosh_low_07',4,'a camera entra pelo zero de 2027',marca='pico'),
 S(p.LV+.25,TK,-5,'relogio da parede da igreja, meia-noite',sala=.8),S(p.LV+1.25,TK,-7,'relogio da parede da igreja, meia-noite',sala=.8),S(p.LV+p.DF-.16,'w_a_p_epic_whoosh_8',-6,'o aro passa pela camera e abre na logo',marca='pico')]
s+=[S(bt(30+k),passo(k),2+k*1.1,'o mostrador anda um passo',marca='inicio',sala=1.2) for k in range(5)]+[S(bt(n),TK,-10,'a roda de fotos anda',sala=1.) for n in (22,23)]
s+=[S(x['t0']+.12,'airy_whoosh_wind_gust_11',-19,'tres janelas abrem de baixo para cima',marca='pico',dur=.9) for x in p.T if x.get('tri')]
C=lambda som,a,b,d,e=.35,x=.45:dict(som=som,ini=a,fim=b,db=d,entra=e,sai=x)
c=[C('vento_1',0,3.3,-24,.8),C('mar_1',2.8,4.75,-24),C('cidade_1',4.5,5.6,-20,.15,.2),C('faixa_pedestre',5.7,6.4,-19,.12,.2),C('teclado_pc',6.5,7.15,-16,.1,.15),C('noite_1',6.95,7.6,-20,.15,.2),C('passaros_1',7.3,8.8,-25),
 C('nave_igreja',8.4,22.9,-22,.5,.6),C('saguao',9.36,22.8,-19,1.2,.7),C('nave_igreja',22.6,50.5,-24,.5,1.5),C('saguao',45.4,50.5,-21,2.0,1.5),
 C('capim_vento',28.35+DS,32.2+DS,-15,.5),C('ovelhas',28.5+DS,32.1+DS,-17,.6),C('sala_2',31.8+DS,46.7+DS,-28),C('fogo_1',46.3+DS,48.4+DS,-23),C('capim_vento',50.2+DS,57.4+DS,-18,.5),
 C('saguao',D,O(62.7),-19,.03,.6),C('nave_igreja',O(58),O(62.7),-22),C('nave_igreja',p.q0-.4,p.RS+.2,-24,.5,.5),C('saguao',p.q0+.2,p.RS+.1,-24,1.,.5),C('vento_1',O(75.31),O(80.3),-23,.6),C('saguao',O(79.8),bt(36)-.05,-20,2.5,.05),C('nave_igreja',bt(36),p.FIM-.4,-26,.3,2.2),C('saguao',p.LV+1.4,p.LV+24.5*G,-21,.6,.4),C('cidade_1',p.LV+24.5*G,p.LV+p.DF,-25,.3,.4)]
json.dump(dict(video=P+'v8/mudo.mp4',voz='voz.wav',musica=[dict(arq='musica.wav',ini=0,fim=p.FIM,como_esta=True)],camas=c,golpes=g,sons=s,golpes_db=-1),open(P+'som8/cinema8.json','w'),ensure_ascii=False,indent=1)
