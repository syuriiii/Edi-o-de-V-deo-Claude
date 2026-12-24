"""Match a clip's colour to a reference shot -> 3D LUT (.cube) usable by ffmpeg (lut3d) / Remotion pre-pass.
Reinhard colour transfer in Lab (mean/std per channel), baked into a 33^3 LUT, with strength blend.
usage: grade_match.py --ref ref.mp4 --ref-t 12.0 [--ref-crop x0,y0,x1,y1] --src clip.mp4 [--src-t 2.0] --out grade.cube [--strength 0.85]
       grade_match.py --measure ref.mp4 --ref-t 12.0 [--ref-crop ...]     (just print the grade numbers for STYLE.md)"""
import argparse, subprocess, io, numpy as np, cv2
from PIL import Image
ap = argparse.ArgumentParser()
ap.add_argument("--ref"); ap.add_argument("--ref-t", type=float, nargs="+", default=[1.0]); ap.add_argument("--ref-crop")
ap.add_argument("--src"); ap.add_argument("--src-t", type=float, nargs="+", default=None); ap.add_argument("--out"); ap.add_argument("--strength", type=float, default=0.85)
ap.add_argument("--measure")
a = ap.parse_args()
def grab(v, t, crop=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "scale=640:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if crop:
        x0, y0, x1, y1 = (int(c) for c in crop.split(",")); W0 = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)
        k = 640 / W0; im = im.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k)))
    return np.array(im)
def lab_stats(imgs):
    L = np.concatenate([cv2.cvtColor(i, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32) for i in imgs])
    return L.mean(0), L.std(0) + 1e-3, L
def describe(imgs):
    m, s, L = lab_stats(imgs); rgb = np.concatenate([i.reshape(-1, 3) for i in imgs]).astype(np.float32)
    hsv = cv2.cvtColor(np.concatenate(imgs, 0), cv2.COLOR_RGB2HSV)
    lum = L[:, 0] / 255 * 100
    print(f"luma mean {lum.mean():.1f}  p5 {np.percentile(lum,5):.1f}  p95 {np.percentile(lum,95):.1f}  (contrast p95-p5 {np.percentile(lum,95)-np.percentile(lum,5):.1f})")
    print(f"saturation mean {hsv[...,1].mean()/2.55:.1f}%   Lab a*={m[1]-128:+.1f} (green-/red+)  b*={m[2]-128:+.1f} (blue-/yellow+)")
    sh = rgb[lum < 25].mean(0) if (lum < 25).any() else rgb.mean(0); hi = rgb[lum > 70].mean(0) if (lum > 70).any() else rgb.mean(0)
    print(f"shadows tint RGB {sh.astype(int)}   highlights tint RGB {hi.astype(int)}")
if a.measure:
    describe([grab(a.measure, t, a.ref_crop) for t in a.ref_t]); raise SystemExit
R = [grab(a.ref, t, a.ref_crop) for t in a.ref_t]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout)
S = [grab(a.src, t) for t in (a.src_t or [dur * f for f in (0.2, 0.5, 0.8)])]
mr, sr, _ = lab_stats(R); ms, ss, _ = lab_stats(S)
N = 33; g = np.linspace(0, 1, N)
b, gg, r = np.meshgrid(g, g, g, indexing="ij")            # .cube order: R fastest
rgb = np.stack([r, gg, b], -1).reshape(-1, 1, 3)
lab = cv2.cvtColor((rgb * 255).astype(np.float32) / 255.0, cv2.COLOR_RGB2LAB)  # float Lab: L 0..100, a,b ~ -127..127
# convert our 8-bit-scale stats to float Lab scale
to_f = lambda m, s: (np.array([m[0] * 100 / 255, m[1] - 128, m[2] - 128]), np.array([s[0] * 100 / 255, s[1], s[2]]))
mR, sR = to_f(mr, sr); mS, sS = to_f(ms, ss)
t = (lab - mS) / sS * sR + mR
t[..., 0] = np.clip(t[..., 0], 0, 100)
out = np.clip(cv2.cvtColor(t.astype(np.float32), cv2.COLOR_LAB2RGB), 0, 1)
out = rgb + a.strength * (out - rgb)
with open(a.out, "w") as f:
    f.write(f"TITLE \"grade_match\"\nLUT_3D_SIZE {N}\n")
    for v in out.reshape(-1, 3): f.write(f"{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n")
print("reference:"); describe(R); print("source:"); describe(S); print("->", a.out, f"(ffmpeg -vf lut3d={a.out})")
