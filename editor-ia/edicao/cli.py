"""Comando único do projeto. Toda edição passa por aqui, nesta ordem:

  ./editar preparar --fonte <vídeos|pasta> --projeto ~/projetos/<nome> [--perfil testemunho]
      → sincroniza as câmeras pelo áudio, transcreve o mestre, classifica as falas. Leia resumo.md e falas.md.
  (Claude escreve trabalho/historia.json — ver skill editar-testemunho)
  ./editar montar --projeto ... --rascunho      → vídeo leve + quadros de conferência + conferencia.md
  ./editar montar --projeto ...                 → final em entregas/ + conferencia.md
  ./editar musica "<termo>" [--baixar ID --saida arq.mp3]   (busca de trilha/efeito no catálogo licenciado)
"""
import argparse
import glob
import os
import shutil
import sys

from . import destaque3d, cameras, conferencia, falantes, legenda, montagem, motion, multicam, render, trilha
from .transcrever import transcrever
from .util import ASSETS, SR_MIX, curva_exposicao, extrair_wav, gravar_json, ler_json, ler_wav, perfil, sh, sonda, tc

EXT = (".mp4", ".mov", ".m4v", ".mkv")


def _videos(fontes):
    out = []
    for f in fontes:
        if os.path.isdir(f):
            out += sorted(p for p in glob.glob(os.path.join(f, "**", "*"), recursive=True) if p.lower().endswith(EXT))
        else:
            out.append(f)
    return out


