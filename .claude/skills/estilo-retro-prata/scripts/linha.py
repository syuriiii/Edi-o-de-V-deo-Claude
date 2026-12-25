# monta a linha do tempo inteira: bloco = musica (grade de batidas) + narracao + cenas presas na palavra falada
import json,math
P='PROJETO_AQUI/'; FPS=30
W=json.load(open(P+'narr/palavras.json')); FT=json.load(open(P+'rt/src_fotos.json')); DEP=json.load(open(P+'dep.json')); DW=json.load(open(P+'dep_w.json'))
MUS=json.load(open(P+'musica/blocos.json'))  # id: dict(bpm, c=tempo do refrao no seg, )
D=[10.72,14.0,13.36,18.96,14.4,12.72,10.64,9.92,10.72,14.24,8.64,11.5,11.27,16.0,14.4,12.55]
fs=lambda s:[x for x in s.split()]
T=lambda a,b,gra,peq=None,pos='be',s=170,**k:dict(a=a,b=b,gra=gra,peq=peq,pos=pos,s=s,**k)
MIX=fs('1pNs9T 1kU1Xv 1mFmjJ 1bF4u1 19uAi4 17KNOQ 11ISxu 1O1gDX 1cQ6se 1MPNoJ 1unjFp 1_HA2W 1fUbIg 1QbmTJ 1xK0TN 1rrvfT 1w0T4P 1i273T 1lhFce 1xtzjn 1k7g3L 1O9570 1jomzE 1bY7Rs 1TtGBD 1ocGAF 10qif6 1vvxjH 1THW3K 1h16bq 1FVrcS 1yEkl6 1xdQ3B 1WfbM7 144vDa 1lgP2G 1FUPBd 1LnTj7 1YLbEI 11Dsbl 1l9NpY 1gOzYe')
TODAS=MIX+[k for k in FT if k not in MIX and not any(x in FT[k]['p'][0] for x in('INTELL','CONSAG'))]
import random; random.Random(4).shuffle(TODAS)
import difflib,re,unicodedata
WV=json.load(open(P+'narr/v1/palavras.json'))
def mapa(n):
    no=lambda t:re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',t.lower()).encode('ascii','ignore').decode()).replace('ide','id')
    a,b=WV[str(n)],W[str(n)]; q=[(0,0)]
    for i,j,k in difflib.SequenceMatcher(None,[no(x[2]) for x in a],[no(x[2]) for x in b],autojunk=False).get_matching_blocks():
        q+=[(a[i+r][0],b[j+r][0]) for r in range(k)]
    q=sorted(dict(q).items()); q.append((q[-1][0]+3,q[-1][1]+3)); X,Y=zip(*q); return lambda t:round(float(np.interp(t,X,Y)),3)
import numpy as np
MAPA={n:mapa(n) for n in(0,11,12)}
V1={a['id']:round((a['ref']-a['ini'])*json.load(open(P+'musica/blocos.json'))[a['id']]['bpm']/60) for a in json.load(open(P+'audio_v1.json'))['aud'] if 'id' in a}  # tempos ate o refrao na v1
S=lambda a,tipo,ent='corta',**k:dict(a=a,tipo=tipo,ent=ent,**k)   # a: numero=segundos da narracao ; 'r8'=batida 8 do respiro ; 'i'=inicio do bloco
B=[]
def bl(id,narr,cor,resp,passa,cenas,textos,**k): B.append(dict(id=id,narr=narr,cor=cor,resp=resp,passa=passa,cenas=cenas,textos=textos,**k))

bl('abertura',0,'azul',12,'queima',[
 S('i','Frase',linhas=[dict(x='2026',g=1,s=470,t='n0',modo='soca')]),
 S(1.05,'Corredor','longe',fotos=MIX[:16]),S(2.84,'Logo','corta',n='ide',w=1120,img='a/fundo_azul.jpg'),
 S(4.76,'Rolo','diag',fotos=MIX[:10]),S(6.46,'Parede','circ',fotos=MIX,cor='azul'),S(8.12,'DaPlay','play',clique=9.72),
 S('r0','Artes','corta',lista=['luau','dance','help','sunset','esporte2','heranca','encontro_t','encontro2','batismo','bairro','esporte','retro'])],
 [T(1.08,2.75,'QUALQUER','não foi um ano','c',230),T(4.84,6.4,'BRASILÂNDIA','e a FJU','b',170),T(6.46,8.05,'CADA SEGUNDO','viveu','c',190),T(8.3,9.55,'SEGURA AÍ',None,'b',130,semSombra=True)])
bl('luau',1,'luau',12,'ouro',[
 S('i','Arte',n='luau',modo='mergulho',h='n0'),S(3.16,'Cheia','dir',foto='1oiFgR',foco='50% 60%'),S(5.24,'Rolo','diag',fotos=fs('1k7g3L 1FVrcS 1XIWTv 1l9NpY 1tszGb')),
 S(7.22,'Cheia','cima',foto='1unjFp',foco='50% 25%'),S(8.34,'Numero','circ',alvo=160,suf=' MIL',s=400,peq='mais de',baixo='jovens no Brasil inteiro',foto='1unjFp'),
 S(12.0,'Recorte','abre',foto='11V6Rz',txt='TAVA LÁ',s=330,y=70,foco='50% 40%',peq='e a gente, claro'),
 S('r0','Multi','corta',n='luau',fotos=fs('1k7g3L 11V6Rz 1XIWTv 1l9NpY 1oiFgR 1unjFp 1tszGb 1FVrcS')),S('r8','Video','giro',src='luau',w=352,h=640,lados=fs('1l9NpY 11V6Rz 1XIWTv 1unjFp'))],
 [T(3.16,5.1,'JANEIRO','mal tinha começado','be',190),T(5.6,7.15,'TEMPLO DE SALOMÃO','na esplanada do','b',118),T(7.22,8.3,'LOTADA',None,'bd',230)])
