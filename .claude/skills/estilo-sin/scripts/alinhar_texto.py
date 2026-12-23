#!/usr/bin/env python3
"""Alinha o texto CERTO (conferido à mão) com o áudio da base decupada e grava palavras.json com o tempo exato de cada palavra.
Use quando o Whisper erra ou "corrige" a fala. textos.txt = 1 linha por clipe do cortes.json, na mesma ordem; clipe sem fala = "-".
Uso: python3 alinhar_texto.py final/decupado.mp4 final/decupado_relatorio.json trabalho/textos.txt trabalho/final/palavras.json
"""
import json, re, subprocess, sys, unicodedata
import numpy as np, torch, torchaudio.functional as AF
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
video, rel, txt, out = sys.argv[1:5]
MID = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"
pr = Wav2Vec2Processor.from_pretrained(MID, cache_dir="/home/user/models"); m = Wav2Vec2ForCTC.from_pretrained(MID, cache_dir="/home/user/models").eval()
V = pr.tokenizer.get_vocab(); blank = pr.tokenizer.pad_token_id
au = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
segs = json.load(open(rel))["segmentos_detalhe"]; L = [l.strip() for l in open(txt) if l.strip()]
assert len(L) == len(segs), f"{len(L)} linhas para {len(segs)} clipes"
t, W = 0.0, []
for s, l in zip(segs, L):
    d = s["fim"] - s["ini"]
    if l == "-": t += d; continue            # clipe sem fala (caixa, logo da parede)
    a = au[int(t * 16000):int((t + d) * 16000)]; a = a / max(1e-3, np.abs(a).max()) * .9
    with torch.no_grad(): lp = m(pr(a, sampling_rate=16000, return_tensors="pt").input_values).logits.log_softmax(-1)
    ws = l.split(); ids, dono = [], []
    for i, w in enumerate(ws):
        if i: ids.append(V["|"]); dono.append(-1)
        for c in re.sub(r"[^\w]", "", w.split("=")[0].lower()):
            c = c if c in V else unicodedata.normalize("NFKD", c)[0]
            if c in V: ids.append(V[c]); dono.append(i)
    al, sc = AF.forced_align(lp, torch.tensor([ids]), blank=blank); tk = AF.merge_tokens(al[0], sc[0].exp(), blank=blank)
    p = d / lp.shape[1]
    for i, w in enumerate(ws):
        k = [x for x, o in zip(tk, dono) if o == i]
        W.append({"w": w, "ini": round(t + k[0].start * p, 3), "fim": round(t + k[-1].end * p, 3), "nota": round(float(np.mean([x.score for x in k])), 2)})
    t += d
# número: no textos.txt escreva como se fala com o que aparece na legenda: "zero_oitocentos=0800,"
for w in W:
    if "=" in w["w"]: w["w"] = w["w"].split("=", 1)[1]
json.dump({"palavras": W}, open(out, "w"), ensure_ascii=False, indent=1)
print(" ".join(f"{w['w']}[{w['ini']:.2f}]" for w in W)); print("conferir (nota baixa):", [(w["w"], w["ini"], w["nota"]) for w in W if w["nota"] < .45])
