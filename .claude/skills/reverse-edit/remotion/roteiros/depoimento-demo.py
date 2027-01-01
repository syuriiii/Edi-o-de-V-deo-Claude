import json
Y,W="#CFBC49","#E90004"
r=dict(dur=16.6,audio="d/voz.wav",musica="d/m.mp3",musicaIni=0,musicaVol=.2,
 direcao=dict(tema="pedir ajuda",tom="íntimo",ideia="a imagem começa apertada e escura e termina aberta e clara"),
 clipes=[
  dict(src="d/fala1.mp4",de=0,ate=1.3,ini=.2,x=.55,y=.3,zoom=1.05,anda=.043),
  dict(src="d/fala2.mp4",de=1.3,ate=2.42,ini=3,x=.5,y=.35,zoom=1.0,anda=.004),
  dict(src="d/dor.mp4",de=2.42,ate=4.76,ini=.2,x=.8,y=.4,anda=.012,clima="dor"),
  dict(src="d/chuva.mp4",de=4.76,ate=7.62,ini=4.2,clima="dor",pisca=True),
  dict(src="d/fala3.mp4",de=7.62,ate=9.78,ini=2.6,x=.95,y=.3,zoom=1.18,anda=.004),
  dict(src="d/vale.mp4",de=9.78,ate=12.6,ini=1,clima="luz",anda=.01)],
 legendas=[dict(t="sorria por fora",at=1.3,ate=2.42),dict(t="mas por dentro",at=2.42,ate=3.3,surge=True),
  dict(t="eu não dormia",at=4.76,ate=5.9),dict(t="não conversava com ninguém",at=5.9,ate=7.62),dict(t="até que um dia",at=7.62,ate=8.42),
  dict(t="e naquele dia",at=9.78,ate=10.8),dict(t="eu voltei a respirar",at=10.8,ate=12.6)],
 destaques=[dict(palavra="cansado",antes="eu vivia",at=.12,ate=1.3,x=.06,y=.47,size=112),
  dict(palavra="limite",antes="eu tava no",at=3.3,ate=4.76,cor=W,x=.09,y=.62,size=118),
  dict(palavra="ajuda",antes="eu pedi",at=8.42,ate=9.78,x=.1,y=.5,size=118)],
 final=dict(de=12.6,fundo="d/fala3.mp4",ini=6,giro=-20,linhas=["Assista ao episódio completo","link na bio"],nome="Sua História"),
 sfx=[dict(src="d/boom.wav",at=11.0,vol=.9)])
json.dump({"roteiro":r},open("demo.json","w"),ensure_ascii=False)
v=json.loads(json.dumps(r));v["formato"]="9:16"
for d in v["destaques"]:d.update(x=.07,y=.63,size=112)
json.dump({"roteiro":v},open("demo_v.json","w"),ensure_ascii=False)