bl('dance',2,'dance',12,'chicote',[
 S('i','Arte',n='dance',modo='cubos',h='n0'),S(1.5,'Cheia','esq',foto='1yEkl6',foco='50% 40%'),S(4.04,'Numero','longe',alvo=15,suf=' MIL',s=460,peq='julho tremeu com',baixo='jovens',foto='1yEkl6',cont=16),
 S(5.58,'Giro','diag',fotos=fs('1_HA2W 1kU1Xv 1pNsks 1U0bJn')),S(7.2,'Cheia','baixo',foto='1O9570',foco='50% 45%'),S(9.44,'Cheia','dir',foto='11PKqb'),S(10.3,'Cheia','esq',foto='1pY3GU'),
 S(11.35,'Recorte','circ',foto='1kU1Xv',txt='COM TUDO',s=270,y=40,foco='50% 60%',peq='a Brasilândia foi'),
 S('r0','Rolo','corta',fotos=fs('1_HA2W 12X5RE 1gOzYe 1UvPaJ 1kU1Xv 1U0bJn'),inv=1),S('r4','Cheia','abre',foto='trofeu',foco='50% 40%')],
 [T(2.25,3.95,'IBIRAPUERA','ginásio do','be',180),T(5.6,7.1,'DANÇA','12 companhias de','b',210),T(7.24,9.3,'MUSICAL','a Bíblia em forma de','be',190),T(9.5,10.2,'ÔNIBUS','do','be',190),T(10.3,11.25,'ARQUIBANCADA','até a','be',160),T(15.8,19.05,'TEVE TROFÉU!','e no Mega Dance','b',150,ouro=True)])
bl('help',3,'help',12,'obturador',[
 S('i','Arte',n='help',modo='persiana',h='n0'),S(1.66,'Cheia','cima',foto='1mFmjJ',foco='50% 42%'),S(4.06,'Dilema','corta',t1=5.1,t2=6.68,img='a/help_bg.jpg'),
 S(8.2,'Rolo','abre',fotos=fs('15FSah 16kSJM 1fUbIg 1jomzE 1szGRU')),S(11.0,'Recorte','corta',foto='1_9SdJ',txt='VOCÊ É ÚNICO',s=210,y=90,foco='50% 45%'),S(12.66,'Recorte','esq',foto='1jomzE',txt='SEM IGUAL',s=260,y=60,foco='50% 50%',peq='você é'),
 S(14.12,'Numero','circ',alvo=300,suf=' MIL',s=400,peq='mais de',baixo='pessoas',foto='1xdQ3B',cont=22),S(16.04,'Pilha','cima',fotos=fs('1V0o0E 1RF35N 1AaL4J 1szGRU')),S(17.45,'Cheia','longe',foto='1xdQ3B',foco='50% 50%'),
 S('r0','Multi','corta',n='help',fotos=fs('1FBTsx 1U_EJB 16kSJM 1lwqMz 1aDs5i 1fUbIg 1xdQ3B 1jomzE')),S('r8','Trio','diag',fotos=fs('1VZZet 1o96Qh 1EsMZs'))],
 [T(1.7,4.0,'ASSUNTO SÉRIO','em setembro','be',150),T(8.46,10.9,'ANHEMBI','Distrito','b',200),T(16.1,17.4,'NO MUNDO','no Brasil e','b',180),T(17.56,19.1,'DA VIDA','em defesa','be',210)])
bl('sunset',4,'sunset',12,'ouro',[
 S('i','Arte',n='sunset',modo='aneis',h='n0'),S(1.8,'Cheia','dir',foto='1EqOoE',foco='50% 55%'),S(4.0,'Pilha','cima',fotos=fs('1bY7Rs 1bF4u1 12pH8Y 1QbmTJ')),
 S(6.85,'Cheia','esq',foto='1WfbM7'),S(7.8,'Cheia','dir',foto='1Rcm6Y'),S(8.5,'Cheia','cima',foto='12pH8Y',foco='50% 60%'),S(9.45,'Cheia','circ',foto='1dq7Pb'),S(10.64,'Cheia','esq',foto='1qx69G'),
 S(12.2,'Recorte','abre',foto='1bF4u1',txt='SE APRENDE',s=240,y=40,foco='50% 60%',peq='amar também'),
 S('r0','Rolo','corta',fotos=fs('1WfbM7 1bF4u1 1Rcm6Y 1QbmTJ 1bY7Rs 1EqOoE')),S('r8','Cheia','diag',foto='1QbmTJ',foco='50% 55%')],
 [T(2.0,3.9,'NOVIDADE','outubro trouxe','be',190),T(4.4,6.7,'VILLA-LOBOS','1ª edição, no Parque','b',165),T(6.9,7.75,'MÚSICA','teve','be',210),T(7.82,8.45,'QUIZ',None,'bd',230),T(8.5,9.35,'KARAOKÊ',None,'be',210),T(10.7,12.1,'VIDA AMOROSA','conversa sincera sobre','be',150)])
