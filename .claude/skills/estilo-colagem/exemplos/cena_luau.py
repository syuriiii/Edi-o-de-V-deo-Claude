import json
MAG,AMA,ROX='#d9067c','#ffd21a','#4a0c7a'
def L(tam,txt,tarja='teal',**k):  # txt: "palavra@t palavra@t:tam"
    p=[]
    for w in txt.split():
        a,b=w.rsplit('@',1); b,*c=b.split(':'); p.append([a.replace('_',' '),float(b)]+[int(x) for x in c])
    return dict(p=p,tam=tam,tarja=tarja,**k)
def T(x,y,linhas,z=0,**k): return dict(x=x,y=y,z=z,texto=linhas,alinha=k.pop('alinha','center'),**k)
def I(n,x,y,larg,z=0,**k): return dict(img=f'pecas/{n}.png' if '/' not in n else n,x=x,y=y,larg=larg,z=z,**k)
def K(*a): return [dict(zip(('t','x','y','dist'),q[:4]),**(q[4] if len(q)>4 else {})) for q in a]
lin=dict(ease='linear'); cai=dict(ease='cai'); quica=dict(ease='quica'); viv=dict(ease='vaivem')
def fundo(n,x=540,y=960,**k): return I(n,x,y,2700,900,blur=0,**k)
def bate(t,rot=0,esc=1.5,dy=0): # objeto "carimbado" na mesa
    return [dict(t=t,esc=esc,rot=rot*2.4,dy=dy),dict(t=t+.25,esc=1,rot=rot,dy=0),dict(t=t+2.5,esc=1.02,rot=rot*.8,ease='linear')]
sons=[]
def S(som,t,vol): sons.append(dict(som=som,t=round(max(0,t),2),vol=vol))

# ---- 1. nunca foi tão fácil (0–3)
k=1000/1600
c1=[fundo('ger/pfrio.png')]
for n,a,b,w,y,r in (('carta',-1,.5,860,1180,-5),('disco',.5,.83,900,1180,4),('cel2000',.83,1.17,470,1190,-3)):
    c1.append(I(n,540,y,w,0,de=a,ate=b,sombra=True,rot=r,anim=[dict(t=max(a,0),esc=1.0 if a<0 else 1.12),dict(t=b,esc=1.05 if a<0 else 1.0)]))
cel=[dict(t=1.17,esc=1.1,dy=60),dict(t=1.5,esc=1,dy=0)]
c1+=[I('t1',540,1130,505,1,de=1.17,blur=0,anim=[dict(t=1.17,dy=60),dict(t=1.5,dy=0)]),I('mao',540,1337,1000,0,de=1.17,sombra=False,anim=[dict(t=1.17,dy=60),dict(t=1.5,dy=0)])]
NP=[(0,330,800,-6,-60),(1,745,950,5,-110),(3,325,1110,4,-50),(2,750,1270,-5,-90),(4,335,1430,5,-120),(5,745,1590,-4,-60),(6,335,1735,4,-100)]
for j,(n,x,y,r,z) in enumerate(NP):
    t=1.45+j*.17; c1.append(I(f'n{n}',x,y,530,z,de=t,sombra=True,anim=[dict(t=t,dx=540-x,dy=1130-y,esc=.3,rot=0),dict(t=t+.4,dx=0,dy=0,esc=1,rot=r),dict(t=3.1,dx=(x-540)*.12,dy=-25,rot=r*1.3,ease='linear')])); S('vibra',t,.0)
c1+=[T(540,330,[L(104,'Nunca@0 foi@.53 tão@.75'),L(230,'fácil@1.07')]),T(540,545,[L(92,'falar@1.59 com@1.93 alguém.@2.13','azul')],z=-20)]
C1=dict(ini=0,fim=3.0,camera=K((0,540,985,960),(1.1,540,960,985,lin),(2.62,540,960,960,lin),(3.0,540,1010,330,cai)),camadas=c1)

