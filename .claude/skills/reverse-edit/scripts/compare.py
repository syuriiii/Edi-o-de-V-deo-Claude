"""Side-by-side + overlay of reference frame vs our render (the QA step).
usage: compare.py ref.mp4 t_seconds ours.png out.png [--screen x0,y0,x1,y1] [--zoom y0,y1]
--screen : rectangle of the edited video inside the reference (if it is a mockup); default full frame
--zoom   : vertical band (fractions 0-1) to enlarge, e.g. 0.3,0.55 around the text block
Overlay: reference in RED channel, ours in CYAN -> white where both agree."""
import sys, subprocess, argparse, numpy as np
from PIL import Image, ImageOps
ap = argparse.ArgumentParser(); ap.add_argument("ref"); ap.add_argument("t", type=float); ap.add_argument("ours"); ap.add_argument("out")
ap.add_argument("--screen", default=None); ap.add_argument("--zoom", default="0.25,0.6"); ap.add_argument("--invert", action="store_true")
a = ap.parse_args()
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.t), "-i", a.ref, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
import io; R = Image.open(io.BytesIO(raw)).convert("RGB")
if a.screen: R = R.crop(tuple(int(v) for v in a.screen.split(",")))
O = Image.open(a.ours).convert("RGB"); R = R.resize(O.size, Image.LANCZOS)
z0, z1 = (float(v) for v in a.zoom.split(",")); box = (0, int(z0 * O.height), O.width, int(z1 * O.height))
Rz, Oz = R.crop(box), O.crop(box)
rg, og = np.array(ImageOps.grayscale(Rz)), np.array(ImageOps.grayscale(Oz))
if a.invert: rg, og = 255 - rg, 255 - og
ov = np.stack([rg, og, og], -1).astype(np.uint8)
# --- numeric QA: best (dx, dy) aligning our text mask to the reference text mask ---
def mask(g):
    t = np.percentile(g, 97) * 0.75  # bright text threshold (use --invert for dark text)
    return (g > max(t, 120)).astype(np.float32)
mr, mo = mask(rg), mask(og)
best = (-1, 0, 0)
for dy in range(-160, 161, 4):
    for dx in range(-80, 81, 4):
        sh = np.roll(np.roll(mo, dy, 0), dx, 1)
        inter = (sh * mr).sum(); uni = np.clip(sh + mr, 0, 1).sum()
        iou = inter / max(uni, 1)
        if iou > best[0]: best = (iou, dx, dy)
iou0 = (mo * mr).sum() / max(np.clip(mo + mr, 0, 1).sum(), 1)
print(f"IoU as rendered={iou0:.3f}   best IoU={best[0]:.3f} if ours moved dx={best[1]:+d}px dy={best[2]:+d}px")
w, h = Rz.size; s = Image.new("RGB", (w, h * 3), "black")
s.paste(Rz, (0, 0)); s.paste(Oz, (0, h)); s.paste(Image.fromarray(ov), (0, 2 * h))
s.save(a.out); print(a.out)
