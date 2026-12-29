"""Exemplo próprio do impacto-pb em 9:16 (boxe, vídeos livres do Mixkit em public/demo/). Sintaxe, não receita. Rode na pasta remotion/ do projeto: grava demo.json"""
import json
def F(s,ini=0,**k): return {"src":f"demo/{s}.mp4","ini":ini,**k}
def L(*a): return [{"t":t,"at":q} for t,q in a]
C=lambda de,ate,f,*t,**k:{"de":de,"ate":ate,"fundo":f,"textos":list(t),**k}
B,W={"tipo":"preto"},{"tipo":"branco"}
r={"dur":15,"formato":"9:16","apaga":1.4,"direcao":{"tema":"cair e levantar","tom":"seco, de luta","ideia":"o branco é o chão: só aparece quando alguém manda parar e no fim"},"cenas":[
C(0,2.2,{"tipo":"midia",**F("c6",1,x=.36,escuro=.68,pb=.5)},{"linhas":[L(("todo",.5),("mundo",.75),("cai.",1.2))]}),
C(2.2,3.4,B,{"linhas":[L(("“desiste.”",2.45))]}),
C(3.4,4.8,W,{"linhas":[L(("“não",3.5),("é",3.65),("pra",3.8),("você.”",3.95))]}),
C(4.8,6.6,{"tipo":"midia",**F("c3",2,x=.42,escuro=.6,pb=.5)},{"linhas":[L(("cair",4.95),("não",5.15),("é",5.35))],"tam":"p","ate":5.6},{"linhas":[L(("O",5.6),("FIM",5.6))],"tam":"xg"},entra="estrobo-giro"),
C(6.6,8.2,{"tipo":"rajada","fotos":[F("c9",1,pb=.7),F("c13",5,x=.8,pb=.7),F("c25",1,x=.86,pb=.7),F("c3",8,x=.45,pb=.7),F("c9",6,pb=.7),F("c13",1,x=.7,pb=.7)]}),
C(8.2,10,{"tipo":"mosaico","itens":[F("c13",0,x=.8,at=8.2,c=[0,.5,.5,.5]),F("c9",3,at=8.5,c=[.5,.5,.5,.25]),F("c3",5,at=8.8,c=[.5,.75,.5,.25]),F("c25",3,x=.9,at=9.1,c=[.5,0,.5,.5]),F("c6",0,x=.36,at=9.4,c=[0,.25,.5,.25]),F("c9",7,at=9.7,c=[0,0,.5,.25])]},{"linhas":[L(("LEVANTA",8.2))],"tam":"g","sombra":True}),
C(10,11.4,B,{"linhas":[L(("DE",10.4),("NOVO",10.4))],"tam":62,"estouro":2}),
C(11.4,12.6,{"tipo":"midia",**F("c6",4,x=.36,escuro=.72,pb=.6)},{"linhas":[L(("ficar",11.5),("no",11.7),("chão",11.9),("é.",12.6))],"tam":"p"}),
C(12.6,15,W,{"linhas":[L(("ficar",12.6),("no",12.6),("chão",12.6),("é.",12.7))],"tam":"p"}),
],"sfx":[{"src":"demo/boom.wav","at":t,"vol":1} for t in (2.2,4.8,8.2,10.33,12.6)]}
json.dump({"roteiro":r},open("demo.json","w"),ensure_ascii=False)