# ---- 2. ninguém para conversar (3–6.85): sai de dentro da tela
c2=[fundo('ger/pfrio.png',espelho=True,filtro='saturate(.35) brightness(.96)'),I('fV',540,1010,840,160,blur=0,sombra=True),
    I('jovem',560,1840,640,-40,ancora='base',sombra=True),
    T(540,400,[L(88,'Então@3.12 por@3.36 que@3.60 é@3.88 tão@4.12','azul'),L(210,'difícil@4.22','azul')],ate=4.6),
    T(540,390,[L(88,'encontrar@4.62 alguém@5.16 para@5.44'),L(165,'conversar?@5.60')],de=4.6),
    I('dig',815,985,190,-60,de=5.35,ate=6.55,sombra=True,anim=[dict(t=5.35,esc=.2),dict(t=5.6,esc=1),dict(t=6.2,op=1),dict(t=6.55,op=0,ease='linear')])]
for j,(n,x,r) in enumerate(((0,220,-30),(4,860,24),(7,330,40),(2,770,-26))):
    t=3.15+j*.13; c2.append(I(f'n{n}',x,300,480,-260,de=3.0,ate=4.6,sombra=True,filtro='grayscale(1)',anim=[dict(t=t,dy=0,rot=0,op=1),dict(t=t+1.0,dy=2100,rot=r,op=.9,ease='cai')]))
C2=dict(ini=3.0,fim=6.85,camera=K((3.0,540,960,330),(3.85,540,960,985),(6.6,548,985,900,lin),(6.85,700,700,560,cai)),camadas=c2)

# ---- 3. chamadas de vídeo e mensagens (6.85–9.64)
esc='brightness(.42) saturate(1.5)'
c3=[fundo('ger/pfrio.png',filtro=esc),fundo('ger/pfrio.png',y=5735,filtro=esc)]
pos=[(540,430)]+[(x,y) for y in (430,1500,-90,2020) for x in (30,540,1050) if (x,y)!=(540,430)]
for j,(x,y) in enumerate(pos):
    t=-1 if j==0 else 7.35+.05*j; c3.append(I(f'v{j}',x,y,490,(j*37)%70,de=t,sombra=True,anim=None if j==0 else [dict(t=t,esc=.5),dict(t=t+.3,esc=1)]))
c3+=[I('bar',540,715,330,-30,ate=7.7,sombra=True),T(540,965,[L(118,'Temos@6.99 chamadas@7.12'),L(215,'de@7.52 vídeo,@7.70')],z=-10)]
for j,(x,y) in enumerate(((330,2990),(745,3140),(300,3300),(730,3460),(350,3620),(660,3790),(360,3960),(760,4120))):
    t=8.3+j*.15; c3.append(I(f'b{j}',x,y,[470,470,350,520,350,680,520,340][j],-40*(j%3),de=t,sombra=True,rot=(-2,2)[j%2],anim=[dict(t=t,esc=.3,dy=160),dict(t=t+.3,esc=1,dy=0),dict(t=9.7,dy=-60,ease='linear')]))
c3.append(T(540,2700,[L(118,'mensagens@8.26','azul'),L(140,'instantâneas@8.76','azul')],z=-60))
C3=dict(ini=6.85,fim=9.64,camera=K((6.85,540,560,640),(7.3,540,600,690,lin),(8.05,540,960,1330),(8.12,540,970,1330,lin),(8.6,540,3270,1000),(9.4,540,3330,960,lin),(9.64,540,3500,520,cai)),camadas=c3)

