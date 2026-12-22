"""Measure a 'hero stack' (small line / big hero word / small line) in a frame crop.
usage: measure_stack.py crop.png [--dark-on-light] [--hero-min 0.55]
Classifies glyph components into HERO (tall) and SMALL, clusters small ones into lines,
reports boxes + ratios relative to hero x-height-ish height so it can be rebuilt at any resolution."""
import sys, argparse, numpy as np, cv2
from PIL import Image, ImageOps
ap = argparse.ArgumentParser(); ap.add_argument("img"); ap.add_argument("--dark-on-light", action="store_true")
ap.add_argument("--hero-min", type=float, default=0.55); ap.add_argument("--thr", type=int, default=150)
a = ap.parse_args()
g = np.array(ImageOps.grayscale(Image.open(a.img)))
if a.dark_on_light: g = 255 - g
m = (g > a.thr).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
st = st[1:]; st = st[st[:, cv2.CC_STAT_AREA] > 6]
hmax = st[:, 3].max()
hero = st[st[:, 3] >= a.hero_min * hmax]; small = st[(st[:, 3] < a.hero_min * hmax) & (st[:, 3] > 0.12 * hmax)]
def box(s): x0 = s[:, 0].min(); y0 = s[:, 1].min(); x1 = (s[:, 0] + s[:, 2]).max(); y1 = (s[:, 1] + s[:, 3]).max(); return x0, y0, x1, y1
H = box(hero); print(f"HERO box x{H[0]}-{H[2]} y{H[1]}-{H[3]}  w={H[2]-H[0]} h={H[3]-H[1]}")
# hero baseline ~ median bottom of hero glyphs; x-height ~ median height of non-ascender glyphs
bots = hero[:, 1] + hero[:, 3]; base = int(np.median(bots))
hh = np.sort(hero[:, 3]); xh = int(np.median(hh[: max(1, len(hh)//2)]))
print(f"HERO baseline y={base}  approx x-height={xh}px  full height={hmax}px")
# cluster small comps into lines by vertical center
ys = small[:, 1] + small[:, 3] / 2; order = np.argsort(ys); lines = []
for i in order:
    if lines and abs(ys[i] - np.mean([ys[j] for j in lines[-1]])) < 0.6 * small[i, 3] + 3: lines[-1].append(i)
    else: lines.append([i])
for L in lines:
    s = small[L]
    if len(s) < 3: continue
    b = box(s); cap = int(np.percentile(s[:, 3], 75)); sbase = int(np.median(s[:, 1] + s[:, 3]))
    pos = "ABOVE" if sbase < base - xh * 0.5 else "BELOW"
    print(f"SMALL {pos}: x{b[0]}-{b[2]} y{b[1]}-{b[3]} glyph~{cap}px  baseline y={sbase}")
    print(f"   size ratio small/heroX = {cap/xh:.2f}   left offset vs hero = {(b[0]-H[0])/xh:+.2f} xh   right offset = {(b[2]-H[2])/xh:+.2f} xh")
    print(f"   baseline gap vs hero baseline = {(sbase-base)/xh:+.2f} xh   center offset = {((b[0]+b[2])/2-(H[0]+H[2])/2)/xh:+.2f} xh")
