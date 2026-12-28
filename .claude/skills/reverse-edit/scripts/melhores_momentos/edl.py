# decupagem. V = fala; P = desenho sem fala; L = lance (som da quadra). Tempos = do bruto.
def l(y,*ps): return (y,[dict(zip(("w","size","dt","marca","forma"),p)) for p in ps])
def papel(a,b,cena,el,*linhas,leg=True,sfx="pop",vol=0,w=860,y=930): return dict(k="papel",a=a,b=b,cena=cena,el=el,linhas=linhas,leg=leg,sfx=sfx,vol=vol,w=w,y=y)
def take(a,b,clip,vin,zoom=1,y=.5): return dict(k="take",a=a,b=b,clip=clip,vin=vin,zoom=zoom,y=y)
def V(clip,a,b,txt,*vis,tail=0,amb=.10,sfx=(),zoom=1,junta=False,sinc=False,exato=None): return dict(t="V",exato=exato,sinc=sinc or junta,clip=clip,a=a,b=b,txt=txt,vis=vis,tail=tail,amb=amb,sfx=sfx,zoom=zoom,junta=junta)
def P(d,cena,el,*linhas,sfx="pop",vol=0,w=860,y=930,extra=()): return dict(t="P",d=d,cena=cena,el=el,linhas=linhas,sfx=sfx,vol=vol,w=w,y=y,extra=extra)
def L(clip,a,b,vel=1,sfx=(),zoom=1,amb=1,y=.5): return dict(t="L",clip=clip,a=a,b=b,vel=vel,sfx=sfx,zoom=zoom,amb=amb,y=y)
AM="amarelo";AZ="azul";OL="oliva"
EDL=[  # EXEMPLO: troque pelos trechos do seu vídeo
 V("clipe1",3.04,6.56,"Aqui o campeonato é super organizado",papel(4.94,9,"organizado",["juiz","listrado"],l(330,("super",120,0),("organizado",120,.3,AM)),leg=False,sfx="passarinho"),tail=.45),
 P(2.1,"titulo",["cacheado","black","oculos"],l(300,("melhores",118,0),("momentos",118,.2,AM)),sfx="apito"),
 "MUSICA2",
 L("clipe1",20.95,24.1,sfx=[("chute2",21.55,4),("torcida",22.1,2)]),
 dict(t="F",d=3.2),
]
MUS={"MUSICA1":("arquivo_a",8.0),"MUSICA2":("arquivo_b",2.0)}  # nome em musica/ e segundo em que ela já está cheia