# ---- 4. milhares de pessoas a um toque (9.64–12.75)
tip=1560; h=1000*1910/779
c4=[I('mosaico',540,960,2600,0,blur=0),I('dedo',560,tip+h/2-20,1000,-20,de=10.6,sombra=True,anim=[dict(t=10.6,dy=2300),dict(t=11.15,dy=230),dict(t=11.5,dy=0,ease='cai'),dict(t=12.0,dy=60),dict(t=12.75,dy=70,ease='linear')])]
for j in range(3): c4.append(I('anel',555,tip,700,-5,de=11.58+j*.17,anim=[dict(t=11.58+j*.17,esc=.1,op=1),dict(t=12.5+j*.17,esc=2.6+j*.3,op=0)]))
c4+=[T(540,40,[L(200,'e@9.64 milhares@9.78','azul'),L(330,'de@10.32 pessoas@10.42','azul')],z=-30),T(540,790,[L(200,'a@10.82 um@10.96 toque@11.08'),L(270,'de@11.42 distância.@11.54')],z=-30)]
C4=dict(fundo='#132b38',ini=9.64,fim=12.75,camera=K((9.64,700,700,420),(10.35,540,960,1840),(11.5,540,965,1790,lin),(11.75,540,985,1720),(12.55,540,990,1690,lin),(12.75,555,1400,500,cai)),camadas=c4,flashes=[11.58])

# ---- 5. conectado x conexão (12.75–18.5)
sai1=lambda d:[dict(t=12.75,dy=500),dict(t=13.3,dy=0),dict(t=15.85,dy=-14,ease='linear',dx=0,rot=0),dict(t=16.35,dx=d*1000,rot=d*24,ease='cai')]
c5=[fundo('ger/pfrio.png'),fundo('ger/pquente.png',de=17.3,anim=[dict(t=17.3,op=0),dict(t=17.55,op=1)]),
    I('raios',540,1240,2300,300,de=17.3,blur=0,op=.75,anim=[dict(t=17.3,esc=.2,rot=0),dict(t=17.75,esc=1,rot=10),dict(t=18.5,rot=17,ease='linear')]),
    I('f0',235,1200,430,20,rot=-6,sombra=True,ate=16.4,anim=sai1(-1)),I('f1',850,1200,430,20,rot=6,sombra=True,ate=16.4,anim=sai1(1)),
    I('cabo',540,1690,760,40,de=14.38,ate=16.4,sombra=True,anim=[dict(t=14.38,rev=0),dict(t=15.0,rev=1,ease='vaivem'),dict(t=15.85,dy=0,rot=0),dict(t=16.35,dy=1100,rot=35,ease='cai')]),
    T(540,365,[L(92,'Mas@12.88 existe@13.02 uma@13.34','azul'),L(200,'diferença@13.50','azul')],ate=13.88),
    T(540,365,[L(92,'entre@13.92 estar@14.38','azul'),L(200,'conectado@14.72','azul')],de=13.88,ate=15.9),
    I('aperto',540,1240,1700,0,de=16.0,ate=17.3,filtro='grayscale(1) brightness(.95)',sombra=True,anim=[dict(t=16.0,dy=1500,rot=6),dict(t=16.75,dy=20,rot=0),dict(t=17.3,dy=0,esc=1,ease='linear')]),
    I('aperto',540,1240,1700,0,de=17.3,sombra=True,anim=[dict(t=17.3,esc=1.14),dict(t=17.6,esc=1),dict(t=18.5,esc=1.03,ease='linear')]),
    T(540,440,[L(92,'e@15.93 realmente@16.04 criar@16.50 uma@17.08'),L(230,'conexão.@17.30',MAG)],de=15.9)]
C5=dict(ini=12.75,fim=18.5,camera=K((12.75,540,1300,560),(13.4,540,960,1000),(15.8,540,965,955,lin),(16.4,540,960,1000),(17.25,540,960,980,lin),(17.3,540,960,900),(18.2,540,970,880,lin),(18.5,540,1200,420,cai)),camadas=c5,flashes=[17.3])