bl('olimp',5,'olimp',12,'faixas',[
 S('i','Arte',n='esporte2',modo='placa',h='n0'),S(1.38,'Cheia','dir',foto='19uAi4',foco='50% 55%'),S(2.5,'Arte','corta',n='esporte',modo='fatias',h=2.62,rap=1),S(3.1,'Arte','corta',n='esporte2',modo='persiana',h=3.25,rap=1),
 S(3.9,'Trio','cima',fotos=fs('1YlLb8 1nJvVA 12ZX0l')),
 *[S(t,'Frase',e,img='a/esporte2_bg.jpg',linhas=[dict(x=x,g=1,s=s,t='s2',modo=m)]) for t,x,s,e,m in((5.1,'VÔLEI',330,'esq','gira'),(5.68,'FUTEBOL',290,'dir','cai'),(6.28,'BASQUETE',260,'cima','sobe'),(6.96,'NATAÇÃO',280,'baixo','soca'))],
 S(7.94,'Cheia','diag',foto='144vDa',foco='50% 55%'),S(8.86,'Cheia','esq',foto='1TtGBD'),S(9.64,'Trio','abre',fotos=fs('12zPSi 14dWZz 1S5FxD 1nqjnJ')),S(11.3,'Cheia','longe',foto='1xK0TN',foco='50% 70%'),
 S('r0','Multi','corta',n='esporte2',fotos=fs('1xK0TN 1Oj3eS 19uAi4 1TtGBD 144vDa 1rn3Bg 1yFXd1 1bJkTw')),S('r8','Trio','diag',fotos=fs('1M_208 1YlLb8 14dWZz'),focos=['50% 20%'])],
 [T(1.45,2.45,'DOSE DUPLA','em','be',180),T(3.95,5.05,'OLÍMPICO','Centro','b',190),T(8.0,8.85,'SUOR','teve','be',230),T(8.88,9.6,'MEDALHA','teve','bd',210),T(11.35,12.9,'BLOCO NORTE','só dava ele','be',180)])
bl('consag',14,'azul',12,'ouro',[
 S('i','Arte',n='consag',modo='placa',h='n0'),S(2.85,'Cheia','dir',foto='1qQ_YK',foco='50% 60%'),S(6.36,'Cheia','cima',foto='14iXR4',foco='50% 60%'),S(9.0,'Cheia','diag',foto='14iXR4z',foco='50% 50%'),
 S(11.9,'Frase','circ',cor='ouro',linhas=[dict(x='UM SÓ POVO',g=1,s=185,t='n12.02'),dict(x='UM SÓ ALTAR',g=1,s=185,t='n13.44',ouro=1)]),
 S('r0','Quadro','corta',foto='1qQ_YK',foco='50% 50%',inteira=1),S('r6','Quadro','diag',foto='14iXR4',foco='50% 50%',inteira=1)],
 [T(4.4,6.2,'FICOU PEQUENO','o altar da Brasilândia','be',150),T(6.45,8.5,'MÃO NO PEITO','cabeça baixa','be',170),T(9.5,11.7,'A PRÓPRIA VIDA','entregou a Deus','be',150)])
bl('vigilia',6,'vigilia',12,'iris',[
 S('i','Recorte',foto='17KNOQ',txt='VIGÍLIAS',s=330,y=70,foco='50% 55%',ini='n0'),S(1.5,'Rolo','dir',fotos=fs('1w1QN8 1JfQKR 114vl9 1CBNto 1ocGAF')),S(4.46,'Arte','corta',n='heranca',modo='placa',h=4.9),
 S(6.35,'Cheia','diag',foto='1MF_gv',foco='50% 60%'),S(7.86,'Cheia','esq',foto='1oAf9u',foco='50% 60%'),S(9.2,'Recorte','circ',foto='1rrvfT',txt='DEUS',s=420,y=30,foco='50% 40%',peq='encontro com',ouro=1),
 S('r0','Multi','corta',n='heranca',fotos=fs('1lyUW5 12FIK0 1TlYSB 1q87Xl 1lgP2G 1_fV1s 1nvdxL 15LT0j')),S('r8','Giro','longe',fotos=fs('114vl9 1akitK 1ocGAF 1oAf9u'))],
 [T(2.2,4.2,'EVENTO GRANDE','nem só de','b',160),T(6.4,7.8,'PELA BUSCA','trocou o sono','be',180),T(7.95,9.15,'MADRUGADA','até a','be',170)])
bl('encontro',7,'encontro',12,'play',[
 S('i','Arte',n='encontro_t',modo='fatias',h='n0'),S(1.5,'VideoCheio','esq',src='ej'),S(4.2,'Recorte','corta',foto='1w0T4P',txt='GENTE NOVA',s=230,y=60,foco='50% 45%',peq='sempre chegando'),
 S(5.68,'Cheia','dir',foto='11ISxu',foco='50% 60%'),S(7.6,'Cheia','circ',foto='1pu5ii',foco='50% 50%'),
 S('r0','Multi','corta',n='encontro2',fotos=fs('10Xh0R 1Usekt 1gXrg6 1dBQdE 10qif6 1S0zpk 1FUPBd 1TVVUc')),S('r8','Rolo','abre',fotos=fs('1qRgQC 1Q_PqL 1inzrn 1sGfvV 1aArS0'))],
 [T(1.6,4.1,'SÁBADO','todo','be',210),T(5.9,7.5,'SUA BANDEIRA','cada nação com a','be',160),T(8.3,10.05,'NOSSA LÍNGUA','uma palavra que fala a','be',160)])
