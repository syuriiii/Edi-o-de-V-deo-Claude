# Plano do teste: tudo que muda de um evento para outro mora aqui.
P='/root/projetos/noite-da-honra/'
R=lambda n:P+f'reuniao/20261220_{n}.mp4'
V=lambda n:P+f'teste/vigilias/VID-20261114-WA00{n}.mp4'
H=P+'broll/hod1080.mp4'; E=P+'broll/j8Xbrl1Eg70.mp4'
B=.78; G=.7795
DL1=164/30; DL2=47/30   # v7: a narracao do Gemini respira mais: a historia ganhou 5,5 s e o 'nos escolhemos honrar' 1,6 s
D=56.7+DL1; FIM=94.5+DL1+DL2
T=[]   # takes: t0,t1,arq,ini + opcoes
def s(t0,t1,a,i,**k): T.append(dict(t0=t0,t1=t1,a=a,i=i,**k))
def b1(n,l,a,i,**k): s(n*B,(n+l)*B,a,i,**k)
def b3(n,l,a,i,**k): e=DL2*(n>=24); s(D+n*G+e,D+(n+l)*G+e,a,i,**k)
K=P+'teste/vigilias/VID_20260417_230737536.mp4'
FT=P+'rm/public/fotos/'
def foto(n,fx=.5,fy=.5,z=1.): return dict(a=FT+n+'.jpg',fx=fx,fy=fy,z=z)
def f1(n,l,ft,**k): b1(n,l,ft.pop('a'),0,**{**ft,**k})
def f3(n,l,ft,**k): b3(n,l,ft.pop('a'),0,**{**ft,**k})
V=lambda n:P+f'banco/v/{n}.mp4'
# ATO 0: a pergunta
s(0,3.12,V('ceu2'),1.5,look='azul',mov='in'); s(3.12,4.68,V('sol27'),3,look='azul',mov='in')
for a,b,n,i,k in [(4.68,5.46,'cidade1',.3,dict(sp=2.2,clarao=0)),(5.46,5.85,'eu18',3,{}),(5.85,6.24,'gente5',1,{}),(6.24,6.63,'grana3',2,{}),(6.63,7.02,'trab22',9,{}),(7.02,7.41,'fone10',3,dict(luz=1.7)),(7.41,8.58,'abraco0',3.6,{})]: s(a,b,V(n),i,**{**dict(look='arq',clarao=.28),**k})
b1(11,1,R('072100'),.4,fy=.36,mov='in',look='noite')
b1(12,1,R('073609'),2.2,fy=.47)
b1(13,2,R('073951'),.6,contraluz=.35,foco=(.50,.27,.40),fy=.27,mov='in',clarao=.5); f1(15,.5,foto('0087',fy=.42),clarao=.5); f1(15.5,.5,foto('0020',fy=.4)); b1(16,1,R('072021'),.9,foco=(.48,.50,.44),fy=.32,mov='dir'); f1(17,.5,foto('0102',fy=.5),clarao=.5); f1(17.5,.5,foto('0023',fy=.45)); b1(18,1,R('072138'),2,fy=.56,mov='dir'); b1(19,1.5,R('074137'),.5,foco=(.44,.40,.36),fy=.42,mov='in',clarao=.5); b1(20.5,1.5,R('074008'),2.2,contraluz=.6,foco=(.46,.42,.50),fy=.29,mov='in')
b1(22,3.2,R('071933'),19.42,foco=(.17,.62,.44),fy=.40,fx=.42,z=1.45)
b1(25.2,3.0,R('072119'),1.7,fy=.41,look='palco')
s(28.2*B,22.88,R('072042'),1.2,foco=(.42,.36,.42),fy=.33,mov='in',look='noite2',clarao=.4); s(22.88,24.18,R('072051'),4.2,fy=.33,mov='in',look='noite2',clarao=.6)
b1(31,.5,R('073526'),1,fy=.42,clarao=.5); f1(31.5,.5,foto('0004',fy=.4)); f1(32,.5,foto('0015',fy=.4)); b1(32.5,.5,R('072250'),9,fy=.5); f1(33,.5,foto('0024',fy=.5),clarao=.4)
for k,(n,fy) in enumerate([('abril',.6),('0017',.4),('0012',.4),('0089',.5),('0092',.62),('0011',.42),('0023',.45),('0020',.4)]): f1(33.5+k*.3125,.3125,foto(n,fy=fy,z=1.0+.08*(k%3)))
# ATO 2: 1 Samuel (fx/z tiram a marca do canal do quadro)
LH=dict(look='historia',fx=.58); LE=dict(look='historia',z=1.17,fx=.42)
s(28.62,32.0,H,41.9,sp=.84,mov='in',**LH)
s(32.0,34.03,E,.9,fy=.45,mov='in',**LE); s(34.03,35.63,E,392.6,fy=.45,mov='dir',**LE); s(35.63,37.2,E,30.7,fy=.42,mov='in',**LE)
s(37.2,39.3,E,4.75,fy=.42,mov='in',**LE)
# o recado de Deus: voz do narrador sobre quem OUVE (boca fechada), nunca sobre labio mexendo
s(39.3,40.8,E,104.0,fy=.42,mov='in',**LE); s(40.8,42.75,E,113.2,fy=.42,mov='in',**LE)
s(42.75,44.4,E,156.2,fy=.42,mov='in',**LE); s(44.4,46.57,E,181.3,fy=.42,mov='in',**LE)
s(46.57,48.3,H,74.80,sp=.68,mov='in',**LH); s(48.3,50.45,H,39.52,sp=.42,**LH)
s(50.45,51.85,H,57.3,**LH); s(51.85,53.55,H,59.55,sp=.95,**LH)
s(53.55,56.0,H,64.5,sp=.74,mov='in',**LH); s(56.0,52.4+DL1,H,54.0,sp=.92,mov='in',**LH)
rap=[(H,62.2,.58),(H,73.9,.58),(H,26.3,.58),(H,32.2,.58),(H,55.0,.58),(R('072119'),.5,.41),(R('072250'),4,.5),(K,7.2,.5),(R('072100'),2,.36),(R('072158'),2,.42),(R('073951'),2.4,.3),(K,9.6,.5)]
t=52.4+DL1
for k,(a,i,f) in enumerate(rap):
    if t>56.08+DL1: break
    d=max(.13,.72*.82**k); s(t,min(t+d,56.2+DL1),a,i,**(dict(fx=f) if a==H else dict(fy=f)),look='historia' if a==H else 'noite',cont=1); t+=d
