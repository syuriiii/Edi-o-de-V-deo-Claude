"""Cortes precisos pela VOZ PRINCIPAL (nível do áudio), sem pegar voz de fundo, sem cortar sílaba e pausa >0,6 s dentro da frase vira corte (abaixo disso fica natural: sem pulinho de imagem).
uso: cortes_precisos.py <projeto> spans.json  -> trabalho/cortes.json (clipes exato) + relatório
spans: [{"arq":0,"de":2.3,"ate":7.0,"nota":"..."}]  (de/ate = começo/fim aproximados da fala desejada)"""
import json, sys, glob, wave, numpy as np
P, spec = sys.argv[1], json.load(open(sys.argv[2]))
wavs = sorted(glob.glob(f"{P}/trabalho/IMG_*.wav"))
H = 0.01
def db_env(f):
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; sr = w.getframerate()
    n = int(len(x) / sr / H)
    return np.array([20 * np.log10(np.sqrt(np.mean(x[int(i*H*sr):int((i+2)*H*sr)]**2)) + 1e-9) for i in range(n)])
cache, clipes, log = {}, [], []
for s in spec:
    e = cache.setdefault(s["arq"], db_env(wavs[s["arq"]]))
    a, b = int(s["de"] / H), int(s["ate"] / H)
    L = np.percentile(e[a:b], 90)                       # nível da voz principal nesse trecho
    forte = e > L - s.get("forte", 13)
    fraco = e > L - s.get("fraco", 24)
    lo, hi = max(0, a - 35), min(len(e), b + 40)
    reg, i = [], lo
    while i < hi:                                       # regiões de voz principal
        if forte[i]:
            j = i
            while j < hi and (forte[j] or (j + 12 < hi and forte[j:j+12].any())): j += 1
            reg.append([i, j]); i = j
        else: i += 1
    reg = [r for r in reg if r[1] > a - 12 and r[0] < b + 12]   # só o que pertence à fala pedida
    for r in reg:                                       # inclui ataque/final suave (s, f, ch), sem atravessar pausa
        k = 0
        while r[0] > 0 and fraco[r[0]-1] and k < 12: r[0] -= 1; k += 1
        k = 0
        while r[1] < len(e) and fraco[r[1]] and k < 15: r[1] += 1; k += 1
    # retake colado: não passar do vale entre a fala pedida e a vizinha
    if reg[0][0] < a - 20:
        v = a - 20 + int(np.argmin(e[a-20:a+3])); reg[0][0] = max(reg[0][0], v)
    if reg[-1][1] > b + 25:
        v = b - 3 + int(np.argmin(e[b-3:b+25])); reg[-1][1] = min(reg[-1][1], v)
    blocos = [reg[0][:]]
    for r in reg[1:]:
        if (r[0] - blocos[-1][1]) * H > s.get("pausa", 0.60): blocos.append(r[:])
        else: blocos[-1][1] = r[1]
    for k, (i0, i1) in enumerate(blocos):
        # respiro natural (cliente: "corte muito em cima da palavra"): 0,15 s antes do ataque e 0,30 s depois do
        # fim da fala, sem encostar na voz principal vizinha (outra frase/retake no mesmo take)
        PRE, POS = s.get("pre", 0.15), s.get("pos", 0.30)
        j = i0 - 1
        while j > max(0, i0 - int(PRE / H) - 10) and not forte[j]: j -= 1
        ini = max(0, i0 * H - PRE, (j + 1) * H + 0.08 if forte[j] else 0)
        j = i1
        lim = min(len(e) - 1, i1 + int(POS / H) + 10)
        while j < lim and not forte[j]: j += 1
        fim = min(i1 * H + POS, j * H - 0.08) if forte[j] else i1 * H + POS
        fim = max(fim, i1 * H + 0.05)
        if k == 0 and "ini_min" in s: ini = max(ini, s["ini_min"])
        if k == len(blocos) - 1 and "fim_max" in s: fim = min(fim, s["fim_max"])
        if k == len(blocos) - 1 and "cauda" in s: fim = i1 * H + s["cauda"]   # respiro real no fim do vídeo (sem congelar)
        c = {"arq": s["arq"], "ini": round(ini, 3), "fim": round(fim, 3), "exato": True, "nota": s.get("nota", "") + (f" [{k+1}/{len(blocos)}]" if len(blocos) > 1 else "")}
        clipes.append(c)
        log.append(f"a{s['arq']} {ini:6.2f}-{fim:6.2f} voz{L:5.0f}dB  antes{e[max(0,i0-4):i0].max() if i0>0 else -99:5.0f} depois{e[i1:i1+4].max():5.0f}  {c['nota']}")
json.dump({"config": {"formato": "vertical"}, "clipes": clipes}, open(f"{P}/trabalho/cortes.json", "w"), ensure_ascii=False, indent=1)
print("\n".join(log)); print("total", round(sum(c["fim"] - c["ini"] for c in clipes), 2), "s")
