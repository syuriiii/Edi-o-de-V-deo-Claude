#!/usr/bin/env python3
"""Revisão final universal: em cada corte do vídeo, compara as LETRAS ouvidas (wav2vec2 PT) com o texto da fala.
Acusa: palavra cortada (começo/fim), voz de outra pessoa vazando na borda, silêncio errado (na emenda e no meio da fala), som zerado.
Uso: revisar.py <projeto> [--audio FINAL.mp4|wav] [--ajustar]
  projeto: trabalho/frases.json (arquivos), final/decupado_relatorio.json (cortes), trabalho/final/palavras.json (texto certo com tempos)
  --ajustar grava trabalho/ajuste.json com o ini/fim certo de cada clipe (na fonte) e os trechos de silêncio a tirar.
Sai com erro 1 se achar problema (serve de trava antes da entrega)."""
import argparse, difflib, json, os, re, subprocess, sys, unicodedata, hashlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from boca import fechada
SR = 16000
def load(f, ss=None, d=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(d)] if d else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32)
_m = None
def letras(x):
    global _m
    import torch; torch.set_num_threads(max(1, int(os.environ.get("NT", os.cpu_count() or 4))))
    if _m is None:
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        M = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"; c = "/home/user/models" if os.path.isdir("/home/user/models") else None
        p = Wav2Vec2Processor.from_pretrained(M, cache_dir=c); _m = (p, Wav2Vec2ForCTC.from_pretrained(M, cache_dir=c).eval(), {v: k for k, v in p.tokenizer.get_vocab().items()}, p.tokenizer.pad_token_id)
    p, m, I, bl = _m
    with torch.no_grad(): l = m(p(x / (abs(x).max() + 1e-6), sampling_rate=SR, return_tensors="pt").input_values).logits[0].argmax(-1).tolist()
    o, a = [], bl
    for i, k in enumerate(l):
        if k != bl and k != a: o.append((round(i * .02 + .01, 3), I[k].replace("|", " ")))
        a = k
    return o
sem = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalpha())
def nivel(x, t0, t1):
    s = x[max(0, int(t0 * SR)):max(0, int(t1 * SR))]; return 10 * np.log10((s ** 2).mean() + 1e-10) if len(s) > 80 else -99.
def quadros(x, h=.02): n = int(h * SR); return np.array([10 * np.log10((x[i:i + n] ** 2).mean() + 1e-10) for i in range(0, len(x) - n + 1, n)])
NUM = {"0800": "zerooitocentos"}
def falado(w):
    w = NUM.get(re.sub(r"\W", "", w), w)
    if re.search(r"\d", w):
        try:
            from num2words import num2words; w = re.sub(r"\d+", lambda k: num2words(int(k.group()), lang="pt_BR"), w)
        except Exception: pass
    return sem(w)
def grupos(alvo, h):
    """trocas vizinhas juntas: letra a mais + letra a menos no mesmo lugar é só fala rápida; vale o saldo"""
    G = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, alvo, h, False).get_opcodes():
        if op == "equal": continue
        if G and i1 - G[-1][1] <= 5: G[-1][1], G[-1][3] = i2, j2
        else: G.append([i1, i2, j1, j2])
    return G
def som(x):   # letras que soam igual em português viram a mesma
    x = re.sub(r"qu(?=[ei])|c(?=[aouclrt]|$)", "k", re.sub(r"ch", "x", x)); x = re.sub(r"[cz]", "s", x).replace("m", "n").replace("h", "").replace("e", "i").replace("o", "u"); return re.sub(r"(.)\1+", r"\1", x)
def falta_ponta(alvo, h):
    """quantas letras do fim (ou começo, com os textos invertidos) não aparecem no som entregue"""
    m = [x for x in difflib.SequenceMatcher(None, alvo[:8], h[:14], False).get_matching_blocks() if x.size >= 2]; return m[0].a if m else 9
