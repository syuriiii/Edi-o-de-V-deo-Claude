"""Demonstração dos elementos da 2ª referência (Zache). É mostruário: usa TUDO de uma vez. Vídeo de verdade usa o que o texto pede.
uso: python3 roteiros/espaco_lab.py > lab.json  (mídia em public/demo2: mesa.mp4, sofa.mp4, mar.mp4, mesa_pessoa.webm)"""
import json
def P(s, t, passo=.22, **k):   # "Oi *Marcos*" -> palavras com tempo; * = amarela
    o = []
    for i, w in enumerate(s.split()): o.append({"p": w.replace("*", "").replace("_", " "), "t": round(t + i * passo, 2), "am": "*" in w, **k})
    return o
M, S, R = "demo2/mesa.mp4", "demo2/sofa.mp4", "demo2/mar.mp4"
def com(ps, *ex):
    for i, e in enumerate(ex): ps[i].update(e)
    return ps
c = [
 dict(tipo="fala", src=M, ini=0, de=0, ate=1.7, entra="foco", cam=[dict(t=0, x=540, y=960, z=1), dict(t=.75, x=560, y=930, z=1.1, dur=.5)], textos=[
   dict(tipo="pilha", x=110, y=860, rot=-4, tam=130, palavras=com(P("oi, meu nome é *Marcos*", .1, .2), {}, {}, {"dx": .1}, {"cola": True}, {"tam": 230, "dx": .5}))]),
 dict(tipo="perfil", src=M, ini=1.7, de=1.7, ate=4.2, nome="marcosescreve", nomeReal="Marcos Lima | Roteiro", bio=["Histórias que prendem até o fim", "Aulas toda semana"], rola=2.9,
   posts=[dict(src=R, ini=1), dict(src=S, ini=2, texto="Como *gravar* sozinho?"), dict(cor="", texto="O *gancho* perfeito"), dict(src=M, ini=3, texto="Pare de *enrolar*"), dict(src=S, ini=5, texto="3 erros no *roteiro*"),
          dict(src=R, ini=3), dict(src=S, ini=0), dict(src=M, ini=5, texto="Sua *história*"), dict(src=R, ini=5, texto="Luz *barata*"), dict(src=M, ini=1), dict(src=S, ini=7, texto="*Câmera* ou celular?")], mergulha=6),
 dict(tipo="fala", src=S, ini=0, de=4.2, ate=7.2, entra="foco", cam=[dict(t=4.2, x=300, y=960, z=1.1), dict(t=5.0, x=430, y=930, z=1.12), dict(t=6.2, x=640, y=900, z=1.28)], textos=[
   dict(tipo="pula", texto="Agora", t=4.3, x=305, y=1060, tam=150, desfoca=5.6), dict(tipo="pilha", x=420, y=520, rot=-3, tam=96, desfoca=6.2, palavras=com(P("eu *vou* te *mostrar*", 5.0, .18), {}, {"cola": True}, {}, {"tam": 120})),
   dict(tipo="pilha", x=530, y=870, rot=3, tam=100, palavras=com(P("como eu *escrevo*", 6.2, .2), {}, {"cola": True}, {"tam": 135}))]),
 dict(tipo="mesa", de=7.2, ate=9.8, entra="mosaico", cam=[dict(t=7.2, x=440, y=760, z=1.15, r=3), dict(t=8.0, x=640, y=1130, z=1.15, r=-3), dict(t=8.8, x=420, y=1690, z=1.15, r=2)],
   fotos=[dict(src=R, ini=1, x=170, y=420, rotulo="ideias", t=7.3), dict(src=M, ini=2, x=560, y=880, rotulo="ganchos", t=8.05), dict(src=S, ini=2, x=130, y=1420, rotulo="roteiros", t=8.85)],
   textos=[dict(tipo="mini", fixo=True, x=540, y=1640, tam=36, palavras=P("ideias, ganchos e roteiros", 7.3, .45))]),
 dict(tipo="fala", src=S, ini=3, de=9.8, ate=12.6, entra="recuo", cam=[dict(t=9.8, x=420, y=900, z=1.3), dict(t=10.5, x=600, y=1100, z=1.0)], textos=[
   dict(tipo="pilha", x=330, y=880, tam=120, palavras=com(P("eu... passava", 9.9, .3), {"tam": 80, "italico": True})), dict(tipo="script", x=400, y=930, tam=215, texto="dias e", t=10.5), 
   dict(tipo="chao", texto="HORAS", x=770, y=1480, larg=500, alt=370, t=11.0, antes=P("travado no", 11.5, .25))]),
 dict(tipo="fala", src=M, recorte="demo2/mesa_pessoa.webm", ini=0, de=12.6, ate=15.4, janela=[dict(t=12.7, y=240, h=1300, x=40), dict(t=13.6, y=250, h=1180, x=40)], cam=[dict(t=12.6, x=540, y=960, z=1), dict(t=13.6, x=560, y=880, z=1.04, dur=.6)], textos=[
   dict(tipo="parede", atras=True, texto="TRAVA", x=540, y=1330, alt=1080, t=13.9), dict(tipo="mini", fixo=True, x=540, y=1330, tam=44, palavras=com(P("porque era a *parte* que eu mais *sofria*", 12.75, .3), {}, {}, {}, {}, {"novo": True}))]),
 dict(tipo="celular", tela=dict(src=R, ini=2), nome="marcosescreve", legenda="Ninguém passa do 3º segundo... mais", de=15.4, ate=17.8, janela=[dict(t=0, y=360, h=1100, dur=0), dict(t=16.0, y=230, h=1400)], cam=[dict(t=15.4, x=540, y=930, z=.8, r=-3), dict(t=16.2, x=540, y=960, z=.98, r=-9)],
   textos=[dict(tipo="mini", fixo=True, x=540, y=1330, tam=44, palavras=com(P("vídeo *bonito* mas quem se *importa?*", 15.5, .33), {}, {}, {"novo": True}))]),
 dict(tipo="notas", de=17.8, ate=20.2, data="16 de dezembro de 2026 22:22", palavras=com(P("Criar ✍️ 🔥 🎥 me tirou do quarto.", 17.9, .22), {}, {"t": 18.15}, {"t": 18.28}, {"t": 18.41})),
 dict(tipo="visor", de=20.2, ate=23.2, circulo="#E60012", paradas=[dict(src=R, ini=0, nome="", t=20.2), dict(src=S, ini=6, nome="", t=21.5), dict(src=M, ini=4, nome="", t=22.3)],
   textos=[dict(tipo="mini", fixo=True, x=540, y=1262, tam=42, palavras=com(P("pro *Japão* *Dubai* e_o *Vietnã*", 20.3, .3), {"t": 20.62}, {"t": 20.75}, {"novo": True, "t": 21.5}, {"novo": True, "t": 22.3}, {"t": 22.5}))]),
 dict(tipo="fala", src=S, ini=6, de=23.2, ate=25.2, entra="recuo", frente=dict(lado="dois"), cam=[dict(t=23.2, x=380, y=900, z=1.25)], textos=[dict(tipo="emojis", x=0, y=0, itens=[dict(e="✍️", t=24.0, x=140, y=1150, tam=110), dict(e="📖", t=24.15, x=330, y=860, tam=120), dict(e="🧠", t=24.3, x=640, y=1130, tam=120)]),
   dict(tipo="palavra", x=400, y=1010, tam=110, palavras=P("mas o que *mudou* tudo foi *ouvir*", 23.3, .25))]),
 dict(tipo="grade", de=25.2, ate=28.2, entra="tinta", topo=["/minha história", "[ dez ] [ 2026 ]"], palavras=[*com(P("Quanto da", 25.3, .2), {}, {"cola": True, "italico": True}), dict(p="minha própria", t=25.8, italico=True, dx=.6), dict(p="vida", t=26.3, am=True), dict(p="eu tinha", t=27.0, italico=True, dx=2.5), dict(p="perdido", t=27.3)],
   etiquetas=[dict(p="Família", x=690, y=470, t=25.7), dict(p="Amigos", x=150, y=690, t=26.0), dict(p="Viagens", x=700, y=880, t=26.2), dict(p="Pôr do sol", x=170, y=1130, t=26.5)]),
 dict(tipo="fala", src=S, ini=8, de=28.2, ate=30.6, entra="recuo", cam=[dict(t=28.2, x=540, y=960, z=1.02)], textos=[dict(tipo="rabisco", x=540, y=330, tam=76, linhas=[dict(p="por isso eu criei", t=28.4), dict(p="aulas de roteiro", t=28.95), dict(p="pra criador", t=29.5)])]),
 dict(tipo="fala", src=M, ini=4, de=30.6, ate=32.9, entra="foco", cam=[dict(t=30.6, x=540, y=1100, z=1.2), dict(t=31.2, x=520, y=1000, z=1.22), dict(t=31.8, x=480, y=960, z=1.22)], textos=[dict(tipo="trilha", x=345, y=1590, passo=170, zig=40, tam=130, palavras=P("mas não *escreve* pra *ela*", 30.8, .35))]),
 dict(tipo="ceu", de=32.9, ate=36.2, tela=dict(src=R, ini=2), x=170, y=260, tam=180, palavras=com(P("vamos achar *x* escrever ganchos e roteiros", 33.0, .34), {"italico": True}, {"italico": True, "cola": True}, {"p": "ideias,", "am": False}, {"italico": True}, {"dx": .45}, {"italico": True, "cola": True}, {})),
 dict(tipo="fala", src=M, ini=1, de=36.2, ate=38.4, entra="recuo", cam=[dict(t=36.2, x=560, y=960, z=1.12)], textos=[dict(tipo="palavra", x=560, y=1060, tam=112, palavras=P("Comenta *“Aula”* que eu te *mando* o *passo* a passo", 36.3, .2))]),
]
som = [dict(t=round(x["de"] - .1, 2), src="sons/whoosh.mp3", vol=.45) for x in c[1:]] + [dict(t=t, src="sons/" + s + ".mp3", vol=v) for t, s, v in [(1.0, "swoosh_quick", .7), (4.3, "pop", .6), (7.3, "click", .7), (8.05, "click", .7), (8.85, "click", .7), (11.0, "impacto", .5), (13.9, "impacto", .4), (18.15, "pop", .6), (18.41, "pop", .6), (21.45, "click", .8), (22.25, "click", .8), (26.3, "impacto", .4), (28.95, "swoosh_quick", .6)]]
print(json.dumps({"roteiro": {"dur": 38.4, "cenas": c, "sfx": som}}, ensure_ascii=False, indent=1))
