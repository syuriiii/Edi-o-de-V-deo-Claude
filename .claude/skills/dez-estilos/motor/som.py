import json
T=1.92; t=lambda k,d=0: round(k*T+d,2)
s=lambda q,n,db,p,**k: dict(t=q,som=n,db=db,porque=p,**k)
J=dict(musica=[dict(arq='trilha/energetic/sports_highlights_51.mp3',de=.1,ini=0,fim=23.03,db=-3,entra=.01,sai=.9)],
 camas=[dict(som=n,ini=t(k),fim=t(k+1,.05),db=d,entra=.12,sai=.15) for k,n,d in ((0,'vento_1',-17),(2,'aplauso_1',-13),(4,'cidade_1',-14),(5,'chuva_1',-14),(7,'pessoas_1',-15),(9,'passaros_1',-12))],
 golpes=[dict(t=t(2),tam='medio',corpo='boom_005',grave='sub_drop_2',vazio=.22,db=-3,porque='a luz vermelha acende e a torcida aparece'),
  dict(t=t(5),tam='medio',corpo='bzbc0224_impact_016',brilho='bzbc0237_impact_017',vazio=.36,db=-1,porque='o grito CORRE! estoura no quadrinho'),
  dict(t=t(10),tam='grande',corpo='boom_036',grave='lfe_rumble_3',brilho='bzbc0226_hit_impact_004',subida='riser_078',subida_dur=1.1,vazio=.3,porque='os dez estilos aparecem juntos: o momento maior')],
 sons=[s(.02,'whoosh_air_steady_smooth_02',-9,'ele já entra correndo no campo'),
  s(t(1),'papel_rasga_1',-5,'o jornal rasgado toma a tela'),s(t(1,.5),'escrita_1',-9,'a caneta vermelha circula o rosto',dur=.8),
  s(t(3),'boing_1',-8,'virou desenho animado'),s(t(3,.75),'pop_3',-9,'laranja quicando no chão',pan=.4),s(t(3,1.3),'pop_5',-10,'outra laranja quica',pan=-.4),
  s(t(4),'pop_7',-7,'a cidade de brinquedo aparece'),s(t(4,.9),'buzina_1',-15,'carrinho passando atrás dele',dur=.5,pan=-.5),
  s(t(5,.95),'glitch_1',-14,'a imagem do quadrinho treme em neon',dur=.35),
  s(t(6),'clique_3',-6,'clique do mouse abrindo o Paint'),s(t(6,.25),'escrita_2',-8,'rabiscando o boneco',dur=1.3),
  s(t(7),'pure_scifi_whoosh_fast_03',-6,'ele dispara na pista neon e ultrapassa a bike',marca='pico'),
  s(t(8),'pagina_1',-6,'abre a folha do caderno'),s(t(8,1.2),'pagina_1',-7,'a folha vira no meio da corrida',inverte_lados=True),
  s(t(9),'brilho_1',-11,'a luz entra na floresta',dur=1.6)])
for m in ('lista','cheia'): json.dump(dict(J,video=f'mudo_{m}.mp4'),open(f'cinema_{m}.json','w'),ensure_ascii=False)
