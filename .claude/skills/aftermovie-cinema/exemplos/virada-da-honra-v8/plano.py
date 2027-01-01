# v8: takes REAIS da vigilia de 31/12/2026. Tempo = segundos do video final.
import json,glob
P='/root/projetos/noite-da-honra/'; HR='/root/projetos/honra-real/'
# trechos ja prontos da v7 reaproveitados inteiros: abertura (0-8.58) e historia de Samuel. DS = quanto o comeco cresceu; DR = quanto a oracao cresceu
B=.78; G=.7795; DS=693/30; DL1=164/30; DL2=47/30; DR=1371/30
D=56.7+DL1+DS            # HONRAR bate aqui
RS=73.07+DR              # o take vira foto e entra na roda
HIT=84.762+DR+DL2; FIM=94.5+DR+DL2; E1=28.1+DS; DF=655/30; LV=HIT+4*G; FIM+=DF   # LV..LV+DF = ato final (depois do 2027, antes da logo). E1 # E1 = preto antes da historia
T=[]
def s(t0,t1,a,i,**k): T.append(dict(t0=round(t0,4),t1=round(t1,4),a=a,i=i,**k))
H='@h'; E='@e'; K='@k'; R=lambda n:n; FT=P+'rm/public/fotos/'
def A(n):   # iPhone (HDR) entra ja convertido; Samsung entra direto em 4K
    return HR+f'sdr/IMG_{n}.mp4' if len(n)==4 else HR+f"bruto/d2/{'20270101' if n[0]=='0' else '20261231'}_{n}.mp4"
def b(n,l,a,i,**k): s(n*B,(n+l)*B,A(a),i,**k)
def tri(t0,t1,*q,**k): T.append(dict(t0=round(t0,4),t1=round(t1,4),a='',i=0,tri=[(A(a),i,fy) for a,i,fy in q],**k))
c=dict(clarao=.5)
# ATO 1: a noite sendo preparada -> a casa cheia
b(11,1,'200501',22.6,mov='in')
b(12,2,'200501',.0,sp=.6,mov='in')
s(14*B,12.25,A('235550'),1.7,mov='in'); s(12.25,13.6,A('235803'),108.0,mov='in',fus=.27); s(13.6,14.75,A('221218'),.7,mov='in',fus=.27); s(14.75,20.3*B,A('221229'),.2,mov='in',fus=.27)   # a rua -> a casa cheia -> as pessoas
tri(20.3*B,22.3*B,('5449',.6,.42),('5467',4.6,.42),('5450',2.0,.42))
b(22.3,1.5,'221152',1.7,mov='in',fus=.3); b(23.8,1.7,'221132',2.6,mov='in',fus=.3); s(25.5*B,22.95,A('221140'),1.1,sp=.7,mov='in',fus=.3)
# a pregacao: a folhinha do calendario. Nenhum zoom digital no pastor
s(22.95,26.25,A('200039'),0,sp=1.62,mov='in')
s(26.25,29.0,A('223219'),3.0,mov='in',fus=.33); s(29.0,31.25,A('223128'),19.6,mov='in',fus=.33)
s(31.25,33.6,A('5486'),.4,mov='in',fus=.33); s(33.6,36.05,A('232915'),.2,mov='in',fus=.33)
s(36.05,38.2,A('223128'),4.0,mov='in',fus=.33); s(38.2,40.2,A('223053'),2.2,mov='in',fus=.33)
s(40.2,42.9,A('235401'),7.9,mov='in',fus=.33)
s(42.9,46.7,A('204015'),.5,sp=.72,mov='in',fus=.33); s(46.7,47.95,A('235803'),253.4,mov='in',fus=.33); s(47.95,E1,A('235550'),17.7,mov='in',fus=.33)   # o 2027 de baloes so aparece depois que a frase sai
VOLTA=(48.85,E1+.5167)   # a cena recua para dentro do aro, os anos voltam, e o aro se abre em Silo (filme8.tsx Volta)
# tunel: rajada (a historia ja vem pronta da v7 ate aqui) e chegada
TN=51.8+DL1+DS
t=TN
LH=dict(look='historia',fx=.58); HO=P+'broll/hod1080.mp4'
rap=[(HO,54.9,.58),(HO,62.2,.58),(HO,73.9,.58),(HO,26.3,.58),(HO,32.2,.58),(HO,55.0,.58),(A('221140'),1,.5),(A('221152'),2,.5),(A('235803'),221,.5),(A('221132'),3,.5),(A('221218'),1,.5),(A('235803'),110,.5),(A('221229'),1,.5)]
s(t,52.4+DL1+DS,HO,54.0+(51.8+DL1-56.0)*.92,sp=.92,mov='in',**LH); t=52.4+DL1+DS
for k,(a,i,f) in enumerate(rap[1:]):
    if t>56.08+DL1+DS: break
    d=max(.13,.72*.82**k); s(t,min(t+d,56.2+DL1+DS),a,i,cont=1,**(dict(look='historia',fx=f) if a==HO else {})); t+=d
