"""Confere se algum clipe do cortes.json corta palavra no começo/fim (pedido da cliente: "corte em cima da palavra").
Transcreve cada clipe com folga (0,7 s antes/depois) e mostra a 1ª/última palavra e a distância até o corte.
uso: conferir_bordas.py <projeto>   -> ALERTA quando a fala começa < 0,06 s depois do corte ou termina < 0,12 s antes,
ou quando há palavra atravessando o corte."""
import json, sys, glob, wave, numpy as np
from faster_whisper import WhisperModel
P = sys.argv[1]
wavs = sorted(glob.glob(f"{P}/trabalho/IMG_*.wav"))
C = json.load(open(f"{P}/trabalho/cortes.json"))["clipes"]
m = WhisperModel("large-v3-turbo", compute_type="int8")
ruins = 0
for c in C:
    w = wave.open(wavs[c["arq"]]); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    a, b = max(0, c["ini"] - 0.7), min(len(x) / sr, c["fim"] + 0.7)
    seg, _ = m.transcribe(x[int(a * sr):int(b * sr)], language="pt", word_timestamps=True, vad_filter=False)
    ws = [(a + t.start, a + t.end, t.word.strip()) for g in seg for t in g.words]
    dentro = [t for t in ws if t[1] > c["ini"] and t[0] < c["fim"]]
    if not dentro:
        print(f"a{c['arq']} {c['ini']:.2f}-{c['fim']:.2f}: sem fala?"); continue
    p, u = dentro[0], dentro[-1]
    al = []
    if p[0] < c["ini"] + 0.06: al.append(f"começo colado/cortado em '{p[2]}' ({p[0]:.2f})")
    if u[1] > c["fim"] - 0.12: al.append(f"fim colado/cortado em '{u[2]}' ({u[1]:.2f})")
    ruins += bool(al)
    print(f"{'ALERTA' if al else 'ok    '} a{c['arq']} {c['ini']:.2f}-{c['fim']:.2f} | {' '.join(t[2] for t in dentro)}"
          + (" | " + "; ".join(al) if al else ""))
print("RESULTADO:", "tudo ok" if not ruins else f"{ruins} clipe(s) para olhar")
