#!/usr/bin/env python3
"""Planejador do estilo editorial: transcrição (palavras com tempo) -> plano.json + plano.md.

Ele decide o RITMO e a VARIEDADE; o Claude revisa o SENTIDO (destaques, B-roll, cortes).
Nada de ordem fixa (tipo "sempre preto, depois branco"): cada fundo é escolhido pelo conteúdo do
trecho + penalidade por repetição/padrão + sorteio com semente do próprio texto (cada vídeo sai diferente,
o mesmo vídeo sai igual se rodar de novo).

uso:
  planejar.py palavras.json --saida trabalho/plano.json [--video base.mp4] [--broll broll.json]
              [--cta "Texto do botão"] [--semente 7] [--fora-max 0.40]
  planejar.py --conferir trabalho/plano.json --palavras palavras.json [--public remotion/public]

palavras.json: {"palavras":[{"w","ini","fim"}]} (fluxo-rapido) ou [{"w"|"word","start","end"}] (whisper).
broll.json (opcional): [{"src":"broll/b1.mp4","tags":["montanha","topo"],"foco":{"x":.5,"y":.5}}]
  — material do cliente/encontrado, com palavras que ele ilustra. Fotos (.jpg/.png) ganham movimento sozinhas.
"""
import argparse, json, os, random, re, sys, unicodedata, hashlib

STOP = set("""a o as os um uma uns umas de do da dos das no na nos nas em por para pra pro com sem sob que se
e ou mas nem ja já não nao sim é e eu tu ele ela nós nos vos eles elas você voce vocês voces me te lhe lhes
meu minha meus minhas teu tua seu sua seus suas nosso nossa isso isto aquilo esse essa este esta aquele aquela
ao aos à às pelo pela pelos pelas como quando onde quem qual quais muito muita mais menos bem só so tão tao
foi era ser ter tem tinha vai vou está esta estar estou estão fica ficar aqui ali lá la então entao porque
pq tipo assim também tambem até ate todo toda todos todas algo alguém agora hoje ainda sempre nunca dessas
desse dessa nesse nessa num numa""".split())
# palavras que "pedem" destaque (emoção / tema / virada); a lista é só um empurrão, o tamanho e a posição contam
FORTES = set("""coração coracao deus jesus senhor fé fe amor vida alegria felicidade feliz paz sonho sonhos topo
subida objetivo propósito proposito verdade verdadeira família familia luta vitória vitoria medo coragem força forca
esperança esperanca futuro sucesso resultado dinheiro tempo liberdade mudança mudanca segredo erro problema solução
solucao nunca sempre impossível impossivel diferente único unico melhor pior primeiro último ultimo""".split())
TEMAS = {  # palavra -> cenas ilustradas que combinam (motion próprio, sem banco de imagens)
    "montanha": ["montanha"], "subida": ["montanha"], "subir": ["montanha"], "subiu": ["montanha"], "objetivo": ["montanha"],
    "alcançar": ["montanha"], "alcancar": ["montanha"], "topo": ["montanha_topo"], "cume": ["montanha_topo"],
    "deus": ["luz"], "jesus": ["luz"], "senhor": ["luz"], "fé": ["luz"], "oração": ["luz"], "oracao": ["luz"],
    "coração": ["luz"], "coracao": ["luz"], "céu": ["luz"], "luz": ["luz"],
}
LIGHT = {"papel", "papel_arcos"}
OFF = {"hud", "preto", "papel", "papel_arcos", "montanha", "montanha_topo", "luz", "lista", "broll"}


def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def carregar(p):
    d = json.load(open(p))
    ws = d["palavras"] if isinstance(d, dict) and "palavras" in d else d["words"] if isinstance(d, dict) else d
    out = []
    for w in ws:
        t = (w.get("w") or w.get("word") or "").strip()
        ini = next(w[k] for k in ("ini", "start", "s") if k in w); fim = next(w[k] for k in ("fim", "end", "e") if k in w)
        if t: out.append({"w": t, "ini": float(ini), "fim": float(fim)})
    return out


