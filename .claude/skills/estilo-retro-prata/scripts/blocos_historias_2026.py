# RETRO FJU 2026 (versao com mini historias)
import os
VIS=[k for k in FT if k not in('xeecca','x744ef')]
MIX=fs('x0c3a8 x699d4 x41453 xc1ddf xfe586 x138ec xcad05 x3ceb1 x1eca5 x18776 xd3266 x3666d xf48f8 x5aebd xb7bfc x8e1bb x58c9c x81eeb x9bcde x40edc x4ee8e x21f22 xec6ca xf8758 xbc62b x76253 xf4a44 x472d3 x49c08 x34d9b x24d55 x283ce xf2d52 xa0d0d x9cdb0 x0d61c')
TODAS=MIX+[k for k in VIS if k not in MIX]
RUA=fs('xa816f x19361 x24687 xc711c x44d04 x57954 xe2006 x8a837 x61d5a xe1c6d')
def H(a,src,m,linhas,ent='corta',**k): return S(a,'Historia',ent,src=src,m=m,linhas=linhas,**k)
def X(x,t,ate,s=110,px=50,py=50,**k): return dict(x=x,t=f'n{t}',ate=f'n{ate}',s=s,px=px,py=py,**k)
REFRAO.update(danca=30,ajuda=40); ADI={'ajuda':.5}   # musicas do cliente: entrada cantada antes da narracao
def A_(n,modo,h,**k): return S(round(h-.62,2),'Arte','corta',n=n,modo=modo,h=f'n{h}',h_=h,sobre=1,**k)

bl('abertura',0,'azul',8,'queima',[
 S('i','Meses',fotos=fs('x59eb5 x8a837 x9419f xb4a4f x41453 x44d04 x699d4 xedf72 xc1ddf x3666d xb7671 x30544'),sons=[('s2','projetor',-9)]),
 S(1.16,'Parede','longe',fotos=TODAS,cor='azul',cols=9,rows=7),S(2.75,'Corredor','diag',fotos=MIX[:16]),
 S(5.72,'Frase','corta',linhas=[dict(x='2026',g=1,s=470,t='n5.76',modo='soca')]),S(7.1,'Frase','circ',cor='ouro',linhas=[dict(x='o ano do',s=110,t='s2'),dict(x='ÍDE',g=1,s=460,t='n7.2',modo='soca',ouro=1)]),
 S(8.42,'Logo','corta',n='fju',w=1050,img='a/fundo_azul.jpg'),S(9.52,'Rolo','diag',fotos=MIX[6:16]),S(10.9,'DaPlay','play',clique=12.5),
 S('r0','Artes','corta',rap=4.7,lista=['luau','esporte','dance','help','sunset','heranca','esporte2','encontro_t','luau27','encontro2','f/x24d55.jpg','f/x4ee8e.jpg']),S('r4','Titulo','corta',sons=[('s0','impacto',-5),('s12','grave',-7)])],
 [T(1.3,2.7,'ROSTOS','milhares de','c',250),T(3.5,5.65,'UMA FOTO SÓ','não cabem em','c',190),T(9.6,10.85,'PAROU','e ninguém','b',190),T(10.95,12.1,'SEGURA AÍ',None,'b',130,semSombra=True)],ris=1)

