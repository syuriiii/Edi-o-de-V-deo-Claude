FIMV=[(1.75,138.43,141.0,[(138.5,139.9,'Nós iniciamos'),(139.9,141.2,'o *novo ano, meu Pai,')]),
 (4.95,142.43,145.35,[(142.5,143.7,'adorando a Ti,'),(143.7,145.6,'buscando a *Tua face.')]),
 (8.75,18.04,20.95,[(18.1,20.95,'Que o teu ano de *2027')]),(11.95,21.55,22.95,[(21.6,23.2,'seja uma *bênção,')]),
 (14.1,43.63,45.45,[(43.7,45.7,'para *honra e glória do Teu nome.')]),(18.75,80.79,82.95,[])]
# ato final: (tempo depois de LV, de, ate na voz limpa, legendas). Recortes: f = gravacao - 2020 (ceia, 23h26) ou - 15 / - 90 (bencao)
for dt,a,b,leg in FIMV: f(L0+dt,NV2,a,b,leg)