def frases(ws):
    """quebra em frases curtas: pontuação, pausa > 0,35 s ou 7 palavras."""
    F, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        gap = ws[i + 1]["ini"] - w["fim"] if i + 1 < len(ws) else 9
        if re.search(r"[.?!;:,]$", w["w"]) or gap > 0.35 or len(cur) >= 7:
            F.append(cur); cur = []
    if cur: F.append(cur)
    return F


def enumeracoes(F):
    """junta frases curtas seguidas terminadas em vírgula (>= 3) numa só: é uma lista ("amizade, trabalho, estudo")."""
    out, i = [], 0
    curta = lambda f: len([w for w in f if norm(w["w"]) not in STOP]) <= 2 and len(f) <= 3
    while i < len(F):
        j = i
        while j < len(F) and curta(F[j]) and re.search(r",$", F[j][-1]["w"]): j += 1
        if j - i >= 3:
            out.append(("lista", sum(F[i:j], []))); i = j
        else:
            out.append(("", F[i])); i += 1
    return out


def blocos(F):
    """junta frases em blocos de 1,2–4,5 s (uma ideia por bloco). Listas viram um bloco próprio."""
    B, cur = [], []
    for marca, f in enumeracoes(F):
        if marca == "lista":
            if cur: B.append(cur); cur = []
            B.append(f); continue
        if cur and (f[-1]["fim"] - cur[0]["ini"] > 4.5 or re.search(r"[.?!]$", cur[-1]["w"])):
            B.append(cur); cur = []
        cur = cur + f
        if cur[-1]["fim"] - cur[0]["ini"] >= 1.2 and re.search(r"[.?!,]$", cur[-1]["w"]) and len(cur) >= 3:
            B.append(cur); cur = []
    if cur:
        if B and cur[-1]["fim"] - cur[0]["ini"] < 0.8: B[-1] += cur
        else: B.append(cur)
    return B


def linhas_curtas(ws, maxc=20):
    """quebra palavras em linhas pequenas por LARGURA (~20 caracteres cabem com a indentação da pilha)."""
    L, cur = [], []
    for w in ws:
        if cur and len(" ".join(x["w"] for x in cur + [w])) > maxc: L.append(cur); cur = []
        cur.append(w)
    if cur: L.append(cur)
    return L


def nota(w, k, n):
    b = norm(w["w"])
    if not b or b in STOP or len(b) < 3: return -9
    s = min(len(b), 10) * 0.35 + (3 if b in FORTES else 0) + (1.2 if k == n - 1 else 0) + (0.8 if re.search(r"[.?!,]$", w["w"]) else 0)
    return s


def classificar(b):
    txt = " ".join(w["w"] for w in b)
    n = len(b)
    if txt.strip().endswith("?") and n <= 4: return "pergunta", None
    # lista: >= 3 itens curtos separados por vírgula (ou "e")
    itens = [p for p in re.split(r",", txt) if p.strip()]
    if len(itens) >= 3 and all(len(p.split()) <= 3 for p in itens[:-1]): return "lista", None
    # nome próprio / tema em sequência de maiúsculas ("A Subida", "Encontro Jovem")
    caps = [k for k, w in enumerate(b) if w["w"][:1].isupper() and k > 0]
    best = max(range(n), key=lambda k: nota(b[k], k, n))
    sc = nota(b[best], best, n)
    if sc < 3.2: return "legenda", None
    return ("destaque" if sc >= 4.4 else "destaque_fraco"), best