bl('luau',1,'luau',16,'onda',[
 H('i','luauA','luau',[X('toda onda passa',.1,1.5,150,66,70),X('a moda passa',1.75,3.05,140,66,70),X('a curtida passa',3.3,4.6,140,66,70)],
   likes=[dict(x=x,t=f'n{t}',dx=dx,dy=dy) for x,t,dx,dy in(('1.204',.3,7,-19),('+ 87',.9,20,-22),('3.590',1.6,31,-9),('+ 212',2.2,12,-12),('8.022',2.9,24,-20),('12 mil',3.4,33,-17))],sons=[('s0','mar',-7)]),
 H(4.62,'luauB','luau',[X('mas teve uma onda...',4.75,6.7,120,62,16),X('que veio pra ficar',6.95,8.3,150,55,16)],ini='s8',vel=1.15,z1=1.14,ox=62,sons=[('n5.2','mar',-3),('n7.6','agua',-7)]),
 A_('luau','persiana',8.52),
 S(11.55,'Cheia','diag',foto='xec6ca'),S(12.6,'Cheia','dir',foto='x24d55'),S(14.1,'Cheia','cima',foto='x9560a'),
 S(15.1,'Numero','circ',alvo=160,suf=' MIL',s=400,peq='mais de',baixo='jovens no Brasil inteiro',foto='xec6ca',cont=26),
 S(18.0,'Rolo','dir',fotos=fs('x1eca5 x8e1bb x0f1d0 x88de9 x1fdda')),
 S(20.05,'Recorte','abre',foto='x0c3a8',txt='A PALAVRA DE DEUS',s=200,y=80,larg=1640,topo=-58,foco='50% 50%',peq='o que não passa nunca:',ouro=1),
 S('r0','Multi','corta',n='luau',fotos=fs('x0c3a8 x1fdda x1eca5 x24d55 x8e1bb x0f1d0 xec6ca x88de9')),S('r8','Trio','diag',fotos=fs('x59eb5 x0c3a8 x0f966'),focos=['50% 40%','50% 60%','30% 60%'])],
 [T(11.62,12.55,'JANEIRO','10 de','be',190),T(12.65,14.0,'TEMPLO DE SALOMÃO','Esplanada do','b',118),T(14.12,15.0,'LOTADA',None,'be',220),T(18.2,19.95,'NÃO PASSA','descobrindo o que','b',190)])

bl('esporte1',2,'olimp',16,'hq',[
 H('i','espA','esp',[X('O ADVERSÁRIO MAIS DIFÍCIL',.05,3.05,88,33,90,rot=-2),X('TINHA O MESMO ROSTO',3.2,4.65,92,66,90,rot=2),X('O MESMO MEDO',4.8,5.8,104,50,90,rot=-2)],vel=.85,z1=1.16,oy=30,sons=[('s0','grave',-6),('n3.6','coracao',-6)]),
 S(5.85,'Olhos','corta',linhas=[X('E SÓ CAI QUANDO VOCÊ DECIDE',6.3,8.0,92,50,88,rot=-2)],sons=[('s0','impacto',-7),('s8','coracao',-4)]),
 H(8.0,'espB','esp',[X('SE DOMINAR!',8.2,9.25,190,64,84,g=1,rot=-5)],ini='s0',vel=1.0,z0=1.12,z1=1.02,sons=[('s1','impacto',-3),('s2','grave',-5)]),
 A_('esporte','fatias',9.34),
 S(10.95,'Video','dir',src='corrida',w=576,h=1024,ini='s150',lados=fs('xfdbf6 x7ebac x472d3 x43123')),
 S(12.35,'Numero','circ',alvo=1500,s=430,peq='mais de',baixo='atletas',foto='x41453',cont=20),S(14.1,'Cheia','dir',foto='x41453',foco='50% 50%'),S(14.9,'Trio','cima',fotos=fs('x6fdd9 x19868 xf0db0')),
 S(16.2,'Cheia','diag',foto='x2b521',foco='50% 50%'),S(17.9,'Recorte','corta',foto='xcda46',txt='3º LUGAR',s=300,y=60,foco='50% 60%',ouro=1,peq='pódio do Bloco Norte:'),
 S('r0','Multi','corta',n='esporte',fotos=fs('xcad05 x2b521 x41453 xae0b6 x472d3 xfdbf6 x9521b xb9413')),S('r8','Rolo','diag',fotos=fs('xcad05 x2b521 xae0b6 xda774 x05ed3'))],
 [T(11.0,12.3,'OLÍMPICO','maio, no Centro','b',150),T(14.15,14.85,'8 REGIÕES',None,'b',170),T(14.95,16.1,'JIU-JÍTSU','do vôlei ao','b',190),T(16.35,17.85,'BLOCO NORTE','e o','b',170)],ris=1)

