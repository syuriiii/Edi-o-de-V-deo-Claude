"""Compositor: hook intocado + tela cheia/dividida + zoom + P&B + legenda Creato Display.
uso: compor.py bruto.mp4 words.json timeline.json broll_dir fonte.otf saida.mp4 [--so-frames t1,t2,...]"""
import sys, json, subprocess, os, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser()
for k in ["bruto", "words", "timeline", "broll", "fonte", "saida"]: ap.add_argument(k)
ap.add_argument("--so-frames", default="")
A = ap.parse_args()
W, H, FPS = 1080, 1920, 30
TL = json.load(open(A.timeline)); SEGS = TL["segs"]; HOOK = TL["hook_fim"]
ANCHOR = (540, 760)          # rosto do falante no quadro cheio (zoom ancorado aqui)
SPLIT_Y0 = 450               # recorte do falante na metade de baixo
CAP_SIZE, CAP_FULL_Y, CAP_SPLIT_Y = 67, 1235, 962

# ---------- legenda ----------
words = json.load(open(A.words)); fix = TL["correcoes"]; ws = []
for w in words:
    if w["s"] < HOOK - 0.05: continue
    k = f"{w['s']:.2f}"
    if k in fix:
        if fix[k] is None:
            ws[-1]["e"] = w["e"]; continue
        w = dict(w, w=fix[k])
    ws.append(dict(w))
bounds = sorted({s["a"] for s in SEGS} | {s["b"] for s in SEGS})
def layout_at(t):
    for s in SEGS:
        if s["a"] <= t < s["b"]: return s
    return None
chunks = []; cur = []
for i, w in enumerate(ws):
    if cur:
        txt = " ".join(x["w"] for x in cur + [w]); gap = w["s"] - cur[-1]["e"]
        crosses = any(cur[0]["s"] < b <= w["s"] + 0.02 for b in bounds)
        endp = cur[-1]["w"][-1] in ".,?!:"
        if len(txt) > 16 or len(cur) >= 3 or gap > 0.35 or crosses or endp:
            chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
caps = []
for i, c in enumerate(chunks):
    a = c[0]["s"]; e = c[-1]["e"] + 0.12
    if i + 1 < len(chunks): e = min(max(e, chunks[i + 1][0]["s"] if chunks[i + 1][0]["s"] - c[-1]["e"] < 0.5 else e), chunks[i + 1][0]["s"])
    caps.append(dict(a=a, b=e, t=" ".join(x["w"] for x in c)))
json.dump(caps, open(os.path.join(os.path.dirname(A.saida) or ".", "legendas.json"), "w"), ensure_ascii=False, indent=0)

font = ImageFont.truetype(A.fonte, CAP_SIZE)
_cache = {}
def cap_img(txt):
    if txt in _cache: return _cache[txt]
    bb = font.getbbox(txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]; pad = 30
    im = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    org = (pad - bb[0], pad - bb[1])
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((org[0], org[1] + 3), txt, font=font, fill=(0, 0, 0, 120))            # sombra suave
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    ol = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ol)
    d.text(org, txt, font=font, fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=(0, 0, 0, 150))  # contorno fino
    ol = ol.filter(ImageFilter.GaussianBlur(0.8))
    im = Image.alpha_composite(sh, ol); d = ImageDraw.Draw(im)
    d.text(org, txt, font=font, fill=(255, 255, 255, 255))
    a = np.asarray(im).astype(np.float32); _cache[txt] = a; return a
def paste(frame, rgba, cx, cy):
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    al = rgba[:, :, 3:4] / 255.0
    reg = frame[y0:y0 + h, x0:x0 + w].astype(np.float32)
    frame[y0:y0 + h, x0:x0 + w] = (reg * (1 - al) + rgba[:, :, :3] * al).astype(np.uint8)

# ---------- imagem ----------
def ease(x): return x * x * (3 - 2 * x)
def zoom(img, s):
    if abs(s - 1) < 1e-3: return img
    ax, ay = ANCHOR; x0 = ax - ax / s; y0 = ay - ay / s
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
class Clip:
    def __init__(s, path):
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        s.frames = []; s.done = False
    def get(s, i):
        while len(s.frames) <= i and not s.done:
            b = s.p.stdout.read(1080 * 960 * 3)
            if len(b) < 1080 * 960 * 3: s.done = True; break
            s.frames.append(np.frombuffer(b, np.uint8).reshape(960, 1080, 3))
        return s.frames[min(i, len(s.frames) - 1)]
clips = {}
def clip(name):
    if name not in clips: clips[name] = Clip(os.path.join(A.broll, name + ".mp4"))
    return clips[name]

def compose(fr, t):
    if t < HOOK: return fr
    s = layout_at(t)
    if s is None: return fr
    if s["tipo"] == "full":
        x = (t - s["a"]) / max(1e-3, s["b"] - s["a"]); z = s["z0"] + (s["z1"] - s["z0"]) * ease(min(1, x))
        out = zoom(fr, z)
        if s.get("bw"):
            g = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY); g = cv2.convertScaleAbs(g, alpha=1.08, beta=-6)
            out = np.dstack([g, g, g])
        cy = CAP_FULL_Y
    else:
        out = np.empty_like(fr)
        out[:960] = clip(s["clip"]).get(int(round((t - s["a"] + s.get("off", 0)) * FPS)))
        out[960:] = fr[SPLIT_Y0:SPLIT_Y0 + 960]
        cy = CAP_SPLIT_Y
    out = np.ascontiguousarray(out)
    for c in caps:
        if c["a"] <= t < c["b"]: paste(out, cap_img(c["t"]), W // 2, cy); break
    return out

src = subprocess.Popen(["ffmpeg", "-v", "error", "-i", A.bruto, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
so = [float(x) for x in A.so_frames.split(",") if x]
if so:
    want = {int(round(x * FPS)): x for x in so}; i = 0
    while want:
        b = src.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        if i in want:
            fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
            Image.fromarray(compose(fr, i / FPS)).save(f"{A.saida}_{want.pop(i):.2f}.png")
        i += 1
    sys.exit()
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", A.bruto, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-shortest", "-movflags", "+faststart", A.saida], stdin=subprocess.PIPE)
i = 0
while True:
    b = src.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    enc.stdin.write(compose(fr, i / FPS).tobytes()); i += 1
    if i % 300 == 0: print("frame", i, flush=True)
enc.stdin.close(); enc.wait(); print("ok", i, "frames ->", A.saida)