def escolher_fundo(tipo, b, hist, rng, fora, total, broll_ok):
    """escolhe o fundo do bloco. hist = fundos anteriores (mais recente por último)."""
    palavras = {norm(w["w"]) for w in b}
    ops = {"fala": 3.0, "desfoque": 0.6, "hud": 0.8, "preto": 0.5, "papel": 0.7, "papel_arcos": 0.6}
    if tipo == "pergunta": ops.update(fala=0.6, papel=2.2, papel_arcos=1.6, preto=1.6, hud=1.4, desfoque=1.2)
    if tipo == "legenda": ops.update(fala=5.0, desfoque=0.3, hud=0.2, preto=0.2, papel=0.2, papel_arcos=0.2)
    if tipo == "destaque": ops.update(fala=2.6, desfoque=1.0, hud=1.0, papel=0.9, papel_arcos=0.8, preto=0.6)
    for p in palavras:
        for cena in TEMAS.get(p, []): ops[cena] = ops.get(cena, 0) + 2.0
    if broll_ok: ops["broll"] = 3.5
    # variedade: nunca o mesmo fundo "fora da fala" duas vezes seguidas; nada de padrão repetido (ex.: hud->papel sempre)
    ultimos = [h for h in hist if h != "fala"][-3:]
    for k in list(ops):
        if k == "fala": continue
        if ultimos and k == ultimos[-1]: ops[k] *= 0.05
        elif k in ultimos: ops[k] *= 0.35
        if ultimos and len(ultimos) >= 2 and (ultimos[-1], k) in zip(ultimos, ultimos[1:]): ops[k] *= 0.3
        if ultimos and ((k in LIGHT) == (ultimos[-1] in LIGHT)) and k not in ("broll", "desfoque"): ops[k] *= 0.8
    if hist and hist[-1] != "fala":           # respiro: depois de cena fora da fala, volta para a fala com mais chance
        ops["fala"] *= 2.2
    if total and fora / total > FORA_MAX:     # cota de tempo fora do rosto estourada
        for k in list(ops):
            if k in OFF: ops[k] *= 0.1
    ks = list(ops); r = rng.random() * sum(ops.values()); acc = 0
    for k in ks:
        acc += ops[k]
        if r <= acc: return k
    return "fala"