bl('danca',3,'dance',12,'cortina',[
 H('i','danA','dan',[X('VEJAM SÓ QUEM CHEGOU!',-2.58,.1,102,48,13),X('O PALCO',.35,1.25,170,50,14),X('A PLATEIA',1.4,2.15,170,50,14),X('OS APLAUSOS',2.3,3.1,170,50,14)],som='t',vel=.84,z0=1.0,z1=1.05,oy=90,sons=[('s0','galera',-13)]),
 H(3.2,'danB','dan',[X('SÓ NÃO TINHA PAZ',3.6,4.7,128,48,13),X('A VAIDADE ENCHE A CASA',4.9,6.95,96,48,13),X('E ESVAZIA A ALMA',7.1,8.6,128,48,13)],ent='corta',som='t',vel=.86,z0=1.0,z1=1.14,oy=70,sons=[('s0','luz',-4),('n7.7','grave',-6)]),
 A_('dance','cubos',9.02),
 S(10.45,'Cheia','diag',foto='xf8758',foco='50% 55%',fixo=('be',150)),S(12.3,'Numero','longe',alvo=15,suf=' MIL',s=460,peq='mais ou menos',baixo='jovens',foto='x18776',cont=14),
 S(13.45,'Quadro','dir',foto='x18776',inteira=1,fixo=('be',104)),S(15.05,'Cheia','cima',foto='x58c9c',foco='50% 45%'),S(16.25,'Frase','circ',img='a/dance_bg.jpg',cor='dance',linhas=[dict(x='ENTRE VERDADES',g=1,s=170,t='n16.36'),dict(x='E VAIDADES',g=1,s=220,t='n17.1',ouro=1)]),
 S(17.8,'Cheia','esq',foto='xde775',foco='50% 50%'),S(18.75,'Recorte','abre',foto='x699d4',txt='VICE-CAMPEÃO',s=210,y=70,foco='50% 60%',ouro=1,peq='troféu de',sons=[('s4','galera',-7)]),
 S('r0','Quadro','corta',foto='x699d4',foco='50% 50%',inteira=1),S('r4','Video','giro',src='ensaio',w=464,h=832,ini='s0',lados=fs('x18776 x283ce xf8758 x58c9c')),S('r8','Trio','diag',fotos=fs('xd1536 xc4e81 xacbba'),focos=['50% 60%','50% 30%','50% 50%'])],
 [T(10.55,12.25,'IBIRAPUERA','julho, no Ginásio do','be',165),T(13.6,14.95,'COMPANHIAS','12','b',190),T(15.15,16.2,'HISTÓRIA','e foi com essa','b',180),T(17.85,18.7,'BLOCO NORTE','e o','b',165)],ris=1)

