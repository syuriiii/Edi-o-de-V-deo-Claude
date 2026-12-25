#!/usr/bin/env python3
"""CONFERÊNCIA DO DECUPADO (depois do render): ouve o vídeo pronto como o cliente vai ouvir.

  python3 conferir_decupagem.py final/decupado.mp4 [--relatorio final/decupado_relatorio.json] [--prompt "..."]

Confere (e grava <video>_conferencia_decup.md):
  1. fala repetida / recomeço que escapou (transcrição nova do vídeo inteiro + verbatim wav2vec2)
  2. marca de erro falada ("ah, não", "pera", "de novo"...)
  3. silêncio estranho / travada: pausa > 0,6 s entre palavras dentro do vídeo
  4. sílaba comida no corte: som ainda alto nos últimos 30 ms antes de cada corte
  5. corte colado demais: menos de 0,03 s entre o fim do som e o corte (começo de palavra cortado)
  6. take curto demais (< 0,5 s) e respiro final (>= 0,8 s depois da última palavra)
Sai com código 1 se achar ERRO (não entregar); AVISO é para olhar.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nucleo as N  # noqa: E402


def t(s):
    return f"{int(s // 60)}:{s % 60:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--relatorio", help="decupado_relatorio.json (para achar os cortes)")
    ap.add_argument("--prompt", default="")
    ap.add_argument("--pausa", type=float, default=0.6)
    ap.add_argument("--sem-verbatim", action="store_true")
    a = ap.parse_args()
    rel = a.relatorio or os.path.splitext(a.video)[0] + "_relatorio.json"

    x = N.carregar(a.video); e = N.envelope(x); dur = len(x) / N.SR
    f = N.piso(e); topo = float(np.percentile(e, 97))
    erros, avisos = [], []

    ws = N.transcrever_isolado(x, 0.0, dur, a.prompt or None)
    texto = " ".join(w["w"] for w in ws)

    # 1. repetição (Whisper) + verbatim
    for r in N.repeticoes(ws):
        erros.append(f"{t(r['ini'])} fala repetida: '{r['texto']}'")
    if not a.sem_verbatim:
        try:
            vw = N.verbatim(x, 0.0, dur)
            ja = {round(r["ini"], 1) for r in N.repeticoes(ws)}
            for r in N.repeticoes(vw):
                if not any(abs(r["ini"] - j) < 0.6 for j in ja):
                    avisos.append(f"{t(r['ini'])} verbatim ouviu repetição: '{r['texto']}' (o Whisper pode ter alisado)")
        except Exception as ex:  # modelo indisponível não pode travar a entrega
            avisos.append(f"verbatim não rodou ({ex.__class__.__name__})")

    # 2. marca de erro
    tok = [p for w in ws for p in N.norm(w["w"])]
    for m in N.marcas_erro(tok):
        erros.append(f"marca de erro falada no vídeo: '{m}'")

    # 3. pausas (pelo som entre palavras, não só pelo Whisper)
    nivel = max(f + 8, topo - 35)
    for w0, w1 in zip(ws, ws[1:]):
        g0, g1 = w0["fim"], w1["ini"]
        if g1 - g0 > a.pausa:
            seg = e[int(g0 / N.FR):int(g1 / N.FR)]
            calado = float(np.mean(seg < nivel)) if len(seg) else 1
            if calado > 0.7:
                avisos.append(f"{t(g0)} silêncio de {g1 - g0:.2f}s entre '{w0['w']}' e '{w1['w']}'")

    # 4/5/6. cortes
    cortes = []
    if os.path.exists(rel):
        segs = json.load(open(rel)).get("segmentos_detalhe", [])
        acc = 0.0
        for s in segs[:-1]:
            acc += s["fim"] - s["ini"]; cortes.append(acc)
        for s in segs:
            if s["fim"] - s["ini"] < 0.5:
                avisos.append(f"take curto ({s['fim'] - s['ini']:.2f}s) do arq{s['arq']}")
    for c in cortes:
        i = int(c / N.FR)
        antes = e[max(0, i - 3):i]; depois = e[i:i + 3]
        if len(antes) and float(antes.max()) > topo - 12:
            erros.append(f"{t(c)} corte com voz alta logo antes → sílaba comida / take acabou antes da fala")
        if len(depois) and float(depois[0]) > topo - 10:
            avisos.append(f"{t(c)} take seguinte começa já em voz alta → conferir se o começo da palavra ficou")
    if ws:
        resp = dur - ws[-1]["fim"]
        som_fim = ws[-1]["fim"]
        k = len(e) - 1
        while k > 0 and e[k] < nivel:
            k -= 1
        som_fim = max(som_fim, k * N.FR) if k * N.FR < dur - 0.05 else som_fim
        resp = dur - som_fim
        if resp < 0.8:
            avisos.append(f"respiro final curto: {resp:.2f}s depois da última fala (padrão ~1 s)")

    out = os.path.splitext(a.video)[0] + "_conferencia_decup.md"
    L = [f"# Conferência da decupagem — {os.path.basename(a.video)} ({t(dur)})", "",
         "Texto ouvido: " + texto, ""]
    L += ["## ERROS (corrigir antes de entregar)"] + ([f"- {x_}" for x_ in erros] or ["- nenhum"])
    L += ["", "## Avisos (olhar)"] + ([f"- {x_}" for x_ in avisos] or ["- nenhum"])
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nGravado: {out}")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
