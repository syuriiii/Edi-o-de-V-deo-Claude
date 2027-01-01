# Falas no tempo do video: (t, arquivo, de, ate, quem). Tudo cortado no silencio, com ~0,07 s de folga.
import json,plano as p
P=p.P; NG=P+'v7/nar/gemini.wav'; PR=p.HR+'voz/pr/bruto_sid.wav'; OR=p.HR+'voz/or/escolhida.wav'
F=[]; C=[]
NA=json.load(open(P+'v7/nar/falas.json')); DEP=p.DR-p.DL1
for t,a,b in NA:
    t+=0 if t<20 else p.DS if t<70 else DEP
    F.append((round(t-min(a,.07),3),NG,a-min(a,.07),b,'n'))
def f(t,arq,a,b,leg):       # leg = [(de,ate,texto)] no tempo da gravacao
    F.append((round(t,3),arq,a,b,'p'))
    for x,y,s in leg: C.append([round(2000+t+x-a,3),round(2000+t+y-a,3),s])
# a casa enchendo
T0=14.9; f(T0,OR,33.17,40.05,[(33.2,35.05,'Essas pessoas que chegam'),(35.38,36.2,'à Tua *casa'),(36.2,38.0,'precisando, meu Pai,')])
# a pregacao
f(23.25,PR,16.53,19.42,[(16.6,17.9,'Às vezes, mudava'),(17.9,19.42,'a *folhinha do calendário')])
f(26.45,PR,20.95,22.92,[(21.0,22.95,'e a vida nova *nunca chegava.')])
f(29.1,PR,24.52,25.95,[(24.56,26.0,'Mas sabe por que nunca chegava?')])
f(31.0,PR,27.12,27.74,[(27.15,27.95,'Porque ela quer')]); f(31.65,PR,28.74,31.34,[(28.74,29.35,'Porque ela quer'),(29.35,31.5,'que aconteça *algo novo')])
f(34.7,PR,33.64,34.30,[(33.7,34.5,'tendo')]); f(35.55,PR,35.08,37.2,[(35.1,37.3,'tendo *atitudes velhas.')])
f(38.25,PR,89.78,90.42,[(89.85,90.6,'Mas,')]); f(39.0,PR,90.72,91.74,[(90.75,91.74,'Mas, se você quer')])
f(40.02,PR,97.57,102.3,[(97.6,98.15,'ter um ano'),(98.15,99.14,'de fato, de verdade,'),(99.14,100.05,'*novo,')]); 
NV=40.02-97.57          # "voce tem que fazer algo novo" vira letra grande sobre o 2027 de baloes
FR=[dict(dy=-440,a=100.08,b=102.75,fina=[[100.08,'VOCÊ TEM QUE FAZER']],forte=[[101.45,104,'ALGO NOVO']])]
FQ=[dict(a=2000+p.LV+18.8,b=2000+p.LV+21.55,fina=[[2000+p.LV+18.82,'UM FELIZ']],forte=[[2000+p.LV+19.55,2000+p.LV+30,'2027']])]
for x in FR: x['a']+=2000+NV; x['b']+=2000+NV; x['fina']=[[t+2000+NV,s] for t,s in x['fina']]; x['forte']=[[a+2000+NV,b+2000+NV,s] for a,b,s in x['forte']]
# a oracao
q=p.q0+.35
f(q,OR,99.76,106.42,[(99.83,100.85,'São pessoas,'),(100.85,101.6,'meu Deus,'),(102.2,104.5,'que não querem mais viver'),(104.8,106.6,'*longe de Ti,')]); q+=6.66+.45
f(q,OR,107.67,111.05,[(107.74,109.0,'e elas *escolheram,'),(109.0,109.5,'meu Pai,'),(109.5,111.3,'entrar esse ano')]); q+=3.38+.5
f(q,OR,112.16,113.8,[(112.23,114.2,'na Tua *presença.')]); q+=1.64+.8
f(q,PR,105.44,107.95,[(105.5,106.45,'A senhora,'),(106.5,106.83,'o senhor,'),(106.83,107.95,'nesta noite,')]); q+=2.51+.35
f(q,PR,108.78,110.12,[(108.85,110.2,'decida que')]); q+=1.34+.4; f(q,PR,110.94,111.9,[(111.0,112.2,'esse ano')]); q+=.96+.35
f(q,PR,112.7,114.4,[(112.75,114.6,'você vai *honrar a Deus.')]); q+=1.7+.55
f(q,PR,189.55,191.9,[(189.6,192.1,'Quem *honrar a Deus,')]); q+=2.35+.35; f(q,PR,194.84,196.1,[(194.9,196.2,'Ele *proverá.')]); FIMP=q+1.26
NV2=p.HR+'voz/fim/escolhida.wav'; L0=p.LV   # bencao da virada: 'nos iniciamos o novo ano, meu Pai...'
exec(open(p.P+'motor8/falas_fim.py').read())
F.sort(key=lambda x:x[0]); C.sort()
# junta a legenda que continua igual ("Porque ela quer")
L=[]
for c in C:
    if L and L[-1][2]==c[2] and c[0]-L[-1][1]<.6: L[-1][1]=c[1]
    else: L.append(c)
for a,b in zip(L,L[1:]):
    if a[1]>b[0] : a[1]=b[0]
ANT=json.load(open(P+'rm/src/caps.json')); ANT=[c for c in ANT if not(18<c[0]<20 or 62.9<c[0]<74)]
if __name__=='__main__':
    json.dump(ANT+L,open(P+'rm/src/caps8.json','w'),ensure_ascii=False); json.dump(FR+FQ,open(P+'rm/src/frentes8.json','w'),ensure_ascii=False)
    for a,b in zip(F,F[1:]):
        if a[0]+a[3]-a[2]>b[0]+.02: print('ENCAVALA',a,b)
    print('fim da oracao',round(FIMP,2),'roda',round(p.RS,2)); print([(x[0],round(x[0]+x[3]-x[2],2)) for x in F if x[4]=='p'])
