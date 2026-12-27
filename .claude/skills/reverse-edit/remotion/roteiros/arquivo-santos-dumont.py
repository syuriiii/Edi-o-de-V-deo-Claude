# Demo de 26 s do estilo arquivo-ensaio (mídia fora do Git). Exemplo de SINTAXE, não de estrutura: escreva a direção do
# vídeo novo (STYLE.md, seção 0) e escolha cenas próprias. conferir_arquivo.py acusa se ficar igual a este.
import json, os
s=lambda n,**k:dict(src=f'santos/{n}.jpg',**k); v=lambda n,**k:dict(src=f'santos/{n}.mp4',**k); c=lambda n:f'santos/c_{n}.png'
L=lambda t,a,b,**k:dict(t=t,at=a,ate=b,**k); m=lambda d:dict(tipo='midia',**d)
trio=lambda foco,nomes:dict(tipo='trio',itens=[dict(src=c('balao'),nome='Balão',px=-900,py=60,h=520),dict(src=c('motor'),nome='Motor',px=0,py=0,h=620),dict(src=c('asa'),nome='Asa',px=1050,py=-20,h=480)],foco=foco,nomes=nomes)
raj=[s('989716',y=.35,zoom=1.35),s('047211',x=.6,y=.4,zoom=1.6),s('083884',x=.55,y=.45,zoom=1.5),s('118267',x=.4,y=.35,zoom=1.25),s('032436',x=.45,y=.5,zoom=1.4),s('084454',x=.5,y=.6,zoom=1.3),s('118849',x=.65,y=.35,zoom=1.2),s('116799',y=.6,zoom=1.2),s('085914',x=.55,y=.42,zoom=1.12)]
LOR='Le ballon dirigeable de M. Santos-Dumont a heurté hier le toit d’un hôtel du Trocadéro. L’aéronaute est resté suspendu au-dessus de la cour avant d’être secouru par les pompiers.'
cenas=[
 dict(de=0,ate=1.16,fundo=dict(tipo='rajada',srcs=raj,cada=2),textos=[dict(t='a habilidade mais importante',at=.04,estilo='legenda',modo='digitado')],neg=[dict(at=.8,q=1)]),
 dict(de=1.16,ate=1.76,fundo=dict(tipo='tiras',fundo=s('085914',x=.55,y=.42,zoom=1.12),tiras=[
   s('olho_083884',anda=.02,at=1.16,px=.33,py=.21,w=.56,h=.22),s('olho_118267',anda=.02,at=1.24,px=.755,py=.5,w=.46,h=.2),s('olho_085914',anda=.02,at=1.32,px=.36,py=.8,w=.62,h=.24)]),
   textos=[dict(t='de um',at=1.2,estilo='legenda',x=.165,y=.43),dict(t='INVENTOR',at=1.44,estilo='cond',cor='#fff',size=180,x=.285,y=.535,modo='seco')]),
 dict(de=1.76,ate=2.44,fundo=dict(tipo='digita',t='é saber',at=1.8,ate=2.12)),
 dict(de=2.44,ate=3.36,entra='ciano',fundo=dict(tipo='digita',cor='vermelho',t='cair',at=2.48,ate=2.64,size=330)),
 dict(de=3.36,ate=4.1,entra='mosaico-centro',fundo=dict(tipo='retrato',src=c('retrato'),h=1.0),textos=[dict(t='SANTOS DUMONT',at=3.36,estilo='caixa',x=.66,y=.66)],neg=[dict(at=3.84,q=3)]),
 dict(de=4.1,ate=5.0,fundo=dict(tipo='jornal',foto=s('085772',x=.5,y=.75,zoom=1.3),manchete='BATEU NO HOTEL',sub='Santos Dumont fica pendurado no telhado',jornal='PARIS, 9 DE AGOSTO DE 1901',olho='Bombeiros fazem o resgate',colunas=LOR)),
 dict(de=5.0,ate=6.0,fundo=m(v('paris0',pb=True,zoom=1.05)),neg=[dict(at=5.6,q=1)]),
 dict(de=6.0,ate=6.72,entra='faixas',fundo=m(v('mar23',zoom=1.1)),textos=[dict(t='caiu',at=6.06,estilo='legenda',x=.34,y=.36,ancora='esq'),dict(t='NO MAR',at=6.4,estilo='cond',x=.335,y=.49,ancora='esq')],ret=[dict(at=6.56,q=2,x=.45,y=.46,w=.26,h=.2)]),
 dict(de=6.72,ate=7.66,fundo=m(v('mar19',ini=.6,zoom=1.1))),
 dict(de=7.66,ate=8.38,fundo=dict(tipo='colagem',centro=s('116799',y=.6),lados=[s('118581',px=-.38,py=-.26,w=.24,h=.3),s('083756',px=.4,py=-.22,w=.17,h=.42),s('117767',px=-.36,py=.27,w=.28,h=.32),s('084098',px=.37,py=.3,w=.27,h=.3)])),
 dict(de=8.38,ate=9.6,entra='mosaico',fundo=m(s('989716',x=.55,y=.33,zoom=1.2,pb=True)),textos=[dict(t='que era',at=8.44,ate=8.7,estilo='legenda'),dict(t='LOUCURA',at=8.7,estilo='serif',size=300)],neg=[dict(at=9.0,q=1)]),
 dict(de=9.6,ate=10.4,entra='foco',fundo=m(s('117665',y=.7,zoom=1.15))),
 dict(de=10.4,ate=11.0,fundo=m(s('084454',x=.55,y=.6,zoom=1.25)),sai='foco'),
 dict(de=11.0,ate=12.4,entra='ciano',fundo=dict(tipo='liso'),textos=[dict(t='uma peça',at=11.04,ate=11.48,estilo='legenda',cor='#1B1B1E'),dict(t='NO LUGAR',at=11.48,estilo='espacado')]),
 dict(de=12.4,ate=13.55,fundo=trio([dict(i=-1,at=12.4,zoom=.8),dict(i=0,at=12.72,zoom=1.15)],[])),
 dict(de=13.55,ate=13.98,fundo=m(v('ceu18',zoom=1.05))),
 dict(de=13.98,ate=15.05,fundo=trio([dict(i=0,at=13.98,zoom=1.15),dict(i=1,at=14.12,zoom=1.15)],[0])),
 dict(de=15.05,ate=15.56,fundo=m(s('118421',y=.28,zoom=1.15)),neg=[dict(at=15.29,q=1)]),
 dict(de=15.56,ate=17.2,fundo=trio([dict(i=1,at=15.56,zoom=1.15),dict(i=2,at=16.2,zoom=1.2)],[0,1])),
 dict(de=17.2,ate=18.68,fundo=m(s('119131',y=.62,zoom=1.12)),textos=[dict(t='em',at=17.24,ate=17.4,estilo='legenda'),dict(t='1906',at=17.4,estilo='numero')],neg=[dict(at=18.2,q=2)]),
 dict(de=18.68,ate=19.44,fundo=dict(tipo='mural',itens=[dict(src='santos/989716.jpg',nome='o motor',px=-900,py=120,giro=-3,at=18.68,nota='1901'),dict(src='santos/116799.jpg',nome='14-Bis',px=250,py=-60,giro=4,at=18.76,nota='1906')])),
 dict(de=19.44,ate=19.9,fundo=m(s('119131',x=.7,y=.6,zoom=2.0,anda=.12))),
 dict(de=19.9,ate=20.68,entra='mosaico',fundo=m(s('116799',x=.6,y=.45,zoom=1.6,anda=.1))),
 dict(de=20.68,ate=22.42,fundo=dict(tipo='manchete',veiculo='12 NOV 1906',linhas=[dict(t='Santos Dumont voa 220 metros',marca=True),dict(t='diante do público, em Paris')],at=20.74,ate=21.7,corpo=LOR)),
 dict(de=22.42,ate=23.12,fundo=dict(tipo='digita',t='ninguém voa',at=22.5,ate=22.96)),
 dict(de=23.12,ate=24.4,entra='ciano',fundo=dict(tipo='digita',cor='vermelho',t='sem cair antes',at=23.16,ate=23.76)),
 dict(de=24.4,ate=26.4,entra='mosaico',fundo=dict(tipo='terminal',linhas=[dict(t='C:\\INVENTOR>',at=24.6,size=52),dict(t='Cair.\nAprender.\nVoar.',at=24.9,size=112)])),
]
leg=[L('em Paris',5.0,5.9),L('em Mônaco',6.72,7.5),L('todo mundo',7.72,8.04),L('achou',8.04,8.38),L('mas toda queda',9.66,10.36),L('deixava',10.4,11.0),L('e por último',15.6,16.16),L('saiu',19.46,19.88),L('do chão',19.9,20.5)]
f=lambda n,at,vol:dict(src=f'santos/som/{n}.mp3',at=round(max(0,at),2),vol=vol)
sfx=[f('click',t/12.5,.22) for t in range(0,9)]+[f('impacto',t,.42) for t in(2.44,3.36,6.4,11.48,17.4,23.12)]+[f('whoosh',t-.12,.34) for t in(1.16,8.38,12.72,14.12,16.2,18.76,19.9,24.4)]+[f('swoosh_quick',t-.04,.4) for t in(4.1,6.0,7.66,9.6,20.68)]+[f('click',1.8+i*.05,.3) for i in range(6)]+[f('click',22.5+i*.06,.3) for i in range(8)]+[f('click',24.9+i*.06,.25) for i in range(9)]+[f('pop',t,.3) for t in(1.24,1.32,5.6,8.7,15.29)]
r=dict(direcao=dict(tema='Santos Dumont',tom='épico, de superação',ideia='cada queda deixa uma peça; as três peças viram o 14-Bis'),dur=26.4,formato='16:9',audio='santos/voz.wav',musica='santos/musica.mp3',musicaIni=17.1,musicaVol=.34,cenas=cenas,legendas=leg,sfx=sfx)
json.dump(dict(roteiro=r),open(os.environ.get('SAIDA','roteiro.json'),'w'),ensure_ascii=False)
