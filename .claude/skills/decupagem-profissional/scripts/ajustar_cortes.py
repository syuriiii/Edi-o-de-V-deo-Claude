#!/usr/bin/env python3
"""Ajusta os cortes escolhidos à mão PELO ÁUDIO (não pelo Whisper).

  ajustar_cortes.py <projeto> [entrada.json] [--gap 0.32] [--pre 0.12] [--pos 0.22]

Lê trabalho/cortes_mao.json (ou o arquivo dado), com clipes {"arq","ini","fim"} e opcionais
"fixo_ini"/"fixo_fim" (tempo exato escolhido ouvindo; não mexe), "rot", "zx", "cx", "cy".
Grava trabalho/cortes.json com clipes "exato", pronto para o renderizar.py.

O que ele faz, clipe a clipe:
- estende o corte até a palavra terminar de verdade (o Whisper costuma marcar o fim cedo: "empres", "habito");
- nunca estende para dentro de uma palavra que ficou de fora (retake, fala da produção);
- quebra o clipe nas pausas maiores que --gap (respiração longa, travada no meio da frase);
- dá folga --pre antes e --pos depois de cada trecho de fala (sem comer começo/fim de palavra).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np


def carregar(f, sr=16000):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768, sr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("entrada", nargs="?", default="trabalho/cortes_mao.json")
    ap.add_argument("--gap", type=float, default=0.32, help="pausa interna acima disso vira corte")
    ap.add_argument("--pre", type=float, default=0.12, help="folga antes da fala")
    ap.add_argument("--pos", type=float, default=0.22, help="folga depois da fala")
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto))
    src = a.entrada if os.path.isabs(a.entrada) else os.path.join(P, a.entrada)
    if not os.path.exists(src):
        sys.exit(f"não achei {src}")
    d = json.load(open(src))
    F = json.load(open(os.path.join(P, "trabalho", "frases.json")))["frases"]
    audio, palavras = {}, {}
    for f in F:
        aud = f.get("audio") or f["arquivo"]
        if not os.path.exists(aud):
            aud = os.path.join(P, "trabalho", os.path.basename(aud))
        audio[f["arq"]] = aud
        palavras.setdefault(f["arq"], []).extend(f["palavras"])
    CL = d["clipes"]

    def fora(arq):  # palavras do take que NÃO entram em nenhum clipe
        return [w for w in palavras.get(arq, []) if not any(
            c["arq"] == arq and c["ini"] - 0.03 <= (w["ini"] + w["fim"]) / 2 <= c["fim"] + 0.03 for c in CL)]

    cache, out = {}, []
    for c in CL:
        if c["arq"] not in cache:
            cache[c["arq"]] = carregar(audio[c["arq"]])
        x, sr = cache[c["arq"]]
        L = len(x) / sr
        E0, E1 = max(0, c["ini"] - 0.25), min(L, c["fim"] + 0.35)
        hop = int(sr * 0.01)
        seg = x[int(E0 * sr):int(E1 * sr)]
        m = len(seg) // hop
        db = 20 * np.log10(np.sqrt((seg[:m * hop].reshape(m, hop) ** 2).mean(1)) + 1e-9)
        db = np.convolve(db, np.ones(3) / 3, "same")
        i0, i1 = int((c["ini"] - E0) / 0.01), int((c["fim"] - E0) / 0.01)
        core = db[i0:i1]
        thr = max(np.percentile(core, 8) + 6, core.max() - 42)
        act = db > thr
        regs, i = [], 0
        while i < m:
            if act[i]:
                j = i
                while j < m and act[j]:
                    j += 1
                regs.append([i, j]); i = j
            else:
                i += 1
        regs = [r for r in regs if r[1] > i0 and r[0] < i1 and (r[1] - r[0]) * 0.01 >= 0.06]
        mr = []
        for r in regs:
            if mr and (r[0] - mr[-1][1]) * 0.01 < a.gap:
                mr[-1][1] = r[1]
            else:
                mr.append(r)
        fo = fora(c["arq"])
        lim_f = min([w["ini"] - 0.02 for w in fo if w["ini"] >= c["fim"] - 0.05] or [L])
        lim_i = max([w["fim"] + 0.02 for w in fo if w["fim"] <= c["ini"] + 0.05] or [0])
        extra = {k: c[k] for k in ("rot", "zx", "cx", "cy") if k in c}
        for ri, r in enumerate(mr):
            ini = max(0, E0 + r[0] * 0.01 - a.pre, c["ini"] - (0 if c.get("fixo_ini") else 0.15))
            fim = min(L, E0 + r[1] * 0.01 + a.pos, c["fim"] + (0 if c.get("fixo_fim") else 0.18))
            fim = max(min(fim, max(lim_f, c["fim"])), ini + 0.05)
            ini = min(max(ini, min(lim_i, c["ini"])), fim - 0.05)
            if c.get("fixo_fim") and ri == len(mr) - 1:
                fim = c["fim"]
            if c.get("fixo_ini") and ri == 0:
                ini = c["ini"]
            out.append({"arq": c["arq"], "ini": round(ini, 3), "fim": round(fim, 3), "exato": True, **extra})
    res = []   # junta vizinhos do mesmo take que se encostam (com o mesmo enquadramento)
    for o in out:
        if res and res[-1]["arq"] == o["arq"] and o["ini"] <= res[-1]["fim"] + 0.12 and \
                all(res[-1].get(k) == o.get(k) for k in ("rot", "zx", "cx", "cy")):
            res[-1]["fim"] = max(res[-1]["fim"], o["fim"])
        else:
            res.append(o)
    d["clipes"] = res
    dst = os.path.join(P, "trabalho", "cortes.json")
    json.dump(d, open(dst, "w"), ensure_ascii=False, indent=1)
    print(f"{dst}: {len(res)} clipes, {sum(o['fim'] - o['ini'] for o in res):.2f} s")


if __name__ == "__main__":
    main()