bl('ajuda',4,'help',12,'portao',[
 H('i','helA','hel',[X('o que tem de errado em mim?',-5.42,-2.85,84,50,15),X('porque eu não sou perfeito assim',-2.7,-.15,78,50,15)],som='t',vel=.9,z0=1.62,z1=1.74,ox=60,oy=66,sons=[('s0','relogio',-8)]),
 H(-.05,'helA','hel',[X('todo brinquedo igual',.35,3.5,90,33,17)],som='t',z0=1.0,z1=1.06,sons=[('s0','relogio',-6)]),
 H(3.55,'helC','hel',[X('diferente?',3.75,4.85,96,72,24),X('DESCARTE',5.0,6.5,128,71,27,carimbo='r')],som='t',vel=1.2,z1=1.05,sons=[('s0','impacto',-9),('n5.2','impacto',-3),('n5.0','relogio',-9)]),
 H(6.55,'helB','hel',[X('até que o Artesão...',6.8,8.9,72,64,11),X('VALIOSO',10.35,11.1,128,78,38,carimbo='v',rot=-6)],ent='corta',vel=1.0,z0=1.12,z1=1.0,ox=45,oy=35,sons=[('s0','feixe',-5),('n9.3','ouro',-6),('n10.55','impacto',-4)]),
 A_('help','cubos',11.66),
 S(12.55,'Cheia','cima',foto='xd3266'),S(13.4,'Cheia','diag',foto='x5fec1',foco='50% 50%'),S(14.6,'Dilema','corta',t1=15.4,t2=16.9,img='a/help_bg.jpg'),
 S(18.0,'Recorte','corta',foto='xc1ddf',txt='VOCÊ É ÚNICO',s=215,y=70,foco='50% 50%'),S(19.25,'Cheia','esq',foto='x81eeb'),
 S(20.7,'Numero','circ',alvo=300,suf=' MIL',s=400,peq='mais de',baixo='pessoas no Brasil e no mundo',foto='xd3266',cont=26),S(23.55,'Cheia','longe',foto='x630c3',foco='50% 50%'),
 S('r0','Multi','corta',n='help',fotos=fs('x81eeb xc1ddf x5fec1 xf2d52 x456a9 x6c8b4 xbc62b x630c3')),S('r8','Pilha','diag',fotos=fs('xf2d52 xc456c xbc62b x09dc1'))],
 [T(12.6,13.35,'SETEMBRO',None,'be',180),T(13.45,14.55,'ANHEMBI','Distrito','b',200),T(19.3,20.6,'SEM IGUAL','você é','be',190),T(23.65,25.3,'DA VIDA','em defesa','b',210)],ris=1)

bl('porsol',5,'sunset',16,'aquarela',[
 H('i','sunA','sun',[X('novo país, novo idioma',.4,2.95,120,50,87),X('amar também é assim',4.0,5.6,130,50,87)],som='b',vel=.86,z1=1.1,sons=[('s0','reverso',-10)]),
 H(5.7,'sunB','sun',[X('ninguém nasce fluente',5.85,7.45,130,50,87)],ent='circ',som='b',z1=1.08,sons=[('s2','feixe',-8)]),
 A_('sunset','aneis',7.72),
 S(9.1,'Cheia','diag',foto='xb79d6',foco='50% 55%'),S(10.3,'Cheia','dir',foto='xbf0da',foco='50% 30%'),S(11.05,'Cheia','cima',foto='x9bcde',foco='50% 55%'),S(12.45,'Cheia','circ',foto='xfe586'),
 S(13.95,'Cheia','esq',foto='x76253'),S(14.85,'Cheia','dir',foto='x87729'),S(16.3,'Pilha','cima',fotos=fs('x8e6f1 xa0d0d x526bb')),
 S(17.95,'Recorte','abre',foto='x3666d',txt='DEVAGAR',s=300,y=70,foco='50% 60%',peq='o sol indo embora'),
 S('r0','Multi','corta',n='sunset',fotos=fs('xa0d0d xfe586 x43298 x76253 xbf0da x9bcde x0f045 x526bb')),S('r8','Rolo','diag',fotos=fs('x3666d x43298 x0f045 x8e6f1 xb79d6'))],
 [T(9.2,10.25,'EDIÇÃO','a primeira','be',200),T(10.35,11.0,'OUTUBRO',None,'be',190),T(11.1,12.4,'VILLA-LOBOS','no Parque','b',165),T(12.55,13.9,'BANDA FJU','teve','be',180),T(14.0,14.8,'KARAOKÊ',None,'be',200),T(14.9,16.2,'NAMORO BLINDADO','quiz do','b',130),T(16.4,17.6,'SINCERA','conversa','b',190)])