def preparar(a):
    P = os.path.expanduser(a.projeto)
    T = os.path.join(P, "trabalho")
    os.makedirs(T, exist_ok=True)
    vids = _videos(a.fonte)
    if not vids:
        sys.exit("nenhum vídeo encontrado")
    print(f"[1/4] sincronizando {len(vids)} câmera(s) pelo áudio...")
    mc = multicam.analisar(vids, T, a.mestre)
    mc["perfil"] = a.perfil
    gravar_json(os.path.join(T, "multicam.json"), mc)
    mestre = mc["cameras"][mc["mestre"]]
    extrair_wav(mestre["arq"], os.path.join(T, "mestre48.wav"), sr=SR_MIX)
    for i, c in enumerate(mc["cameras"]):  # um quadro de cada câmera para identificar frente/lateral
        t = max(c["cobre"][0], 0) + c["offset"] + 30
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{min(t, c['dur'] - 1):.2f}", "-i", c["arq"], "-frames:v", "1",
            "-vf", "scale=640:-2", os.path.join(T, f"cam{i}.jpg")])
    print("[2/4] transcrevendo o áudio mestre (palavra a palavra)...")
    tr = transcrever(mc["audio_mestre"], os.path.join(T, "transcricao.json"), a.modelo)
    print("[3/4] separando quem fala e o que é história x bastidor...")
    x, _ = ler_wav(mc["audio_mestre"])
    falas = falantes.medir(falantes.segmentar(tr["palavras"]), x)
    prot = falantes.perfil_protagonista(falas)
    falas = falantes.classificar(falas, prot)
    gravar_json(os.path.join(T, "falas.json"), {"protagonista": prot, "falas": falas})
    with open(os.path.join(P, "falas.md"), "w") as f:
        f.write(falantes.resumo_md(falas, prot))
    print("[4/4] resumo")
    lin = ["# Resumo", f"Perfil: {a.perfil}", f"Áudio mestre: cam{mc['mestre']} (voz mais limpa)", "", "| cam | arquivo | offset | confiança | cobre | imagem ruim |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(mc["cameras"]):
        ruins = sum(b - a for a, b in c["ruins"])
        lin.append(f"| {i} | {os.path.basename(c['arq'])} {c['w']}x{c['h']} {c['hdr'] or 'SDR'} | {c['offset']:+.3f}s | "
                   f"{c['confianca']} | {tc(c['cobre'][0])}–{tc(c['cobre'][1])} | {ruins:.0f}s |")
    lin += ["", f"Falas: {len(falas)} · duração bruta {tc(mestre['dur'])}", "Quadros das câmeras: trabalho/cam*.jpg "
            "(veja qual é FRENTE e qual é LATERAL e anote em historia.json → cameras).", "Próximo: ler falas.md e escrever trabalho/historia.json."]
    for i, c in enumerate(mc["cameras"]):
        if c.get("trechos"):
            lin.append(f"⚠️ cam{i} perdeu/ganhou tempo no meio da gravação: sincronia por trecho "
                       + ", ".join(f"desde {tc(t)} {o:+.3f}s" for t, o in c["trechos"])
                       + ". Nas zonas de salto a câmera não é usada.")
    if any(c["confianca"] < 8 for c in mc["cameras"]):
        lin.append("⚠️ Sincronia com confiança baixa: confira o rascunho (boca x som) antes do final.")
    with open(os.path.join(P, "resumo.md"), "w") as f:
        f.write("\n".join(lin) + "\n")
    print("\n".join(lin))


def montar(a):
    P = os.path.expanduser(a.projeto)
    T = os.path.join(P, "trabalho")
    mc = ler_json(os.path.join(T, "multicam.json"))
    hist = ler_json(os.path.join(T, "historia.json"))
    if not hist:
        sys.exit("falta trabalho/historia.json")
    cfg = perfil(mc.get("perfil", "testemunho"))
    cfg["cameras"].update(hist.get("cameras", {}))
    fl = ler_json(os.path.join(T, "falas.json"))
    falas, palavras = fl["falas"], ler_json(os.path.join(T, "transcricao.json"))["palavras"]
    x, _ = ler_wav(mc["audio_mestre"])
    en = montagem.Energia(x)
    mestre = mc["cameras"][mc["mestre"]]
    if hist.get("exposicao"):   # clareia só as câmeras do protagonista (meios-tons; preto continua preto)
        for c in mc["cameras"]:
            c["ajuste"] = curva_exposicao(float(hist["exposicao"]))
    fmt = hist.get("formato", cfg["formato"])
    if fmt == "auto":
        fmt = "16:9" if mestre["w"] >= mestre["h"] else "9:16"
    W, H = (1920, 1080) if fmt == "16:9" else (1080, 1920)
    if a.rascunho:
        W, H = W // 2, H // 2
    fps = round(mestre["fps"], 3)
    cfg["fps"] = fps
    # 1. decupagem → pedaços com bordas seguras
    blocos = montagem.itens_para_palavras(hist, falas, palavras)
    # outras pessoas (ex.: a mãe): vídeo próprio, transcrição própria, energia própria
    fontes, mc["fontes"], fontes_en, fontes_wav = {}, {}, {}, {}
    for nome_f, fd in hist.get("fontes", {}).items():
        arq = os.path.expanduser(fd["video"])
        base = os.path.splitext(arq)[0]
        if not os.path.exists(base + "16.wav"):
            sh(["ffmpeg", "-y", "-v", "error", "-i", arq, "-vn", "-ac", "1", "-ar", "16000", base + "16.wav"])
        tr = transcrever(base + "16.wav", base + "_transcricao.json")
        xf, _ = ler_wav(base + "16.wav")
        fontes[nome_f] = (tr["palavras"], montagem.Energia(xf))
        fontes_en[nome_f] = fontes[nome_f][1]
        fontes_wav[nome_f] = arq
        info = sonda(arq)
        mc["fontes"][nome_f] = {"arq": arq, "offset": 0.0, "w": info["w"], "h": info["h"], "fps": info["fps"], "hdr": info["hdr"]}
        cfg["cameras"].setdefault("centro", {}).setdefault(nome_f, fd.get("centro", [0.5, 0.42]))
    peds, run = [], []

    def decupar(run):
        f = run[0].get("fonte")
        pal, ene = fontes[f] if f else (palavras, en)
        ps = montagem.apertar_pausas(montagem.pedacos(run, pal, ene, cfg["decupagem"]), pal, ene, cfg["decupagem"])
        ps = montagem.reparar_bordas(ps, ene)
        for p in ps:
            if f:
                p["fonte"] = f
        return ps
    for b in blocos:   # cada trecho seguido da mesma pessoa é decupado com o áudio e as palavras DELA
        if run and run[-1].get("fonte") != b.get("fonte"):
            peds += decupar(run)
            run = []
        run.append(b)
    if run:
        peds += decupar(run)
    for b in blocos:   # ajuste fino da entrada de um item (medido no áudio): começo exato, respiro antes da 1ª fala
        p0 = next((p for p in peds if p.get("item") == b["item"] and "cartela" not in p), None)
        if not p0:
            continue
        if "comeca" in b:   # vale para o pedaço dessa pessoa que contém o instante (a decupagem pode ter unido itens)
            p0 = next((p for p in peds if "cartela" not in p and p.get("fonte") == b.get("fonte")
                       and p["ini"] - 0.6 <= b["comeca"] < p["fim"]), p0)
            p0["ini"] = float(b["comeca"])
            p0["conferido"] = bool(b.get("conferido"))   # borda conferida por ouvido/transcrição do pedaço
        if b.get("respiro_antes"):
            ene = fontes[b["fonte"]][1] if b.get("fonte") else en
            t = p0["ini"]
            while p0["ini"] - t < b["respiro_antes"] and t - 0.01 > 0 and not ene.voz(t - 0.01):
                t -= 0.01
            p0["ini"] = round(t, 3)
    fim_max = min(c["cobre"][1] for c in mc["cameras"] if c["cobre"][0] <= peds[-1]["ini"]) - 0.05
    if "cartela" not in peds[-1]:
        peds[-1]["fim"] = min(peds[-1]["fim"] + cfg["respiro_final"], fim_max)   # ~1 s de respiro no final
    peds, mapa, total = montagem.linha_do_tempo(peds, palavras, fps)
    # 2. atos → câmeras
    atos_item, atual = {}, "antes"
    for k, it in enumerate(hist["sequencia"]):
        chave = it.get("s", "").split("-")[0]
        atual = it.get("ato") or hist.get("atos", {}).get(chave, atual)   # "ato" no item vale mais
        atos_item[k] = atual
    planos = cameras.em_quadros(cameras.planejar(peds, palavras, mc, atos_item, cfg["cameras"]), peds, fps)
    marcos_atos, ult = [], None
    for p in peds:
        ato = atos_item.get(p["item"], "antes")
        if ato != ult:
            marcos_atos.append((p["out_ini"], ato))
            ult = ato
    virada = next((t for t, at in marcos_atos if at == "virada"), None)
    # 3. destaques e fotos ancorados nas palavras
    por_id = {f["id"]: f for f in falas}
    pos = {w["i"]: w for w in mapa}

    def ancora(fid, palavra=None, de=0):
        f = por_id[fid]
        idx = [i for i in range(f["p0"], f["p1"] + 1) if i in pos][de:]
        if palavra:
            alvo = falantes.norm(palavra)
            idx = [i for i in idx if alvo in falantes.norm(palavras[i]["w"])] or idx
        return pos[idx[0]] if idx else None
    destaques = []
    for d in hist.get("destaques", []):
        f = por_id[d["s"]]
        idx = [i for i in range(f["p0"] + d.get("de", 0), f["p0"] + d.get("ate", 999) + 1) if i in pos and i <= f["p1"]]
        if idx:
            ini = pos[idx[0]]["ini"] - 0.05
            fim = max(pos[idx[-1]]["fim"] + 0.7, ini + 1.8)
            k = next((k for k, p in enumerate(peds) if p["out_ini"] <= pos[idx[-1]]["ini"] < p["out_fim"]), None)
            if k is not None and k + 1 < len(peds) and peds[k + 1].get("fonte"):   # não invade a outra pessoa
                fim = min(fim, peds[k]["out_fim"] - 0.05)
            destaques.append({"ini": ini, "fim": fim, "linhas": d["linhas"]})
    destaques.sort(key=lambda d: d["ini"])
    for d1, d2 in zip(destaques, destaques[1:]):   # destaque nunca encosta no seguinte
        d1["fim"] = min(d1["fim"], d2["ini"] - 0.15)
    fotos, livre = [], 0.0
    pasta_fotos = os.path.expanduser(hist.get("pasta_fotos", os.path.join(P, "fotos")))
    pasta_broll = os.path.expanduser(hist.get("pasta_broll", os.path.join(P, "broll")))
    padrao_gal = {"trevas": [os.path.join(ASSETS, "galeria", f"escura{i}.jpg") for i in (1, 2)],
                  "luz": [os.path.join(ASSETS, "galeria", f"clara{i}.jpg") for i in (1, 2)]}
    galeria = dict(padrao_gal, **hist.get("galeria", {}))   # paredes da galeria (padrão em assets/galeria)
    for k, fo in enumerate(hist.get("fotos", [])):
        w = ancora(fo["s"], fo.get("palavra"), fo.get("de", 0))
        if not w:
            print(f"  ⚠️ {fo.get('arq') or fo.get('video')}: fala {fo['s']} não entrou no corte")
            continue
        ini = max(w["ini"] - 0.25, livre)
        dur = fo.get("dur", cfg["fotos"]["dur"])
        fase = fo.get("fase") or ("virada" if virada and abs(ini - virada) < 1.0 else "antes" if not virada or ini < virada else "depois")
        item = {"q0": round(ini * fps), "n": round(dur * fps), "fase": fase, "k": k}
        if fo.get("video"):                      # B-roll curto (explica o que ele fala)
            item.update(arq=os.path.join(pasta_broll, fo["video"]), clipe=os.path.join(pasta_broll, fo["video"]),
                        ss=fo.get("ss", 0.0), broll=True)
        else:
            tom = "trevas" if fase == "antes" else "luz"
            paredes = galeria[tom]
            mesma = [os.path.join(pasta_fotos, g["arq"]) for g in hist.get("fotos", []) if g.get("arq") and g["arq"] != fo["arq"]
                     and (g.get("fase", "antes") == "antes") == (fase == "antes")]
            item.update(arq=os.path.join(pasta_fotos, fo["arq"]), tela={
                "modo": "foto", "tom": tom, "fundo": os.path.expanduser(paredes[k % len(paredes)]),
                "foto": os.path.join(pasta_fotos, fo["arq"]), "palavra": fo.get("rotulo", ""),
                "vizinhas": (mesma[k % max(1, len(mesma)):] + mesma[:k % max(1, len(mesma))])[:6], "semente": k})
        fotos.append(item)
        livre = ini + dur + 0.4
    for f in fotos:  # foto nunca briga com destaque: encurta até 0,2 s antes dele (ou sai, se ficar < 1,5 s)
        f["_pedido"] = (round(f["q0"] / fps, 2), round((f["q0"] + f["n"]) / fps, 2))
        for p in peds:   # nem cobre a outra pessoa (a mãe entra limpa, com o nome dela)
            if p.get("fonte") and f["q0"] < round(p["out_fim"] * fps) and f["q0"] + f["n"] > round(p["out_ini"] * fps):
                f["n"] = max(0, round(p["out_ini"] * fps) - f["q0"])
                if f.get("tela"):
                    f["tela"]["dur"] = f["n"] / fps
        for d in destaques:
            fa, fb = f["q0"] / fps, (f["q0"] + f["n"]) / fps
            if fa < d["fim"] and fb > d["ini"]:
                f["n"] = round((d["ini"] - 0.2 - fa) * fps) if fa < d["ini"] else 0
    for f in [f for f in fotos if f["n"] < 1.5 * fps]:
        bate = [f"{d['ini']:.1f}-{d['fim']:.1f}" for d in destaques if f["_pedido"][0] < d["fim"] and f["_pedido"][1] > d["ini"]]
        print(f"  ⚠️ foto {os.path.basename(f['arq'])} sem espaço: queria {f['_pedido'][0]}-{f['_pedido'][1]} s, "
              f"destaque em {', '.join(bate)} — reposicione no historia.json")
        fotos.remove(f)
    planos = cameras.segurar_apos_fotos(planos, fotos, fps, cfg["cameras"].get("segurar_apos_foto", 1.8), destaques)
    planos = cameras.sem_troca_em_destaque(planos, destaques, fps)
    planos = cameras.garantir_troca_nos_cortes(planos, cfg["cameras"])
    # telas em motion (Remotion): fotos na galeria + telas de frase na mesma parede
    telas_frase = []
    for p in peds:
        if "cartela" in p:
            it = hist["sequencia"][p["item"]]
            cima, baixo = p["cartela"] if isinstance(p["cartela"], list) else ["", p["cartela"]]
            tom = it.get("tom") or ("trevas" if not virada or p["out_ini"] < virada else "luz")
            paredes = galeria[tom]
            viz = [f["arq"] for f in fotos if not f.get("broll") and (f["fase"] == "antes") == (tom == "trevas")] or \
                  [f["arq"] for f in fotos if not f.get("broll")]
            telas_frase.append((p, {"modo": "frase", "tom": tom, "fundo": os.path.expanduser(paredes[len(telas_frase) % len(paredes)]),
                                    "cima": cima, "baixo": baixo, "vizinhas": viz[:6], "traco": it.get("traco", True), "semente": 100 + len(telas_frase),
                                    "dur": p["quadros"] / fps}))
    com_tela = [f for f in fotos if f.get("tela")]
    for f in com_tela:
        f["tela"]["dur"] = f["n"] / fps
    clipes = motion.preparar([f["tela"] for f in com_tela] + [t for _, t in telas_frase], T, W, H, fps)
    for f, c in zip(com_tela, clipes):
        f["clipe"] = c
    q_cartela = {round(p["out_ini"] * fps): c for (p, _), c in zip(telas_frase, clipes[len(com_tela):])}
    for pl in planos:
        if "cartela" in pl and pl["q0"] in q_cartela:
            pl["clipe"] = q_cartela[pl["q0"]]
    socos = []   # sem soco de zoom: o destaque 3D já é o movimento
    # transições do cliente (luz vazada / filme queimado) nas passagens: entrada e saída de cada tela de frase
    transicoes, passagens = [], []
    ct = hist.get("transicoes")
    if ct:
        pasta_t = os.path.expanduser(ct["pasta"])
        arq_t = lambda n: os.path.join(pasta_t, n if isinstance(n, str) else f"Transição -{n}.mp4")
        uso = {}
        def escolhe(tipo):
            lista = ct.get(tipo) or ct.get("trevas")
            k = uso.get(tipo, 0)
            uso[tipo] = k + 1
            return arq_t(lista[k % len(lista)])
        for n, (p, tl) in enumerate(telas_frase):
            ent = "abertura" if n == 0 else tl["tom"]
            sai = "virada" if virada and abs(p["out_fim"] - virada) < 0.6 else tl["tom"]
            transicoes.append({"q": round(p["out_ini"] * fps), "arq": escolhe(ent)})
            if p["out_fim"] < total - 0.5:
                transicoes.append({"q": round(p["out_fim"] * fps), "arq": escolhe(sai)})
                passagens.append(p["out_fim"])
    # 4. legenda, som, imagem
    titulos = []
    for tt in hist.get("titulos", []):  # nome na abertura / ano / lugar (como na referência)
        w = ancora(tt["s"], tt.get("palavra")) if "s" in tt else None
        if w:
            titulos.append({"ini": w["ini"] - 0.1, "fim": w["ini"] - 0.1 + tt.get("dur", 2.8), "texto": tt["texto"],
                            "tipo": tt.get("tipo", "data")})
        elif "item" in tt:   # título na entrada de outra pessoa (nome da mãe etc.)
            p0 = next((p for p in peds if p["item"] == tt["item"]), None)
            if p0:
                ini = p0["out_ini"] + tt.get("atraso", 0.4)
                titulos.append({"ini": ini, "fim": ini + tt.get("dur", 2.8), "texto": tt["texto"], "tipo": tt.get("tipo", "data")})
    if "legenda_fala" in hist:
        cfg["legenda"]["fala"] = bool(hist["legenda_fala"])
    ass = legenda.gerar(mapa, destaques, W, H, os.path.join(T, "legenda.ass"), cfg["legenda"], hist.get("correcoes"), titulos) \
        if hist.get("legenda", True) else None
    print(f"[som] voz + trilha ({tc(total)})")
    v = trilha.voz(peds, os.path.join(T, "mestre48.wav"), fps, os.path.join(T, "voz.wav"), limpar=not a.rascunho,
                   fontes=fontes_wav)
    teclas, tracos = [], []
    for f in com_tela:
        tk, _ = motion.teclas(f["tela"])
        teclas += [(f["q0"] / fps + t, tipo) for tipo, t in tk]
    for p, tl in telas_frase:
        tk, tr = motion.teclas(tl)
        teclas += [(p["out_ini"] + t, tipo) for tipo, t in tk]
        if tr is not None:
            tracos.append(p["out_ini"] + tr)
    marcos = {"cartelas": [p["out_ini"] for p in peds if "cartela" in p], "teclas": teclas, "tracos": tracos,
              "brolls": [f["q0"] / fps for f in fotos if f.get("broll")], "atos": marcos_atos, "virada": virada, "fotos": [(f["q0"] / fps, (f["q0"] + f["n"]) / fps) for f in fotos if not f.get("broll")],
              "destaques": [d["ini"] + destaque3d.tempos(d["linhas"], d["fim"] - d["ini"])[2] for d in destaques],
              "passagens": passagens}
    musicas = [os.path.expanduser(m) if isinstance(m, str) else dict(m, arq=os.path.expanduser(m["arq"]))
               for m in hist.get("musicas", [])]
    if hist.get("trilha_db"):   # cliente pediu a música mais baixa/alta: desloca todos os atos (a voz não muda)
        cfg["trilha"]["atos"] = {k: v_ + float(hist["trilha_db"]) for k, v_ in cfg["trilha"]["atos"].items()}
        print(f"  trilha {float(hist['trilha_db']):+.1f} dB em todos os atos")
    for ato, d in hist.get("trilha_atos", {}).items():   # ajuste fino por ato (ex.: {"climax": -5})
        cfg["trilha"]["atos"][ato] = cfg["trilha"]["atos"].get(ato, -17) + float(d)
        print(f"  trilha {float(d):+.1f} dB no ato {ato}")
    audio = trilha.mix(v, total, marcos, musicas, cfg["trilha"], os.path.join(T, "mix.wav"))
    nome = hist.get("nome", os.path.basename(P.rstrip("/")))
    saida = os.path.join(P, f"{nome}_{'rascunho' if a.rascunho else 'final'}.mp4")
    if getattr(a, "so_audio", False) and os.path.exists(saida):   # ajuste só de som: troca o áudio, imagem intacta
        print(f"[som] trocando só o áudio de {saida}")
        tmp = saida.replace(".mp4", "_tmp.mp4")
        sh(["ffmpeg", "-y", "-v", "error", "-i", saida, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", tmp])
        os.replace(tmp, saida)
    else:
        print(f"[imagem] {len(planos)} planos, {len(fotos)} fotos, {len(destaques)} destaques → {saida}")
        render.renderizar(planos, fotos, mc, W, H, fps, round(total * fps), audio, saida, ass, socos, cfg["cameras"], a.rascunho,
                          [{"q0": round(d["ini"] * fps), "n": round((d["fim"] - d["ini"]) * fps), "linhas": d["linhas"]} for d in destaques], transicoes)
    # 5. quadros para o Claude olhar (1 por foto, destaque e alguns planos) + conferência
    tempos = sorted({round((f["q0"] + f["n"] * 0.5) / fps, 2) for f in fotos} | {round(d["ini"] + 0.6, 2) for d in destaques}
                    | {round((p["q0"] + 5) / fps, 2) for p in planos[:: max(1, len(planos) // 6)]})
    pasta_q = os.path.join(T, "quadros")
    shutil.rmtree(pasta_q, ignore_errors=True)
    os.makedirs(pasta_q)
    for t in tempos[:16]:
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{t}", "-i", saida, "-frames:v", "1", "-vf", "scale=480:-2",
            os.path.join(pasta_q, f"{t:07.2f}.jpg")])
    gravar_json(os.path.join(T, "linha_do_tempo.json"), {"peds": peds, "planos": planos, "fotos": [{k: v for k, v in f.items() if k != "obj"} for f in fotos],
                                                         "destaques": destaques, "virada": virada, "atos": marcos_atos})
    ok, txt = conferencia.conferir(P, peds, planos, mapa, falas, palavras, en, fotos, destaques, saida, cfg, fontes_en)
    print(txt)
    if not a.rascunho and ok:
        dest = os.path.expanduser(f"~/entregas/{nome}/")
        os.makedirs(dest, exist_ok=True)
        shutil.copy(saida, dest)
        print(f"entregue em {dest}")


def musica(a):
    import json
    import urllib.parse
    import urllib.request
    api = "https://api.magnific.com/v1"
    ep = "sound-effects" if a.efeito else "music"

    def get(u):
        r = urllib.request.Request(u, headers={"Accept": "application/json", "User-Agent": "editor-ia"})
        return json.load(urllib.request.urlopen(r, timeout=40))
    if a.baixar:
        d = get(f"{api}/{ep}/{a.baixar}/download")
        urllib.request.urlretrieve(d["download_url"], os.path.expanduser(a.saida))
        print("->", a.saida)
        return
    for r in get(f"{api}/{ep}?q={urllib.parse.quote(a.termo)}&limit={a.limite}").get("results", []):
        print(f"{r['id']:>7}  {r['title'][:34]:34s} {r.get('time', '')}  "
              f"{','.join(m['name'] for m in r.get('moods', [])[:4])}  premium={r.get('is_premium')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="etapa", required=True)
    p = sub.add_parser("preparar")
    p.add_argument("--fonte", nargs="+", required=True)
    p.add_argument("--projeto", required=True)
    p.add_argument("--perfil", default="testemunho")
    p.add_argument("--mestre", type=int, help="força qual câmera dá o áudio")
    p.add_argument("--modelo", default="large-v3-turbo")
    p = sub.add_parser("montar")
    p.add_argument("--projeto", required=True)
    p.add_argument("--rascunho", action="store_true")
    p.add_argument("--so-audio", action="store_true", help="refaz só voz/trilha e troca o áudio do vídeo já renderizado")
    p = sub.add_parser("musica")
    p.add_argument("termo", nargs="?", default="")
    p.add_argument("--efeito", action="store_true")
    p.add_argument("--limite", type=int, default=10)
    p.add_argument("--baixar")
    p.add_argument("--saida")
    a = ap.parse_args()
    {"preparar": preparar, "montar": montar, "musica": musica}[a.etapa](a)


if __name__ == "__main__":
    main()
