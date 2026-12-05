#!/usr/bin/env python3
"""Montagem livre (Reel de procedimento / bastidores sem roteiro): junta trechos de vários clipes, cada um com
velocidade própria, e escolhe por trecho se o áudio original entra (fala útil) ou fica mudo (ambiente com
conversa de bastidor; a trilha cobre). Imagens (jpg/png) entram com Ken Burns suave.

montagem.json:
{"segmentos": [
  {"arq": "sdr/IMG_0359.mp4", "ini": 36.0, "fim": 39.5, "vel": 1.5},              # mudo, acelerado
  {"arq": "sdr/IMG_0359.mp4", "ini": 27.3, "fim": 33.0, "audio": true},           # fala (vel 1)
  {"arq": "fotos/IMG_0352.jpg", "dur": 2.6, "x": 0.5},                            # foto
  {"arq": "sdr/IMG_0361.mp4", "ini": 4.0, "fim": 6.0, "vel": 1.5, "zoom": 1.1}    # punch-in
]}
Uso: python3 montar.py montagem.json --saida final/decupado.mp4
Imprime o tempo de cada troca de cena (use no lightleak.py) e grava <saida>_cortes.json.
"""
import argparse
import json
import os
import subprocess
import tempfile

W, H, FPS = 1080, 1920, 30


def seg_cmd(s, out):
    img = s["arq"].lower().endswith((".jpg", ".jpeg", ".png"))
    z = s.get("zoom", 1.0)
    if img:
        d = s["dur"]
        n = int(d * FPS) + 1
        vf = (f"scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={2 * W}:{2 * H}:(iw-{2 * W})*{s.get('x', 0.5)}:(ih-{2 * H})*{s.get('y', 0.5)},setsar=1,"
              f"zoompan=z='1.0+0.06*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},"
              f"trim=duration={d},format=yuv420p")
        return (["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", str(d + 0.2), "-i",
                 s["arq"], "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo", "-vf", vf,
                 "-map", "0:v", "-map", "1:a", "-shortest"], d)
    v = s.get("vel", 1.0)
    d = (s["fim"] - s["ini"]) / v
    crop = "" if z == 1.0 else f",scale=iw*{z}:ih*{z},crop={W}:{H}"
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}{crop},setpts=(PTS-STARTPTS)/{v},fps={FPS},setsar=1,format=yuv420p"
    c = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ini']:.3f}", "-t", f"{s['fim'] - s['ini']:.3f}", "-i", s["arq"]]
    if s.get("audio"):
        af = (f"asetpts=PTS-STARTPTS,atempo={v},aresample=48000,aformat=channel_layouts=stereo,"
              "afade=t=in:d=0.03,afade=t=out:st=" + f"{max(0, d - 0.04):.3f}:d=0.04")
        c += ["-vf", vf, "-af", af]
    else:
        c += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-vf", vf,
              "-map", "0:v", "-map", "1:a"]
    return c + ["-t", f"{d:.3f}"], d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("montagem")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    segs = json.load(open(a.montagem))["segmentos"]
    tmp = tempfile.mkdtemp()
    partes, t, cortes = [], 0.0, []
    for k, s in enumerate(segs):
        out = os.path.join(tmp, f"{k:03d}.mp4")
        c, d = seg_cmd(s, out)
        subprocess.run(c + ["-c:v", "libx264", "-preset", "fast", "-crf", "16", "-r", str(FPS),
                            "-c:a", "pcm_s16le", out.replace(".mp4", ".mov")], check=True)
        partes.append(out.replace(".mp4", ".mov"))
        real = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     partes[-1]], capture_output=True, text=True).stdout)
        cortes.append({"ini": round(t, 3), "fim": round(t + real, 3), "arq": s["arq"], "audio": bool(s.get("audio"))})
        t += real
    lst = os.path.join(tmp, "l.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264",
                    "-preset", "medium", "-crf", "16", "-c:a", "aac", "-b:a", "256k", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", a.saida], check=True)
    json.dump(cortes, open(os.path.splitext(a.saida)[0] + "_cortes.json", "w"), indent=1, ensure_ascii=False)
    for c in cortes:
        print(f"{c['ini']:6.2f}–{c['fim']:6.2f}  {'FALA' if c['audio'] else 'mudo'}  {os.path.basename(c['arq'])}")
    print("PRONTO:", a.saida, f"({t:.2f}s)")


if __name__ == "__main__":
    main()
