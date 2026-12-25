"""Contact sheets of a video: contact_sheet.py video.mp4 outdir [fps=2] [crop=x0,y0,x1,y1]
Writes sheet_N.jpg (21 frames each, timestamped) — the first thing to LOOK at."""
import sys, os, glob, subprocess
from PIL import Image, ImageDraw
v, out = sys.argv[1], sys.argv[2]; fps = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
crop = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(f"{out}/frames", exist_ok=True)
vf = f"fps={fps}"
if crop:
    x0, y0, x1, y1 = map(int, crop.split(",")); vf += f",crop={x1-x0}:{y1-y0}:{x0}:{y0}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", vf + ",scale=240:-2", f"{out}/frames/f_%04d.jpg"], check=True)
fs = sorted(glob.glob(f"{out}/frames/f_*.jpg"))
for s in range(0, len(fs), 21):
    ch = fs[s:s+21]; w, h = Image.open(ch[0]).size; cols = 7; rows = (len(ch) + cols - 1) // cols
    sh = Image.new("RGB", (cols * w, rows * (h + 16)), "white"); d = ImageDraw.Draw(sh)
    for i, f in enumerate(ch):
        x, y = (i % cols) * w, (i // cols) * (h + 16); sh.paste(Image.open(f), (x, y + 16)); d.text((x + 3, y + 2), f"{(s+i)/fps:.1f}s", fill="black")
    sh.save(f"{out}/sheet_{s//21}.jpg", quality=85)
print(f"{len(fs)} frames -> {out}/sheet_*.jpg")