# ---- 6. rir pela tela x rir junto (18.5–24.0)
queda=[dict(t=18.5,dy=900,rot=5),dict(t=19.0,dy=0,rot=-2),dict(t=22.36,dy=0,rot=-3,ease='linear'),dict(t=22.76,dy=2300,rot=-26,ease='cai')]
c6=[fundo('ger/pfrio.png',espelho=True,filtro='saturate(.5) brightness(.92)',ate=22.75),fundo('ger/pquente.png',de=22.75),
    I('raios',540,1150,2600,300,de=22.75,blur=0,op=.8,anim=[dict(t=22.75,esc=.3,rot=0),dict(t=23.2,esc=1,rot=12),dict(t=24,rot=20,ease='linear')]),
    I('maot2',540,1337,1000,0,ate=22.75,pivo='50% 60%',anim=queda),
    T(540,350,[L(92,'Uma@18.67 tela@18.79 pode@19.15 transmitir@19.45','azul'),L(200,'uma@20.03 risada,@20.13','azul')],ate=20.78),
    T(540,350,[L(92,'mas@20.81 não@21.11'),L(170,'substitui@21.31'),L(92,'a@21.95 experiência@22.03 de@22.57')],ate=22.74),
    I('pe',250,1540,560,-20,de=23.0,sombra=True,anim=bate(23.0,-9)),I('pk',850,1590,560,-40,de=23.25,sombra=True,anim=bate(23.25,8)),
    I('pj',540,1080,860,-10,de=22.75,sombra=True,anim=bate(22.75,-2.5,1.35)),
    T(540,425,[L(250,'rir@22.75 junto.@22.91',MAG)],z=-20,de=22.74)]
for j,(n,x,y,t,w) in enumerate(((1,265,760,19.75,330),(1,830,900,19.95,360),(1,250,1240,20.13,380),(1,835,1480,20.3,340),(4,270,1640,20.45,300))):
    c6.append(I(f'b{n}',x,y,w,-60-12*j,de=t,ate=22.75,sombra=True,rot=(-6,5)[j%2],anim=[dict(t=t,esc=.2),dict(t=t+.28,esc=1),dict(t=22.1,dy=-50,ease='linear',op=1),dict(t=22.7,dy=1900,op=1,ease='cai')]))
C6=dict(ini=18.5,fim=24.0,camera=K((18.5,540,1130,560),(19.1,540,960,1000),(22.1,540,965,940,lin),(22.7,540,960,1010),(22.75,540,960,880),(23.7,540,975,1000,lin),(24.0,540,1080,520,cai)),camadas=c6)

# ---- 7. trocar horas online por algo que valha a pena (24.0–29.35)
sai=lambda dx,r:[dict(t=26.0,dx=0,rot=r),dict(t=27.0,dx=0,rot=r,ease='linear'),dict(t=27.45,dx=dx,rot=r*5,ease='cai')]
c7=[fundo('ger/pquente.png',espelho=True),fundo('ger/pquente.png',x=3240)]
rel=[dict(t=24.0,dx=0),dict(t=25.5,dx=0,ease='linear')]
c7+=[I('relogio',540,1160,900,10,sombra=True),
   dict(cor='#1b1d1f',x=540,y=1160,larg=26,alt=235,z=9,ancora='base',anim=[dict(t=24.0,rot=30),dict(t=25.9,rot=210,ease='vaivem')]),
   dict(cor='#1b1d1f',x=540,y=1160,larg=15,alt=355,z=8,ancora='base',anim=[dict(t=24.0,rot=0),dict(t=25.9,rot=2160,ease='vaivem')]),
   dict(cor=MAG,x=540,y=1160,larg=44,alt=44,z=7,rot=45),
   T(540,350,[L(92,'Talvez@24.25 esteja@24.54 na@24.90','azul'),L(230,'hora@25.04','azul')])]
X=2350
c7+=[I('t1',X,1130,505,1,ate=27.5,blur=0,anim=sai(-1500,-1)),I('mao',X,1337,1000,0,ate=27.5,anim=sai(-1500,-1)),
   T(X,350,[L(92,'de@25.22 trocar@25.38 algumas@25.68','azul'),L(200,'horas@26.00 online@26.34','azul')],ate=27.02),
   T(X,350,[L(92,'por@27.04 algo@27.16 que@27.34 valha@27.54 a@27.86 pena@28.09'),L(210,'recordar.@28.22',MAG)],de=27.02)]