T[-1]['t1']=D      # o ultimo take da rajada segue embaixo do tunel ate a camera atravessar o aro
# ATO 3: honrar e...
f3(0,1,foto('0087',fy=.42)); b3(1,1,R('072739'),1,fy=.52,mov='in'); b3(2,1,R('072051'),2,fy=.33,mov='dir'); b3(3,1,R('072100'),1.6,fy=.6,mov='in'); b3(4,1,R('074137'),1.6,foco=(.44,.40,.36),fy=.33,mov='in',clarao=.4); b3(5,1,R('072042'),2.6,foco=(.42,.36,.42),fy=.33,mov='in'); b3(6,2.1,R('073951'),1.4,contraluz=.35,foco=(.42,.27,.40),fy=.27,mov='in')
b3(8.1,2.1,V('ceu4'),4,look='azul',sp=2,mov='in'); b3(10.2,1.4,V('sol17'),2,look='ouro',mov='in'); b3(11.6,1.6,V('sol0'),12,look='ouro',mov='in')
b3(13.2,1.3,R('072012'),.6,contraluz=.35,foco=(.52,.45,.44),fy=.33,mov='in'); b3(14.5,.8,V('abraco15'),2.2,look='azul',clarao=.5); f3(15.3,.5,foto('0017',fy=.4),clarao=.4); f3(15.8,.5,foto('0024',fy=.5)); f3(16.3,.5,foto('0004',fy=.4)); f3(16.8,.5,foto('0092',fy=.62,z=1.2)); b3(17.3,1.2,R('072235'),3,fy=.45,mov='in')
b3(18.5,1.2,R('072138'),4,fy=.55,mov='dir'); b3(19.7,1.3,R('074008'),4.4,contraluz=.6,foco=(.44,.45,.50),fy=.29,mov='in')
# 21-24 anel de fotos (Remotion) | 24-30 versiculo sobre o ceu
b3(24,6,V('ceu4'),8,look='azul',sp=1,mov='in',luz=.62)
# contagem: o ponteiro da uma volta por batida e descobre o take seguinte
CONTA=[]
ct=[R('072033'),R('072051'),FT+'0015.jpg',R('073951'),FT+'0020.jpg',FT+'0087.jpg']; cf=[.33,.33,.4,.27,.4,.42]; ci=[2,4,0,2.2,0,0]
for k in range(6): CONTA.append(dict(a=ct[k],i=ci[k],fy=cf[k],t0=round(D+DL2+(30+k)*G-(G if k else 0),3),t1=round(D+DL2+(31+k)*G,3),mov='in',**({} if ct[k].endswith('jpg') else {})))
s(D+36*G+DL2,87.6+DL1+DL2,V('fogos7'),1.0,look='ouro',clarao=1.,mov='in')
SEQ={}
MOS=[]
# falas: (inicio no video, arquivo, de, ate, quem)
vz=P+'voz/'; c1=vz+'cb/roteiro/trechos/'; c2=vz+'cb2/rot2/trechos/'
import glob
def N(p,n): return sorted(glob.glob(p+n+'*.wav'))[0]
import json
NG=P+'v7/nar/gemini.wav'; PB=P+'v7/voz/pastor_final.wav'   # voz nova: narrador do Gemini; pastor reconstruido (v7/pastor.py), nos mesmos segundos do pastor_pro
F=[(round(t-min(a,.07),3),NG,a-min(a,.07),b,'n') for t,a,b in json.load(open(P+'v7/nar/falas.json'))]
F.append((18.08,PB,4.98,10.92,'p')); q=56.7+DL1+8*G
for a,b in [(11.95,13.62),(14.55,16.7),(17.4,18.95),(19.6,22.15),(22.35,24)]: F.append((round(q-.07,3),PB,a-.07,b,'p')); q+=b-a+.12   # 0,07 s de folga: o comeco da palavra nunca encosta no corte
F.sort(key=lambda x:x[0])
# legendas: (t0,t1,texto) ouro
C=[(1.95,3.0,'Ninguém sabe'),(3.0,4.3,'o dia de amanhã'),
(18.1,19.17,'Nós queremos,'),(19.17,19.62,'meu Pai'),
(29.9,31.35,'Há mais de *três mil anos*,'),(31.35,32.8,'um sacerdote chamado Eli'),(32.8,34.25,'honrou os próprios filhos'),(34.25,35.45,'mais do que a Deus.'),
(35.78,37.5,'E Deus mandou um recado.'),
(38.0,39.5,'“porque eu honrarei'),(39.5,40.95,'aqueles que me honram,'),(41.42,42.6,'porém desprezarei'),(42.6,43.8,'os que me desprezam.”'),
(44.35,45.75,'Mas, naquela mesma casa,'),(45.75,47.3,'um menino escolheu ouvir.'),(47.8,49.5,'O nome dele era Samuel.'),
(49.98,51.4,'E foi pelas mãos dele'),(51.4,52.7,'que Deus levantou reis.'),(53.2,54.65,'Três mil anos depois,'),(54.65,56.15,'a escolha é a mesma.'),]
p=[x[0] for x in F if x[4]=='p' and x[0]>60]
C+=[(p[0],p[0]+1.7,'Quando chegarmos,'),(p[1],p[1]+2.2,'meu Pai, na glória,'),(p[2],p[2]+1.6,'possamos ter'),(p[3],p[3]+2.55,'o gozo, a alegria'),(p[4],p[4]+1.75,'em nós, meu Pai.')]
