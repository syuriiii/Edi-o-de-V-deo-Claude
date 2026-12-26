import json,subprocess,os
AM,MG,BR,VM='#FFD500','#F500AD','#FFF8F5','#FF084F'
def T(t,em,x,y,tam,cor=BR,r=-3,**k): return dict(estilo='luau',t=t,em=em,x=x,y=y,tam=tam,cor=cor,r=r,**k)
def B(t,em,x,y,tam,cor=AM,r=-3,lado='#7900B8',**k): return dict(estilo='bloco',t=t,em=em,x=x,y=y,tam=tam,cor=cor,r=r,lado=lado,**k)
def C(img,em,x,y,w,**k): return dict(img=f'img/{img}.png',em=em,x=x,y=y,w=w,**k)
def fim(ini,fundo,entra,logoem,sab,nove,tres,templo=True,logo_y=430,galera=False,som='brilho'):
    cs=[]
    if templo: cs.append(C('templo_roxo',ini,540,900,1120,prof=.8,entra='baixo',balanco=0))
    if galera: cs.append(C('galera_roxa',ini,540,1290,1500,prof=1.05,entra='baixo',balanco=0))
    cs.append(C('logo',logoem,540,logo_y,860,prof=1.1,entra='nada',salta=1.35,pulsa=.018,bpm=96,sombra='0 24px 34px rgba(15,0,35,.6)',som=som,vol=1.1))
    return dict(tipo='camadas',ini=ini,entra=entra,fundo=f'img/{fundo}.jpg',cam=dict(de=dict(y=260,z=.35),dur=1.3),camadas=cs,escuro=.75,textos=[
        T('SÁBADO',sab,540,870,150,BR,som='impacto'),T('9 DE JANEIRO',nove,540,990,112,AM),T('ÀS 15H',tres,540,1098,112,BR),
        T('ESPLANADA DO TEMPLO DE SALOMÃO',tres+'+0.45',540,1200,43,BR,0,brilho='#7900B8'),T('SÃO PAULO/SP',tres+'+0.6',540,1254,34,AM,0,brilho='#7900B8')])
V={}
V[1]=dict(musica=(823,1.6),cenas=[
 dict(tipo='camadas',ini=0,fundo='img/f_grade.jpg',cam=dict(de=dict(y=0,z=.9),dur=1.4),camadas=[
   C('celular',-.3,540,775,400,prof=.95,entra='baixo',r=-5,gira=[-70,0]),C('curtida',.35,205,560,190,prof=1.15,entra='nada',salta=.2,r=-12,sai='@acaba',som='papel'),C('curtida',.65,880,690,230,prof=1.25,entra='nada',salta=.2,r=10,sai='@em',som='papel'),C('curtida',.95,215,930,160,prof=1.1,entra='nada',salta=.2,r=6,sai='@menos',som='papel')],textos=[
   T('METADE DA FORÇA','@Metade',540,232,88),T('DE UM POST ACABA EM','@um',540,322,62),
   T('MENOS DE','@menos',540,1140,96,BR),B('1 DIA','@um#2',540,1256,165,AM)]),
 dict(tipo='camadas',ini='@mas-0.05',entra='zoom',fundo='img/f_magenta.jpg',cam=dict(de=dict(y=0,z=.8),dur=1.1),camadas=[
   C('curtida','@uma',540,690,620,prof=1.05,entra='baixo',gira=[-360,0],pulsa=.05,bpm=117)],escuro=.45,textos=[
   T('MAS TEM UMA','@mas',540,235,74),T('CURTIDA','@curtida',540,335,120,AM),T('QUE DURA','@que',540,1070,88),B('PRA SEMPRE','@para',540,1200,116,AM)]),
 fim('@Luau-0.05','f_noite','sobe','@Luau','@sábado','@9','@às',galera=True)])