bl('intelli',15,'intelli',16,'faixas',[
 S('i','Recorte',foto='1LnIzD',txt='INTELLIMEN',s=230,y=60,foco='50% 40%',ini='n0'),S(.86,'Cheia','dir',foto='1jwQ05',foco='50% 40%'),S(1.9,'Cheia','cima',foto='1uWDBr',foco='50% 45%'),S(3.08,'Cheia','diag',foto='1RQAYO',foco='50% 45%'),
 S(4.3,'Cheia','longe',foto='1P_UIp',foco='50% 45%'),S(5.7,'Cheia','esq',foto='1vJZtS',foco='50% 45%'),
 S(7.92,'Frase','circ',cor='intelli',linhas=[dict(x='um só desafio:',s=90,t='s3'),dict(x='VENCER',g=1,s=280,t='n9.24',modo='soca'),dict(x='A SI MESMO',g=1,s=200,t='n9.62',modo='soca')]),
 S(10.4,'Cheia','abre',foto='1LnIzD',foco='50% 45%'),
 S('r0','Quadro','corta',foto='1P_UIp',foco='50% 50%',inteira=1),S('r4','Quadro','diag',foto='1RQAYO',foco='50% 50%',inteira=1),S('r8','Rolo','cima',fotos=fs('1jwQ05 1vJZtS 1uWDBr 1LnIzD 1RQAYO 1P_UIp'))],
 [T(.88,1.88,'CARRO CHEIO',None,'be',170),T(1.92,3.08,'PUNHO FECHADO',None,'be',160),T(3.1,4.28,'DESTINO CERTO',None,'be',160),T(4.4,5.6,'TEMPLO DE SALOMÃO',None,'b',130),T(5.9,7.8,'MAIS EXPERIENTES','dos mais novos aos','b',150),T(10.64,12.1,'QUEM TÁ DO LADO','e inspirar','b',150)])
bl('algo',8,'algo',12,'queima',[
 S('i','Recorte',foto='1O1gDX',txt='ALGO A MAIS',s=230,y=60,foco='50% 30%',ini='n0'),S(1.54,'Cheia','dir',foto='1vvxjH',foco='50% 40%'),S(3.84,'Cheia','diag',foto='1i273T',foco='50% 40%'),S(5.1,'Cheia','cima',foto='13ZI1t',foco='50% 60%'),
 S(6.46,'Rolo','esq',fotos=fs('1Jf0Dy 1lcpNs 1sl3zk 1E0yvY')),S(8.98,'Cheia','longe',foto='1ZSE8R',foco='50% 40%'),
 S('r0','Quadro','diag',foto='1LnTj7',foco='50% 50%',inteira=1),S('r8','Video','abre',src='algo',w=686,h=942,lados=fs('1R4VpG 1XUXWE 1Ia1V6 1952LT 1Jf0Dy 1lcpNs 1sl3zk 1E0yvY 1O1gDX 1ZSE8R 1ihHNb 1vvxjH'))],
 [T(2.2,3.75,'DO RASO','tem jovem que cansou','be',200),T(3.95,5.05,'DEUS','quer mais de','be',260,ouro=1),T(5.2,6.4,'PALAVRA','mais da','bd',200),T(7.1,8.9,'PAROU TUDO','no meio da semana, a gente','b',170),T(9.3,10.9,'MAIS FUNDO','e foi','be',200)])
bl('atend',9,'atend',12,'iris',[
 S('i','Cheia',foto='1cQ6se',foco='50% 55%'),S(1.4,'Cheia','baixo',foto='1CXa0Z'),S(2.9,'Trio','cima',fotos=fs('1_zBas 13rWje 1fZ70G')),S(4.76,'Cheia','diag',foto='1VLr2r'),S(5.85,'Trio','abre',fotos=fs('16l4C9 1S7jFs 1A6wpq')),
 S(7.35,'Cheia','esq',foto='1THW3K',foco='50% 40%'),S(8.7,'Trio','cima',fotos=fs('1vUkbf 1DLd8N 1pN7f3')),S(10.4,'Cheia','circ',foto='1YLbEI'),S(11.8,'Frase','corta',cor='atend',linhas=[dict(x='tudo começa com uma pergunta:',s=74,t='s2'),dict(x='QUER',g=1,s=210,t='n13.18'),dict(x='CONVERSAR?',g=1,s=210,t='n13.32')]),
 S('r0','Leque','corta',fotos=fs('1Lo3Bi 1pN7f3 1KrKXw 1A6wpq 1G4Ewj 16l4C9 1vUkbf 1DLd8N 1fZ70G')),S('r8','Cheia','diag',foto='1lhFce',foco='50% 45%')],
 [T(0,1.35,'ATENDIMENTOS',None,'b',170),T(1.54,2.85,'PESO APERTOU','quando o','be',165),T(3.0,4.7,'PRA OUVIR','sempre teve alguém','b',185),T(4.8,5.8,'JULGAR','sem','be',230),T(5.95,7.3,'DESABAFO','Cantinho do','b',190),T(7.5,8.65,'ARCANJOS','Projeto','bd',190),T(8.95,10.35,'ALI DO LADO','numa cadeira','b',180)])
