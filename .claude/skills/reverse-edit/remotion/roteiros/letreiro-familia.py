"""Exemplo próprio do letreiro-seriado em 16:9 ("comida de família", 25 s). Sintaxe, não receita: em outro roteiro mude cenas, cores e ordem.
Rode na pasta remotion/ com a mídia em public/vo/ (fontes no STYLE.md, seção 11): grava roteiro.json. RASTREAR=caminho do rastrear.py se a pasta foi copiada."""
import json,os,subprocess
S=os.environ.get('RASTREAR','../scripts/rastrear.py');P='public/vo/'
def seg(c,ini,dur,area,em,rec=True):
    r=subprocess.run(['python3','-I',S,P+c+'.mp4',str(ini),str(dur),'--area',area,'--em',str(em)]+(['--recorte',P+c+'.webm'] if rec else []),capture_output=True,text=True)
    print(c,r.stdout[:60].replace('\n',' '),r.stdout[-70:].strip(),r.stderr[-80:]);l=[x for x in r.stdout.splitlines() if x.startswith('[')]
    return json.loads(l[0]) if l else None
L=lambda t,at,**k:dict(t=t,at=at,**k)
V=lambda s,**k:dict(src=f'vo/{s}.mp4',**k)
C=[
 dict(de=0,ate=1.42,midia=V('mesa'),recorte='vo/mesa.webm',textos=[dict(x=.4,y=.27,tam=140,cor='#F7B52E',contorno='#B3200F',passo=.6,segue=seg('mesa',0,1.42,'0.25,0.0,0.75,0.5',0),linhas=[L('já parou',.3),L('pra pensar',.72)])]),
 dict(de=1.42,ate=2.8,midia=V('longe',ini=0,zoom=1.12,x=.6,y=.4),textos=[dict(x=.33,y=.3,tam=128,cor='#F58A2A',contorno='#FFF3DC',passo=.7,segue=seg('longe',0,1.38,'0.1,0.05,0.7,0.5',1.42,False),linhas=[L('comida',1.8),L('de família',2.12)])]),
 dict(de=2.8,ate=3.98,midia=V('massa',anda=.03)),
 dict(de=3.98,ate=4.42),
 dict(de=4.42,ate=6.05,midia=V('pratos',anda=.03),brilho=.8,textos=[dict(x=.5,y=.5,giro=-5,entra='pronto',anda=.03,entrelinha=.84,tam=92,cor='#FFFDF6',contorno='#1F5C2E',linhas=[L('Por que',4.42),L('comida de família',4.42,cor='#C5E84A',arco=.1),L('é tão',4.42,tam=80),L('gostosa?',4.42,tam=178,cor='#FFD93B',contorno='#C4261B')])]),
 dict(de=6.05,ate=7.62,midia=V('alm',anda=.02)),
 dict(de=7.62,ate=8.85,midia=V('tia2',ini=0),textos=[dict(x=.24,y=.36,tam=108,cor='#E8508A',contorno='#FFF6F3',passo=.6,linhas=[L('além',7.78),L('da receita',8.0)])]),
 dict(de=8.85,ate=10.3,midia=V('tia'),recorte='vo/tia.webm',contornoPessoa='#FF9CC2',fundoPB=1,vinheta=.35,textos=[dict(x=.73,y=.25,tam=190,entra='pronto',atras=True,anda=.03,cor='#E8407E',contorno='#FFF6F3',linhas=[L('a tia',9.25)])]),
 dict(de=10.3,ate=11.12,midia=V('mesa2',ini=.2),textos=[dict(x=.5,y=.42,tam=250,entra='pronto',anda=.12,entrelinha=.62,cor='#F2C060',contorno='#C2170F',linhas=[L('20',10.42),L('pessoas',10.42,tam=130)])]),
 dict(de=11.12,ate=12.72,midia=V('serve')),
 dict(de=12.72,ate=14.06,midia=V('tio'),recorte='vo/tio.webm',contornoPessoa='#FFD34D',textos=[dict(x=.225,y=.36,tam=190,entra='pronto',atras=True,anda=.03,cor='#4A3FD0',contorno='#FFD34D',linhas=[L('o tio',13.08)])]),
 dict(de=14.06,ate=15.68,midia=V('ruiva',ini=.1),recorte='vo/ruiva.webm',textos=[dict(x=.19,y=.3,tam=96,atras=True,passo=.6,cor='#D9501E',contorno='#FFF8EE',linhas=[L('a mesma',14.12),L('piada',14.42,tam=128)])]),
 dict(de=15.68,ate=18.05,colagem=dict(raios=['#C4261B','#F7B52E','#1F7A5C','#F58A2A'],papel='#F8EBD2',itens=[
   dict(src='vo/i_mesa.jpg',x=.13,y=.25,w=.25,at=15.78,de='esq',giro=-8,foto=True),dict(src='vo/i_massa.jpg',x=.875,y=.27,w=.24,at=15.9,de='dir',giro=9,foto=True),
   dict(src='vo/i_tia.png',x=.285,y=.58,w=.25,at=16.02,de='baixo',giro=-4,gira=10),dict(src='vo/i_ruiva.png',x=.72,y=.6,w=.25,at=16.14,de='baixo',giro=4,gira=10),dict(src='vo/i_tio.png',x=.5,y=.5,w=.36,at=16.26,de='baixo',gira=6),
   dict(src='vo/i_alm.png',x=.1,y=.82,w=.19,at=16.42,de='esq',giro=-10,gira=60,frente=True),dict(src='vo/i_alm.png',x=.91,y=.8,w=.16,at=16.52,de='dir',giro=20,gira=-60,frente=True)]),
   textos=[dict(x=.5,y=.77,tam=104,entra='palavras',cor='#C4261B',contorno='#FFFDF6',entrelinha=.8,linhas=[L('todo mundo',16.2),L('falando',16.6),L('ao mesmo tempo',17.0,tam=94)])]),
 dict(de=18.05,ate=19.62,midia=V('longe2',anda=.02)),
 dict(de=19.62,ate=21.3,midia=V('serve2')),
 dict(de=21.3,ate=25,midia=V('riso',zoom=1.2,x=1,y=.35),recorte='vo/riso.webm',textos=[dict(x=.8,y=.36,tam=108,passo=1,anda=.01,cor='#F9B94F',contorno='#FFFBF5',linhas=[L('a gente',21.36),L('foi pela',21.66),L('família',22.1,tam=124)])]),
]
G=[('por que comida de família',1.46,1.8),('tem um gosto diferente?',2.8,3.95),('Eu acho que a resposta',6.12,7.18),('vai muito além da receita.',7.2,8.8),('Tem a tia, que cozinha',8.89,10.2),('pra vinte pessoas',10.21,11.12),('e ainda acha que é pouco.',11.15,12.66),('Tem o tio, que conta',12.74,14.02),('a mesma piada todo domingo.',14.06,15.66),('E tem todo mundo',15.74,16.2),('Porque, no fim das contas,',18.14,19.6),('a gente nunca foi pela comida.',19.7,21.25)]
r=dict(dur=25,formato='16:9',fps=24,direcao=dict(tema='comida de família',tom='afetivo e bem-humorado',ideia='jantar escuro e quente, cor tirada da comida e da roupa de cada um'),cenas=C,legendas=[dict(t=a,at=b,ate=c) for a,b,c in G],audio='vo/voz.wav',
 musica=[dict(src='vo/musica.mp3',de=0,ate=18.05,ini=0,fade=.06,vol=[[0,.2],[3.95,.2],[4.1,.5],[5.9,.5],[6.1,.2]]),dict(src='vo/musica.mp3',de=19.62,ate=25,ini=19.6,fade=1.1,vol=[[19.62,.24],[22.7,.24],[23.0,.55]])],
 sfx=[dict(src='sons/impacto.mp3',at=4.40,vol=.35),dict(src='sons/click.mp3',at=9.25,vol=.5),dict(src='sons/click.mp3',at=10.42,vol=.5),dict(src='sons/click.mp3',at=13.08,vol=.5),dict(src='sons/whoosh.mp3',at=15.6,vol=.4),dict(src='sons/whoosh.mp3',at=16.15,vol=.3)])
json.dump(dict(roteiro=r),open('roteiro.json','w'),ensure_ascii=False,indent=0)
