#!/usr/bin/env python3
"""Mixagem final: voz limpa + efeitos sonoros (lidos do plan.ts) + trilha com ducking leve.
uso: python3 mixar.py --projeto ~/projetos/x --video final/edit_mudo.mp4 --saida final/x.mp4 --musica trilha.mp3"""
import argparse, os, re, subprocess, json

ap = argparse.ArgumentParser()
ap.add_argument("--projeto", required=True); ap.add_argument("--video", required=True)
ap.add_argument("--saida", required=True); ap.add_argument("--musica", required=True)
A = ap.parse_args()
P = os.path.abspath(os.path.expanduser(A.projeto))
SK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
plan = open(f"{P}/remotion/src/plan.ts").read()
END = float(re.search(r"END = ([\d.]+)", plan).group(1)); TAIL = float(re.search(r"TAIL = ([\d.]+)", plan).group(1))
DUR = END + TAIL

def block(name):
    s = plan.index(f"export const {name}"); e = plan.index("];", s)
    return plan[s:e]

ev = []  # (tempo, arquivo, ganho_dB)
CAM = f"{SK}/estilo-carol/assets/sons/camera.wav"
POP = f"{SK}/estilo-tac/assets/sons/pop.mp3"
HIT = f"{SK}/estilo-serenari/assets/sons/impacto_2.mp3"
WHO = f"{SK}/estilo-tac/assets/sons/swoosh_quick.mp3"

# destaques vermelhos: 1ª linha = câmera, linhas seguintes = pop
for ln in block("HLS").splitlines():
    ts = [float(x) for x in re.findall(r"t: ([\d.]+)", ln)]
    for i, t in enumerate(ts):
        ev.append((t, CAM, -9) if i == 0 else (t, POP, -12))
# telas cheias: whoosh na entrada + impacto em cada palavra
for ln in block("FULLS").splitlines():
    m = re.search(r"t0: ([\d.]+)", ln)
    if not m:
        continue
    ev.append((max(0, float(m.group(1)) - 0.12), WHO, -14))
    for t in re.findall(r"t: ([\d.]+)", ln):
        ev.append((float(t), HIT, -17))
# cards: câmera em cada foto que entra, pop quando o rótulo troca
cb = block("CARDS")
for m in re.finditer(r"shutter: \[([^\]]*)\]", cb):
    for t in m.group(1).split(","):
        ev.append((float(t), CAM, -6))
for m in re.finditer(r"labels: \[(.*?)\] \}", cb, re.S):
    for t in re.findall(r"t: ([\d.]+)", m.group(1))[1:]:
        ev.append((float(t), POP, -13))
ev.sort()
# não empilhar dois efeitos a menos de 80 ms
dedup = []
for e in ev:
    if dedup and e[0] - dedup[-1][0] < 0.08:
        continue
    dedup.append(e)
ev = dedup

video, out, musica = A.video, A.saida, A.musica
inp = ["-i", video, "-i", f"{P}/audio/voz_df.wav", "-stream_loop", "-1", "-i", musica]
fil = []
for k, (t, f, g) in enumerate(ev):
    inp += ["-i", f]
    d = int(t * 1000)
    fil.append(f"[{k+3}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={d}|{d}[s{k}]")
n = len(ev)
fil.append("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:%.3f,asplit=2[voz][vk]" % DUR)
fil.append("".join(f"[s{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{DUR:.3f}[sfx]")
# trilha: começa cheia no 1º quadro, ducking leve sob a voz, fade só no fim
fil.append(f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR:.3f},volume=-17dB[m0]")
fil.append("[m0][vk]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=400:makeup=1[m1]")
fil.append(f"[m1]afade=t=out:st={DUR-1.2:.3f}:d=1.2[mus]")
fil.append("[voz][sfx][mus]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
cmd = ["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fil), "-map", "0:v", "-map", "[a]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", out]
subprocess.run(cmd, check=True)
json.dump(ev, open(f"{P}/trabalho/sfx_eventos.json", "w"), indent=0)
print(f"ok {out} | {n} efeitos")