def planejar(a):
    ws = carregar(a.palavras)
    if not ws: sys.exit("sem palavras")
    texto = " ".join(w["w"] for w in ws)
    rng = random.Random(a.semente if a.semente is not None else int(hashlib.md5(texto.encode()).hexdigest()[:8], 16))
    broll = json.load(open(a.broll)) if a.broll else []
    usados = set()
    B = blocos(frases(ws))
    dur = a.duracao or round(ws[-1]["fim"] + 1.2, 2)
    P = {"duracao": dur, "video": a.video, "zoom_base": 1.18, "zooms": [], "cenas": [], "broll": [], "textos": [],
         "flashes": [], "sfx": []}
    hist, fora, linhas, hist_tipos = [], 0.0, [], []
    for i, b in enumerate(B):
        t0, t1 = b[0]["ini"], (B[i + 1][0]["ini"] if i + 1 < len(B) else dur)
        tipo, hk = classificar(b)
        # ritmo: destaque fraco logo depois de outro destaque vira legenda (pilha toda hora cansa)
        if tipo == "destaque_fraco":
            tipo = "legenda" if hist_tipos and hist_tipos[-1] == "destaque" else "destaque"
        hist_tipos.append(tipo)
        # B-roll disponível que combina com as palavras do bloco
        match = None
        for k, item in enumerate(broll):
            if k in usados: continue
            if {norm(t) for t in item.get("tags", [])} & {norm(w["w"]) for w in b}: match = k; break
        if i == 0 or i == len(B) - 1 or (t1 - t0 < 1.0 and tipo != "pergunta"):
            fundo = "fala"                          # gancho com o rosto; bloco curto não troca de fundo
        elif tipo == "lista":
            fundo = "lista"
        else:
            fundo = escolher_fundo(tipo, b, hist, rng, fora, t0, match is not None)
            if fundo == "broll" and match is None: fundo = "fala"
        if fundo not in ("fala", "desfoque"): fora += t1 - t0
        hist.append(fundo)
        frase = lambda ws_: " ".join(f"{w['w']}@{w['ini']:.2f}" for w in ws_)
        motivo = tipo
        # ---------- fundo ----------
        if fundo == "broll":
            item = broll[match]; usados.add(match)
            trat = item.get("tratamento") or rng.choice(["janela", "split", "janela", "tela_cheia"])
            P["broll"].append({"src": item["src"], "de": round(t0, 2), "ate": round(t1, 2), "tratamento": trat,
                               **({"foco": item["foco"]} if item.get("foco") else {})})
            motivo += f" · B-roll {item['src']} ({trat})"
        elif fundo == "lista":
            itens = [p.strip() for p in re.split(r",", " ".join(w["w"] for w in b)) if p.strip()]
            tempos, k = [], 0
            for it in itens:
                pal = it.split(); n = len(pal)
                j = next((m for m in range(n) if norm(pal[m]) not in STOP), 0)
                tempos.append(f"{pal[j].strip(',.').capitalize()}@{b[min(k + j, len(b) - 1)]['ini']:.2f}"); k += n
            P["cenas"].append({"tipo": "lista", "de": round(t0, 2), "ate": round(t1, 2), "itens": " ".join(tempos[:-1]),
                               "final": {"texto": itens[-1].strip(" ,.").capitalize(), "em": round(b[-1]["ini"], 2)}})
        elif fundo != "fala":
            P["cenas"].append({"tipo": fundo, "de": round(t0, 2), "ate": round(t1, 2)})
        # ---------- texto ----------
        if fundo == "lista":
            pass
        elif fundo == "broll" and P["broll"][-1]["tratamento"] == "split":
            parts, cur = [], []
            for w in b:
                cur.append(w)
                if len(cur) >= 4 or re.search(r"[.?!,]$", w["w"]): parts.append(cur); cur = []
            if cur: parts.append(cur)
            P["textos"].append({"tipo": "pilula", "ate": round(t1, 2), "blocos": [{"texto": " ".join(w["w"] for w in p), "em": round(p[0]["ini"], 2)} for p in parts]})
        elif tipo == "pergunta":
            pre = [w for w in b[:-2]] if len(b) > 2 else []
            heavy = b[len(pre):]
            linhas_ = [{"k": "small", "p": frase(l)} for l in linhas_curtas(pre)] + [{"k": "heavy", "p": " ".join(f"{w['w'].upper()}@{w['ini']:.2f}" for w in heavy)}]
            P["textos"].append({"tipo": "pilha", "ate": round(t1, 2), "linhas": linhas_})
        elif tipo == "destaque":
            antes, hero, depois = b[:hk], b[hk], b[hk + 1:]
            # no máx. 10 palavras pequenas antes do destaque; o que sobrar no começo vira legenda (nada fica sem texto)
            if len(antes) > 10:
                extra, antes = antes[:-10], antes[-10:]
                P["textos"].append({"tipo": "legenda", "ate": round(antes[0]["ini"], 2), "blocos": [frase(extra[j:j + 4]) for j in range(0, len(extra), 4)]})
                motivo += " · começo em legenda"
            if len(linhas_curtas(antes)) > 2:   # no máx. 2 linhas pequenas antes; o resto vira legenda
                ll = linhas_curtas(antes); extra = sum(ll[:-2], []); antes = sum(ll[-2:], [])
                P["textos"].append({"tipo": "legenda", "ate": round(antes[0]["ini"], 2), "blocos": [frase(extra[j:j + 4]) for j in range(0, len(extra), 4)]})
            ls = [{"k": "small", "p": frase(l)} for l in linhas_curtas(antes)]
            ls.append({"k": "hero", "p": f"{hero['w']}@{hero['ini']:.2f}"})
            ls += [{"k": "small", "p": frase(l)} for l in linhas_curtas(depois)]
            P["textos"].append({"tipo": "pilha", "ate": round(t1, 2), "linhas": ls})
            if fundo == "fala":
                esc = rng.choice([1.30, 1.34, 1.38])
                P["zooms"].append({"de": round(max(0, hero["ini"] - 0.9), 2), "ate": round(t1, 2), "escala": esc, "seco": rng.random() < 0.7})
        else:
            ch, cur = [], []
            for w in b:
                cur.append(w)
                if len(" ".join(x["w"] for x in cur)) >= 22 or re.search(r"[.?!,]$", w["w"]): ch.append(cur); cur = []
            if cur: ch.append(cur)
            P["textos"].append({"tipo": "legenda", "ate": round(t1, 2), "blocos": [frase(c) for c in ch]})
            if fundo == "fala" and rng.random() < 0.5:
                P["zooms"].append({"de": round(t0, 2), "ate": round(t1, 2), "escala": 1.08})   # respiro (abre)
        # flash: no máx. 2 por vídeo, só entrando em papel depois de fala
        if fundo in LIGHT and len(P["flashes"]) < 2 and len(hist) > 1 and hist[-2] == "fala" and rng.random() < 0.5:
            P["flashes"].append(round(t0, 2))
        linhas.append(f"| {t0:5.1f}–{t1:5.1f} | {' '.join(w['w'] for w in b)[:70]} | {fundo} | {motivo} |")
    if a.cta:
        P["cta"] = {"texto": a.cta, "de": round(max(0, dur - 3.0), 2), "ate": dur}
    P["fim_preto"] = {"de": round(dur - 0.9, 2), "ate": dur}
    json.dump(P, open(a.saida, "w"), ensure_ascii=False, indent=1)
    fundos = [h for h in hist if h != "fala"]
    md = ["# Plano da edição (rascunho do planejar.py — revise o SENTIDO)", "",
          f"- duração {dur:.1f}s · {len(B)} blocos · fora do rosto {fora / dur:.0%} (máx {FORA_MAX:.0%})",
          f"- sequência de fundos: {' → '.join(fundos) or '(só fala)'}", "",
          "| tempo | falado | fundo | motivo |", "|---|---|---|---|"] + linhas + ["",
          "Revisar: destaque é a palavra que carrega a ideia? B-roll mostra EXATAMENTE o que é falado?",
          "Trecho concreto sem B-roll (lugar, ação, objeto) → buscar material (MANUAL §B-roll) e pôr em broll.json."]
    open(os.path.splitext(a.saida)[0] + ".md", "w").write("\n".join(md) + "\n")
    print(f"PRONTO: {a.saida} (+ .md) · fundos: {' → '.join(fundos) or 'só fala'}")