bl('batismo',10,'batismo',12,'ouro',[
 S('i','Arte',n='batismo',modo='mergulho',h='n0'),S(1.35,'Trio','dir',fotos=fs('142EgR 13RwHJ 1bhXGZ')),S(3.32,'Trio','cima',fotos=fs('1SUAoW 1J24Pb'),focos=['50% 45%','50% 45%']),S(5.02,'Trio','diag',fotos=fs('1Vlieq 1XmN11'),focos=['50% 40%','50% 40%']),
 S(6.7,'Frase','circ',cor='batismo',linhas=[dict(x='levantar pra uma',s=84,t='s3'),dict(x='VIDA NOVA',g=1,s=270,t='n7.55',ouro=1)]),S('r0','Leque','corta',fotos=fs('1SUAoW 142EgR 1XmN11 13RwHJ 1J24Pb 1bhXGZ 1Vlieq'))],
 [T(1.4,3.25,'MUDA TUDO','a decisão que','b',190),T(3.4,4.95,'ÁGUAS','descer às','b',230),T(5.05,6.6,'LÁ EMBAIXO','deixar o passado','b',190)])
bl('bairro',11,'bairro',12,'chicote',[
 S('i','Arte',n='bairro',modo='cubos',h='n0'),S(1.9,'Cheia','cima',foto='1MPNoJ',foco='50% 0%'),S(4.42,'Giro','longe',fotos=fs('1h16bq 11Dsbl 1wllG3 1h16bq')),S(6.55,'Cheia','dir',foto='1qspXN',foco='50% 45%'),S(7.3,'Cheia','esq',foto='1xtzjn',foco='50% 55%'),S(7.98,'Cheia','baixo',foto='1I1hHj'),
 S(9.14,'Cheia','circ',foto='1h3KaZ',foco='50% 55%'),S(10.9,'Logo','corta',n='ide',w=1050,cor='bairro'),
 S('r0','Multi','corta',n='bairro',fotos=fs('1MPNoJ 1h16bq 1xtzjn 11Dsbl 1mttLc 1I1hHj 1qspXN 1h3KaZ')),S('r8','Cheia','diag',foto='1mttLc',foco='50% 45%')],
 [T(2.2,4.3,'NÃO FICOU PARADO','quem foi alcançado','be',125),T(4.9,6.5,'4 PAREDES','a FJU saiu das','b',200),T(6.6,7.25,'RUA','pra','be',240),T(7.35,7.95,'QUADRA','pra','bd',220),T(8.0,9.1,'PORTA DE CASA','pra','be',160),T(9.5,10.85,'NÃO ESPERA','porque o Ide','be',190)])
bl('ide',12,'azul',0,'queima',[
 S('i','Logo',n='ide',w=1120,modo='longe',cor='azul'),S(1.6,'Corredor','circ',fotos=fs('1S0zpk 1gXrg6 11ISxu 10qif6 1aArS0 1oAf9u 1ocGAF 1TlYSB 1MPNoJ 1i273T')),S(4.6,'Cheia','diag',foto='1S0zpk',foco='50% 55%'),
 S(6.95,'Frase','cima',cor='azul',linhas=[dict(x='EIS-ME',g=1,s=300,t='n7.75',modo='soca'),dict(x='AQUI',g=1,s=300,t='n8.1',modo='soca')]),S(8.95,'Ide','circ')],
 [T(1.9,4.5,'MAIS LONGE','essa ordem foi ainda','c',190),T(5.1,6.9,'BRASILÂNDIA','começaram aqui na','be',165),T(9.3,11.9,'PELO BRASIL','a obra de Deus','bd',150)])
bl('final',13,'azul',16,'ouro',[
 S('i','Parede',fotos=TODAS,cor='azul',cols=9,rows=7),S(2.18,'Logo','corta',n='ide',w=1150,cor='azul',modo='longe'),S(4.82,'Cheia','circ',foto='1TtGBD',foco='50% 45%'),S(6.3,'Cheia','diag',foto='1xdQ3B',foco='50% 50%'),S(8.06,'Frase','cima',cor='ouro',linhas=[dict(x='e segura a',s=100,t='s2'),dict(x='ANSIEDADE',g=1,s=250,t='n8.84')]),
 S(9.6,'Frase','corta',cor='ouro',linhas=[dict(x='2027',g=1,s=500,t='n9.78',modo='soca',ouro=1)]),S(10.72,'Frase','longe',cor='ouro',linhas=[dict(x='será o ano do',s=100,t='s2'),dict(x='JUBILEU',g=1,s=330,t='n11.62',ouro=1)]),S(12.25,'Parede','abre',fotos=TODAS[::-1],cols=9,rows=7,cor='azul',giro=-1),
 *[S(f'r{i*2}','Cheia',e,foto=k,foco=fo) for i,(k,e,fo) in enumerate((('1pNs9T','corta','50% 40%'),('1_HA2W','esq','50% 45%'),('1fUbIg','dir','50% 45%'),('1bF4u1','cima','50% 40%'),('19uAi4','longe','50% 55%'),('10Xh0R','diag','50% 50%'),('1lgP2G','esq','50% 45%'),('1MPNoJ','circ','50% 0%')))],
 S('r16','Frase','corta',cor='azul',linhas=[dict(x='AGRADECEMOS A DEUS',g=1,s=140,t='s3'),dict(x='por nos sustentar até aqui',s=84,t='s14')]),
 S('r24','Frase','circ',cor='ouro',linhas=[dict(x='2027 será o',s=84,t='s3'),dict(x='ANO DO JUBILEU',g=1,s=180,t='s7',ouro=1),dict(x='e a FJU estará cumprindo o Ide neste próximo ano',s=62,t='s20')]),
 S('r36','Capa','corta')],
 [T(0.0,.85,'UM ANO',None,'c',300),T(.92,2.15,'HISTÓRIAS','muitas','c',240),T(4.95,8.0,'BRASILÂNDIA','obrigado por fazer parte da FJU','be',160),T(12.7,16.1,'CUMPRINDO O IDE','a FJU vai estar','c',190)],fimr=50)

