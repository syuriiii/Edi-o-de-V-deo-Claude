"""Demo do estilo piada-visual: "Café fiado". Sintaxe, não molde (o roteiro do seu vídeo pede outras piadas).
   python3 piada-cafe.py palavras.json saida.json [9:16]     mídia em public/cafe/ (não vai para o Git)"""
import json, sys
W = json.load(open(sys.argv[1]))["words"]; V = len(sys.argv) > 3 and sys.argv[3] == "9:16"
def q(p, n=1, fim=False):                      # tempo da n-ésima vez que a palavra é dita (tolera pontuação)
    k = [w for w in W if w["w"].strip('.,?!"').lower() == p.lower()][n - 1]; return k["e" if fim else "s"]
A = .04                                        # imagem e palavra entram 1 quadro antes da voz
C, T, X = [], [], []
def cena(at, fundo, **k): C.append(dict(de=round(max(0, at - A), 3), fundo=fundo, **k))
def pal(p, n=1, w=None, **k): return dict(w=w or p, at=round(max(0, q(p, n) - A), 3), **k)
def som(s, at, vol=.5): X.append(dict(src=f"sons/{s}.mp3", at=round(max(0, at), 3), vol=vol))
def des(mundo, *p, **k): return dict(tipo="desenho", mundo=mundo, pecas=list(p), **k)
BY = -235                                      # pés do boneco perto do pé do quadro
clau = lambda pose="parado", x=0, **k: dict(dict(p="boneco", pose=pose, x=x, y=BY), **k)
chao = lambda x=0: dict(p="sombra", x=x, y=BY + 588)
nome = lambda x=0, **k: dict(p="placa", texto="Cláudio_CLT", x=x, y=BY - 150, **k)

cena(0, dict(tipo="midia", src="cafe/cafe.mp4", foco=[50, 62]), zoom=[1.02, 1.08])
T.append(dict(de=q("Café"), ate=q("Esse") - A, linhas=[
    dict(estilo="grossa", escala=.62, dx=-.03, palavras=[pal("Café", w="café"), pal("não"), pal("te"), pal("dá")]),
    dict(estilo="serifa", escala=1.15, cor="limao", dx=.05, palavras=[pal("energia", w="energia.")])]))
cena(q("Esse"), des("claro", chao(), clau(), nome(em=round(q("Cláudio") - A, 3)))); som("pop", q("Cláudio") - A, .6)
dx = -190 if V else -330
cena(q("Quem"), des("claro", chao(dx), clau(x=dx), nome(dx), dict(p="video", src="cafe/quem.webm", w=2300 if V else 1500, h=1294 if V else 844, x=330 if V else 300, y=246 if V else 80, ini=2.2)))
n = q("trabalhador") - A
cena(q("Cláudio", 3), des("claro", chao(), clau(gravata="#D8342E"), nome(), dict(p="papel", linhas=["BOLETO", "vence: ontem"], x=-270, y=-120, giro=-12, tam=46, cor="#FFF2B8", em=n),
     dict(p="maleta", x=98, y=BY + 380, cor="#C98A4B", em=n), dict(p="relogio", hora="5:59", x=280, y=-150, s=.42, giro=10, cor="#BFE3FF", em=n))); som("pop", n, .7)
cena(q("6"), des("claro", dict(p="relogio", hora="6:00", s=1.25), dict(p="raios", s=1.45)), zoom=[1, 1.05]); som("click", q("6") - A, .7)
cena(q("Cláudio", 4), des("claro", dict(p="estante", y=-60), chao(), clau("bebe"), dict(p="xicara", x=82, y=BY + 22, s=.62, em=round(q("café", 2) - .3, 3))), zoom=[1, 1.06]); som("deep_bloop_cartoon_gulp", q("café", 2), .7)
cena(q("fica") - .08, dict(tipo="midia", src="cafe/ligado.mp4", ini=.35, foco=[50, 12]), entra="branco"); som("impacto", q("fica") - .1, .6)
cena(q("Só"), des("claro", dict(p="bateria", nivel=.62, s=1.1, cor="#7BD66B", ate=round(q("nenhuma") - A, 3)), dict(p="bateria", nivel=.05, s=1.1, cor="#ED2023", em=round(q("nenhuma") - A, 3)),
     dict(p="texto", texto="energia de verdade", y=235, tam=70)), zoom=[1, 1.05]); som("say_no_sad_trombone", q("nenhuma") - A, .45)