for n,x,y,w,r,t in (('p2',-250,860,540,-7,27.12),('pg',250,1010,560,6,27.45),('pe',-240,1500,560,5,27.85),('p1',200,1590,640,-4,28.22)):
    c7.append(I(n,X+x,y,w,-20,de=t,sombra=True,anim=[dict(t=t,dx=1300,rot=r*5),dict(t=t+.4,dx=0,rot=r),dict(t=29.35,rot=r*.8,ease='linear')])); 
C7=dict(ini=24.0,fim=29.35,camera=K((24.0,540,1160,430),(24.6,540,960,1000),(25.3,540,965,985,lin),(25.85,X,960,1000),(27.0,X,965,970,lin),(28.2,X,980,985,lin),(28.55,X,985,1010),(29.1,X,990,990,lin),(29.35,X+200,1590,420,cai)),camadas=c7)

# ---- 8. dia 9, às 15 horas (29.35–31.55)
c8=[fundo('ger/psol.png',x=540,y=760,filtro='brightness(.96)'),fundo('ger/psol.png',x=3240,y=760,espelho=True,filtro='brightness(.96)'),
   I('cal',540,1090,800,0,sombra=True,de=29.55,anim=bate(29.55,-4,1.7)),T(540,330,[L(110,'Dia@29.60 9@29.77 de@30.09',MAG),L(210,'janeiro,@30.25',MAG)]),
   I('relogio',X,1110,880,10,sombra=True),
   dict(cor='#1b1d1f',x=X,y=1110,larg=28,alt=230,z=9,ancora='base',anim=[dict(t=30.6,rot=-90),dict(t=31.0,rot=90)]),
   dict(cor='#1b1d1f',x=X,y=1110,larg=16,alt=350,z=8,ancora='base',anim=[dict(t=30.6,rot=-720),dict(t=31.0,rot=0)]),
   dict(cor=MAG,x=X,y=1110,larg=44,alt=44,z=7,rot=45),
   T(X,340,[L(110,'às@30.73',MAG),L(220,'15@30.91 horas,@31.21',AMA,cor='#3a0a63')])]
C8=dict(ini=29.35,fim=31.55,camera=K((29.35,540,1000,1500),(29.9,540,960,1000),(30.55,540,965,975,lin),(30.95,X,960,1000),(31.4,X,965,970,lin),(31.55,X,1110,500,cai)),camadas=c8)

# ---- 9. esplanada -> logo (31.55–fim), mesmo mundo
F=42.0
c9=[I('ger/psol.png',540,780,3300,1300,blur=0),I('raios',540,640,2600,700,de=34.15,blur=0,op=.0,anim=[dict(t=34.15,esc=.2,rot=0,op=.55),dict(t=34.7,esc=1,rot=8),dict(t=F,rot=60,ease='linear')]),
   I('templo',560,1660,1480,260,blur=0,ancora='base',sombra=True,anim=[dict(t=31.55,dy=1100),dict(t=32.2,dy=0),dict(t=33.95,dy=-10,ease='linear'),dict(t=34.55,dy=230),dict(t=F,dy=215,ease='linear')]),
   I('multidao',540,2010,1500,-120,ancora='base',blur=0,sombra=True,anim=[dict(t=31.8,dy=900),dict(t=32.4,dy=0),dict(t=33.95,dy=0),dict(t=34.55,dy=60),dict(t=F,dy=30,ease='linear')]),
   T(540,390,[L(110,'na@31.63 Esplanada@31.83 do@32.39',MAG),L(185,'Templo@32.53 de@32.95',AMA,cor='#3a0a63'),L(185,'Salomão.@33.11',AMA,cor='#3a0a63')],ate=33.98),
   I('p2',165,1235,400,-60,de=35.75,sombra=True,anim=bate(35.75,-10)[:2]+[dict(t=38.4,dy=0,rot=-8,ease='linear'),dict(t=38.95,dy=500,rot=-12),dict(t=F,dy=490,rot=-10,ease='linear')]),I('pj',920,1255,400,-80,de=36.1,sombra=True,anim=bate(36.1,9)[:2]+[dict(t=38.4,dy=0,rot=7,ease='linear'),dict(t=38.95,dy=470,rot=11),dict(t=F,dy=460,rot=9,ease='linear')]),
   I('logo',540,640,1010,-20,de=34.17,anim=[dict(t=34.17,esc=2.3,rot=-7),dict(t=34.5,esc=1,rot=0),dict(t=37.05,esc=1.02,ease='linear'),dict(t=37.2,esc=1.1),dict(t=37.6,esc=1.03),dict(t=F,esc=1.06,ease='linear')]),
   I('ano',540,1075,400,-100,blur=0,rot=-4,de=35.46,sombra=True,anim=[dict(t=35.46,esc=1.9),dict(t=35.75,esc=1)]),
   I('placa',540,1365,790,-150,blur=0,de=38.45,sombra=True,anim=[dict(t=38.45,dy=900,rot=5),dict(t=38.95,dy=0,rot=0)]),
   ]