TX=json.load(open(P+'dcompl/textos.json')); LEG={k:v['leg'] for k,v in TX.items()}; DES={k:v['dest'] for k,v in TX.items()}
INFO=[('cinthya','Cinthya','MARANHÃO','MA',1.35,104),('cristopher','Cristopher','BAHIA','BA',1.55,130),('bianca','Bianca','ESPÍRITO SANTO','ES',1.9,84),('mateus','Mateus','RIO DE JANEIRO','RJ',2.1,84),('samuel','Samuel','GOIÁS','GO',1.8,130),('elizabeth','Elizabeth','MATO GROSSO','MT',1.5,96),('renato','Renato','RONDÔNIA','RO',1.35,112),('felipe','Felipe','RORAIMA','RR',1.15,116),('thiago','Thiago','CUMPRINDO O IDE','',1,96)]

ORD=[i[0] for i in INFO]  # mesma ordem da v1
TAGS=dict(zip([i[0] for i in INFO],['Maranhão','Bahia','Espírito Santo','Rio de Janeiro','Goiás','Mato Grosso','Rondônia','Roraima','Cumprindo o Ide']))
ROS=json.load(open(P+'rostos.json'))
def caixa(x,pos,quadro=False):
    n=len(x['gra']); mx=1660 if pos in('b','c','t') else 1500; w=n*.835*x['s']; sz=x['s']*min(1,mx/w); w=min(w,mx); peq=max(56,sz*.36) if x.get('peq') else 0; h=sz*.95+peq*1.15; wp=len(x.get('peq') or '')*peq*.55; w=max(w,wp)
    X=110 if pos[-1]=='e' else 1810-w if pos[-1]=='d' else 960-w/2; Y=(952-h) if pos[0]=='b' else 128
    return X-10,Y-10,X+w+10,Y+h+10
def proj(k,bx,foco,esc=1.1):
    X0,Y0,X1,Y1=bx; W_,H_=X1-X0,Y1-Y0; w,h=FT[k]['w'],FT[k]['h']; e=max(W_/w,H_/h)*esc; fx,fy=foco; ox=X0+(W_-w*max(W_/w,H_/h))*fx; oy=Y0+(H_-h*max(W_/w,H_/h))*fy; cx,cy=(X0+X1)/2,(Y0+Y1)/2; r=[]
    for a,b,c,d in ROS[k]:
        q=[ox+a*w*e/esc,oy+b*h*e/esc,ox+c*w*e/esc,oy+d*h*e/esc]; r.append([cx+(q[0]-cx)*esc,cy+(q[1]-cy)*esc,cx+(q[2]-cx)*esc,cy+(q[3]-cy)*esc])
    return r
def custo(fs_,cx,tela=(0,0,1920,1080)):
    t=0
    for a,b,c,d in fs_:
        A=(c-a)*(d-b); i=max(0,min(c,cx[2])-max(a,cx[0]))*max(0,min(d,cx[3])-max(b,cx[1])); v=max(0,min(c,tela[2])-max(a,tela[0]))*max(0,min(d,tela[3])-max(b,tela[1])); t+=(i/A)*min(3,(A**.5)/70)+(1-v/A)*min(3,(A**.5)/70)*.9*(A>2500)
    return t
def encaixa(c,xs):
    k=c['foto']; f0=[float(v.strip('%'))/100 for v in c.get('foco','50% 38%').split()]; best=None
    for quadro in(0,1):
        bx=(210,28,1710,756) if quadro else (0,0,1920,1080)
        for y in [i/10 for i in range(0,11)]:
            pr=proj(k,bx,(f0[0],y),1.03 if quadro else 1.1)
            for pos in(('be','bd','b') if quadro else ('be','bd','te','td','b')):
                cc=0; 
                for x in xs:
                    q=caixa(dict(x,s=min(x['s'],150)) if quadro else x,pos); 
                    if quadro: q=(q[0],q[1]+58,q[2],q[3]+58)
                    cc+=custo(pr,q,bx)
                cc+=abs(y-f0[1])*.05+(.02 if pos in('te','td') else .03 if pos=='b' else 0)+quadro*.45
                if best is None or cc<best[0]: best=(cc,quadro,y,pos)
    cc,quadro,y,pos=best; c['foco']=f"{f0[0]*100:.0f}% {y*100:.0f}%"
    for x in xs: x['pos']=pos; x['s']=min(x['s'],150) if quadro else x['s']; x['quadro']=quadro
    if quadro: c['tipo']='Quadro'; c['tx']=pos
    print('   texto',[x['gra'] for x in xs],'em',k,pos,'QUADRO' if quadro else '',round(cc-quadro*.45,2))
def encaixa_trio(c,xs):
    ks=c['fotos']; n=len(ks); foc=[[float(v.strip('%'))/100 for v in(c.get('focos',[])+['50% 35%']*9)[i].split()] for i in range(n)]
    fs_=[r for i,k in enumerate(ks) for r in proj(k,(i*1920/n,0,(i+1)*1920/n,1080),foc[i],1.12)]; r=[(sum(custo(fs_,caixa(x,p)) for x in xs),p) for p in('b','t')]; pos=min(r)[1]
    for x in xs: x['pos']=pos
    print('   trio',[x['gra'] for x in xs],r)
