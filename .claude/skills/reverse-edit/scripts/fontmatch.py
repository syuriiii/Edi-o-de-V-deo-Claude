"""Rank fonts against a reference text crop, searching tracking (letter-spacing) too.
usage: fontmatch.py ref.png "text" fontdir [--dark-on-light] [--band 0.35] [--top 10] [--out sheet.png]
--band F : compare only rows from F*height to bottom (ignores overlapping text above, e.g. small line over ascenders)
Prints: score (IoU of glyph masks), font, best tracking (em), width/height ratio vs reference."""
import sys, glob, os, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("text"); ap.add_argument("fontdir")
ap.add_argument("--dark-on-light", action="store_true")
ap.add_argument("--band", type=float, default=0.0)
ap.add_argument("--big-only", type=float, default=0.0, help="keep components with height >= F*max")
ap.add_argument("--tmin", type=float, default=-0.16)
ap.add_argument("--tmax", type=float, default=0.06)
ap.add_argument("--top", type=int, default=10)
ap.add_argument("--out", default=None)
a = ap.parse_args()

def otsu(g):
    h = np.bincount(g.ravel(), minlength=256).astype(float); p = h / h.sum()
    w = np.cumsum(p); mu = np.cumsum(p * np.arange(256)); mt = mu[-1]
    s = (mt * w - mu) ** 2 / (w * (1 - w) + 1e-9); return int(np.argmax(s))

g = np.array(ImageOps.grayscale(Image.open(a.ref)))
if a.dark_on_light: g = 255 - g
ref = g > otsu(g)
if a.big_only:  # keep only large glyph components (drops small overlapping text / noise)
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats(ref.astype(np.uint8), 8)
    hs = st[1:, cv2.CC_STAT_HEIGHT]; keep = np.where(hs >= a.big_only * hs.max())[0] + 1
    ref = np.isin(lab, keep)
ys, xs = np.where(ref); ref = ref[ys.min():ys.max()+1, xs.min():xs.max()+1]
H, W = ref.shape
b0 = int(H * a.band)

def render(fp, text, track_em, size=200):
    f = ImageFont.truetype(fp, size)
    adv = []; x = 0.0
    for i, ch in enumerate(text):  # kerned advance per char + tracking
        adv.append(x)
        x += f.getlength(text[:i+1]) - f.getlength(text[:i]) + track_em * size
    im = Image.new("L", (int(x + size * 2), int(size * 2)), 0); d = ImageDraw.Draw(im)
    for ch, px in zip(text, adv): d.text((px + size * 0.5, size * 0.4), ch, font=f, fill=255)
    m = np.array(im) > 127
    ys, xs = np.where(m)
    if len(xs) == 0: return None
    return m[ys.min():ys.max()+1, xs.min():xs.max()+1]

def score(m):
    h, w = m.shape
    nw = max(1, int(round(w * H / h)))           # scale to ref height, keep aspect
    r = np.array(Image.fromarray(m.astype(np.uint8)*255).resize((nw, H), Image.BILINEAR)) > 127
    c = np.zeros_like(ref); c[:, :min(W, nw)] = r[:, :min(W, nw)]
    A, B = ref[b0:], c[b0:]
    iou = (A & B).sum() / max(1, (A | B).sum())
    return iou, nw / W, c

res = []
for fp in sorted(glob.glob(os.path.join(a.fontdir, "*.[to]tf"))):
    best = None
    for t in np.arange(a.tmin, a.tmax + 1e-6, 0.01):
        m = render(fp, a.text, t)
        if m is None: continue
        s, wr, c = score(m)
        if best is None or s > best[0]: best = (s, t, wr, c)
    if best: res.append((best[0], os.path.basename(fp)[:-4], best[1], best[2], best[3]))
res.sort(key=lambda r: -r[0])
print(f"ref ink box {W}x{H}px  (band from row {b0})")
for s, n, t, wr, _ in res[:a.top]:
    print(f"{s:.3f}  {n:28s} tracking={t:+.2f}em  width_ratio={wr:.3f}")
if a.out:  # visual sheet: ref vs top candidates (red=ref only, cyan=cand only, white=both)
    rows = []
    for s, n, t, wr, c in res[:min(6, len(res))]:
        rgb = np.zeros((H, W, 3), np.uint8)
        rgb[ref & c] = 255; rgb[ref & ~c] = (255, 60, 60); rgb[~ref & c] = (60, 220, 255)
        im = Image.fromarray(rgb); d = ImageDraw.Draw(im); d.text((4, 2), f"{n} {s:.3f} t={t:+.2f}", fill=(255, 255, 0))
        rows.append(im)
    sheet = Image.new("RGB", (W, H * len(rows))); [sheet.paste(r, (0, i * H)) for i, r in enumerate(rows)]
    sheet.save(a.out)