def analisa(P, audio=None):
    S = json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"]; A = json.load(open(P + "/trabalho/frases.json"))["arquivos"]; W = json.load(open(P + "/trabalho/final/palavras.json"))["palavras"]
    audio = audio or next(z for z in (P + "/edit/public/base.mp4", P + "/audio/voz_tratada.wav", P + "/audio/voz_df.wav", P + "/final/decupado.mp4") if os.path.exists(z)); F = load(audio); C, R, t = {}, [], 0.
    cp = P + "/trabalho/letras_cache.json"; K = json.load(open(cp)) if os.path.exists(cp) else {}
    for n, s in enumerate(S):
        d = s["fim"] - s["ini"]; ws = [w for w in W if t - .02 <= w["ini"] < t + d - .02]; r = dict(n=n + 1, t=t, d=d, arq=s["arq"], ini=s["ini"], fim=s["fim"], txt=" ".join(w["w"] for w in ws)); R.append(r)
        if not ws: t += d; continue
        if s["arq"] not in C: C[s["arq"]] = load(A[s["arq"]])
        x = C[s["arq"]]; q = max(0, s["ini"] - 1.); y = x[int(q * SR):int((s["fim"] + 1.) * SR)]; ch = f"{A[s['arq']]}|{q:.3f}|{s['fim']:.3f}"
        if ch not in K: K[ch] = letras(y)
        o = [(a + q, c) for a, c in K[ch]]; g = quadros(y); dur = lambda z: max(0, int((z - q) / .02))
        pk = np.percentile(g[dur(s["ini"]):dur(s["fim"])], 85); piso = np.percentile(g, 6)
        # janela de letras com folga: até 0,30 s fora do corte ainda pode ser a própria fala
        alvo = "".join(falado(w["w"]) for w in ws)
        dentro = [(a, c) for a, c in o if s["ini"] - .5 <= a <= s["fim"] + .5 and sem(c)]
        c0, cf = s["ini"] + ws[0]["ini"] - t, min(s["fim"], s["ini"] + ws[-1]["fim"] - t)   # onde a 1ª/última palavra do texto cai na fonte
        def borda(fim):
            L = dentro[::-1] if fim else dentro; tr = alvo[::-1][:16] if fim else alvo[:16]; lim = s["fim"] if fim else s["ini"]
            L = [z for z in L if (abs(z[0] - cf) < 1.5 if fim else abs(z[0] - c0) < 1.5)]; m = "".join(sem(c)[:1] for _, c in L)
            # alinhamento semi-global: pode sobrar letra ouvida fora do texto só do lado de fora da borda
            D = np.zeros((len(tr) + 1, len(m) + 1)); D[:, 0] = np.arange(len(tr) + 1); O = np.tile(np.arange(len(m) + 1), (len(tr) + 1, 1)); O[1:, 0] = 0
            for i in range(1, len(tr) + 1):
                for j in range(1, len(m) + 1): D[i, j], O[i, j] = min((D[i-1, j-1] + (tr[i-1] != m[j-1]) * 1.1, O[i-1, j-1]), (D[i-1, j] + 1, O[i-1, j]), (D[i, j-1] + 1, O[i, j-1]))
            j = int(D[len(tr)].argmin()); k = int(O[len(tr), j]); return L[k:k + 1], L[:k], float(D[len(tr), j]) / len(tr)
        (ul, fora, e1), (pl, antes, e0) = borda(True), borda(False)
        r.update(erro=round(max(e0, e1), 2), pk=pk)
        T1, T0 = ul[0][0] if ul else s["fim"] - .1, pl[0][0] if pl else s["ini"] + .08
        # letras coladas na última palavra (sem espaço e sem a voz subir de novo) são a cauda dela mesma; com espaço ou subida = outra fala
        seq = [(a_, c) for a_, c in o if a_ > T1 + .005]; u0 = T1; vale = lambda b_: min([nivel(x, z, z + .03) for z in np.arange(u0, max(u0 + .01, b_ - .01), .02)])
        Tb = T1
        for a_, c in seq:
            if not sem(c) or a_ - T1 > .22 or nivel(x, a_, a_ + .05) > vale(a_ + .03) + 9: break
            T1 = a_
        prox = [z for z in fora if z[0] > T1]; ant = [z for z in antes if z[0] < T0]
        lim1 = min([z[0] for z in prox], default=9e9) - .05; lim0 = max([z[0] for z in ant], default=-9e9) + .06
        # fim real: segue a cauda da última letra enquanto a energia cai; para no vale antes de outra voz
        vogal = sem(ws[-1]["w"])[-1:] in "aeiou"
        i = dur(T1 + .02); j = i; mi = g[min(i, len(g) - 1)]
        while j + 1 < len(g) and (j + 1 - i) * .02 < .34 and q + (j + 1) * .02 < lim1:
            v = g[j + 1]
            if v < max(pk - 27, piso + 5): break
            if vogal and (j + 1 - i) >= 4 and v < pk - 17: break      # vogal acaba logo; depois é eco da sala ou outra pessoa
            if v > mi + 7 and (j + 1 - i) >= 3 and mi < pk - 9: break
            mi = min(mi, v); j += 1
        E1 = q + (j + 1) * .02
        i = dur(T0); j = i
        while j - 1 >= 0 and (i - j) * .02 < .16 and q + (j - 1) * .02 > lim0:
            if g[j - 1] < max(pk - 27, piso + 5): break
            j -= 1
        E0 = q + j * .02
        bf = fechada(P, s)      # a boca fechou e não abriu mais: o que vem depois é voz de outra pessoa
        for u, v in bf:
            if u > Tb - .15 and u < E1 and v > min(E1, s["fim"]) - .1: E1 = max(Tb, u + .04)
        r.update(E0=round(E0, 3), E1=round(E1, 3), lim0=round(lim0, 3), lim1=round(lim1, 3))
        ouve = lambda Z: "".join(c for _, c in sorted(Z))
        dentro_fora = [z for z in prox if z[0] < s["fim"] - .01 and nivel(x, z[0] - .02, z[0] + .05) > pk - 32]
        dentro_antes = [z for z in ant if z[0] > s["ini"] + .01 and nivel(x, z[0] - .02, z[0] + .05) > pk - 32]
        p = r["prob"] = []
        pg = S[n + 1] if n + 1 < len(S) else None; an = S[n - 1] if n else None   # emenda contínua na mesma gravação não corta nada
        segue = pg and pg["arq"] == s["arq"] and -.02 < pg["ini"] - s["fim"] < .12; vem = an and an["arq"] == s["arq"] and -.02 < s["ini"] - an["fim"] < .12
        if E1 > s["fim"] + .05 and not segue: p.append(f"FIM CORTADO ~{(E1 - s['fim']) * 1000:.0f} ms")
        if s["ini"] < .05 and dentro and dentro[0][0] < .06 and nivel(x, 0, .02) > pk - 14: p.append("COMEÇO PERDIDO NA GRAVAÇÃO: o arquivo já começa no meio da 1ª palavra; use outra tomada (ou só o som dela, se a tela estiver coberta)")
        if E0 < s["ini"] - .035 and not vem: p.append(f"COMEÇO CORTADO ~{(s['ini'] - E0) * 1000:.0f} ms")
        if len(dentro_fora) > 1: p.append(f"VOZ VAZANDO no fim «{ouve(dentro_fora)}» em {t + min(z[0] for z in dentro_fora) - s['ini']:.2f}s")
        if len(dentro_antes) > 1: p.append(f"VOZ VAZANDO no começo «{ouve(dentro_antes)}» em {t:.2f}s")
        if sem(ws[-1]["w"])[-1:] in ("s", "z") and ul:   # "s" final fraco no som entregue: a palavra soa sem o "s"
            a0, a1 = T1 - .03, min(E1, s["fim"]); f0 = t + a0 - s["ini"]; med = np.percentile(quadros(F[int(t * SR):int((t + d) * SR)]), 85) - pk
            dif = nivel(F, f0, f0 + a1 - a0) - nivel(x, a0, a1) - med; r["s_final"] = round(float(dif), 1)
            if dif < -6: p.append(f"«s» FINAL SUMIDO em «{ws[-1]['w']}» ({dif:.0f} dB)")
        # meio da fala: letra ouvida que não está no texto (gaguejo, palavra trocada, alguém falando junto) ou texto que não foi ouvido
        fh = f"FINAL|{ch}|{os.path.getmtime(audio):.0f}"
        if fh not in K: K[fh] = letras(F[int(t * SR):int((t + d) * SR)])
        h = "".join(sem(c)[:1] for _, c in K[fh]); tm = [z for z, c in K[fh] if sem(c)]
        gf = quadros(F[int(t * SR):int((t + d) * SR)]); pf = np.percentile(gf, 85)
        for u, v in bf:         # voz com a boca fechada, medida no som entregue
            u, v = max(u + .05, s["ini"]) - s["ini"], min(v - .03, s["fim"]) - s["ini"]; z = gf[int(u / .02):int(v / .02)]
            if v - u >= .1 and ((z > pf - 22).sum() * .02 >= .35 or ((z > pf - 30) & (z < pf - 9)).sum() * .02 >= .1 and np.percentile(z, 90) < pf - 9): p.append(f"VOZ COM A BOCA FECHADA em {t + u:.2f}-{t + v:.2f}s (é de quem está atrás da câmera)")
        fl = falta_ponta(som(alvo)[::-1], som(h)[::-1])   # a palavra tem que terminar no som entregue, letra por letra
        if fl >= 2: p.append(f"FINAL INCOMPLETO «{ws[-1]['w']}»: ouvido «{h[-10:]}»")
        G = grupos(alvo, h); hb = "".join(sem(c)[:1] for z, c in o if s["ini"] <= z <= s["fim"])   # o tratamento não inventa fala: o que sobra tem que sobrar também no bruto
        sobra = max([(j2 - j1) - (i2 - i1) for i1, i2, j1, j2 in grupos(alvo, hb)], default=0) >= 3
        for i1, i2, j1, j2 in G:
            saldo = (j2 - j1) - (i2 - i1)
            if sobra and saldo >= max(4, .3 * (i2 - i1)): p.append(f"A MAIS no áudio «{h[j1:j2]}» (texto «{alvo[i1:i2]}») em {t + tm[j1]:.2f}s")
            if saldo <= -max(4, .3 * (i2 - i1)): p.append(f"LEGENDA sem áudio «{alvo[i1:i2]}» (ouvido «{h[j1:j2]}») em {t + tm[min(j1, len(tm) - 1)]:.2f}s")
        t += d
    json.dump(K, open(cp, "w"))
    # silêncios no áudio final (emenda e meio da fala), medidos no som entregue
    g = quadros(F[:int(t * SR)]); v = np.percentile(g, 85); k = 0; sil = []
    for i in range(len(g) + 1):
        if i < len(g) and g[i] < v - 21: k += 1
        else:
            if k * .02 >= .26: sil.append((round((i - k) * .02, 2), round(i * .02, 2), round(float(g[i-k:i].min()))))
            k = 0
    # retake: a mesma sequência de 4 palavras duas vezes em até 25 s
    q = [(sem(w["w"]), w["ini"]) for w in W]; rep = []
    for i in range(len(q) - 3):
        for j in range(i + 1, min(len(q) - 3, i + 90)):
            if q[j][1] - q[i][1] < 25 and [z[0] for z in q[i:i+4]] == [z[0] for z in q[j:j+4]]: rep.append(f"{' '.join(w['w'] for w in W[i:i+4])} ({q[i][1]:.1f}s e {q[j][1]:.1f}s)")
        if q[i][0] == q[i+1][0] and len(q[i][0]) > 1: rep.append(f"palavra dobrada {W[i]['w']} ({q[i][1]:.1f}s)")
    try: J0 = json.load(open(P + "/trabalho/cortes.json")); CJ = J0["clipes"]
    except Exception: J0, CJ = {}, []
    if len(CJ) == len(R):
        for r, c in zip(R, CJ):
            if c.get("prova") and r.get("prob"): r["prova"] = f"{c['prova']} [{'; '.join(r['prob'])}]"; r["prob"] = []
    rot = J0.get("roteiro_repete", {}); chave = lambda z: " ".join(sem(i) for i in z.split(" (")[0].split())   # frase que o roteiro repete de propósito: sai da conta, mas aparece
    vis = [z for z in rep if any(chave(z) == " ".join(sem(i) for i in f.split()) for f in rot)]; rep = [z for z in rep if z not in vis]
    if vis: R[0]["prova"] = "; ".join(([R[0]["prova"]] if "prova" in R[0] else []) + [f"repete no roteiro: {z}: {m}" for z in vis for f, m in rot.items() if chave(z) == " ".join(sem(i) for i in f.split())])
    R[0].setdefault("prob", []).extend("REPETIDO (retake?): " + z for z in rep)
    sil = [z for z in sil if z[0] < W[-1]["fim"] - .3 and z[1] > W[0]["ini"] + .1]
    return R, sil, t
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--audio"); ap.add_argument("--ajustar", action="store_true"); ap.add_argument("--tudo", action="store_true"); a = ap.parse_args()
    P = os.path.abspath(a.projeto); R, sil, tot = analisa(P, a.audio); ruim = 0
    print("=====", os.path.basename(P), len(R), "cortes")
    for r in R:
        if r.get("prob") or a.tudo or r.get("erro", 0) > .45:
            ruim += bool(r.get("prob")); print(f"[{r['n']}] {r['t']:.2f}s «{' '.join(r['txt'].split()[:2])} … {' '.join(r['txt'].split()[-2:])}»", "; ".join(r.get("prob", [])) or "ok", f"(fonte {r['ini']:.2f}-{r['fim']:.2f}, fala {r.get('E0', 0):.2f}-{r.get('E1', 0):.2f}, dif {r.get('erro', 0)})")
    for r in R:
        if r.get("prova"): print(f"[{r['n']}] REVISTO À MÃO: {r['prova']}")
    try: PED = json.load(open(P + "/trabalho/cortes.json")).get("pausa_pedida", [])
    except (OSError, ValueError, AttributeError): PED = []
    for u, v, m in sil:   # "pausa_pedida" no cortes.json: só a pausa que o EDITOR pediu, no trecho exato; continua aparecendo no relatório
        q = next((z for z in PED if z["de"] - .1 <= u and v <= z["ate"] + .1), None)
        if q: print(f"PAUSA PEDIDA {u:.2f}-{v:.2f}s: {q['motivo']}"); continue
        ruim += 1; print(f"SILÊNCIO {u:.2f}-{v:.2f}s ({v - u:.2f}s, {m} dB)")
    if a.ajustar: json.dump({"clipes": R, "silencios": sil}, open(P + "/trabalho/ajuste.json", "w"), ensure_ascii=False, indent=1, default=float)
    print("PROBLEMAS:", ruim); sys.exit(1 if ruim else 0)