import random; random.seed(8)
for j in range(11):
    t=37.2+j*.11; x=90+((j*389)%900); w=random.choice([170,210,250])
    c9.append(I('like',x,1700,w,8,de=t,ate=40.9,anim=[dict(t=t,dy=200,esc=.4,rot=-14,op=1),dict(t=t+1.2,dy=-900-(j*53)%300,esc=1,rot=12,op=1,ease='vaivem'),dict(t=t+2.0,dy=-1500-(j*53)%300,rot=-10,op=0,ease='linear')]))
C9=dict(ini=31.55,fim=F,camera=K((31.55,540,1200,640),(32.3,540,960,1000),(33.9,540,950,950,lin),(34.17,540,900,1080),(34.6,540,960,985),(37.05,540,960,960,lin),(38.4,540,960,975,lin),(F,540,965,945,lin)),camadas=c9)

# ---- som: um efeito para cada movimento
for a in [('papel1',0,.9),('papel2',.5,.8),('papel1',.83,.8),('papel2',1.17,.9),('vibra',1.45,.30),('vibra',2.0,.22),('ar1',2.6,.55),('grave',3.05,.55),('papel2',4.6,.5),('ar2',6.55,.45),
 ('papel1',7.4,.7),('ar1',8.1,.5),('vibra',8.35,.22),('ar2',9.4,.45),('ar1',10.6,.4),('grave',11.55,.7),('ar2',12.5,.45),('papel1',12.95,.7),('papel2',14.4,.6),('ar1',15.9,.45),('subida',15.5,.30),('grave',17.3,.8),('ar2',18.25,.45),
 ('papel2',18.6,.6),('subida',20.95,.38),('ar1',22.3,.5),('grave',22.75,.85),('risos',23.4,.45),('foto',22.78,.9),('foto',23.0,.7),('foto',23.25,.7),('ar2',23.75,.45),('relogio',24.05,.75),('ar1',25.1,.5),('papel1',26.0,.4),
 ('foto',27.12,.8),('foto',27.45,.75),('foto',27.85,.75),('foto',28.22,.85),('ar2',29.1,.45),('grave',29.55,.65),('papel1',29.55,.8),('ar1',30.55,.5),('foto',31.0,.5),('ar2',31.35,.45),('papel2',31.75,.7),('galera',32.0,.22),('grave',34.1,.65),
 ('galera',37.9,.40),('papel1',35.46,.8),('foto',35.75,.7),('foto',36.1,.7),('grave',37.1,.35),('papel2',38.45,.8),]: S(*a)
for s in sons[:]:
    if s['vol']==0: sons.remove(s)
for c in (C1,C2,C3,C4,C5,C6,C7,C8,C9):
    for l in c['camadas']:
        if l.get('anim') is None: l.pop('anim',None)
json.dump(dict(cor='viva',largura=1080,altura=1920,dur=F,marca=dict(img='pecas/marcad.png',x=540,y=135,larg=150,op=.9,ate=34.1),cenas=[C1,C2,C3,C4,C5,C6,C7,C8,C9],audio=dict(auto=False,musica_db=-4.5,voz_db=7,duck=3,sons_db=-2.5,lufs=-13,sons=sons)),open('cena.json','w'),ensure_ascii=False,indent=1)
