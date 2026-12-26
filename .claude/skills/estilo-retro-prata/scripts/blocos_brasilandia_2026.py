# EXEMPLO: Retro 2026 da FJU Brasilandia (roteiro completo). Para um video novo comece por blocos_modelo.py e copie daqui as cenas que servirem.
# lido pelo linha.py: usa bl(), S(), T(), fs(), FT, W que ja existem la
D=dict(enumerate([10.72,14.0,13.36,18.96,14.4,12.72,10.64,9.92,10.72,14.24,8.64,11.5,11.27,16.0,14.4,12.55,16.0,17.95]))   # duracao falada de cada narracao
MIX=fs('1pNs9T 1kU1Xv 1mFmjJ 1bF4u1 19uAi4 17KNOQ 11ISxu 1O1gDX 1cQ6se 1MPNoJ 1unjFp 1_HA2W 1fUbIg 1QbmTJ 1xK0TN 1rrvfT 1w0T4P 1i273T 1lhFce 1xtzjn 1k7g3L 1O9570 1jomzE 1bY7Rs 1TtGBD 1ocGAF 10qif6 1vvxjH 1THW3K 1h16bq 1FVrcS 1yEkl6 1xdQ3B 1WfbM7 144vDa 1lgP2G 1FUPBd 1LnTj7 1YLbEI 11Dsbl 1l9NpY 1gOzYe')
TODAS=MIX+[k for k in FT if k not in MIX and not any(x in FT[k]['p'][0] for x in('INTELL','CONSAG','GODLLY','MISSION'))]
embaralha(TODAS)
FOLGA.update(god=1.15,missao=1.0); INTEIRO+=['god','missao']   # a voz da musica entra inteira no refrao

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
bl('god',16,'god',16,'circ',[
 S('i','Recorte',foto='1svIgZ',txt='GODLLYWOOD',s=198,y=50,dyf=245,foco='50% 40%',ini='n0'),S(2.0,'Cheia','dir',foto='1bAIb5',foco='50% 45%'),S(3.0,'Cheia','cima',foto='1LGicj',foco='50% 45%'),S(4.35,'Quadro','diag',foto='1blHB6',foco='50% 50%',inteira=1),
 S(6.05,'Cheia','longe',foto='1H9kBT',foco='50% 50%'),S(8.45,'Frase','circ',cor='god',linhas=[dict(x='o que quase ninguém vê:',s=84,t='s2'),dict(x='O INTERIOR',g=1,s=250,t='n8.82',modo='soca')]),
 S(9.6,'Cheia','abre',foto='1Y5YV0',foco='50% 45%'),S(11.88,'Trio','cima',fotos=fs('1DA_zd 1KgPzm'),focos=['50% 45%','82% 45%']),S(13.85,'Cheia','esq',foto='1svIgZ',foco='50% 45%'),
 S('r0','Quadro','corta',foto='godA',foco='50% 50%',inteira=1),S('r6','Quadro','diag',foto='godB',foco='50% 50%',inteira=1),S('r10','Rolo','esq',fotos=fs('1blHB6 1Y5YV0 1LGicj 1H9kBT 1bAIb5 1KgPzm'))],
 [T(2.08,2.95,'VAN CHEIA',None,'be',170),T(3.05,4.3,'CHUVA NA JANELA',None,'b',140),T(6.75,8.4,'CUIDAR DE SI','elas foram','b',150),T(9.8,11.75,'NÃO NASCE PRONTA','mulher de Deus','b',130),T(12.1,13.75,'SE CONSTRÓI','todo dia, ela','b',170),T(14.0,16.0,'MAIS LEVE','juntas, fica bem','b',180)])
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
bl('missao',17,'ouro',28,'queima',[
 S('i','Cheia',foto='misB',foco='50% 36%'),S(2.36,'Video','circ',src='felipe',w=552,h=750,ini=1890,lados=fs('misA misB')),S(3.96,'Cheia','diag',foto='misA',foco='50% 50%'),
 S(7.3,'Frase','longe',cor='ouro',linhas=[dict(x='a história deles ganhou um',s=84,t='s4'),dict(x='NOVO',g=1,s=250,t='n8.78',modo='soca',ouro=1),dict(x='CAPÍTULO',g=1,s=250,t='n9.08',modo='soca',ouro=1)]),
 S(9.8,'Recorte','abre',foto='misB',txt='MISSIONÁRIOS',s=165,y=60,peq='Adilson e Edina são obreiros',dyf=190,foco='50% 30%',ini='n12.12',ouro=1),S(13.2,'Logo','circ',n='ide',w=1120,cor='ouro',modo='longe'),S(15.4,'Cheia','cima',foto='misA',foco='50% 50%'),
 S('r0','Quadro','corta',foto='misB',foco='50% 50%',inteira=1),S('r8','Quadro','diag',foto='misA',foco='50% 50%',inteira=1),
 S('r16','Frase','circ',cor='ouro',linhas=[dict(x='ADILSON E EDINA',g=1,s=170,t='s3',ouro=1),dict(x='obreiros missionários',s=96,t='s14')])],
 [T(.3,2.3,'ADILSON E EDINA','lembra deles?','b',140),T(2.5,3.9,'AGRADECEU','o pastor Felipe','b',150),T(4.2,7.1,'ATÉ O ALTAR','ajudaram um jovem a chegar','b',150),T(15.9,18.0,'MAIS LONGE','agora leva o Ide ainda','b',160)])