# FJU NIGHTS do ano (cenas e artes dos videos oficiais do canal da Forca Jovem Universal)
VC=lambda a,src,ent='corta',**k:S(a,'VideoCheio',ent,src=src,**k)
bl('night',12,'vigilia',16,'apaga',[
 VC('i','nCid',sons=[('s0','grave',-8)]),VC(1.72,'nGal',sons=[('s0','luz',-3),('s1','galera',-5)]),VC(3.22,'nNor'),VC(4.5,'nNig',sons=[('s1','impacto',-5)]),
 VC(5.78,'nBol','circ',sons=[('s50','agua',-9)]),VC(7.78,'nAmi','corta'),VC(8.72,'nCer','corta',sons=[('s4','feixe',-10)]),
 VC(10.3,'n3','diag',sons=[('s20','impacto',-3),('s20','feixe',-5)]),VC(12.1,'nAjo','corta'),
 VC(13.12,'nRet','corta',sons=[('s4','impacto',-4)]),VC(14.9,'nIr','corta',sons=[('s0','coracao',-6)]),VC(16.2,'nVol','corta',sons=[('s2','ouro',-9)]),
 VC(17.62,'nGer','circ',sons=[('s0','feixe',-6),('s2','impacto',-5)]),VC(19.6,'nPai','corta'),VC(21.08,'nMae','corta'),
 S(21.84,'Frase','corta',img='a/heranca_bg.jpg',cor='vigilia',linhas=[dict(x='e a última do ano',s=110,t='n22.0'),dict(x='DIRETO NA RAIZ',g=1,s=196,t='n23.75',modo='soca',ouro=1)],sons=[('s0','grave',-5),('n22.6','reverso',-6),('n23.8','grave',-3)]),
 VC('r0','nC1'),S('r4','Noites','corta',itens=[dict(n='noi1',m='FEVEREIRO'),dict(n='noi2',m='ABRIL'),dict(n='noi3',m='JUNHO'),dict(n='noi4',m='AGOSTO'),dict(n='heranca',m='NOVEMBRO')],sons=[('s70','impacto',-3),('s70','grave',-4)])],
 [T(.15,1.6,'DORMINDO','a cidade','be',170),T(1.95,3.15,'ACORDADA','e a FJU','be',170),T(4.6,5.7,'FJU NIGHT',None,'b',230),T(5.95,7.7,'FEVEREIRO','1ª do ano','te',110),T(10.45,12.0,'ABRIL','2ª do ano','te',110),T(12.2,13.05,'ESCOLHA','e uma','be',160),
  T(13.35,14.85,'JUNHO','3ª do ano','te',110),T(16.4,17.55,'PRA CASA','voltou','be',160),T(17.8,19.5,'AGOSTO','4ª do ano','te',110),T(19.75,21.75,'MESMA VIGÍLIA','pais e filhos na','be',140)],ris=1)

bl('heranca',6,'vigilia',16,'tinta',[
 H('i','herA','her',[X('A HERANÇA QUE NINGUÉM PEDIU',.1,1.8,78,50,88),X('VÍCIO',2.2,6.2,120,20,88),X('RAIVA',3.4,6.2,120,48,88,sang=1),X('MEDO',4.4,6.2,120,76,88)],som='b',vel=.8,z1=1.1,sons=[('s0','grave',-5),('n4.4','coracao',-5)]),
 H(6.35,'herB','her',[X('ATÉ QUE UMA GERAÇÃO DIZ',6.5,8.45,78,50,88),X('PARA EM MIM!',8.85,9.75,150,50,87,ouro=1)],som='b',vel=1.1,z0=1.12,z1=1.0,sons=[('s2','reverso',-6),('n8.9','impacto',-3),('n8.95','ouro',-6)]),
 A_('heranca','placa',9.9),
 S(11.4,'Cheia','diag',foto='x43c53',foco='50% 50%'),S(12.4,'Cheia','cima',foto='x34d9b',foco='50% 50%'),S(13.95,'Numero','circ',alvo=7,suf=' MIL',s=460,peq='mais de',baixo='pessoas',foto='x6d7b4',cont=12),
 S(15.6,'Numero','cima',alvo=146,s=460,peq='e na mesma noite',baixo='batismos',cont=24,img='a/fundo_batismo.jpg',cor='batismo',sons=[('s6','agua',-4)]),
 S(17.7,'Cheia','esq',foto='x2aa39',foco='50% 50%'),S(19.7,'Recorte','abre',foto='x138ec',txt='NOVO PAI',s=300,y=50,foco='50% 60%',ouro=1,peq='saiu com um'),
 S('r0','Multi','corta',n='heranca',fotos=fs('x43c53 xf48f8 x81b0f xb7671 x61116 x40edc x34d9b xf4a44')),S('r8','Giro','longe',fotos=fs('xf48f8 x61116 x40edc xf66b1'))],
 [T(11.45,12.35,'NOVEMBRO','13 de','be',180),T(12.5,13.85,'JOÃO DIAS','Catedral','b',190),T(17.8,19.5,'HERANÇA RUIM','quem chegou carregando uma','b',160)],ris=1)

