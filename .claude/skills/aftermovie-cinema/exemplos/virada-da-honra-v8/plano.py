# v8: takes REAIS da vigilia de 31/12/2026. Tempo = segundos do video final.
import json,glob
P='/root/projetos/noite-da-honra/'; HR='/root/projetos/honra-real/'
# trechos ja prontos da v7 reaproveitados inteiros: abertura (0-8.58) e historia de Samuel. DS = quanto o comeco cresceu; DR = quanto a oracao cresceu
B=.78; G=.7795; DS=693/30; DL1=164/30; DL2=47/30; DR=1371/30
D=56.7+DL1+DS            # HONRAR bate aqui
RS=73.07+DR              # o take vira foto e entra na roda
HIT=84.762+DR+DL2; FIM=94.5+DR+DL2; E1=28.1+DS   # E1 = preto antes da historia
T=[]
def s(t0,t1,a,i,**k): T.append(dict(t0=round(t0,4),t1=round(t1,4),a=a,i=i,**k))
H='@h'; E='@e'; K='@k'; R=lambda n:n; FT=P+'rm/public/fotos/'
def A(n):   # iPhone (HDR) entra ja convertido; Samsung entra direto em 4K
    return HR+f'sdr/IMG_{n}.mp4' if len(n)==4 else HR+f"bruto/d2/{'20270101' if n[0]=='0' else '20261231'}_{n}.mp4"
def b(n,l,a,i,**k): s(n*B,(n+l)*B,A(a),i,**k)
def tri(t0,t1,*q,**k): T.append(dict(t0=round(t0,4),t1=round(t1,4),a='',i=0,tri=[(A(a),i,fy) for a,i,fy in q],**k))
c=dict(clarao=.5)
# ATO 1: a noite sendo preparada -> a casa cheia
b(11,1,'202727',10.6,mov='in')
b(12,2,'200501',.0,sp=.6,mov='in')
b(14,1,'202516',1.9,z=1.4,fx=.72,fy=.40,mov='in'); b(15,1,'200014',2.2,mov='dir'); b(16,1.5,'204027',.9,**c)
b(17.5,1.3,'200501',22.6,mov='in'); b(18.8,1.7,'221229',.6,mov='in',clarao=.6)
tri(20.5*B,23.3*B,('5449',.6,.42),('5467',.6,.42),('5450',1.2,.42))
b(23.3,2.2,'221132',.6,mov='in'); s(25.5*B,22.95,A('221140'),1.1,sp=.7,mov='in')
# a pregacao: a folhinha do calendario
s(22.95,26.25,A('200039'),0,sp=1.62,mov='in',**c)
tri(26.25,29.0,('223240',.6,.45),('223257',3.0,.45),('223348',.8,.45))
s(29.0,31.25,A('223128'),24.2,z=1.55,fx=.47,fy=.42,mov='in')
s(31.25,33.6,A('223030'),1.0,contraluz=.7,mov='dir'); s(33.6,36.05,A('5441'),1.0,contraluz=.35,mov='in')
s(36.05,38.2,A('223053'),2.2,contraluz=.5,z=1.25,fx=.42,fy=.55,mov='in'); s(38.2,40.2,A('5435'),3.0,mov='in')
s(40.2,42.9,A('223128'),33.6,z=1.75,fx=.44,fy=.42,mov='in')
s(42.9,46.7,A('204015'),.5,sp=.72,mov='in',**c); s(46.7,48.15,A('221218'),.6,mov='in')   # o 2027 de baloes so aparece depois que a frase sai
t=48.15
for a,i,k in [('221152',.8,{}),('221022',2.3,dict(contraluz=.5)),('221208',3.2,{}),('224116',.6,{}),('5448',4.,{}),('5452',3.,{}),('221001',2.,{}),('221229',3.,{})]:
    d=(E1-.02-48.15)/8; s(t,t+d,A(a),i,cont=1,clarao=.35,**k); t+=d
T[-1]['t1']=E1
# tunel: rajada (a historia ja vem pronta da v7 ate aqui) e chegada
TN=51.8+DL1+DS
t=TN
LH=dict(look='historia',fx=.58); HO=P+'broll/hod1080.mp4'
rap=[(HO,54.9,.58),(HO,62.2,.58),(HO,73.9,.58),(HO,26.3,.58),(HO,32.2,.58),(HO,55.0,.58),(A('221001'),1,.5),(A('221152'),2,.5),(A('5440'),4,.5),(A('221132'),3,.5),(A('221022'),1,.5),(A('221208'),3.6,.5),(A('221229'),1,.5)]
s(t,52.4+DL1+DS,HO,54.0+(51.8+DL1-56.0)*.92,sp=.92,mov='in',**LH); t=52.4+DL1+DS
for k,(a,i,f) in enumerate(rap[1:]):
    if t>56.08+DL1+DS: break
    d=max(.13,.72*.82**k); s(t,min(t+d,56.2+DL1+DS),a,i,cont=1,**(dict(look='historia',fx=f) if a==HO else {})); t+=d
T[-1]['t1']=round(D,4)
# ATO 3: honrar e...
g=lambda n:D+n*G
def b3(n,l,a,i,**k): s(g(n),g(n+l),A(a),i,**k)
b3(0,2,'221229',1.0,mov='in')
b3(2,1,'223030',2.4,contraluz=.7,z=1.25,fx=.33,fy=.62,mov='in'); b3(3,1,'221934',1.3,mov='in'); b3(4,1,'221001',1.2,mov='in'); b3(5,1,'001257',.5,mov='in',clarao=.4); b3(6,2.1,'221152',2.2,mov='in')
# a oracao: 'pessoas que nao querem mais viver longe de Ti'
q0=g(8.1)
s(q0,94.5,A('221200'),.6,mov='in')
tri(94.5,97.3,('5451',.5,.55),('5455',1.6,.45),('5468',.3,.42))
s(97.3,99.9,A('221934'),3.2,mov='in')
tri(99.9,102.6,('5471',.6,.42),('5465',5.0,.42),('5480',1.5,.45))
s(102.6,104.9,A('5515'),.1,mov='in'); s(104.9,107.2,A('5516'),.5,mov='in')   # a Santa Ceia
s(107.2,109.2,A('5448'),14.0,z=1.45,fx=.60,fy=.60,mov='in')
s(109.2,111.3,A('5514'),.2,mov='in'); tri(111.3,114.1,('5469',10.6,.55),('224030',19.2,.62),('5470',.1,.55))
s(114.1,116.3,A('001257'),4.3,mov='in'); s(116.3,RS,A('224116'),.5,mov='in',**c)
# contagem: o ponteiro da uma volta por batida e descobre o take seguinte
CONTA=[]; G0=81-0  # local 80.085 = b3(30)
C0=56.7+30*G+DR+DL2
for k,(a,i) in enumerate([('5456',2),('221140',1.6),('221152',3.6),('221218',2.4),('5452',9),('221229',2.4)]): CONTA.append(dict(a=A(a),i=i,fy=.45,t0=round(C0+k*G-(G if k else 0),3),t1=round(C0+(k+1)*G,3),mov='in'))
s(3680/30,C0,P+'banco/v/ceu4.mp4',8,look='azul',mov='in',luz=.62)
SEQ={}; MOS=[]; F=[]; C=[]

for x in T: x['t0']-=.0005; x['t1']-=.0005   # corte que cai em cima do quadro nunca deixa um quadro preto
