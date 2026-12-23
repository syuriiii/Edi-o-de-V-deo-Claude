#!/usr/bin/env python3
"""Audita TODO corte contra o áudio BRUTO: a última palavra terminou? a primeira entrou inteira? o silenciamento de respiro comeu voz?
Uso: auditar_cortes.py <projeto> [--corrigir]   → sai com erro se houver fala cortada. OBRIGATÓRIO antes do render e da entrega.
--corrigir: estica ini/fim em cortes.json até a voz acabar (depois refazer decupar, voz e alinhamento)."""
import json, os, subprocess, sys
import numpy as np
P = sys.argv[1]; SR = 16000; H = 160
C = json.load(open(P + "/trabalho/cortes.json")); A = json.load(open(P + "/trabalho/frases.json"))["arquivos"]
S = json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"]; cache = {}
for s in S: s["arquivo"] = A[s["arq"]]
# o decupar conserta as bordas e grava cortes_ok.json; lá "emenda"/"resto_ini" = já apontado pela conferência da decupagem
OK = json.load(open(P + "/trabalho/cortes_ok.json"))["clipes"] if os.path.exists(P + "/trabalho/cortes_ok.json") else []
try: W = json.load(open(P + "/trabalho/final/palavras.json"))["palavras"]
except FileNotFoundError: W = []
def nivel(arq):
    if arq not in cache:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        cache[arq] = np.array([10 * np.log10(np.mean(x[max(0, i - H):i + H] ** 2) + 1e-10) for i in range(0, len(x), H)])
    return cache[arq]
ruim = 0; t = 0.0
for n, s in enumerate(S):
    r = nivel(s["arquivo"]); a, b = int(round(s["ini"] * 100)), int(round(s["fim"] * 100)); voz = np.percentile(r[a:b], 80); lim = max(voz - 17, np.percentile(r, 5) + 8)   # acima do ruído da sala
    cont = lambda p, q: p["arquivo"] == q["arquivo"] and 0 <= q["ini"] - p["fim"] < .6
    # cauda: a voz continua logo depois do corte? (pausa de até 0,14 s, como no "-ção", dentro da palavra não conta como fim)
    calado = lambda p, d: next((j for j in range(14) if not 0 <= p + d * j < len(r) or r[p + d * j] > lim), 14)   # silêncio que já existe DENTRO do clipe, na ponta
    k, q = b, calado(b - 1, -1); fim = b
    while k < min(len(r), b + 70) and q < 14:
        if r[k] > lim: q = 0; fim = k + 1
        else: q += 1
        k += 1
    k, q = a, calado(a, 1); ini = a
    while k > max(0, a - 50) and q < 5:
        k -= 1
        if r[k] > lim: q = 0; ini = k
        else: q += 1
    d = s["fim"] - s["ini"]; ws = [w["w"] for w in W if t - .02 <= w["ini"] < t + d - .02] or ["?"]
    seg = n + 1 < len(S) and cont(s, S[n + 1]) and S[n + 1]["ini"] * 100 <= fim; ant = n and cont(S[n - 1], s) and S[n - 1]["fim"] * 100 >= ini
    e, i = (fim - b) / 100, (a - ini) / 100
    if len(C["clipes"]) == len(S) and C["clipes"][n].get("cauda_ok"): e = 0   # conferido no ouvido/espectro: é respiração ou outra fala
    m = OK[n] if len(OK) == len(S) and abs(OK[n]["ini"] - s["ini"]) < .05 else {}
    if "fim" in m.get("emenda", ""): e = 0
    if "ini" in m.get("emenda", "") or m.get("resto_ini"): i = 0
    ruins = [f"FIM cortado: '{ws[-1]}' segue por {e:.2f}s"] * (e >= .04 and not seg) + [f"COMEÇO cortado: '{ws[0]}' começa {i:.2f}s antes"] * (i >= .04 and not ant)
    for m in ruins: ruim += 1; print(f"  {t if 'COM' in m else t + d:6.2f}s clipe {n + 1} ({s['arquivo'][-12:-4]} {s['ini']:.2f}-{s['fim']:.2f}) {m}")
    if "--corrigir" in sys.argv and len(C["clipes"]) == len(S):
        if e >= .04 and not seg: C["clipes"][n]["fim"] = round(fim / 100 + .05, 3)
        if i >= .04 and not ant: C["clipes"][n]["ini"] = round(ini / 100 - .03, 3)
    t += d
try: M = json.load(open(P + "/trabalho/respiros.json"))["mudo"]
except FileNotFoundError: M = []
r = nivel(P + "/final/decupado.mp4"); voz = np.percentile(r, 80)
for u, v in M:
    z = r[int(u * 100) + 2:int(min(v, len(r) / 100) * 100) - 1]
    if len(z) > 3 and np.sort(z)[-4] > voz - 13: ruim += 1; print(f"  {u:.2f}-{v:.2f}s SILENCIADO com som de voz ({z.max() - voz:.0f} dB): perto de", [w["w"] for w in W if w["fim"] > u - .2 and w["ini"] < v + .2])
if "--corrigir" in sys.argv: json.dump(C, open(P + "/trabalho/cortes.json", "w"), indent=1)
print(P, "->", "nenhuma fala cortada" if not ruim else f"{ruim} pontos para corrigir"); sys.exit(bool(ruim))