V[2]=dict(musica=(963,9.8),cenas=[
 dict(tipo='camadas',ini=0,fundo='img/f_amarelo.jpg',cam=dict(de=dict(y=0,z=1.0),dur=1.2),camadas=[
   C('colar',-.2,540,720,860,prof=.9,entra='nada',salta=1.5,roda=9,som='papel')],escuro=.25,textos=[
   B('LUAU','@Luau',540,720,205,BR,-4,lado='#F500AD'),T('A PALAVRA','@a',540,1180,76,BR,brilho='#7900B8'),T('VEM DO...','@vem',540,1270,76,BR,brilho='#7900B8')]),
 dict(tipo='camadas',ini='@do-0.02',entra='lado',fundo='img/havai.jpg',cam=dict(de=dict(y=60,z=.7),dur=1.3),camadas=[
   C('ukulele','@festa',770,900,400,prof=1.15,entra='dir',r=12),C('colar','@música',290,1010,420,prof=1.25,entra='esq',roda=6)],escuro=.6,textos=[
   B('HAVAÍ','@Havaí',540,330,190,AM),T('FESTA','@festa',330,560,92),T('MÚSICA','@música',330,660,92),T('TODO MUNDO JUNTO','@todo',540,1250,82,AM)]),
 dict(tipo='camadas',ini='@A-0.05',entra='sobe',fundo='img/f_magenta.jpg',cam=dict(de=dict(y=0,z=.5),dur=1),camadas=[
   dict(img='img/cartao.png',em='@A-0.05',x=540,y=800,w=640,prof=.95,entra='cima',r=5),C('xis','@praia',540,770,560,prof=1.0,entra='nada',salta=1.8,som='impacto',vol=.8)],escuro=.3,textos=[
   T('A NOSSA','@nossa',540,240,92),T('NÃO É NA PRAIA','@não',540,342,92,AM)]),
 dict(tipo='camadas',ini='@é#2-0.05',entra='zoom',fundo='img/f_sol.jpg',cam=dict(de=dict(y=420,z=.6),dur=1.2),camadas=[
   C('templo','@é',540,725,920,prof=.85,entra='baixo',balanco=0),C('galera','@na+0.1',540,1170,1350,prof=1.15,entra='baixo',balanco=0,som='galera',vol=.7)],escuro=.55,textos=[
   T('É NA ESPLANADA','@esplanada',540,262,94),T('DO TEMPLO DE SALOMÃO','@Templo',540,356,70,AM)]),
 fim('@sábado-0.12','f_noite','lado','@sábado','@sábado','@9','@às')])
V[3]=dict(musica=(680,1.58),cenas=[
 dict(tipo='camadas',ini=0,fundo='img/f_noite.jpg',cam=dict(de=dict(y=300,z=.8),dur=1.6,deriva=.012),camadas=[
   C('templo',-.25,540,760,930,prof=.8,entra='baixo',balanco=0),C('galera',-.1,540,960,1400,prof=1.05,entra='baixo',balanco=0,som='galera',vol=.8)],escuro=.7,textos=[
   T('NO ÚLTIMO LUAU, MAIS DE','@último',540,235,60),B('160 MIL','@160',540,385,178,AM),T('JOVENS NO BRASIL','@jovens',540,1210,90),T('LUAU FJU 2026 · FOTO: UNIVERSAL.ORG','@160',540,1290,32,AM,0)]),
 dict(tipo='camadas',ini='@e-0.05',entra='fenda',fundo='img/f_amarelo.jpg',cam=dict(de=dict(y=0,z=.7),dur=1.1),camadas=[
   C('polaroid','@e',540,800,600,prof=1.0,entra='cima',r=-6,gira=[-180,0])],escuro=.2,textos=[
   T('E MESMO ASSIM','@mesmo',540,245,84,BR,brilho='#7900B8'),T('FALTOU ALGUÉM','@faltou',540,345,96,BR,brilho='#7900B8')]),
 dict(tipo='camadas',ini='@Você-0.03',entra='zoom',fundo='img/f_magenta.jpg',cam=dict(de=dict(y=0,z=1.3),dur=.6,deriva=.05),camadas=[],escuro=.3,textos=[
   B('VOCÊ','@Você',540,700,265,AM,-5,dur=.12)]),
 fim('@Luau-0.05','f_sol','sobe','@Luau','@sábado','@9','@às',galera=True)])
