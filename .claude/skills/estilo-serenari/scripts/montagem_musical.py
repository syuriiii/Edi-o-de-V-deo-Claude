#!/usr/bin/env python3
"""Versão "só música" (sem fala/textos): cenas com movimento lento (zoom suave alternando entra/sai) e
transições suaves (xfade) no ritmo da trilha: cada cena dura N batidas. Saída muda (a trilha entra no
legendar.py junto com a logo).

Uso: python3 montagem_musical.py cenas.json --saida var/base.mp4 --bpm 108 [--batidas 4] [--trans 0.45]
cenas.json: {"cenas": [{"arq": "sdr/X.mp4", "ini": 36.0, "vel": 1.0, "x": 0.5}, {"arq": "fotos/F.jpg"}],
             "transicoes": ["fade", "smoothleft", "dissolve", ...]}   # opcional, repete em ciclo
"""
import argparse, json, os, subprocess, tempfile

W, H, FPS = 1080, 1920, 30
ap = argparse.ArgumentParser()
ap.add_argument("cenas"); ap.add_argument("--saida", required=True)
ap.add_argument("--bpm", type=float, default=108); ap.add_argument("--batidas", type=int, default=4)
ap.add_argument("--trans", type=float, default=0.45); ap.add_argument("--final", type=float, default=3.0)
a = ap.parse_args()
cfg = json.load(open(a.cenas)); cenas = cfg["cenas"]
trans = cfg.get("transicoes", ["fade", "smoothleft", "fade", "smoothup", "dissolve", "fade", "smoothright", "fade"])
passo = a.batidas * 60 / a.bpm
tmp = tempfile.mkdtemp(); partes = []
for k, c in enumerate(cenas):
    ult = k == len(cenas) - 1
    d = (a.final if ult else passo) + a.trans
    n = int(d * FPS) + 1
    z = 0.07
    zexp = f"1+{z}*on/{n}" if k % 2 == 0 else f"{1 + z}-{z}*on/{n}"
    img = c["arq"].lower().endswith((".jpg", ".jpeg", ".png"))
    pre = (f"scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase:flags=lanczos,"
           f"crop={2 * W}:{2 * H}:(iw-{2 * W})*{c.get('x', 0.5)}:(ih-{2 * H})*{c.get('y', 0.5)},setsar=1,")
    vf = pre + (f"zoompan=z='{zexp}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},"
                f"trim=duration={d:.3f},setpts=PTS-STARTPTS,format=yuv420p")
    out = os.path.join(tmp, f"{k:02d}.mp4")
    if img:
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d + 0.2:.3f}", "-i", c["arq"]]
    else:
        v = c.get("vel", 1.0)
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{c['ini']:.3f}", "-t", f"{d * v + 0.2:.3f}", "-i", c["arq"]]
        vf = f"setpts=(PTS-STARTPTS)/{v},fps={FPS}," + vf
    subprocess.run(cmd + ["-vf", vf, "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15", out], check=True)
    partes.append(out)
cmd = ["ffmpeg", "-v", "error", "-y"]
for p in partes:
    cmd += ["-i", p]
fc, last = [], "[0:v]"
for k in range(1, len(partes)):
    off = k * passo
    fc.append(f"{last}[{k}:v]xfade=transition={trans[(k - 1) % len(trans)]}:duration={a.trans}:offset={off:.3f}[x{k}]")
    last = f"[x{k}]"
fc.append(f"{last}format=yuv420p[v]")
tot = (len(partes) - 1) * passo + a.final + a.trans
cmd += ["-f", "lavfi", "-t", f"{tot:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(partes)}:a", "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-c:a", "aac", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-movflags", "+faststart", a.saida]
subprocess.run(cmd, check=True)
print(f"PRONTO: {a.saida} ({tot:.2f}s, {len(partes)} cenas, troca a cada {passo:.2f}s)")
