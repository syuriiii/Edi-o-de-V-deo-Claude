# troca planos prontos por "mural" (molduras, várias telas, letreiro). A fala e o tempo não mudam.
import json,copy,sys
sys.path.insert(0,'.'); from elenco import E
r=json.load(open('rot/video.json')); R=r['roteiro']; P=R['planos']; X=[]   # X = efeitos extras (nome, tempo, ganho)
def T(i,**k): return {**{q:v for q,v in P[i]['take'].items()},**k}
def M(i,cam,fundo='grade',cor='verde',som=(),**k):
    p=P[i]; a=p['de']
    for c in cam: c['at']=round(a+c.get('at',0),3); c.setdefault('x',540); c.setdefault('y',760)
    P[i]=dict(de=p['de'],ate=p['ate'],tipo='mural',fundo=fundo,cor=cor,camadas=cam,**k); X.extend((n,a+d,g) for n,d,g in som)
mold=lambda take,**k:dict(tipo='moldura',**{**dict(w=735,h=1040,take=take),**k})
est=lambda x,y,w=420,**k:dict(tipo='estouro',x=x,y=y,w=w,**k); bri=lambda **k:dict(tipo='brilhos',**{**dict(w=960,h=1500,y=900),**k})
let=lambda w,y,size,**k:dict(tipo='letreiro',w=w,y=y,size=size,**k); eti=lambda w,x,y,**k:dict(tipo='etiqueta',w=w,x=x,y=y,**k)
tk=lambda c,i,**k:dict(src=f'hd/{c}.mp4',**{'in':i},**k)
# 0 abertura: quatro telas de uma vez = "melhores momentos" já no primeiro quadro
M(0,[bri(),mold(tk('183625',22.3,x=.4,y=.1),x=300,y=560,w=400,h=600,rot=-2,cor='ouro'),mold(tk('185630',60),x=785,y=600,w=400,h=600,rot=2),mold(tk('183625',6.2,x=.25,y=.08),x=300,y=1240,w=400,h=440,rot=1.5),mold(tk('183823',4.2),x=785,y=1280,w=400,h=440,rot=-1.5,cor='ouro')])
# 7 título em letreiro
M(7,[dict(tipo='barbante'),est(540,1230,900,at=.25),let('melhores',420,150,cor='creme',at=.0),let('momentos',590,176,cor='amarelo',at=.35),eti('(e os piores também)',540,735,at=.95,rot=-2),dict(tipo='futebol',cena='titulo',w=620,x=540,y=1240,at=.3,elenco=[E['cacheado'],E['black'],E['oculos']])],fundo='pintado',cor='vermelho',empurra=True,som=[('whoosh',0,-3)])
M(8,[est(120,1080,460),bri(),mold(T(8),nome='nosso mídia')])
M(14,[dict(tipo='barbante'),est(540,980,980,cor='amarelo'),let('goooool!',470,190,cor='creme'),dict(tipo='futebol',cena='titulo',w=700,x=540,y=1010,at=.1,elenco=[E['listrado'],E['listrado'],E['listrado']])],fundo='pintado',cor='vermelho',empurra=False)
for i in (15,16,17): M(i,[est(990,420,430),bri(),mold(T(i,x=.1,y=.05),nome='Nome')])
M(21,[bri(at=.8),mold(T(21,y=0),cor='ouro',nome='participação especial')],fundo='pintado',cor='vinho',cortina=True,som=[('brilho',.45,-4)])
M(36,[est(960,440,460,cor='amarelo'),mold(T(36),cor='ouro'),eti('campeão dos travessões',400,1330,at=.7,rot=-3,size=62)],fundo='pintado',cor='vermelho')
# 38-39 goleiro: três telas
M(38,[bri(),mold(T(38),x=375,y=720,w=560,h=930),mold(tk('183823',4.3,y=.05),x=850,y=500,w=330,h=440,at=.75,rot=3,cor='ouro'),mold(tk('183823',5.6,y=.1),x=850,y=1010,w=330,h=440,at=1.35,rot=-3,cor='ouro')],som=[('pop',.75,-3),('pop',1.35,-3)])
M(47,[est(110,1080,470,cor='amarelo'),est(980,430,400,cor='creme'),mold(T(47,y=0),w=700,h=980)],fundo='pintado',cor='vermelho')
M(53,[bri(),mold(tk('183625',66.3),x=500,y=640,w=800,h=820,nome='replay'),mold(T(53,y=.05),x=830,y=1130,w=360,h=400,at=.25,rot=2,cor='ouro')],som=[('camera',0,-3)])
M(63,[est(110,1050,440,cor='amarelo'),mold(T(63),w=760,h=1060,cor='azul',nome='o homem de verdade')],fundo='chuva',cor='noite')
M(70,[mold(T(70),w=790,h=1060,cor='rosa')],fundo='chuva',cor='noite')
for i in (56,): P[i]['empurra']=True; X.append(('whoosh2',P[i]['de'],-3))
json.dump(r,open('rot/video3.json','w'),ensure_ascii=False); json.dump(X,open('sfx_extra.json','w'))
print(len([p for p in P if p['tipo']=='mural']),'murais,',round(100*sum(p['ate']-p['de'] for p in P if p['tipo']=='mural')/R['dur']),'% do tempo')