V[4]=dict(musica=(662,10.0),cenas=[
 dict(tipo='camadas',ini=0,fundo='img/f_sol.jpg',cam=dict(de=dict(x=300,y=0,z=.5),dur=1.2),camadas=[
   C('metro',-.25,540,770,930,prof=1.05,entra='esq',balanco=0,dur=1.3,som='trem',vol=.9)],escuro=.45,textos=[
   T('DESCE NO METRÔ','@Desce',540,255,84),B('BRESSER','@BresserMooca',540,1130,140,AM),B('MOOCA','@BresserMooca+0.18',540,1262,140,BR)]),
 dict(tipo='camadas',ini='@Anda-0.05',entra='lado',fundo='img/f_grade.jpg',cam=dict(de=dict(x=0,y=300,z=.6),dur=1.3),camadas=[
   C('rota','@Anda',540,760,980,prof=.8,entra='nada',balanco=0,sombra='0 0 18px rgba(255,213,0,.5)'),C('tenis','@Anda',540,800,760,prof=1.15,entra='esq',r=-8,balanco=3)],escuro=.35,textos=[
   T('ANDA UNS','@Anda',540,265,92),B('15 MINUTOS','@15',540,1200,116,AM)]),
 dict(tipo='camadas',ini='@e-0.02',entra='sobe',fundo='img/f_magenta.jpg',cam=dict(de=dict(y=420,z=.7),dur=1.3),camadas=[
   C('templo','@e',540,880,960,prof=.85,entra='baixo',balanco=0),C('galera','@esplanada',540,1260,1300,prof=1.15,entra='baixo',balanco=0,som='galera',vol=.6),C('pino','@aqui',540,590,180,prof=1.0,entra='cima',dur=.4,som='impacto')],escuro=.6,textos=[
   T('E VOCÊ CHEGA','@você',540,215,80),T('AQUI','@aqui',540,325,130,AM),T('ESPLANADA DO','@esplanada',540,1150,72),T('TEMPLO DE SALOMÃO','@Templo',540,1238,86,AM)]),
 fim('@Luau-0.05','f_magenta','zoom','@Luau','@sábado','@9','@às',templo=True,galera=True)])
V[5]=dict(musica=(350,.08),cenas=[
 dict(tipo='camadas',ini=0,fundo='img/f_amarelo.jpg',cam=dict(de=dict(y=0,z=.9),dur=1.2),camadas=[
   C('calendario',-.3,540,790,790,prof=1.0,entra='baixo',r=-3,balanco=0),C('circulo','@sábado',881,775,185,prof=1.0,entra='nada',salta=1.9,balanco=0,som='papel',sombra='0 2px 4px rgba(0,0,0,.2)')],escuro=.2,textos=[
   T('2º SÁBADO DE JANEIRO','@Segundo',540,250,80,BR,brilho='#7900B8')]),
 dict(tipo='camadas',ini='@Tá-0.05',entra='sobe',fundo='img/f_grade.jpg',cam=dict(de=dict(y=0,z=.8),dur=1.1),camadas=[
   C('livro','@Tá',540,730,560,prof=1.0,entra='baixo',r=6,gira=[-120,0],som='papel')],escuro=.5,textos=[
   B('TÁ NA LEI','@Tá',540,265,150,AM),T('DIA NACIONAL','@Dia',540,1130,110),T('DA FJU','@da',540,1235,110,AM),T('LEI 14.616/2023','@FJU+0.15',540,1312,40,BR,0)]),
 dict(tipo='camadas',ini='@e#2-0.05',entra='zoom',fundo='img/f_magenta.jpg',cam=dict(de=dict(y=200,z=.7),dur=1.2),camadas=[
   C('bolo','@em-0.15',540,770,730,prof=1.0,entra='baixo',balanco=.4)],escuro=.45,textos=[
   T('1977 — 2027','@2027',540,240,104),B('50 ANOS','@50',540,1215,160,AM)]),
 fim('@A-0.05','f_sol','fenda','@Luau','@dia','@9','@às')])
V[5]['cenas'][3]['textos'].insert(0,T('A FESTA É NO','@festa',540,205,60))
V[5]['cenas'][3]['camadas'][-1]['y']=480
for i,v in V.items():
    m,ini=v['musica']; o=f'som/m{i}.wav'; subprocess.check_call(['ffmpeg','-v','error','-y','-ss',str(ini),'-t','16','-i',f'mus/mk_{m}.mp3',o])
    w=['sfx/w1.mp3','sfx/w2.mp3','sfx/w3.mp3']; w=w[i%3:]+w[:i%3]; p=['sfx/p1.mp3','sfx/p2.mp3','sfx/p3.mp3']; p=p[i%3:]+p[:i%3]
    S='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-serenari/assets/sons/'
    for t in v['cenas'][0]['textos'][:1]: t['som']='nenhum'
    json.dump(dict(altura=1440,voz=f'som/n{i}.wav',musica=o,palavras=f'p{i}.json',respiro=1.2,musica_db=-7,sfx_db=-11,fontes={'Luau':'fontes/exo.ttf'},marca=dict(img='img/fju.png',y=120,w=118),
      sons=dict(nenhum=[],vento=w,desliza=w,gira=w,impacto=['sfx/i1.mp3','sfx/i2.mp3'][::1 if i%2 else -1],pop=p,papel=p,clique=p,trem='sfx/trem.mp3',galera='sfx/galera.mp3',brilho=S+f'brilho_{i%3+1}.mp3'),cenas=v['cenas']),open(f'v{i}.json','w'),ensure_ascii=False,indent=1)