def conferir(a):
    P = json.load(open(a.conferir)); ws = carregar(a.palavras) if a.palavras else []
    msgs, ok = [], True
    def ruim(m):
        nonlocal ok; ok = False; msgs.append("❌ " + m)
    # 1) toda palavra falada aparece em algum texto (legenda certinha)
    tem = set()
    for x in P["textos"]:
        if x["tipo"] == "pilula":
            for b in x["blocos"]:
                for w in b["texto"].split(): tem.add((norm(w), round(b["em"], 1)))
        else:
            src = [l["p"] for l in x["linhas"]] if x["tipo"] == "pilha" else x["blocos"]
            for s in src:
                for t in s.split():
                    i = t.rfind("@"); tem.add((norm(t[:i]), round(float(t[i + 1:]), 1)))
    for c in P["cenas"]:
        if c["tipo"] == "lista":
            for t in (c.get("itens") or "").split():
                i = t.rfind("@"); tem.add((norm(t[:i]), round(float(t[i + 1:]), 1)))
            for w in c["final"]["texto"].split(): tem.add((norm(w), None))
    nomes = {n for n, _ in tem}
    listas = [(c["de"], c["ate"]) for c in P["cenas"] if c["tipo"] == "lista"]
    falt = [w for w in ws if norm(w["w"]) and norm(w["w"]) not in nomes
            and not (norm(w["w"]) in STOP and any(a0 <= w["ini"] < a1 for a0, a1 in listas))]  # "um/uma" da lista podem sair
    if falt: ruim(f"{len(falt)} palavra(s) faladas sem texto: " + ", ".join(f"{w['w']}@{w['ini']:.1f}" for w in falt[:12]))
    # 2) textos sobrepostos
    jan = []
    for x in P["textos"]:
        ts = [b["em"] for b in x["blocos"]] if x["tipo"] == "pilula" else [float(t[t.rfind('@') + 1:]) for s in ([l["p"] for l in x["linhas"]] if x["tipo"] == "pilha" else x["blocos"]) for t in s.split()]
        jan.append((min(ts), x["ate"]))
    jan.sort()
    for (a0, a1), (b0, b1) in zip(jan, jan[1:]):
        if b0 < a1 - 0.08: ruim(f"textos sobrepostos em {b0:.2f}s (um termina {a1:.2f})")
    # 3) variedade
    seq = sorted([(c["de"], c["tipo"]) for c in P["cenas"]] + [(b["de"], "broll:" + b["tratamento"]) for b in P["broll"]])
    tipos = [t for _, t in seq]
    # montagem de "flashes" (tela_cheia colados, cortes rápidos) conta como uma cena só
    tipos = [t for k, t in enumerate(tipos) if not (k and t == "broll:tela_cheia" and tipos[k - 1] == t)]
    for x, y in zip(tipos, tipos[1:]):
        if x == y and x != "broll:janela": ruim(f"fundo repetido em sequência: {x}")
    pares = list(zip(tipos, tipos[1:]))
    rep = {p for p in pares if pares.count(p) > 1 and p[0] != p[1]}
    if rep: msgs.append("⚠️ padrão repetido (parece fórmula): " + ", ".join(f"{p}→{q}" for p, q in rep))
    iv = sorted([(c["de"], c["ate"]) for c in P["cenas"] if c["tipo"] != "desfoque"] + [(b["de"], b["ate"]) for b in P["broll"] if b["tratamento"] != "split"])
    fora, fim_ = 0.0, -1.0   # união dos intervalos (janela sobre papel/HUD não conta duas vezes)
    for a0, a1 in iv:
        a0 = max(a0, fim_)
        if a1 > a0: fora += a1 - a0; fim_ = a1
    if fora / P["duracao"] > 0.5: msgs.append(f"⚠️ {fora / P['duracao']:.0%} do vídeo sem o rosto (ideal ≤ 40%)")
    # 4) arquivos
    if a.public:
        for f in [P["video"]] + [b["src"] for b in P["broll"]] + [s["arq"] for s in P.get("sfx", [])] + ([P["musica"]["arq"]] if P.get("musica") else []):
            if not os.path.exists(os.path.join(a.public, f)): ruim(f"arquivo faltando em public/: {f}")
    msgs.append(f"fundos: {' → '.join(tipos) or 'só fala'}")
    print("\n".join(msgs)); print("tudo certo ✅" if ok else "corrigir ❌")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("palavras", nargs="?"); ap.add_argument("--saida", default="plano.json")
    ap.add_argument("--video", default="base.mp4"); ap.add_argument("--broll"); ap.add_argument("--cta")
    ap.add_argument("--semente", type=int); ap.add_argument("--duracao", type=float)
    ap.add_argument("--fora-max", type=float, default=0.40)
    ap.add_argument("--conferir"); ap.add_argument("--palavras", dest="palavras_c"); ap.add_argument("--public")
    a = ap.parse_args()
    FORA_MAX = a.fora_max
    if a.conferir:
        a.palavras = a.palavras_c or a.palavras; conferir(a)
    else:
        planejar(a)
