"""Classify every shot of a reference: TALKING (face) / BROLL (photographic, no main face) / GRAPHIC (flat, synthetic).
usage: classify_shots.py video.mp4 cuts.txt out.json [--screen x0,y0,x1,y1]
Per shot: start/end, label, face size/position, brightness, saturation, dominant colours, layout hints
(split-screen = photo in one half + face in other; window = photo inside dark border). Then LOOK to confirm."""
import sys, json, argparse, subprocess, io
import numpy as np, cv2
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("cuts"); ap.add_argument("out"); ap.add_argument("--screen", default=None)
a = ap.parse_args()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout)
cuts = [0.0] + [float(x) for x in open(a.cuts).read().split()] + [dur]
face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
def grab(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if a.screen: im = im.crop(tuple(int(v) for v in a.screen.split(",")))
    return np.array(im)
def analyse(img):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); h, w = g.shape
    ge = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(g)  # low-key footage: lift shadows first
    fs = face.detectMultiScale(ge, 1.08, 4, minSize=(w // 14, w // 14))
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    edges = cv2.Canny(g, 60, 160).mean() / 255
    # "flatness": share of pixels in the 8 most common quantised colours (graphics are flat)
    lit = img.reshape(-1, 3)[g.reshape(-1) > 45]          # ignore near-black (dark footage is not "flat")
    if len(lit) < 500: flat = 1.0
    else:
        q = lit // 24; _, cnt = np.unique(q, axis=0, return_counts=True); flat = np.sort(cnt)[-6:].sum() / len(q)
    halves = [g[: h // 2], g[h // 2:]]; tex = [cv2.Laplacian(x, cv2.CV_64F).var() for x in halves]
    border = np.concatenate([g[:, : w // 10].ravel(), g[:, -w // 10:].ravel()]).mean(); center = g[h // 4: 3 * h // 4, w // 4: 3 * w // 4].mean()
    km = cv2.kmeans(img.reshape(-1, 3).astype(np.float32)[::37], 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 2, cv2.KMEANS_PP_CENTERS)
    cols = ["#%02x%02x%02x" % tuple(int(c) for c in cc) for cc in km[2]]
    return dict(faces=[[int(v) for v in f] for f in fs], bright=float(g.mean()), sat=float(hsv[..., 1].mean()), edges=float(edges), flat=float(flat),
                tex_top=float(tex[0]), tex_bot=float(tex[1]), border=float(border), center=float(center), colors=cols, wh=[w, h])
shots = []
for s, e in zip(cuts[:-1], cuts[1:]):
    if e - s < 0.2: continue
    samples = [analyse(grab(s + (e - s) * f)) for f in (0.25, 0.5, 0.75)]
    m = samples[1]; w, h = m["wh"]
    nf = max(len(x["faces"]) for x in samples)
    hits = [x for x in samples if any(f[2] > w * 0.15 for f in x["faces"])]
    big = [f for x in hits for f in x["faces"] if f[2] > w * 0.15] if len(hits) >= 2 else []  # face must persist
    flat = np.mean([x["flat"] for x in samples]); bright = np.mean([x["bright"] for x in samples])
    if big: label = "TALKING"
    elif flat > 0.80 or (bright > 200 and m["sat"] < 25): label = "GRAPHIC"
    else: label = "BROLL"
    layout = "full"
    if big and label == "TALKING":
        fy = np.mean([f[1] + f[3] / 2 for f in big]) / h
        if fy > 0.55 and m["tex_top"] > 1.5 * m["tex_bot"] * 0.5 and m["bright"] > 0: layout = "split? (face in lower half — check for B-roll on top)"
    if label == "BROLL" and m["border"] < 0.45 * m["center"]: layout = "window (photo inside dark frame)"
    shots.append(dict(start=round(s, 2), end=round(e, 2), dur=round(e - s, 2), label=label, layout=layout, faces=nf,
                      bright=round(bright, 1), sat=round(m["sat"], 1), flat=round(float(flat), 2), colors=m["colors"]))
json.dump(shots, open(a.out, "w"), indent=1)
for x in shots: print(f"{x['start']:6.2f}-{x['end']:6.2f}  {x['label']:8s} {x['layout']:45s} bright={x['bright']:5.1f} sat={x['sat']:5.1f} flat={x['flat']}  {' '.join(x['colors'])}")
