#!/usr/bin/env python3
"""Revisa um vídeo pronto SEM projeto: isola a voz (tira a música) e aponta silêncio/respiração, corte seco de fala,
retake, gaguejo, tela preta, imagem congelada e qualidade. Só aponta: para consertar é preciso o bruto.
Uso: revisar_avulso.py video.mp4"""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); SKILLS = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(SKILLS, "decupagem-profissional", "scripts"))
from fala import Fala, buracos, carregar  # noqa: E402


def ff(*c):
    return subprocess.run(["ffmpeg", "-nostdin", *c], capture_output=True)


def main():
    V = os.path.abspath(sys.argv[1]); al = []; tmp = tempfile.mkdtemp()
    img = {}

    def imagem():
        r = ff("-v", "error", "-i", V, "-vf", "fps=30,scale=54:96:flags=area,format=gray", "-f", "rawvideo", "-").stdout
        img["f"] = np.frombuffer(r, np.uint8).reshape(-1, 96, 54).astype(np.float32)
        img["fz"] = ff("-v", "info", "-i", V, "-vf", "crop=iw:ih*0.55:0:0,freezedetect=n=0.002:d=0.5", "-an", "-f", "null", "-").stderr.decode()
    th = threading.Thread(target=imagem); th.start()
    voz = os.path.join(tmp, "voz.wav")
    subprocess.run([sys.executable, os.path.join(SKILLS, "estilo-serenari", "scripts", "limpar_voz.py"), V, "--saida", voz, "--seco", "0"],
                   check=True, capture_output=True)
    x = carregar(voz); fl = Fala(x); il = fl.ilhas()
    il = [(a, b) for a, b in il if b - a > .45 or fl.db[int(a * 100):int(b * 100)].max() > fl.sp - 14]   # efeito sonoro fraco não é fala
    from faster_whisper import WhisperModel
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    ouvir = lambda **k: [w for s in m.transcribe(x, language="pt", word_timestamps=True, condition_on_previous_text=False, **k)[0] for w in s.words]
    try:
        ws = ouvir()
    except IndexError:      # o Whisper quebra ao alinhar trecho sem fala (ex.: cartela final só com música): repete só onde há voz
        ws = ouvir(vad_filter=True)
    th.join(); F = img["f"]
    n = [re.sub(r"\W", "", w.word.lower()) for w in ws]
    perto = lambda t: " ".join(w.word.strip() for w in ws if t - 1 <= w.start <= t + .8)
    for (_, y), (z, _) in zip(il, il[1:]):
        if z - y >= .45:
            al.append((y, "SILÊNCIO/RESPIRAÇÃO", f"{z - y:.2f}s sem fala"))
    # corte seco: a voz despenca de cheia a nada em 30 ms exatamente numa troca de imagem
    mv = np.abs(np.diff(F, axis=0)).mean((1, 2))
    for i in np.nonzero(mv > 9)[0]:
        t = (i + 1) / 30; j = int(t * 100)
        for q in range(j - 5, j + 6):
            if 6 < q < len(fl.db) - 12 and fl.db[q - 6:q - 1].mean() > fl.sp - 14 and fl.db[q + 3:q + 6].max() < fl.sp - 34 and fl.voz[q - 5:q - 1].all():
                al.append((t, "FIM DE PALAVRA CORTADO?", "a voz é interrompida cheia, junto com a troca de take")); break
    for i in range(1, len(n)):
        if n[i] and n[i] == n[i - 1] and ws[i].start - ws[i - 1].start < 1.2:
            al.append((ws[i].start, "GAGUEJO", f"\"{n[i]} {n[i]}\""))
    for i in range(len(n) - 3):
        for k in range(i + 4, min(len(n) - 3, i + 25)):
            if n[i:i + 4] == n[k:k + 4] and ws[k].start - ws[i].start < 6:
                al.append((ws[k].start, "RETAKE?", f"\"{' '.join(n[k:k + 4])}\" dito duas vezes")); break
    for i in np.nonzero(F.reshape(len(F), -1).max(1) < 24)[0][:1]:
        al.append((i / 30, "TELA PRETA", ""))
    for q in re.finditer(r"freeze_start: ([\d.]+)", img["fz"]):
        if float(q[1]) < len(F) / 30 - 3.5:
            al.append((float(q[1]), "IMAGEM PARADA?", "pode ser card/motion: olhe"))
    for t, f in buracos(V):
        al.append((t, "FALHA NO SOM", f"buraco de {f * 1000:.0f} ms no áudio, e o resto sai atrasado da boca"))
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,bit_rate", "-of", "json", V],
                                  capture_output=True, text=True).stdout)["streams"][0]
    if min(s["width"], s["height"]) < 1080 or int(s.get("bit_rate") or 9e9) < 5e6:
        al.append((0, "QUALIDADE BAIXA", f"{s['width']}x{s['height']}, {int(s.get('bit_rate') or 0) / 1e6:.1f} Mbps"))
    print(f"REVISÃO de {os.path.basename(V)}: {len(al)} apontamento(s)")
    for t, tp, d in sorted(al):
        print(f"  {int(t // 60)}:{t % 60:05.2f}  {tp}: {d}   … {perto(t)}")
    print("TEXTO (leia inteiro: fala errada, frase pela metade):", " ".join(w.word.strip() for w in ws))
    return 1 if al else 0


if __name__ == "__main__":
    sys.exit(main())
