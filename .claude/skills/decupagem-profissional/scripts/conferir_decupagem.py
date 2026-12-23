#!/usr/bin/env python3
"""CONFERÊNCIA AUTOMÁTICA DA DECUPAGEM — roda depois de todo render do decupado (o editar.py chama sozinho).

  conferir_decupagem.py <projeto> [--video final/decupado.mp4] [--sil 0.5]

Lê final/decupado.mp4 + final/decupado_relatorio.json + trabalho/frases.json (+ audio/voz_df.wav se houver)
e grava <projeto>/conferencia_decupagem.md + <projeto>/folha_decupagem.jpg.

ÁUDIO (pelo áudio de verdade, não pelo Whisper — o Whisper esconde fim de palavra cortado e silêncio):
  1. FIM/INÍCIO de palavra cortado em cada corte (energia + chiado do S/fricativa)
  2. SILÊNCIO / respiração longa no decupado (> --sil s)
  3. VOZ DE FUNDO: fala bem mais baixa que a do apresentador dentro de um trecho (produção lendo o texto,
     alguém falando fora do microfone)
  4. TRAVADA / GAGUEJO: palavra repetida colada ("que que"), palavra arrastada, retake que vazou
     (mesma sequência de palavras dita duas vezes), RETAKE REFORMULADO (frase parecida dita de novo com outras
     palavras), COMEÇO FALSO ("hoje eu… hoje a gente vai"), e — se houver trabalho/roteiro.txt (texto que a cliente
     mandou) ou --roteiro — FORA DO ROTEIRO: palavra/número trocado, trecho que faltou, trecho a mais
IMAGEM (um quadro do meio de cada trecho):
  5. CANTO PRETO (rotação mal compensada)
  6. BORRADO (nitidez bem abaixo dos outros trechos: zoom demais, foco)
  7. ZOOM EXAGERADO (zoom do take > 1,15 ou total > 1,25)
  8. PAREAMENTO DE ENQUADRAMENTO: rosto muda de tamanho/altura demais entre trechos vizinhos;
     cabeça baixa demais ou cortada
  9. TORTO (linha vertical do fundo inclinada no resultado)
 10. IMAGEM CONGELADA (freeze)
 11. FOLHA DE CONTATO: um quadro por trecho → OLHE SEMPRE (pessoa no fundo, bagunça, objeto estranho
     não dá para medir com segurança: é conferência visual obrigatória)
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from fala import Fala  # noqa: E402
from medir_inclinacao import inclinacao_fundo  # noqa: E402

try:
    from PIL import ImageFont
    FONTE = ImageFont.load_default(size=44)
except Exception:
    FONTE = None
FR = 50   # quadros de análise de áudio por segundo (20 ms)


def carregar(f, sr=16000):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def nivel(x, h=320):
    n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)


def agudos(x, h=320):   # energia acima de ~3 kHz (S, X, F no fim da palavra)
    n = len(x) // h
    X = np.abs(np.fft.rfft(x[:n * h].reshape(n, h) * np.hanning(h), axis=1))
    return 20 * np.log10(X[:, 60:].sum(1) + 1e-6)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def quadro(v, t, larg=540):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1",
                        "-vf", f"scale={larg}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB") if b else None


def nitidez(g):
    return float(np.abs(g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]).var())


def zoom_rot(rot, W=1080, H=1920):
    import math
    mx = max((abs(g) for _, g in rot), default=0) if isinstance(rot, list) else abs(float(rot or 0))
    if mx <= 0.05:
        return 1.0
    t = math.radians(mx); r = max(H / W, W / H)
    return (math.cos(t) + r * math.sin(t)) * 1.005


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("--video", default="final/decupado.mp4")
    ap.add_argument("--sil", type=float, default=0.45, help="silêncio máximo aceito no decupado (s)")
    ap.add_argument("--so-fala", action="store_true", help="só as checagens de fala/áudio (rápido; sem imagem)")
    ap.add_argument("--roteiro", default="trabalho/roteiro.txt", help="texto que a cliente mandou (se existir)")
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto))
    V = a.video if os.path.isabs(a.video) else os.path.join(P, a.video)
    rel = json.load(open(os.path.splitext(V)[0] + "_relatorio.json"))["segmentos_detalhe"]
    F = json.load(open(os.path.join(P, "trabalho", "frases.json")))["frases"]
    aud, arq_v, pal = {}, {}, {}
    for f in F:
        x = f.get("audio") or f["arquivo"]
        aud[f["arq"]] = x if os.path.exists(x) else os.path.join(P, "trabalho", os.path.basename(x))
        arq_v[f["arq"]] = f["arquivo"]
        pal.setdefault(f["arq"], []).extend(f["palavras"])
    al = []   # (tempo no decupado, tipo, detalhe)
    # linha do tempo: início de cada trecho no decupado + palavras que ficaram
    t0s, t, seq = [], 0.0, []
    for s in rel:
        t0s.append(t)
        for w in pal.get(s["arq"], []):
            if s["ini"] - 0.03 <= (w["ini"] + w["fim"]) / 2 <= s["fim"]:
                seq.append({**w, "t": t + w["ini"] - s["ini"], "arq": s["arq"]})
        t += s["fim"] - s["ini"]
    total = t

    def perto(tt):
        return " ".join(w["w"] for w in seq if tt - 0.7 <= w["t"] <= tt + 0.4)

    # ---------------- 1 e 3: cortes e voz de fundo, no áudio original de cada take
    cache = {}
    fo = os.path.join(P, "trabalho", "cortes_ok.json")
    ok = json.load(open(fo))["clipes"] if os.path.exists(fo) else []
    for i, s in enumerate(rel):
        k = s["arq"]
        if k not in cache:
            x = carregar(aud[k]); e = nivel(x); hh = agudos(x)
            cache[k] = (e, np.percentile(e, 10), np.percentile(e, 97), hh, np.percentile(hh, 20))
        e, nf, sp, hh, hnf = cache[k]
        d = s["fim"] - s["ini"]; tt = t0s[i]
        fl = Fala.de(aud[k])
        # a ilha de fala que atravessa a borda foi cortada no meio (emenda com o trecho seguinte do mesmo take não conta)
        seg_ant = i and rel[i - 1]["arq"] == k and abs(rel[i - 1]["fim"] - s["ini"]) < 0.06
        seg_prox = i + 1 < len(rel) and rel[i + 1]["arq"] == k and abs(rel[i + 1]["ini"] - s["fim"]) < 0.06

        # corte em cima de fala só é aceito se o conserto automático registrou que parou numa palavra que ficou de fora
        clipe = next((c for c in ok if c["arq"] == k and abs(c["ini"] - s["ini"]) < 0.05 and abs(c["fim"] - s["fim"]) < 0.08), {})
        marca = clipe.get("emenda", "")
        if marca:
            al.append((tt + (d if "fim" in marca else 0), "FALA EMENDADA NO CORTE", f"take {k} {s['ini']:.2f}–{s['fim']:.2f}s: a fala é grudada numa palavra "
                       "que ficou de fora — prefira outra take ou inclua a palavra", perto(tt + (d if "fim" in marca else 0))))
        for x0, y0 in fl.ilhas(max(0, s["ini"] - 1.0), min(fl.dur, s["fim"] + 1.0)):
            if x0 < s["fim"] - 0.05 and y0 > s["fim"] + 0.06 and not seg_prox and "fim" not in marca:
                al.append((tt + d, "FIM DE PALAVRA CORTADO", f"take {k} corte em {s['fim']:.2f}s, a fala emendada vai até {y0:.2f}s "
                           f"(+{(y0 - s['fim']) * 1000:.0f} ms)", perto(tt + d)))
            if x0 < s["ini"] - 0.06 and y0 > s["ini"] + 0.05 and not seg_ant and "ini" not in marca and not clipe.get("resto_ini"):
                al.append((tt, "INÍCIO DE PALAVRA CORTADO", f"take {k} corte em {s['ini']:.2f}s, a fala emendada começa em {x0:.2f}s",
                           perto(tt + 0.3)))
        # voz de fundo: trecho com "fala" 14 dB+ abaixo da voz principal, por 0,35 s ou mais
        a0, a1 = int(s["ini"] * FR), int(s["fim"] * FR)
        seg = e[a0:a1]
        if len(seg) > 20:
            forte = np.percentile(e, 90)
            baixa = (seg > nf + 9) & (seg < forte - 14)
            perto_forte = np.convolve(seg > forte - 10, np.ones(15), "same") > 0   # não confundir com fim de palavra
            q = baixa & ~perto_forte
            r = 0
            while r < len(q):
                if q[r]:
                    m = r
                    while m < len(q) and q[m]:
                        m += 1
                    if (m - r) / FR >= 0.35:
                        al.append((tt + r / FR, "VOZ DE FUNDO?", f"take {k} {s['ini'] + r / FR:.2f}–{s['ini'] + m / FR:.2f}s: som de fala "
                                   f"bem mais baixo que o apresentador (produção/fora do microfone?) — ouça e tire", perto(tt + r / FR)))
                    r = m
                else:
                    r += 1
    # ---------------- 2: silêncio OU respiração: tempo sem fala, medido pela voz (respiração tem volume e enganava)
    il = []
    for i, s in enumerate(rel):
        il += [(t0s[i] + x - s["ini"], t0s[i] + y - s["ini"]) for x, y in Fala.de(aud[s["arq"]]).ilhas(s["ini"], s["fim"])]
    for (_, y), (x, _) in zip(il, il[1:]):
        if x - y >= a.sil:
            al.append((y, "SILÊNCIO/RESPIRAÇÃO", f"{(x - y) * 1000:.0f} ms sem fala — tire (ou \"manter_pausa\" no clipe, se tirar soar pior)",
                       perto(y)))
    # ---------------- 4: travada, gaguejo, retake que vazou
    ws = [norm(w["w"]) for w in seq]
    for i in range(1, len(seq)):
        if ws[i] and ws[i] == ws[i - 1] and ws[i] not in ("ne",) and seq[i]["t"] - seq[i - 1]["t"] < 1.2:
            al.append((seq[i]["t"], "GAGUEJO/REPETIÇÃO", f"\"{seq[i - 1]['w']} {seq[i]['w']}\" colado — tire a 1ª", perto(seq[i]["t"])))
    for w in seq:
        if len(norm(w["w"])) <= 6 and not re.search(r"\d", w["w"]) and w["fim"] - w["ini"] > 1.2:
            al.append((w["t"], "PALAVRA ARRASTADA/TRAVADA", f"\"{w['w']}\" dura {w['fim'] - w['ini']:.1f}s — confira se ele travou", perto(w["t"])))
    # retake que vazou: 4 palavras iguais em até 4 s, ou 6 palavras iguais em até 10 s
    ja = -1
    for N, jan in ((4, 4.0), (6, 10.0)):
      for i in range(len(ws) - N + 1):
        g = tuple(ws[i:i + N])
        for j in range(i + N, len(ws) - N + 1):
            if seq[j]["t"] - seq[i]["t"] > jan:
                break
            if tuple(ws[j:j + N]) == g and j > ja:
                ja = j + N
                al.append((seq[j]["t"], "RETAKE REPETIDO?", f"\"{' '.join(w['w'] for w in seq[j:j + N])}\" dito duas vezes "
                           f"({seq[i]['t']:.1f}s e {seq[j]['t']:.1f}s) — fique só com a melhor", perto(seq[j]["t"])))
                break
    # frases faladas = palavras separadas por pausa (> 0,3 s) ou por corte
    frs, cur = [], []
    for i, w in enumerate(seq):
        if cur and (w["t"] - (cur[-1]["t"] + cur[-1]["fim"] - cur[-1]["ini"]) > 0.3 or w["arq"] != cur[-1]["arq"]):
            frs.append(cur); cur = []
        cur.append({**w, "n": ws[i]})
    if cur:
        frs.append(cur)
    txt = lambda f: " ".join(w["n"] for w in f if w["n"])
    # começo falso: fragmento curto (1–4 palavras) e logo depois ele recomeça com as mesmas primeiras palavras
    for a_, b_ in zip(frs, frs[1:]):
        if len(a_) <= 4 and a_[0]["n"] and len(a_[0]["n"]) >= 2 and b_[0]["n"] == a_[0]["n"] and b_[0]["t"] - a_[0]["t"] < 4 \
                and txt(a_) != txt(b_[:len(a_)]):
            al.append((a_[0]["t"], "COMEÇO FALSO?", f"\"{' '.join(w['w'] for w in a_)}\" e logo recomeça \"{' '.join(w['w'] for w in b_[:5])}…\" "
                       f"— tire o fragmento", perto(a_[0]["t"] + 0.3)))
    # retake reformulado: duas frases (5+ palavras) muito parecidas em até 15 s, terminando igual (a conclusão
    # repetida é o que denuncia o retake; frases que só começam igual costumam ser falas diferentes)
    try:
        from rapidfuzz import fuzz
        for i, a_ in enumerate(frs):
            for b_ in frs[i + 1:]:
                if b_[0]["t"] - a_[0]["t"] > 15:
                    break
                ta, tb = txt(a_), txt(b_)
                if min(len(a_), len(b_)) >= 5 and 0.6 < len(ta) / max(1, len(tb)) < 1.6 and ta != tb \
                        and max(fuzz.ratio(ta, tb), fuzz.partial_ratio(ta, tb) - 8) >= 72 \
                        and fuzz.ratio(ta[-25:], tb[-25:]) >= 55 \
                        and not any(x[1] == "RETAKE REPETIDO?" and a_[0]["t"] - 0.1 <= x[0] <= b_[-1]["t"] for x in al):
                    al.append((b_[0]["t"], "RETAKE REFORMULADO?", f"\"{' '.join(w['w'] for w in a_)}\" ({a_[0]['t']:.1f}s) e "
                               f"\"{' '.join(w['w'] for w in b_)}\" ({b_[0]['t']:.1f}s) dizem quase o mesmo — fique só com a melhor", ""))
    except ImportError:
        pass
    # fora do roteiro (só se a cliente mandou o texto)
    rot_f = a.roteiro if os.path.isabs(a.roteiro) else os.path.join(P, a.roteiro)
    if os.path.exists(rot_f):
        import difflib
        rw = [x for x in (norm(t) for t in open(rot_f).read().split()) if x]
        fw = [i for i, x in enumerate(ws) if x]
        sm = difflib.SequenceMatcher(None, rw, [ws[i] for i in fw], autojunk=False)
        enche = {"ne", "entao", "ai", "ta", "tipo", "assim", "e", "ok"}
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            r_, f_ = " ".join(rw[i1:i2]), " ".join(ws[fw[j]] for j in range(j1, j2))
            tq = seq[fw[min(j1, len(fw) - 1)]]["t"] if fw else 0
            if op == "insert" and (j2 - j1 == 1 and f_ in enche):
                continue
            if op == "replace":
                from rapidfuzz import fuzz as _f
                if _f.ratio(r_, f_) >= 80 and not re.search(r"\d", r_ + f_):   # só grafia diferente do Whisper (número: sempre avisa)
                    continue
            msg = {"replace": f"falou \"{f_}\", roteiro diz \"{r_}\"", "delete": f"FALTOU do roteiro: \"{r_}\"",
                   "insert": f"a mais (não está no roteiro): \"{f_}\""}[op]
            al.append((tq, "FORA DO ROTEIRO", msg + " — confira (número/nome errado? retake? cortou frase?)", perto(tq)))
    # ---------------- 5–9: imagem, um quadro do meio de cada trecho
    try:
        import cv2
        face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    except Exception:
        cv2 = None
    info, tiles = [], []
    for i, s in enumerate([] if a.so_fala else rel):
        d = s["fim"] - s["ini"]; tm = t0s[i] + d / 2
        im = quadro(V, tm)
        if im is None:
            continue
        g = np.asarray(im.convert("L")).astype(np.float32); H, W = g.shape
        c = 10
        cant = [g[:c, :c].mean(), g[:c, -c:].mean(), g[-c:, :c].mean(), g[-c:, -c:].mean()]
        if min(cant) < 6 and np.median(g) > 40:
            al.append((tm, "CANTO PRETO", f"trecho {i + 1} (take {s['arq']}): canto preto da rotação — aumente o zoom de compensação ou tire o deslocamento", ""))
        lap = nitidez(g)
        src = quadro(s.get("arquivo") or arq_v[s["arq"]], s["ini"] + d / 2, W)
        if src is not None:   # mesmo conteúdo no original, mesma largura: a razão mede a perda de nitidez do render
            gs = np.asarray(src.convert("L")).astype(np.float32)
            lap = lap / max(nitidez(gs), 1e-6)
        zt = float(s.get("zx", 1) or 1) * float(s.get("zoom", 1) or 1) * zoom_rot(s.get("rot", 0))
        if float(s.get("zx", 1) or 1) > 1.15:
            al.append((tm, "ZOOM EXAGERADO", f"trecho {i + 1} (take {s['arq']}): zoom do take {s['zx']:.2f} (> 1,15). Zoom não serve para esconder "
                       f"bagunça/pessoa: troque o take ou cubra com card/B-roll", ""))
        elif zt > 1.25:
            al.append((tm, "ZOOM EXAGERADO", f"trecho {i + 1} (take {s['arq']}): zoom total {zt:.2f} (take × punch-in × rotação)", ""))
        fz = None
        if cv2 is not None:
            fs = face.detectMultiScale(np.asarray(im.convert("L")), 1.1, 6, minSize=(W // 12, W // 12))
            if len(fs):
                x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
                fz = (h / H, (y + h / 2) / H, y / H)
        ang, nb = inclinacao_fundo(im.resize((540, 960)))
        if ang is not None and abs(ang) > 1.8:
            prova = os.path.join(P, f"torto_trecho{i + 1}.jpg")
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{tm:.3f}", "-i", V, "-frames:v", "1", "-filter_complex",
                            f"[0]scale=480:-2,split[a][b];[b]rotate={ang:.2f}*PI/180:c=black[r];[a][r]hstack,"
                            "drawgrid=w=40:h=4000:color=red@0.5", prova])
            al.append((tm, "TORTO?", f"trecho {i + 1} (take {s['arq']}): {nb} linhas fortes do fundo a {ang:+.1f}°. OLHE `{prova}` "
                       f"(esq. = como está, dir. = girado {ang:+.1f}°): se a direita fica mais reta (parede/porta/armário paralelos "
                       f"à grade), corrija com rot {ang:+.1f} no take; se a esquerda já está reta, ignore (borda de braço/ripas)", ""))
        info.append({"i": i, "t": tm, "lap": lap, "fz": fz, "arq": s["arq"], "zt": zt})
        lab = ImageDraw.Draw(im)
        lab.rectangle([0, 0, W, 64], fill=(0, 0, 0))
        lab.text((8, 6), f"#{i + 1}  {tm:.1f}s  take {s['arq']}  zoom {zt:.2f}", fill=(255, 255, 0), font=FONTE)
        tiles.append(im.resize((216, 384)))
    if info:
        for x in info:
            if x["lap"] < 0.45:
                al.append((x["t"], "BORRADO?", f"trecho {x['i'] + 1} (take {x['arq']}): nitidez {x['lap']:.0%} do original "
                           f"(zoom demais/rotação) — reduza o zoom ou troque o take", ""))
            if x["fz"]:
                tam, cy, topo = x["fz"]
                if cy > 0.45:
                    al.append((x["t"], "CABEÇA BAIXA", f"trecho {x['i'] + 1}: rosto no meio/baixo do quadro ({cy:.0%}); o rosto fica no terço de cima", ""))
                if topo < 0.02:
                    al.append((x["t"], "CABEÇA CORTADA", f"trecho {x['i'] + 1}: topo da cabeça encostado/cortado", ""))
        for x, y in zip(info, info[1:]):
            if x["fz"] and y["fz"]:
                r = max(x["fz"][0], y["fz"][0]) / min(x["fz"][0], y["fz"][0])
                if r > 1.45 and x["arq"] != y["arq"]:
                    al.append((y["t"], "ENQUADRAMENTO DESPAREADO", f"trechos {x['i'] + 1}→{y['i'] + 1}: o rosto muda {r:.1f}x de tamanho "
                               f"entre takes (um aberto, outro muito fechado). Iguale o zoom (zx) ou escolha takes parecidos", ""))
    # ---------------- 10: imagem congelada
    r = "" if a.so_fala else subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", V, "-vf", "freezedetect=n=0.002:d=0.6", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    for m in re.finditer(r"freeze_start: ([\d.]+)", r):
        tt = float(m.group(1))
        if tt < total - 1.0:
            al.append((tt, "IMAGEM CONGELADA", "quadro parado ≥ 0,6 s — take acabou antes do áudio ou travou", perto(tt)))
    # ---------------- 11: folha de contato
    folha = os.path.join(P, "folha_decupagem.jpg")
    if tiles:
        cols = min(8, len(tiles)); rows = (len(tiles) + cols - 1) // cols
        fl = Image.new("RGB", (216 * cols, 384 * rows))
        for i, tl in enumerate(tiles):
            fl.paste(tl, (216 * (i % cols), 384 * (i // cols)))
        fl.save(folha, quality=85)
    al.sort(key=lambda x: x[0])
    md = [f"# Conferência da decupagem — {os.path.basename(P)}", "",
          f"Vídeo: `{V}` ({total:.1f} s, {len(rel)} trechos)", "",
          f"**Folha de contato (OLHE SEMPRE): `{folha}`** — procure pessoa no fundo, bagunça, objeto estranho, "
          "take torto, zoom desproporcional, cabeça cortada. Isso não dá para medir com segurança.", ""]
    if al:
        md += [f"## ⚠️ {len(al)} alerta(s)", "", "| tempo | problema | detalhe | fala perto |", "|---|---|---|---|"]
        md += [f"| {tt:.2f} | {tp} | {dt} | {pt} |" for tt, tp, dt, pt in al]
        md += ["", "Cada alerta: corrija OU explique por que está certo (ex.: corte de retake proposital). "
               "Alerta de áudio se confere ouvindo o trecho / olhando a energia; de imagem, na folha."]
    else:
        md += ["## ✅ Nenhum alerta automático", "", "Falta só olhar a folha de contato."]
    out = os.path.join(P, "conferencia_decupagem.md")
    open(out, "w").write("\n".join(md) + "\n")

    # JSON para a trava (liberar_decupagem.py): id estável = tipo + take + tempo no ORIGINAL do take,
    # para a justificativa continuar valendo se outro corte do vídeo mudar
    def ident(tt, tp):
        for i, s in enumerate(rel):
            if t0s[i] - 0.02 <= tt <= t0s[i] + s["fim"] - s["ini"] + 0.02:
                return f"{tp.rstrip('?')}|take{s['arq']}|{s['ini'] + tt - t0s[i]:.1f}"
        return f"{tp.rstrip('?')}|{tt:.1f}"
    json.dump({"video": V, "video_mtime": os.path.getmtime(V), "so_fala": a.so_fala, "folha": folha,
               "alertas": [{"id": ident(tt, tp), "tempo": round(tt, 2), "tipo": tp, "detalhe": dt, "fala": pt} for tt, tp, dt, pt in al]},
              open(os.path.join(P, "conferencia_decupagem.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{len(al)} alerta(s) → {out}\nfolha: {folha}")
    for tt, tp, dt, _ in al[:40]:
        print(f"  {tt:6.2f}s  {tp}: {dt}")


if __name__ == "__main__":
    main()
