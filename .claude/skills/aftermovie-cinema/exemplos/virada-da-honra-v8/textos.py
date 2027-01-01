# Letra ATRAS da pessoa (parede livre). Reta e parada na tela. A letra da FRENTE mora no Remotion.
def ev(a,b,x,y,w,linhas,modo='luz',**k): return dict(a=a,b=b,x=x,y=y,w=w,linhas=[(t,e,ti) for t,e,ti in linhas],modo=modo,**k)
TI=dict(modo='tinta',tinta=(.20,.062,.020),op=.94,desf=.8)
OV=(20.10,20.66)
EV=[
 ev(9.75,10.92,1085,210,640,[('A ÚLTIMA','fina',9.75),('NOITE','forte',10.0),('DO ANO','fina',10.3)],**TI),
 ev(19.90,22.94,1120,292,700,[('OUVIR','fina',OV[0]),('A TUA VOZ','forte',OV[1])],mat='parede',parede=[(1100,250,1870,450),(1000,60,1400,240),(40,60,260,330)],gente=[(330,110,700,1000),(780,760,1560,1060),(1000,560,1500,760)],**TI),
]