bl('esporte2',7,'olimp',16,'pixel',[
 H('i','pixA','pix',[X('ROUND 2',.1,1.25,170,50,48),X('NOVEMBRO',1.4,2.2,120,50,48,c='#fff',c2='#2f6bff')],hud=1,z0=1.0,z1=1.04,sons=[('s0','apito',-6),('s6','galera',-6)]),
 A_('esporte2','cubos',2.62),
 S(4.85,'Numero','diag',alvo=6,suf=' MIL',s=460,peq='mais de',baixo='atletas e torcedores',foto='x4ee8e',cont=12),
 S(7.6,'Trio','cima',fotos=fs('xca011 x1361b x522f0'),focos=['50% 20%','50% 10%','50% 0%']),S(9.25,'Cheia','dir',foto='x0d61c',foco='50% 60%'),S(10.9,'Cheia','esq',foto='x87b05',foco='50% 40%'),S(11.8,'Cheia','longe',foto='x4ee8e',foco='50% 60%'),
 S('r0','Multi','corta',n='esporte2',fotos=fs('x5aebd x24c07 xcad05 x7d673 xced14 x74cab xdbfbf xea017')),S('r8','Video','giro',src='time',w=832,h=464,ini='s2',lados=[])],
 [T(7.75,9.2,'MASCOTE','cada região com o seu','b',190),T(9.35,10.85,'BANDEIRA','pra todo lado','b',190),T(11.0,11.75,'TORCIDA','e uma','b',200),T(11.95,13.6,'SILÊNCIO','que não sabe o que é','b',190)],ris=1)

bl('encontroj',8,'encontro',12,'caderno',[
 H('i','ejA','ej',[X('uma cadeira vazia',.1,1.4,120,48,14),X('um nome que você lembrou',1.6,3.35,104,48,14)],vel=.16,z0=1.0,z1=1.06,oy=80,sons=[('s0','paginas',-6)]),
 H(3.6,'ejA','ej',[X('Bora comigo?',3.75,5.9,78,29,12,msg=1,dig=30)],ini='s27',vel=1.75,z0=1.06,z1=1.0,oy=80,sons=[('n3.75','click',-6),('n4.75','ouro',-7),('n5.0','coracao',-9)]),
 A_('encontro_t','fatias',5.98),
 S(7.2,'Rolo','diag',fotos=fs('xe2006 x57954 x19361 xb4a4f x5537f x30544')),S(9.0,'Cheia','dir',foto='x3ceb1',foco='50% 60%'),S(10.25,'Cheia','cima',foto='x49c08',foco='50% 55%'),S(11.3,'Cheia','esq',foto='xb7bfc',foco='50% 60%'),
 S(13.6,'Artes','abre',rap=1.1,lista=['luau','esporte','dance','help','sunset','heranca','esporte2','luau27','encontro2','encontro_t','f/x24d55.jpg','f/x4ee8e.jpg']),S(15.35,'Pilha','cima',fotos=fs('xc711c x44d04 x61d5a')),S(16.65,'Recorte','circ',foto='xf4a44',txt='A VIDA MUDA',s=230,y=50,foco='50% 50%',ouro=1),
 S('r0','Multi','corta',n='encontro2',fotos=fs('x21f22 xa816f xedf72 x8a837 x5e951 xca92d x334cc x6b64f')),S('r8','Rolo','diag',fotos=fs('xeedc9 x24687 xe7554 xbb7ac x9419f xbf034 x96d82 xe1c6d'))],
 [T(7.35,8.95,'O ANO INTEIRO','foi assim','b',170),T(9.1,10.2,'GENTE NOVA','sempre','b',180),T(10.35,11.25,'BANDEIRA','levantada','b',180),T(11.6,13.5,'MAIS DE DEUS','querendo algo a','b',170),T(13.75,15.25,'O ANO','evento marca','c',230),T(15.5,16.6,'NO DIA A DIA','mas é','b',160)])