cena(q("Ele"), des("claro", dict(p="moita", y=130, s=1.0), dict(p="video", src="cafe/homer.webm", w=1150, h=647, x=0, y=60, ini=.35, vel=1.45), dict(p="moita", x=30, y=235, s=.86), dict(p="placa", texto="cansaço_oficial", x=0, y=-310, ate=round(q("cansaço", fim=True), 3))))
cena(q("3"), dict(tipo="cartela", linhas=["TRÊS HORAS", "DEPOIS"]), entra="acende", durEntra=.25); som("time_skip", q("3") - .1, .5)
px = 150 if V else 260
cena(q("o", 4), des("escuro", dict(p="porta", x=px, y=30), clau("parado", px, s=.86, chapeu=True, oculos=True), dict(p="placa", texto="Cansaço", x=px, y=-425, em=round(q("cansaço", 2) - A, 3)), clau("caido", -230 if V else -330, s=.95)), zoom=[1, 1.07]); som("ominous_boom_vine_style", q("cansaço", 2) - A, .7)
cena(q("com"), des("escuro", clau("costas", -170 if V else -420, s=1.25 if V else 1) | dict(y=330 if V else 110), dict(p="papel", linhas=["VOCÊ DEVE:", "1 SONECA", "+ JUROS"], estrela=2, x=170 if V else 420, y=-330 if V else -40, tam=78)), foco=[12, 45], abre=dict(de=1.75, at=round(q("com") + .02, 3), dur=.55)); som("money_ching_8bit", q("juros") + .05, .6)
cena(q("E", 2), des("escuro", clau("pensa", s=2.1, y=-120, esp=5)))
v = q("outro") - A
xic = lambda x, y, at: dict(p="xicara", x=x, y=y, s=.62, em=round(at, 3))
b = clau("bebe", -120 if V else -260)
m = 200 if V else 330
cena(q("Toma", 2), des("escuro", b, dict(p="xicara", x=b["x"] + 82, y=BY + 22, s=.62), dict(p="mesa", x=m, y=190, s=.9), xic(m - 130, 146, v), xic(m, 146, v + .13), xic(m + 130, 146, v + .26), xic(m - 66, 58, v + .39), xic(m + 66, 58, v + .52), xic(m, -30, v + .65), virar=round(v, 3)))
for i in range(6): som("pop", v + .13 * i, .5)
fim_m = q("6", 2) + .75
ORD = [12, 11, 10, 8, 6, 3, 1]; dur = (q("6", 2) - A - q("Agora")) / len(ORD)
cena(q("Agora"), dict(tipo="memoria", cenas=[dict(cena=i, dur=round(dur, 3)) for i in ORD] + [dict(cena=5, t=round(q("café", 2), 3), dur=9)])); som("rewind", q("Agora"), .5)
cena(q("Pois"), des("escuro", clau("ombros", s=2.1, y=-120, esp=5)))
cena(q("não", 3), dict(tipo="liso"))
T.append(dict(de=q("não", 3) - A, ate=q("era", 2) - A, linhas=[dict(estilo="grossa", escala=.62, dx=-.12, palavras=[pal("não", 3), pal("era")]), dict(estilo="serifa", escala=1.1, cor="limao", palavras=[pal("energia", 3, w="energia.")])]))
ab = clau("oferece", -90, s=1.9, y=-150, chapeu=True, oculos=True, esp=5)
cena(q("era", 2), des("escuro", ab), zoom=[1.05, 1.12]); som("ominous_boom_vine_style", q("empréstimo") - A, .6)
T.append(dict(de=q("era", 2) - A, ate=q("empréstimo", fim=True) + .5, largura=.62 if not V else .84, brilho="vermelho", linhas=[dict(estilo="grossa", escala=.6, dx=-.16, palavras=[pal("era", 2)]), dict(estilo="serifa", escala=1.1, cor="vermelho", palavras=[pal("empréstimo", w="empréstimo.")])]))
f = q("empréstimo", fim=True) + .5
cena(f + A, dict(tipo="liso"))
T.append(dict(de=f, ate=f + 1.7, escurece=0, largura=.56 if not V else .8, linhas=[dict(estilo="mao", cor="ambar", palavras=[dict(w="cafe_fiado.mp4", at=f)]), dict(estilo="mao", escala=.52, palavras=[dict(w="(a soneca vence amanhã)", at=f)])]))
fim = f + 1.9
for a, b in zip(C, C[1:] + [dict(de=fim)]): a["ate"] = b["de"]
PIADA = ['ao pé da letra: o café bonito que vai ser desmentido', 'coisa vira personagem de jogo', 'interrupção: outro universo entra procurando o Cláudio', 'trabalhador normal = boleto vencido e 5:59', 'o relógio grita', 'bebe como poção', 'troca de universo: ligadão = festa do filme', 'contradição: a bateria não encheu', 'ao pé da letra: o cansaço se esconde na moita', 'passagem de tempo de desenho antigo', 'o cansaço vira cobrador de chapéu', 'sentido duplo de juros: a conta é de soneca', 'pausa para pensar', 'a solução é o problema: pilha de xícaras', 'rebobinar até o café que mudou de sentido', 'dar de ombros', 'tela limpa para a frase séria', 'o cobrador atrás da palavra', 'assinatura']
for c, p in zip(C, PIADA): c["piada"] = p
R = dict(formato="9:16" if V else "16:9", dur=round(fim, 2), direcao=dict(tema="café e cansaço", tom="ironia de professor", ideia="o café é um agiota do sono: tudo vira dívida"),
    audio="cafe/voz2.wav", musica="cafe/musica.mp3", musicaIni=0, sfx=X, cenas=C, textos=T)
json.dump(dict(roteiro=R), open(sys.argv[2], "w"), ensure_ascii=False, indent=1); print(len(C), "cenas", R["dur"], "s")
for i, c in enumerate(C): print(i, c["de"], c["ate"], c["fundo"]["tipo"])
