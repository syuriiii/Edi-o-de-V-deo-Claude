# Exemplo próprio do estilo ideia-literal (sintaxe, NÃO receita de ordem). Gera roteiros/ideia-exemplo.json
import json
M="luxo/"; P=M+"p0.webm"; F=[M+f"{n}.jpg" for n in "cam1 foto1 edit1 ny1 olho1 rio1 sala1 sp1 ted1 vo1".split()]
def T(tipo,p,x,y,t,**k): return dict(tipo=tipo,p=p,x=x,y=y,t=t,**k)
cenas=[
 dict(tipo="fala",recorte=P,ini=.2,estudio="vermelho",de=0,ate=.96,py=60,pz=.9,cam=[dict(t=0,z=1.25,y=120),dict(t=0,z=1.02,y=0,dur=.6)],
  objetos=[dict(tipo="dinheiro",t=.55)],
  textos=[T("serifa","você",110,130,.05,tam=96,frente=True),T("serifa","tá",150,225,.4,tam=96,frente=True),T("bloco","GASTANDO",540,150,.56,tam=560,estica=1.12,entra="cresce",cantos=True,contorno=True)]),
 dict(tipo="poster",entra="negativo",de=.96,ate=1.9,img=M+"edit1.jpg",numero="1000",tNumero=.96,forte="mil",tForte=1.0,bloco="REAIS",tBloco=1.18,laco="em vídeo",tLaco=1.42,miudo="todo mês, sem ninguém ver",lado="ORÇAMENTO"),
 dict(tipo="chao",entra="raio",de=1.9,ate=3.55,imgs=F,palavras=[dict(p="QUE",t=1.96,col=-1,lin=-1),dict(p="NINGUÉM",t=2.18,col=-1,lin=0,tam=300),dict(p="ASSISTE",t=2.42,col=-1,lin=1,tam=300)]),
 dict(tipo="fala",entra="recorte-negativo",recorte=P,ini=3.4,estudio="vermelho",de=3.55,ate=6.45,py=40,cam=[dict(t=3.55,z=1.0),dict(t=4.35,z=1.18,y=-60,dur=.6)],
  objetos=[dict(tipo="ponteiro",t=5.0,ate=6.4,x=540,y=1500,raio=370)],
  textos=[T("arco","a pessoa",520,760,3.72,raio=450,ini=-168,tam=104,sai=4.45),T("arco","decide",520,760,4.04,raio=450,ini=-84,tam=104,cor="v",sai=4.45),
   T("serifa","nos",150,1010,4.34,tam=92,frente=True),T("assina","primeiros",140,1070,4.5,tam=170,frente=True),T("bloco","3",620,1010,4.96,tam=520,frente=True),T("laco","segundos",330,1440,5.2,tam=165,frente=True,rot=-5)]),
 dict(tipo="fala",recorte=P,ini=5.6,estudio="petroleo",de=6.45,ate=8.1,py=60,px=30,pz=.92,cam=[dict(t=6.45,z=1.12),dict(t=6.45,z=1.0,dur=1.2)],
  objetos=[dict(tipo="fotos",t=6.5,x=560,y=170,imgs=[F[7],F[6],F[3]],quebra=7.26),dict(tipo="luz",pts=[[6.6,-40,1700],[6.9,300,1560],[7.1,900,1180],[7.26,860,560],[7.45,540,420],[7.7,200,300],[7.9,-60,120]])],
  textos=[T("arco","imagem",540,960,6.56,raio=440,ini=168,baixo=True,tam=96,frente=True,sai=7.9),T("arco","parada",540,960,6.84,raio=440,ini=92,baixo=True,tam=96,cor="v",frente=True,sai=7.9),T("grossa","cansa",300,1400,7.28,tam=170,frente=True)]),
 dict(tipo="galeria",entra="chicote",de=8.1,ate=9.0,imgs=[M+"olho1.jpg",M+"pol1.jpg",M+"foto1.jpg"],bloco="IDEIA",tBloco=8.46,forte="boa",tForte=8.7,serifa="mas",tSerifa=8.34,gira=8.5),
 dict(tipo="tvs",entra="flash",de=9.0,ate=10.0,telas=[M+n+".mp4" for n in("cam","olho","sp","foto")],recorte=P,ini=7.2,py=90,pz=.86,cam=[dict(t=9.0,z=1.3,y=-60),dict(t=9.35,z=1.02,dur=.6)],
  textos=[T("bloco","PRENDE",540,130,9.02,tam=560,estica=1.05,contorno=True)]),
 dict(tipo="fala",entra="flash",recorte=P,ini=1.6,estudio="vermelho",de=10.0,ate=12.5,py=70,pz=.92,cam=[dict(t=10,z=1.15),dict(t=10,z=1.0,dur=1.4),dict(t=11.42,z=1.09,dur=.25)],
  objetos=[dict(tipo="dinheiro",t=11.4,modo="cai",n=34,frente=True),dict(tipo="dinheiro",t=11.4,modo="cai",n=20)],
  textos=[T("limpa","falou",110,200,10.12,tam=92,sai=11.4),T("bloco","DINHEIRO?",540,300,10.34,tam=470,estica=1.1,entra="acende",sai=11.4),T("bloco","CAI",540,170,11.4,tam=640,entra="cresce",cantos=True,contorno=True)]),
 dict(tipo="filme",de=12.5,ate=13.8,cima=dict(p="FALOU",t=12.6),meio=dict(t=12.72),baixo=dict(p="CÂMERA?",t=12.88)),
 dict(tipo="objeto",de=13.8,ate=14.95,entra="raio",src=M+"cam.mp4",textos=[T("tarja","entra",70,560,13.88,tam=104,rot=-10),T("tarja","a câmera",420,1240,14.08,tam=112,rot=-6,cor="b")]),
 dict(tipo="fala",entra="recorte-negativo",recorte=P,ini=4.2,estudio="vermelho",de=14.95,ate=15.72,py=110,pz=.86,cam=[dict(t=14.95,z=1.06),dict(t=14.95,z=1,dur=.8)],
  objetos=[dict(tipo="mapa",t=15.16,uf="SP",x=560,y=570,w=820),dict(tipo="selos",x=250,y=1420,itens=[dict(p="São Paulo",s="SP",t=15.3)])],textos=[T("neon","São Paulo",210,170,15.2,tam=140)]),
 dict(tipo="fala",recorte=P,ini=8.1,estudio="petroleo",de=15.72,ate=16.95,py=110,pz=.86,cam=[dict(t=15.72,z=1.12),dict(t=15.72,z=1,dur=.8)],
  objetos=[dict(tipo="mapa",t=15.86,uf="BA",x=560,y=560,w=700),dict(tipo="selos",x=250,y=1420,itens=[dict(p="São Paulo",s="SP",t=15),dict(p="Bahia",s="BA",t=16.05)])],textos=[T("neon","Bahia",320,120,15.94,tam=160)]),
 dict(tipo="papel",entra="barras",de=16.95,ate=17.62,imgs=[M+"sp.mp4",M+"olho.mp4",M+"foto.mp4"],tira=[dict(p="cada",t=17.02),dict(p="palavra",t=17.16)]),
 dict(tipo="tiras",entra="rasgo",de=17.62,ate=18.95,imgs=[dict(src=M+"olho1.jpg",foco="66% 50%"),dict(src=M+"p11.jpg",foco="58% 40%"),dict(src=M+"foto1.jpg",foco="74% 50%")],
  textos=[T("laco","vira uma",590,110,17.62,tam=130,cor="p"),T("bloco","CENA",780,240,17.98,tam=400,cor="p")]),
 dict(tipo="fim",de=18.95,ate=22,marca="IDEIA LITERAL",tMarca=19.44,linhas=["falou, apareceu"],textos=[T("limpa","edição com",330,800,19.0,tam=80,sai=19.5)]),
]
# A voz do exemplo tinha pausas de ~1 s: corta e leva TODOS os tempos junto (0,30 s de respiro por pausa)
import re,subprocess,sys
def pausas(wav,fica=.30):
    o=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=n=-42dB:d=0.4","-f","null","-"],capture_output=True,text=True).stderr
    a=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",o)];b=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",o)]
    return [(x+fica*.6,y-fica*.4) for x,y in zip(a,b) if y<19.4]