bl('passou',9,'ouro',12,'queima',[
 S('i','Parede',fotos=TODAS,cor='azul',cols=9,rows=7),
 S(1.65,'Passou','corta',fotos=TODAS[:34],vai='n3.9',linhas=[dict(peq='deixa eu te falar uma coisa',t='n1.9',ate='n3.4',sp=84),dict(x='PASSOU',peq='o que passou,',t='n3.5',tg='n4.6',ate='n5.5',s=250)],sons=[('n3.9','whoosh',-5),('n4.6','grave',-4)]),
 S(5.52,'Cheia','corta',foto='xcad05',foco='50% 50%'),
 S(6.8,'Passou','corta',fotos=TODAS[34:],vai='n6.9',cai=1,linhas=[dict(x='QUEDAS',peq='as',t='n6.86',ate='n8.05',s=250,modo='cai')],sons=[('n7.0','impacto',-6),('n7.0','grave',-6)]),
 S(8.05,'Segredo','corta',linhas=[X('aquilo que você fez',8.1,11.0,130,50,43),X('e ninguém sabe',9.5,11.0,130,50,58)],sons=[('s4','luz',-5),('n8.2','relogio',-9)]),
 S(11.0,'Rebobina','corta',fotos=TODAS,linhas=[dict(x='PRA TRÁS',peq='retrospectiva olha',t='n11.04',tg='n11.75',ate='n12.75',s=230)],sons=[('s0','projetor',-5),('s2','reverso',-5)]),
 S(12.75,'Hoje','corta',h='n16.1',linhas=[dict(x='PRA DEUS',peq='mas',t='n12.85',tg='n13.0',ate='n14.0',s=230,ouro=1),dict(x='VAI FAZER',peq='o que importa é o que você',t='n14.1',tg='n15.08',ate='n16.2',s=220,sp=84,py=42),dict(peq='a partir de',t='n15.6',ate='n16.2',sp=110,py=63),dict(x='HOJE',peq='a partir de',t='n16.14',tg='n16.18',s=430,sp=110,ouro=1,modo='soca')],sons=[('n12.9','feixe',-6),('n16.2','impacto',-2),('n16.2','grave',-4)]),
 S('r0','Cheia','corta',foto='xf48f8',foco='50% 40%'),S('r3','Trio','diag',fotos=fs('x04b87 xb7671 x9cdb0')),S('r6','Cheia','dir',foto='x81b0f',foco='50% 40%'),S('r9','Parede','longe',fotos=TODAS,cor='ouro',cols=7,rows=6)],
 [T(.1,1.6,'E TANTO','foi um ano','c',250),T(5.6,6.75,'VITÓRIAS','as','b',220,ouro=True)],ris=1)

