#!/usr/bin/env python3
"""Acerta o tempo de cada palavra pelo SOM (alinhamento forçado wav2vec2 em português), para qualquer cliente.
Teste de 28/12/2026 (105 palavras): Whisper erra ~108 ms no início da palavra; com isto ~32 ms. Mesma técnica do WhisperX.
Não muda o texto. Palavra em que o alinhador não confia fica com o tempo do Whisper. Se algo falhar, o arquivo original fica como está.
Uso: python3 alinhar_palavras.py VIDEO_OU_AUDIO palavras.json      (cópia do original: palavras_whisper.json)
O `decupar` já chama sozinho; para pular: SEM_ALINHAR=1.
"""
import json, os, re, shutil, subprocess, sys, unicodedata
import numpy as np

MID = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"; VIES = 0.03; JANELA = 22.0


def escrito(w):   # como a palavra se fala, só letras; número por extenso quando der
    s = w.lower()
    if re.search(r"\d", s):
        try:
            from num2words import num2words
            s = re.sub(r"\d+(?:\.\d{3})*", lambda m: num2words(int(m.group().replace(".", "")), lang="pt_BR"), s.replace("%", " por cento"))
        except Exception: return ""
    return re.sub(r"[^\w]|_|\d", "", s)


def alinhar(audio, W):
    import torch, torchaudio.functional as AF
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    pr = Wav2Vec2Processor.from_pretrained(MID); m = Wav2Vec2ForCTC.from_pretrained(MID).eval(); V = pr.tokenizer.get_vocab(); vz = pr.tokenizer.pad_token_id
    au = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); dur = len(au) / 16000
    blocos, cur = [], []            # janelas de até ~22 s, quebradas na maior pausa (memória baixa em vídeo longo)
    for w in W:
        cur.append(w)
        if cur[-1]["fim"] - cur[0]["ini"] > JANELA and len(cur) > 4:
            g = [cur[i + 1]["ini"] - cur[i]["fim"] for i in range(len(cur) // 2, len(cur) - 1)]; k = len(cur) // 2 + int(np.argmax(g)) + 1
            blocos.append(cur[:k]); cur = cur[k:]
    if cur: blocos.append(cur)
    novos = []
    for n, b in enumerate(blocos):
        a = max(0, b[0]["ini"] - .35) if not n else (blocos[n - 1][-1]["fim"] + b[0]["ini"]) / 2; z = min(dur, b[-1]["fim"] + .5) if n == len(blocos) - 1 else (b[-1]["fim"] + blocos[n + 1][0]["ini"]) / 2
        x = au[int(a * 16000):int(z * 16000)]; x = x / max(1e-3, np.abs(x).max()) * .9; ids, dono = [], []
        for i, w in enumerate(b):
            cs = [c if c in V else unicodedata.normalize("NFKD", c)[0] for c in escrito(w["w"])]; cs = [V[c] for c in cs if c in V]
            if cs and ids: ids.append(V["|"]); dono.append(-1)
            ids += cs; dono += [i] * len(cs)
        r = [None] * len(b)
        if ids:
            with torch.no_grad(): lp = m(pr(x, sampling_rate=16000, return_tensors="pt").input_values).logits.log_softmax(-1)
            al, sc = AF.forced_align(lp, torch.tensor([ids]), blank=vz); tk = AF.merge_tokens(al[0], sc[0].exp(), blank=vz); p = (z - a) / lp.shape[1]
            for i in range(len(b)):
                k = [t for t, o in zip(tk, dono) if o == i]
                if k: r[i] = (a + k[0].start * p - VIES, a + k[-1].end * p, float(np.mean([t.score for t in k])))
        novos += r
    return novos, dur


def main():
    audio, p = sys.argv[1:3]
    if os.environ.get("SEM_ALINHAR"): return
    D = json.load(open(p)); W = D["palavras"]
    if not W: return
    try: N, dur = alinhar(audio, [dict(w) for w in W])
    except Exception as e: print(f"alinhamento pelo som não rodou ({type(e).__name__}: {str(e)[:90]}); fica o tempo do Whisper"); return
    mud, mant = [], 0; R = [dict(w) for w in W]
    for w, n in zip(R, N):
        if not n or n[2] < .35 or abs(n[0] - w["ini"]) > .7 or n[1] - n[0] > 1.6: mant += 1; continue
        mud.append(abs(n[0] - w["ini"])); w["ini"], w["fim"], w["nota"] = round(max(0, n[0]), 3), round(min(dur, n[1]), 3), round(n[2], 2)
    for a, b in zip(R, R[1:]):     # nunca fora de ordem nem uma por cima da outra
        b["ini"] = round(max(b["ini"], a["ini"] + .03), 3); a["fim"] = round(max(a["ini"] + .03, min(a["fim"], b["ini"])), 3)
    R[-1]["fim"] = max(R[-1]["fim"], round(R[-1]["ini"] + .05, 3))
    if mant > len(W) * .5: print(f"alinhamento pouco confiável ({mant} de {len(W)}); fica o tempo do Whisper"); return
    shutil.copy(p, os.path.join(os.path.dirname(os.path.abspath(p)), "palavras_whisper.json")); D["palavras"] = R; json.dump(D, open(p, "w"), ensure_ascii=False, indent=1)
    print(f"tempo das palavras acertado pelo som: {len(mud)} de {len(W)} (correção típica {np.median(mud) * 1000 if mud else 0:.0f} ms)")


if __name__ == "__main__": main()