CORTES=pausas("public/"+M+"voz_bruta.wav")
def m(t): return round(t-sum(min(max(t-a,0),b-a) for a,b in CORTES),3)
TEMPO={"t","de","ate","sai","quebra","gira","foco","brilho"}
def anda(o,k=None):
    if isinstance(o,dict): return {q:(m(v) if (q in TEMPO or re.match("t[A-Z]",q)) and isinstance(v,(int,float)) else anda(v,q)) for q,v in o.items()}
    if isinstance(o,list): return [[m(v[0]),*v[1:]] for v in o] if k=="pts" else [anda(v) for v in o]
    return o
cenas=anda(cenas); DUR=round(m(19.98)+1.6,2); cenas[-1]["ate"]=DUR
f=";".join(f"[0]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.004[a{i}]" for i,(x,y) in enumerate(zip([0]+[b for _,b in CORTES],[a for a,_ in CORTES]+[19.98])))
n=len(CORTES)+1
subprocess.run(["ffmpeg","-v","error","-y","-i","public/"+M+"voz_bruta.wav","-filter_complex",f+";"+"".join(f"[a{i}]" for i in range(n))+f"concat=n={n}:v=0:a=1,loudnorm=I=-15:TP=-2:LRA=7","-ar","48000","public/"+M+"voz.wav"],check=True)
# som: (arquivo, segundo do batida DENTRO do arquivo, volume); batida cai no quadro da entrada ou do corte
SOM={"hit":("whoosh_hit",.40,1),"vento":("whoosh",.25,.95),"pop":("pop",.0,.45),"falha":("glitch_cut",.12,.8),"faisca":("spark",0,.5),"desliza":("swish_pop",.22,.7),"sobe":("riser_hit",.8,.75),"marca":("logo_sting",.5,1),"pops":("pop_run",0,.45)}
FILA=[("hit",.56),("falha",.96),("pop",1.18),("hit",1.96),("pop",2.18),("pop",2.42),("falha",3.55),("desliza",4.34),("hit",4.96),("vento",6.5),("faisca",7.26),("faisca",7.42),("faisca",7.58),("vento",8.1),("hit",8.62),("falha",9.0),("sobe",11.44),("pops",12.6),("pops",12.88),("hit",13.8),("pop",13.88),("desliza",14.08),("falha",14.95),("vento",15.22),("vento",15.9),("desliza",17.02),("pop",17.16),("vento",17.62),("hit",17.98),("marca",19.44)]
SFX=[dict(t=round(max(0,m(t)-SOM[k][1]),3),src="sons/ideia/"+SOM[k][0]+".mp3",vol=SOM[k][2]) for k,t in FILA]
json.dump({"roteiro":{"dur":DUR,"fps":24,"cenas":cenas,"voz":M+"voz.wav","musica":M+"musica.mp3","musicaIni":12.6,"musicaVol":.32,"sfx":SFX}},open("roteiros/ideia-exemplo.json","w"),ensure_ascii=False,indent=0)
print(DUR,[(c["tipo"],c["de"],c["ate"]) for c in cenas])