T[-1]['t1']=round(D,4)
# ATO 3: honrar e...
g=lambda n:D+n*G
def b3(n,l,a,i,**k): s(g(n),g(n+l),A(a),i,**k)
b3(0,2,'221229',1.0,mov='in')
b3(2,1,'5486',16.0,mov='in'); b3(3,1,'235803',126.4,mov='in'); b3(4,1,'5504',11.7,mov='in'); b3(5,1,'001257',2.7,mov='in'); b3(6,2.1,'221218',2.3,mov='in')
# a oracao: 'pessoas que nao querem mais viver longe de Ti'
q0=g(8.1)
s(q0,94.5,A('221200'),1.4,mov='in',fus=.4)
tri(94.5,97.3,('5520',.4,.42),('5455',.0,.45),('5468',.3,.42))
s(97.3,99.9,A('235803'),88.0,sp=.85,mov='in',fus=.4)
tri(99.9,102.6,('5471',.3,.42),('5465',8.2,.42),('5480',2.6,.45))
s(102.6,104.9,A('5510'),.9,mov='in',fus=.4); s(104.9,107.2,A('235711'),.3,mov='in',fus=.4)   # a Santa Ceia: servir, a casa com o calice, o pastor, as pessoas
s(107.2,109.2,A('235721'),2.0,mov='in',fus=.4)
s(109.2,111.3,A('5515'),.1,mov='in',fus=.4); tri(111.3,114.1,('5469',10.6,.55),('221030',34.4,.62),('5470',.1,.55))
s(114.1,116.3,A('001257'),4.3,mov='in',fus=.4); s(116.3,RS,A('224116'),.5,mov='in',fus=.4)
# contagem: o ponteiro da uma volta por batida e descobre o take seguinte
CONTA=[]; G0=81-0  # local 80.085 = b3(30)
C0=56.7+30*G+DR+DL2
for k,(a,i) in enumerate([('5456',2),('221140',1.6),('221152',3.6),('221218',2.4),('5452',9),('221229',2.4)]): CONTA.append(dict(a=A(a),i=i,fy=.45,t0=round(C0+k*G-(G if k else 0),3),t1=round(C0+(k+1)*G,3),mov='in'))
s(3680/30,C0,P+'banco/v/ceu4.mp4',8,look='azul',mov='in',luz=.62)
# ATO FINAL: a camera entra no zero de 2027 e cai no relogio da igreja, na meia-noite de verdade
def z(n,l,a,i,**k): s(LV+n*G-(.06 if n==0 else 0),LV+(n+l)*G+(.1 if n+l==28 else 0),A(a),i,**k)
z(0,2,'235803',141.6,mov='in'); z(2,3,'235803',174.3,mov='in',fus=.33)
z(5,2,'235803',20.4,mov='in',fus=.33); z(7,2,'5499',4.3,mov='in',fus=.33); z(9,2,'5504',6.9,mov='in',fus=.33)
tri(LV+11*G,LV+14*G,('5525',.5,.45),('5533',.4,.42),('5534',.5,.45))
z(14,2,'235803',235.0,mov='in',fus=.33); z(16,2,'235550',13.0,mov='in',fus=.33); z(18,2,'235803',197.8,mov='in',fus=.33); z(20,4.5,'235803',219.8,mov='in',fus=.4)
z(24.5,3.5,'235401',69.98,sp=.77,z=1.12,fy=.42,mov='in',fus=.45)   # a rua, a igreja acesa: a casa continua
SEQ={}; MOS=[]; F=[]; C=[]

for k,x in enumerate(T):   # fusao centrada na batida: o novo take comeca meia fusao antes
    if x.get('fus'):
        y=next(y for y in T if abs(y['t1']-x['t0'])<.002 or abs(y['t1']-x['t0']-.1)<.002); x['t0']=round(x['t0']-x['fus']/2,4); y['t1']=x['t0']
for x in T: x['t0']-=.0005; x['t1']-=.0005   # corte que cai em cima do quadro nunca deixa um quadro preto

# prumo: giro medido nas linhas verticais do meio do take (v9/niv.py + v9/prumo.py); so corrige torto que se ve
import json as _j,os as _o
_g='/root/projetos/noite-da-honra/v9/prumo.json'
if _o.path.exists(_g):
    _P=_j.load(open(_g))
    for x in T:
        k=f"{x['a'][-10:-4]}@{x['i']}"
        if k in _P and not x.get('tri') and not _o.environ.get('SEMPRUMO'): x['rot']=_P[k]