import numpy as np
from PIL import Image
def recorta(c):
    a=np.asarray(Image.open(P+f"rt/public/r/{c['foto']}.png").getchannel('A').resize((FT[c['foto']]['w']//4,FT[c['foto']]['h']//4))).astype('f4')/255
    n=len(c['txt']); s=min(c.get('s',300),1660/(n*.835)); w=n*.835*s; ty=c['y']+(s*.24*1.1 if c.get('peq') else 0); fy=float(c.get('foco','50% 30%').split()[1].strip('%'))/100
    h,W_=a.shape; e=1920/W_*1.17; oy=(1080-h*e)*fy; best=None; hit=None
    for dy in range(-200,1000,20):
        y0,y1=(ty-oy-dy)/e,(ty+s-oy-dy)/e; x0,x1=((960-w/2)-960)/e+W_/2,((960+w/2)-960)/e+W_/2
        z=np.zeros((60,200)); yy=np.linspace(y0,y1,60).astype(int); xx=np.linspace(x0,x1,200).astype(int); ok=(yy>=0)&(yy<h); z[ok]=a[yy[ok]][:,np.clip(xx,0,W_-1)]
        if z.mean()<=.2 and max(q.mean() for q in np.array_split(z,n,1))<=.31: hit=dy; break
    c['dy']=hit if hit is not None else 600; print('   recorte',c['foto'],c['txt'],'desce',hit,'pe em',round(oy+(hit or 0)+h*e))
OUT=[];t=INTRO=9.72;AUD=[];SFX=[];n=0;SALTOS=[]
for q,b in enumerate(B):
    if b['narr'] in MAPA:
        g=MAPA[b['narr']]; nn=lambda v:'n'+str(g(float(v[1:]))) if isinstance(v,str) and v[0]=='n' else v
        for c in b['cenas']:
            if isinstance(c['a'],(int,float)): c['a']=g(c['a'])
            for z in('h','t1','t2','clique','ini'):
                if z in c: c[z]=nn(c[z]) if isinstance(c[z],str) else g(c[z])
            for l in c.get('linhas',[]): l['t']=nn(l['t'])
        for x in b['textos']: x['a'],x['b']=g(x['a']),g(x['b'])
    m=MUS[b['id']]; bt=60/m['bpm']; d=D[b['narr']]; dep=0
    if b['id']=='ide': dep=sum(DEP[i[0]]['dur']+.6 for i in INFO)+.5
    k=math.ceil((d+.75+dep)/bt/2)*2          # tempos ate o refrao (multiplo de 2)
    if b['id'] not in('ide',): 
        while (k%4): k+=1
        if k*bt-d-.25>2.2: k-=2
    if b['id']=='abertura': k=max(k,24)
    if b['id'] not in('ide','bairro','final','consag','intelli'): k=V1[b['id']]
    if b['id']=='consag': k=32
    if b['id']=='ide': m['c']=k*bt+m['c']
    n0=k*bt-d-.25-dep; fimb=k+(b.get('fimr') or b['resp']); L=fimb*bt; EX=0
    if b['id']=='algo': EX=678/FPS; SALTOS.append([round((t+(k+8)*bt+3)*FPS),678,0])
    if b['id'] in('consag','intelli'): EX=math.ceil(L*FPS)/FPS-L; SALTOS.append([round((t+(k+1.6)*bt)*FPS),round((L+EX)*FPS),1500])
    L+=EX
    fr=lambda s:round((t+s)*FPS)
    f0=fr(0); f1=fr(L); beats=[i*bt for i in range((k+8 if b['id']=='algo' else fimb)+1)]
    def an(a):
        if a=='i': return 0
        if isinstance(a,str): return (k+float(a[1:]))*bt
        s=n0+a; h=min((i*bt/2 for i in range(2*fimb)),key=lambda x:abs(x-s)); return h if abs(h-s)<.13 else s
    cs=[]
    for i,c in enumerate(b['cenas']): c=dict(c); c['st0']=an(c.pop('a')); cs.append(c)
    tx=[]
    for x in b['textos']:
        x=dict(x); x['_a']=x['a']; x['a'],x['b']=n0+x['a'],n0+x['b']; tx.append(x)
    for i,c in enumerate(cs):
        e=cs[i+1]['st0'] if i+1<len(cs) else L; xs=[x for x in tx if c['st0']-.15<=(x['a']+x['b'])/2<e]
        if c['tipo']=='Recorte': recorta(c)
        if xs and c['tipo']=='Cheia': encaixa(c,xs)
        elif xs and c['tipo']=='Trio': encaixa_trio(c,xs)
        elif xs and c['tipo'] in('Rolo','Pilha','Giro','VideoCheio') and xs[0]['pos']!='c': c['tx']=1
    outc=[]
    for i,c in enumerate(cs):
        e=cs[i+1]['st0'] if i+1<len(cs) else L; ini=fr(c['st0'])-f0; fim=fr(e)-f0; sob=0 if i+1>=len(cs) else 12
        rel=lambda x: (round((n0+float(x[1:]))*FPS)-ini if x[0]=='n' else int(x[1:])) if isinstance(x,str) else round((n0+x)*FPS)-ini
        c['cor']=c.get('cor',b['cor'])
        for kk in('h','clique','t1','t2','ini'):
            if kk in c and not(kk=='h' and c['tipo']!='Arte'): c[kk]=max(rel(c[kk]),0 if kk=='ini' else 5)
        if 'linhas' in c: c['linhas']=[dict(l,t=max(1,rel(l['t']))) for l in c['linhas']]
        c['b']=[round(x*FPS)-ini for x in beats if ini-1<=x*FPS<fim-3]
        if c['tipo']=='Ide':
            x0=n0+d+.3; it=[]
            for nome,N,E_,uf,z,s in sorted(INFO,key=lambda i:ORD.index(i[0])):
                de=round(x0*FPS)-ini; x1=(de+ini)/FPS; Q=DEP[nome]; du=Q['dur']; AUD.append(dict(n=nome,t=round(f0/FPS+x1,4))); it.append(dict(n=nome,nome=N,estado=E_,tag=TAGS[nome],uf=uf,z=z,s=s,de=de,dur=round(du*FPS)-dict(cristopher=14,renato=12).get(nome,0),W=Q['W'],H=Q['H'],L=Q['L'],T=Q['T'],leg=[dict(de=round(a*FPS),ate=round(z_*FPS),t=tt) for a,z_,tt in LEG[nome]],dest=[dict(de=round(a*FPS),ate=round(z_*FPS),p=p_,g=g_,o=o_) for a,z_,p_,g_,o_ in DES[nome]])); SFX.append((t+x0-.3,'whoosh',-10)); SFX.append((t+x0+.18,'ouro',-14)); SFX+=[(t+x0+a+.1,'whoosh',-17) for a,*_ in DES[nome]]+[(t+x0+a+.2,'ouro',-21) for a,*_ in DES[nome]]; x0+=du+.6
            c['itens']=it
        c['de']=ini; c['dur']=fim-ini+sob; c['d']=fim-ini; outc.append(c); T0=t+c['st0']
        if c['tipo']=='Video' and c['src']=='algo': AUD.append(dict(video='algo',t=(f0+ini)/FPS,fim=t+L))
        # som de cada coisa
        ty=c['tipo']; nb=c['b']
        if i and c['ent']!='corta': SFX.append((T0-.12,'whoosh',-13 if ty!='Cheia' else -14))
        if ty in('Cheia','Quadro','VideoCheio','Recorte'): SFX.append((T0+.03,'foto',-13))
        if ty=='Arte': SFX+=[(T0+c['h']/FPS-.5,'whoosh',-9),(T0+c['h']/FPS,'impacto',-6 if not c.get('rap') else -10)]
        if ty in('Numero','Recorte','Logo'): SFX.append((T0+(.28 if ty=='Logo' else 0 if ty=='Numero' else .1),'impacto',-9))
        if ty in('Multi','Trio','Artes','Pilha','Giro'): SFX+=[(T0+x/FPS,'foto',-14) for x in (sorted(nb+[(p+q)/2 for p,q in zip(nb,nb[1:])]) if ty in('Multi','Artes') else nb)[:len(c.get('fotos',c.get('lista',[])))]]
        if ty=='Rolo': SFX+=[(T0+x/FPS,'click',-14) for x in nb]+[(T0,'projetor',-20)]
        if ty=='Dilema': SFX+=[(T0+c['t2']/FPS,'impacto',-5)]
        if ty=='DaPlay': SFX+=[(T0+c['clique']/FPS,'click',-3),(T0+c['clique']/FPS+.02,'impacto',-12)]
        if ty in('Frase',): SFX+=[(T0+l['t']/FPS,'impacto',-8) for l in c['linhas'] if l.get('g')]
        if ty=='Capa': SFX+=[(T0,'impacto',-4),(T0+.3,'ouro',-9)]
        if ty in('Logo','Capa'): SFX.append((T0+.4,'ouro',-12))
    for x in tx: x['de']=max(0,round(x['a']*FPS)-2); x['ate']=round(x['b']*FPS); SFX.append((t+x['a'],'click2',-15)); [x.pop(q) for q in('a','b','_a')]
    if b['id']=='batismo': SFX.append((t+n0+3.3,'agua',-9))
    OUT.append(dict(id=b['id'],cor=b['cor'],ini=f0,fim=f1,cenas=outc,textos=tx,passa=b['passa'],pf=[p for c in outc for p in c.get('fotos',[])][:7]))
    AUD.append(dict(narr=b['narr'],id=b['id'],t=round(t+n0,3),ini=t,ref=t+k*bt,fim=t+L,c=m['c'],resp=b['resp'],dep=dep))
    SFX.append((t-.35,'whoosh',-6)); SFX.append((t-.02,'impacto',-7))
    if b['id'] in('abertura','final','olimp','help','dance','vigilia'): SFX.append((t+k*bt-2.9,'riser',-15))
    if b['id']!='ide': SFX.append((t+k*bt,'impacto',-8))
    print(b['id'],'ini',round(t,2),'narr+',round(n0,2),'refrao',round(t+k*bt,2),'fim',round(t+L,2),'| seg',round(m['c']-k*bt,2),'->',round(m['c']-k*bt+L,2)); t+=L
json.dump(dict(fps=FPS,total=round(t*FPS),intro=round(INTRO*FPS),saltos=SALTOS,blocos=OUT),open(P+'rt/linha.json','w'),ensure_ascii=False)
json.dump(dict(aud=AUD,sfx=sorted(SFX),dur=t),open(P+'audio.json','w'),ensure_ascii=False)
us=set(p for b in OUT for c in b['cenas'] for p in c.get('fotos',[])+([c['foto']] if c.get('foto') else [])); print('total',round(t,1),'s; fotos usadas',len(us),'de',len(FT),'faltando',[p for p in us if p not in FT]); 
print('nao usadas:',' '.join(p+':'+FT[p]['p'][1 if FT[p]['p'][0]=='EVENTOS' else 0][:9] for p in FT if p not in us))
