import json
T=lambda s,*p,**k:dict(p=[list(x) for x in p],tam=s,**k)
# --- cena A: farol (mundo contínuo). farol larg 900 -> alt 2633; base em y=2500
def mundo(f0,extra,cam,ini,fim,**k):
    return dict(ini=ini,fim=fim,camera=cam,camadas=[
      dict(img="pecas/mar.png",x=540,y=700,larg=3600,z=1600,filtro="saturate(.55) brightness(1.12)"),
      dict(img="pecas/nuvem.png",x=1250,y=-420,larg=1500,z=700,op=.85,anim=[dict(t=ini,dx=0),dict(t=fim,dx=-160,ease="linear")]),
      dict(img="pecas/nuvem.png",x=-100,y=350,larg=1300,z=500,op=.8,espelho=True,anim=[dict(t=ini,dx=0),dict(t=fim,dx=140,ease="linear")]),
      dict(img="pecas/farol.png",x=620,y=2350,larg=900,z=120,ancora="base"),
      dict(img="pecas/rocha.png",x=560,y=2700,larg=2300,z=-60,ancora="base"),
      dict(img="pecas/homem.png",x=330,y=2160,larg=300,z=-90,ancora="base",sombra=True,**f0),
      ]+extra,**k)
A=mundo({}, [
   dict(x=520,y=1830,z=-100,alinha="left",texto=[T(70,("Ele",0),("subiu",.18),("no",.52),tarja="teal"),T(118,("farol,",.58),tarja="teal")]),
   dict(x=640,y=640,z=100,texto=[T(84,("no",1.22),("meio",1.34),("da",1.52),("pior",1.68),tarja="azul"),T(130,("tempestade",1.98),tarja="azul"),T(76,("do",2.6),("ano,",2.76),tarja="azul")]),
   dict(img="pecas/luz.png",x=620,y=-15,larg=2600,z=110,de=4.0,anim=[dict(t=4.0,op=1,esc=.4),dict(t=4.5,op=.85,esc=1),dict(t=5,op=.75,esc=1.05,ease="linear")]),
   dict(x=620,y=330,z=90,texto=[T(76,("e",3.38),("acendeu",3.46),tarja="teal"),T(120,("uma",3.82),("única",4.04),("luz.",4.34),tarja="teal")]),
 ],[dict(t=0,x=430,y=2250,dist=700,foco=0),dict(t=.95,x=520,y=1840,dist=690,foco=0),dict(t=1.2,x=524,y=1830,dist=688,ease="linear"),
    dict(t=2.1,x=620,y=620,dist=800),dict(t=3.15,x=620,y=600,dist=790,ease="linear"),dict(t=3.9,x=620,y=150,dist=640),dict(t=4.75,x=620,y=140,dist=615,ease="linear")],0,4.75,flashes=[4.0])
B=dict(ini=4.75,fim=6.5,fundo="#efdfe2",camera=[dict(t=4.75,dist=1000,x=540,y=960),dict(t=6.5,dist=965,ease="linear")],camadas=[
   dict(img="pecas/papel.png",x=540,y=960,larg=1240,z=0,blur=0,filtro="saturate(.35) brightness(1.02)"),
   dict(x=540,y=900,alinha="center",corTexto="#23282a",texto=[T(150,("É",5.0,100),("1871.",5.18))])])
C=dict(ini=6.5,fim=10.2,camera=[dict(t=6.5,x=760,y=620,dist=1250,foco=100),dict(t=7.4,x=560,y=930,dist=900,foco=100),dict(t=8.35,x=550,y=940,dist=880,ease="linear"),dict(t=9.1,x=470,y=1040,dist=690),dict(t=10.2,x=460,y=1050,dist=665,ease="linear")],camadas=[
   dict(img="pecas/mar.png",x=540,y=760,larg=3300,z=1500,filtro="saturate(.55) brightness(1.1)"),
   dict(img="pecas/nuvem.png",x=1050,y=80,larg=1300,z=500,op=.9,anim=[dict(t=6.5,dx=0),dict(t=10.2,dx=-200,ease="linear")]),
   dict(img="pecas/navio.png",x=560,y=1120,larg=1150,z=100,pivo="50% 85%",anim=[dict(t=6.5,rot=-3,dy=0),dict(t=7.3,rot=4,dy=20,ease="vaivem"),dict(t=8.2,rot=-2,dy=0,ease="vaivem"),dict(t=9.2,rot=9,dy=90,ease="vaivem"),dict(t=10.2,rot=13,dy=170,ease="vaivem")]),
   dict(img="pecas/onda.png",x=540,y=1900,larg=2300,z=0,filtro="saturate(.6) brightness(.95)",anim=[dict(t=6.5,dx=-60),dict(t=10.2,dx=80,ease="linear")]),
   dict(img="pecas/rocha.png",x=250,y=2300,larg=1700,z=-350,ancora="base"),
   dict(x=560,y=1180,z=60,ate=8.6,texto=[T(80,("Os",6.7),("navios",6.78),tarja="teal"),T(92,("não",7.08),("param",7.28),("de",7.54),("afundar,",7.72),tarja="teal")]),
   dict(x=470,y=1450,z=-20,rot=-5,texto=[T(80,("e",8.5),("ninguém",8.6),("quer",8.8),tarja="azul"),T(104,("navegar",9.06),("à",9.5),("noite.",9.62),tarja="azul")])])
Dd=dict(ini=10.2,fim=13.55,pb=True,entra=dict(tipo="escuro",dur=.7),camera=[dict(t=10.2,x=540,y=960,dist=1000,treme=.6),dict(t=13.55,x=540,y=930,dist=900,ease="linear")],camadas=[
   dict(img="pecas/cidade.png",x=540,y=960,larg=1300,z=0,blur=0),
   dict(x=540,y=900,ate=11.25,texto=[T(100,("Dez",10.3),("anos",10.56),("depois,",10.72))]),
   dict(x=560,y=560,de=11.25,texto=[T(84,("a",11.3),("cidade",11.38),("inteira",11.56)),T(140,("cresceu",12.04)),T(80,("em",12.42),("volta",12.54),("do",12.7),("porto.",12.92))])])
E=mundo({}, [
   dict(img="pecas/luz.png",x=620,y=-15,larg=2600,z=110,op=.8),
   dict(img="pecas/povo.png",x=600,y=2275,larg=1370,z=-380,ancora="base",de=14.7,blur=2,anim=[dict(t=14.7,dy=900),dict(t=15.6,dy=0)]),
   dict(x=500,y=1440,z=-100,texto=[T(72,("Tudo",13.64),("por",13.76),("causa",13.98),("de",14.14),tarja="azul")]),
   dict(x=560,y=1800,z=-100,texto=[T(100,("um",14.38),("homem",14.5),tarja="azul")]),
   dict(x=700,y=420,z=90,texto=[T(170,("e",14.78),("uma",15.12),("luz.",15.24),tarja="teal")]),
 ],[dict(t=13.55,x=430,y=1900,dist=640),dict(t=14.4,x=490,y=1680,dist=740),dict(t=14.75,x=492,y=1675,dist=744,ease="linear"),dict(t=15.5,x=600,y=1170,dist=1460),dict(t=17,x=600,y=1165,dist=1500,ease="linear")],13.55,17.0)
json.dump(dict(largura=1080,altura=1920,dur=17.0,cenas=[A,B,C,Dd,E]),open("cena.json","w"),ensure_ascii=False,indent=1)
