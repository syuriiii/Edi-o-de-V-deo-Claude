"""Animation strip: every frame of a short window, to read easing/blur/order.
usage: strip.py video.mp4 t0 dur out.png [fps=15] [crop=x0,y0,x1,y1]"""
import sys, os, glob, subprocess, tempfile
from PIL import Image, ImageDraw
v, t0, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
fps = float(sys.argv[5]) if len(sys.argv) > 5 else 15; crop = sys.argv[6] if len(sys.argv) > 6 else None
td = tempfile.mkdtemp(); vf = f"fps={fps}"
if crop: x0, y0, x1, y1 = map(int, crop.split(",")); vf += f",crop={x1-x0}:{y1-y0}:{x0}:{y0}"
subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", v, "-vf", vf, f"{td}/a_%03d.png"], check=True)
fs = sorted(glob.glob(f"{td}/a_*.png")); ims = [Image.open(f) for f in fs]; cols = 3; w, h = ims[0].size
s = Image.new("RGB", (w * cols, (h + 14) * ((len(ims) + cols - 1) // cols)), "gray"); d = ImageDraw.Draw(s)
for i, im in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * (h + 14); s.paste(im, (x, y + 14)); d.text((x + 2, y + 1), f"{t0 + i / fps:.2f}s", fill="yellow")
s.save(out); print(out)
