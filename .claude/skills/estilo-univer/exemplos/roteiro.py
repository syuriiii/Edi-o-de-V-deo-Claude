# exemplo inventado (combina com cortes.json e textos.json desta pasta). Funções: h, serie, fita, site, posters, at, fs
CAPAS=[dict(img='img/p0.jpg'),dict(img='img/p1.jpg',pos='78% 50%')]      # capas da parede e da fita (em rm/public)
fita(at(0,'Univer',0,-.1),fs(0,.6))
h(at(1,'conteúdos',0,-.1),fs(1),'FAMÍLIA',['Conteúdos para','todo mundo'])
serie(at(3,'Nome',0,-.3),fs(3),'NOME DA SÉRIE',['sr/serie_banner.jpg','sr/serie_ep1.jpg','sr/serie_ep2.jpg','sr/serie_ep3.jpg'],xArte='35%')
site(at(4,'só',0,-.2),fs(4),dig=at(4,'site',0,-.55))
DY.update({'3':330,'4':560})   # quanto a pessoa desce, em px, enquanto o painel está aberto
