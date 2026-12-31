# Letra ATRAS da pessoa (parede ou ceu livres). Reta e parada na tela. A letra da FRENTE mora no Remotion (frases.ts).
# x,y,w em 1920x1080, dentro da margem de 110; t = segundo em que a palavra e falada (ou a batida). fina = linha leve; forte = linha pesada.
def ev(a,b,x,y,w,linhas,modo='luz',**k): return dict(a=a,b=b,x=x,y=y,w=w,linhas=[(t,e,ti) for t,e,ti in linhas],modo=modo,**k)
EV=[
 ev(10.14,11.70,1150,180,660,[('A ÚLTIMA','fina',10.14),('NOITE','forte',10.53),('DO ANO','fina',10.92)],modo='tinta',tinta=(.20,.062,.020),op=.94,desf=.8,mat='parede',parede=[(1100,60,1900,620)],gente=[(480,120,860,480)]),
 ev(19.80,21.99,210,84,1500,[('OUVIR','fina',19.94),('A TUA VOZ','forte',20.62)],mat='png',modo='tinta',tinta=(.20,.062,.020),op=.94,desf=.8),
 ev(29.00,31.00,680,192,560,[('SILÓ','forte',29.0)],mat='ceu',ceu=(.30,.46),modo='tinta',tinta=(.05,.12,.2),op=.88,desf=1.),
 ev(48.92,49.65,900,200,910,[('SAMUEL','forte',48.95)],modo='tinta',mat='parede',parede=[(1000,130,1900,420)],gente=[(300,200,700,800)],tinta=(.04,.10,.18),op=.80,desf=1.2),
]
