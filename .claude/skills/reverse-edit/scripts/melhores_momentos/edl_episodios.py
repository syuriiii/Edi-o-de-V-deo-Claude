# Exemplo da variação "minissérie em episódios" (edl.py com mural). Troque clipes, tempos e falas pelos do seu vídeo.
# V = fala; P = desenho sem fala; PM = mural sem fala; "MUSICAx" = troca de música; efeito 'MUDO' = a música para ali
def l(y,*ps): return (y,[dict(zip(("w","size","dt","marca","forma"),p)) for p in ps])
def papel(a,b,cena,el,*linhas,leg=True,sfx="pop",vol=0,w=860,y=930): return dict(k="papel",a=a,b=b,cena=cena,el=el,linhas=linhas,leg=leg,sfx=sfx,vol=vol,w=w,y=y)
def take(a,b,clip,vin,zoom=1,y=.5,x=.5): return dict(k="take",a=a,b=b,clip=clip,vin=vin,zoom=zoom,y=y,x=x)
def zz(a,b,zoom,x=.5,y=.4): return dict(k="zoom",a=a,b=b,zoom=zoom,x=x,y=y)           # mesmo take, mais perto (soco de zoom)
# mural: peças com "at" em segundos do início do plano; take="sync" = filmagem da própria fala. sobre=True: filmagem em tela cheia por baixo
def mural(a,b,cam,fundo="grade",cor="verde",leg=True,som=(),sobre=None,congela=None,**k): return dict(k="mural",a=a,b=b,cam=cam,fundo=fundo,cor=cor,leg=leg,som=som,sobre=sobre,congela=congela,x=k)
def V(clip,a,b,txt,*vis,tail=0,amb=.10,sfx=(),zoom=1,junta=False,sinc=False,exato=None): return dict(t="V",exato=exato or (a,b),sinc=sinc or junta,clip=clip,a=a,b=b,txt=txt,vis=vis,tail=tail,amb=amb,sfx=sfx,zoom=zoom,junta=junta)
def P(d,cena,el,*linhas,sfx="pop",vol=0,w=860,y=930,extra=()): return dict(t="P",d=d,cena=cena,el=el,linhas=linhas,sfx=sfx,vol=vol,w=w,y=y,extra=extra)
def PM(d,cam,fundo="grade",cor="verde",som=(),congela=None,**k): return dict(t="PM",d=d,m=mural(0,d,cam,fundo,cor,som=som,congela=congela,**k))
from elenco import E
mold=lambda take="sync",**k:dict(tipo='moldura',**{**dict(x=540,y=760,w=735,h=1040,take=take),**k})
tk=lambda c,i,**k:dict(src=f'hd/{c}.mp4',**{'in':i},**k)
est=lambda x,y,w=420,**k:dict(tipo='estouro',x=x,y=y,w=w,**k)
bri=lambda **k:dict(tipo='brilhos',**{**dict(x=540,w=960,h=1500,y=900),**k})
let=lambda w,y,size,**k:dict(tipo='letreiro',**{**dict(x=540,w=w,y=y,size=size),**k})
eti=lambda w,x,y,**k:dict(tipo='etiqueta',w=w,x=x,y=y,**k)
cir=lambda x,y,w,h,**k:dict(tipo='circulo',x=x,y=y,w=w,h=h,**k)
fut=lambda cena,el,**k:dict(tipo='futebol',cena=cena,elenco=[E[e] for e in el],**{**dict(x=540,y=1150,w=720),**k})
bar=dict(tipo='barbante')
def ep(n,nome,cor,cena,el,som,size=150,**k):                                              # cartela de episódio
    return PM(1.75,[est(540,1150,900,at=.1),let(f'episódio {n}',330,112,cor='creme',pula=False),let(nome,500,size,cor='amarelo',at=.25),fut(cena,el,at=.15,**k)],'pintado',cor,som=[('whoosh',0,-3),(som,.25,0)],empurra=True)
EDL=[
 "MUSICA0",
 # gancho: a fala mais absurda, com a resposta em letreiro no silêncio
 V("clipe1",35.68,37.41,"A frase mais engraçada!",mural(0,36.7,[est(540,900,1000,cor="amarelo"),fut("maonabola",["juiz"],w=860,y=900)],"pintado","vermelho",som=[("apito_curto",0,-2)]),sinc=True),
 PM(2.0,[est(540,1130,860,cor='amarelo',at=.55),let('mas ele é o',480,118,cor='creme'),let('goleiro!',650,190,cor='amarelo',at=.55),fut('muralha',['juiz'],w=600,y=1190,at=.55)],'pintado','vermelho',som=[('MUDO',0,0),('disco',0,2),('boing',.55,0)]),
 "MUSICA1",
 ep(1,'a tática','noite','tatica',['listrado'],'ding'),
 V("clipe2",8.28,13.35,"Explicação séria da tática",papel(11.74,99,"tatica",[],sfx="falha_xilofone"),tail=.5),
 # filmagem por baixo, círculo e etiqueta que desmente a fala
 V("clipe3",24.6,28.5,"O goleiro aqui tá salvando, né?",mural(25.45,27.2,[cir(500,1270,760,760,cor='ouro',at=.1),eti('salvando',300,640,at=.2,seta=[470,940],size=74),eti('(sentado)',810,560,at=.95,size=62)],sobre="sync",som=[('camera',.1,0),('pop_bobo',.95,2)]),sinc=True),
 # quadro congelado em P&B: a prova do absurdo
 PM(3.3,[cir(540,165,1020,430,cor='ouro',at=.35),eti('ué... e isso aqui?',540,820,at=.7,seta=[540,370],size=84)],congela='hd/quadro.png',som=[('MUDO',0,0),('disco',0,3),('camera',.05,0)]),
 dict(t="F",d=3.4,frase="continua...",elenco=["juiz","listrado","black"]),
]
MUS={"MUDO":None,"MUSICA0":("1063",4.0),"MUSICA1":("6",2.0)}      # arquivo em musica/ e segundo em que entra
