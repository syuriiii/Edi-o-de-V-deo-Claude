# Onde cada palavra mora. x,y,w em 1920x1080; t = segundo em que a palavra e falada (ou a batida). fina = linha leve; forte = linha pesada.
B=.78; D=56.7; G=.7795; g=lambda n:D+n*G
def ev(a,b,x,y,w,linhas,modo='luz',**k): return dict(a=a,b=b,x=x,y=y,w=w,linhas=[(t,e,ti) for t,e,ti in linhas],modo=modo,**k)
MO=lambda t0,t1,x,y,w,pal,**k: ev(t0,t1,x,y,w,[('HONRAR É','fina',t0-.25),(pal,'forte',t0+.02)],**k)
MULHER=dict(mat='parede',parede=[(20,60,480,520)],gente=[(760,100,1100,900)])
EV=[
 ev(6.60,7.02, 70,150,560,[('QUEM','forte',6.60),('FOI QUE','fina',6.70)],mat='parede',parede=[(20,60,620,300)],gente=[(760,300,960,700)],alvo=.5,op=.9,foco=(900,300,1100)),
 ev(7.02,7.40, 60,190,540,[('VOCÊ','forte',7.08)],alvo=.42,op=.85,foco=(860,450,520)),
 ev(7.40,8.58, 60,190,620,[('HONROU?','forte',7.40)],mat='parede',parede=[(0,40,560,480)],gente=[(1080,300,1500,800),(760,120,960,560),(300,560,1000,900)],desf=2.6,alvo=.8,op=.8,tex=.6),
 ev(10.14,11.70,1130,130,700,[('A ÚLTIMA','fina',10.14),('NOITE','forte',10.53),('DO ANO','fina',10.92)],mat='parede',parede=[(1100,60,1900,620)],gente=[(480,120,860,480)]),
 ev(19.80,21.99,330,120,1260,[('OUVIR','fina',19.94),('A TUA VOZ','forte',20.62)],mat='png',alvo=.62,foco=(960,430,1000)),
 ev(22.00,24.18, 60,150,540,[('FAZER A TUA','fina',22.0),('VONTADE','forte',22.88)],alvo=.75,**MULHER),
 ev(29.00,31.00,700,165,520,[('SILÓ','forte',29.0)],mat='ceu',ceu=(.30,.46),modo='tinta',tinta=(.05,.12,.2),op=.88,desf=1.,my=110),
 ev(48.92,49.65,840,190,980,[('SAMUEL','forte',48.95)],modo='tinta',mat='parede',parede=[(1000,130,1900,420)],gente=[(300,200,700,800)],tinta=(.04,.10,.18),op=.78,desf=1.4),
 MO(g(2),g(3), 60,185,520,'OUVIR',**MULHER), MO(g(3),g(4),60,64,490,'SE CURVAR',mat='parede',parede=[(20,20,680,260)],gente=[(900,60,1500,900),(260,420,560,900)]),
 MO(g(4),g(5),60,48,470,'ABRAÇAR',mat='parede',parede=[(20,20,560,220),(1450,20,1900,200)],gente=[(760,60,1300,900)],desf=.8), MO(g(5),g(6),60,200,470,'ADORAR',**MULHER),
 ev(g(6),62.94,1190,150,650,[('DEUS','forte',g(6)),('PRIMEIRO','fina',g(6.5))],mat='parede',parede=[(1100,60,1900,620)],gente=[(480,120,860,480)]),
]
