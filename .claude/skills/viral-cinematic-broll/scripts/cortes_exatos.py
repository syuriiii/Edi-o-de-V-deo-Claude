"""Acha o PRIMEIRO QUADRO de cada corte do bruto (diferença entre quadros) e imprime o tempo para usar no timeline.
uso: cortes_exatos.py bruto.mp4 [--a 24] [--limiar 6]
Saída: lista de (quadro, tempo_exato, tempo_para_timeline = quadro/fps - 0.002). Use o 3º valor como 'a'/'b' dos segmentos:
assim a troca de layout acontece exatamente no 1º quadro da fala nova (sem 1 quadro de 'bug')."""
import sys, subprocess, argparse, json
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--a", type=float, default=0); ap.add_argument("--limiar", type=float, default=6, help="sensibilidade: menor = acha mais cortes")
A = ap.parse_args()
fps = eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", A.video], capture_output=True, text=True).stdout.strip())
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", A.video, "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
fr = []
while True:
    b = p.stdout.read(90 * 160)
    if len(b) < 90 * 160: break
    fr.append(np.frombuffer(b, np.uint8).astype(np.float32))
d = np.array([0] + [np.abs(fr[k] - fr[k - 1]).mean() for k in range(1, len(fr))])
out = []
for k in range(2, len(d) - 2):
    if k / fps < A.a: continue
    viz = np.median(np.r_[d[k - 4:k], d[k + 1:k + 5]])
    if d[k] > max(5.5, A.limiar * 0.3 * viz + 1.5) and d[k] == d[k - 2:k + 3].max():
        out.append((k, round(k / fps, 4), round(k / fps - 0.002, 4)))
print(json.dumps(out))