w10=[a for a,b,c in W['10']]
g=lambda i,j:[f'n{a}' for a in w10[i:j]]
def L_(x,i,ate,s,py,**k): n=len(x.split()); return dict(x=x,t=f'n{w10[i]}',ts=g(i,i+n),ate=f'n{ate}',s=s,py=py,**k)
bl('verso',10,'ouro',8,'apaga',[
 S('i','Verso',T=dict(c='n6.06',m='n7.6',s='n12.85',p='n14.1',n='n16.95',q='n19.84',some='n20.6'),linhas=[
  L_('E não ensinará mais',0,3.15,118,40),L_('cada um a seu próximo,',4,3.15,118,52),
  L_('nem cada um a seu irmão,',9,5.95,118,42),L_('dizendo:',15,5.95,118,54),
  L_('CONHECEI',16,7.55,230,40,g=1,ouro=1),L_('AO SENHOR',17,7.55,230,61,g=1,ouro=1),
  L_('porque todos me conhecerão,',19,9.9,104,78),L_('desde o menor',23,12.8,110,71),L_('ATÉ AO MAIOR DELES,',26,12.8,130,84,g=1),
  L_('diz o Senhor.',30,14.05,120,50,ouro=1),
  L_('Porque lhes perdoarei',33,16.4,110,73),L_('A SUA MALDADE',36,16.4,190,87,g=1),
  L_('e nunca mais',39,19.05,130,38,esc=1),L_('ME LEMBRAREI',42,19.7,200,53,g=1,esc=1),L_('dos seus',44,20.7,120,36,esc=1)],
  sons=[('n0.1','impacto',-8),('n0.1','grave',-6),('n3.24','grave',-9),('n6.06','impacto',-2),('n6.1','feixe',-6),('n8.2','luz',-6),('n12.9','grave',-3),('n14.2','reverso',-6),('n15.7','impacto',-4),('n17.0','feixe',-5),('n19.84','impacto',-2),('n20.6','whoosh',-6),('n21.0','ouro',-8)])],
 [],fimr=8)

bl('vidanova',11,'azul',36,'luz',[
 S('i','Pagina','corta',linhas=[dict(x='tudo',t='s2',s=300,py=50,apaga='n0.5',dur=8)],sons=[('s2','letras',-8),('n0.5','whoosh',-7)]),
 S(2.65,'Rebobina','corta',fotos=TODAS[20:],linhas=[dict(x='RETROSPECTIVA',peq='então não vive só uma',t='n2.75',tg='n4.2',ate='n5.45',s=175)],sons=[('s0','projetor',-7)]),
 S(5.42,'Vida','corta',linhas=[dict(x='VIDA',peq='vive uma',t='n5.5',tg='n5.9',ate='n7.85',s=196,py=38,esq=1,ouro=1),dict(x='NOVA',t='n6.14',ate='n7.85',s=196,py=56,esq=1,ouro=1),dict(peq='com Deus',t='n6.88',ate='n7.85',sp=100,py=70,esq=1)],sons=[('s0','feixe',-4),('n6.14','impacto',-3)]),
 S(7.88,'Pagina','corta',linhas=[dict(x='a primeira página',t='n7.95',s=150,py=40,dur=16),dict(x='COMEÇA AGORA',t='n9.1',s=148,py=56,g=1,dur=16)],sons=[('s0','paginas',-3),('n9.1','letras',-6)]),
 S('r0','Cheia','corta',foto='x40edc',foco='50% 40%'),S('r2','Cheia','dir',foto='xc1ddf',foco='50% 40%'),S('r4','Cheia','cima',foto='xa816f'),S('r6','Cheia','diag',foto='x8e1bb',foco='50% 40%'),
 S('r8','Trio','corta',fotos=fs('x6fdd9 x81b0f x59eb5')),S('r12','Cheia','longe',foto='x24d55',foco='50% 70%'),S('r14','Cheia','esq',foto='xf66b1',foco='50% 45%'),
 S('r16','Final','corta',fotos=TODAS,h='s50',sons=[('s4','riser',-7),('s50','impacto',-2),('s50','grave',-3),('s60','ouro',-6)])],
 [],fimr=36)