bl('final',13,'azul',16,'ouro',[
 S('i','Parede',fotos=TODAS,cor='azul',cols=9,rows=7),S(2.18,'Logo','corta',n='ide',w=1150,cor='azul',modo='longe'),S(4.82,'Cheia','circ',foto='1TtGBD',foco='50% 45%'),S(6.3,'Cheia','diag',foto='1xdQ3B',foco='50% 50%'),S(8.06,'Frase','cima',cor='ouro',linhas=[dict(x='e segura a',s=100,t='s2'),dict(x='ANSIEDADE',g=1,s=250,t='n8.84')]),
 S(9.6,'Frase','corta',cor='ouro',linhas=[dict(x='2027',g=1,s=500,t='n9.78',modo='soca',ouro=1)]),S(10.72,'Frase','longe',cor='ouro',linhas=[dict(x='será o ano do',s=100,t='s2'),dict(x='JUBILEU',g=1,s=330,t='n11.62',ouro=1)]),S(12.25,'Parede','abre',fotos=TODAS[::-1],cols=9,rows=7,cor='azul',giro=-1),
 *[S(f'r{i*2}','Cheia',e,foto=k,foco=fo) for i,(k,e,fo) in enumerate((('1pNs9T','corta','50% 40%'),('1_HA2W','esq','50% 45%'),('1fUbIg','dir','50% 45%'),('1bF4u1','cima','50% 40%'),('19uAi4','longe','50% 55%'),('10Xh0R','diag','50% 50%'),('1lgP2G','esq','50% 45%'),('1MPNoJ','circ','50% 0%')))],
 S('r16','Frase','corta',cor='azul',linhas=[dict(x='AGRADECEMOS A DEUS',g=1,s=140,t='s3'),dict(x='por nos sustentar até aqui',s=84,t='s14')]),
 S('r24','Frase','circ',cor='ouro',linhas=[dict(x='2027 será o',s=84,t='s3'),dict(x='ANO DO JUBILEU',g=1,s=180,t='s7',ouro=1),dict(x='e a FJU estará cumprindo o Ide neste próximo ano',s=62,t='s20')]),
 S('r36','Capa','corta')],
 [T(0.0,.85,'UM ANO',None,'c',300),T(.92,2.15,'HISTÓRIAS','muitas','c',240),T(4.95,8.0,'BRASILÂNDIA','obrigado por fazer parte da FJU','be',160),T(12.7,16.1,'CUMPRINDO O IDE','a FJU vai estar','c',190)],fimr=50)

# quem cumpriu o Ide: id, nome, estado grande, UF no mapa, zoom, tamanho
INFO=[('cinthya','Cinthya','MARANHÃO','MA',1.35,104),('cristopher','Cristopher','BAHIA','BA',1.55,130),('bianca','Bianca','ESPÍRITO SANTO','ES',1.9,84),('mateus','Mateus','RIO DE JANEIRO','RJ',2.1,84),('samuel','Samuel','GOIÁS','GO',1.8,130),('elizabeth','Elizabeth','MATO GROSSO','MT',1.5,96),('renato','Renato','RONDÔNIA','RO',1.35,112),('felipe','Felipe','RORAIMA','RR',1.15,116),('thiago','Thiago','CUMPRINDO O IDE','',1,96)]
TAGS=dict(zip([i[0] for i in INFO],['Maranhão','Bahia','Espírito Santo','Rio de Janeiro','Goiás','Mato Grosso','Rondônia','Roraima','Cumprindo o Ide']))
CORTA_FIM=dict(cristopher=14,renato=12)  # quadros a menos na saida da janela (pessoa parada no fim)
REFRAO=dict(consag=32,god=38,missao=54)                   # tempos ate o refrao, quando o calculo automatico nao serve
