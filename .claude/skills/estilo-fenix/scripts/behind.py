"""'Print behind the speaker' scene: person segmentation, blurred/darkened set, result print as a
tilted screen behind the head, hand-drawn circle on the value, person kept in front.
Usage: behind.py base.mov t0 dur image.png '[x0,y0,x1,y1]' out.mov"""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, math, subprocess
import numpy as np, torch, torchvision
from PIL import Image, ImageDraw, ImageFilter

base, t0, dur, img_path, box, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], json.loads(sys.argv[5]), sys.argv[6]
W, H, FPS = 1080, 1920, 30000 / 1001
RED = (255, 59, 48)
torch.set_num_threads(4)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                      '-r', '30000/1001', '-'], capture_output=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
n = len(frames)

# ---- person masks (DeepLabV3, class 15 = person), temporally smoothed ----
wts = torchvision.models.segmentation.DeepLabV3_ResNet101_Weights.DEFAULT
model = torchvision.models.segmentation.deeplabv3_resnet101(weights=wts).eval()
mean = torch.tensor([0.485, 0.456, 0.406])[:, None, None]; std = torch.tensor([0.229, 0.224, 0.225])[:, None, None]
masks = []; prev = None
with torch.no_grad():
    for i in range(n):
        x = torch.from_numpy(frames[i]).permute(2, 0, 1).float() / 255
        x = torch.nn.functional.interpolate(x[None], size=(800, 450), mode='bilinear', align_corners=False)[0]
        prob = torch.softmax(model(((x - mean) / std)[None])['out'][0], 0)[15]
        m = torch.nn.functional.interpolate(prob[None, None], size=(H, W), mode='bilinear', align_corners=False)[0, 0].numpy()
        prev = m if prev is None else 0.6 * prev + 0.4 * m
        masks.append(prev.copy())

def soft(m):
    im = Image.fromarray((np.clip((m - 0.35) / 0.3, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(im).astype(np.float32)[..., None] / 255

# head geometry from first mask -> where to place the value
m0 = masks[0] > 0.5; ys = np.where(m0.any(1))[0]; head_top = int(ys[0]) if len(ys) else 400
cols = np.where(m0[head_top:head_top + 120].any(0))[0]; head_cx = int(cols.mean()) if len(cols) else 540

# ---- print card ----
card = Image.open(img_path).convert('RGB')
scale = 760 / card.width; cw, ch = int(card.width * scale), int(card.height * scale)
card = card.resize((cw, ch), Image.LANCZOS)
bx0, by0, bx1, by1 = [v * scale for v in box]
tx = min(W - 60 - (bx1 - bx0) / 2, head_cx + 260); ty = max(230, head_top - 50)   # value centre target (above-right of head)
ox, oy = tx - (bx0 + bx1) / 2, ty - (by0 + by1) / 2
ox = min(max(ox, 40), W - 40 - cw); oy = max(oy, 70)   # keep the whole card on screen
mask_c = Image.new('L', (cw, ch), 0); ImageDraw.Draw(mask_c).rounded_rectangle((0, 0, cw - 1, ch - 1), 34, fill=255)
card_rgba = card.copy(); card_rgba.putalpha(mask_c)
ANG = -4

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def eio(x): x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30000/1001', '-i', '-',
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(n):
    t = i / FPS
    fr = Image.fromarray(frames[i])
    k_in = eio(t / 0.35); k_out = eio((dur - t) / 0.3); k = min(k_in, k_out)
    bg = fr.filter(ImageFilter.GaussianBlur(4 + 22 * k))
    bga = np.asarray(bg).astype(np.float32) * (1 - 0.5 * k) + np.array([22, 14, 40]) * 0.5 * k   # darken + violet tint
    canvas = Image.fromarray(np.clip(bga, 0, 255).astype(np.uint8)).convert('RGBA')
    # card enters, slow push
    ce = ease((t - 0.12) / 0.45) * k_out
    if ce > 0:
        s = (0.9 + 0.1 * ce) * (1 + 0.03 * t / dur)
        c2 = card_rgba.resize((int(cw * s), int(ch * s)), Image.BICUBIC).rotate(ANG, expand=True, resample=Image.BICUBIC)
        glow = Image.new('RGBA', c2.size, (155, 107, 255, 0)); ga = c2.getchannel('A').filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.55))
        glow.putalpha(ga)
        a = c2.getchannel('A').point(lambda v: int(v * ce)); c2.putalpha(a)
        cx, cy = ox + cw / 2, oy + ch / 2 - 50 * (1 - ce)
        pos = (int(cx - c2.width / 2), int(cy - c2.height / 2))
        canvas.alpha_composite(glow, (pos[0], pos[1] + 18)); canvas.alpha_composite(c2, pos)
        # hand-drawn circle on the value
        cp = eio((t - 0.85) / 0.5) * k_out
        if cp > 0:
            vx, vy = (bx0 + bx1) / 2 - cw / 2, (by0 + by1) / 2 - ch / 2
            r = math.radians(-ANG); vx2 = vx * math.cos(r) - vy * math.sin(r); vy2 = vx * math.sin(r) + vy * math.cos(r)
            ex, ey = cx + vx2 * s, cy + vy2 * s; rx, ry = (bx1 - bx0) * s / 2 + 34, (by1 - by0) * s / 2 + 30
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); pts = []
            sweep = 380 * cp
            for j in range(int(sweep / 3) + 2):
                ang = math.radians(-110 + min(sweep, j * 3)); kk = 1 + 0.05 * (min(sweep, j * 3) / 380)
                pts.append((ex + rx * kk * math.cos(ang), ey + ry * kk * math.sin(ang)))
            d.line(pts, fill=RED + (int(255 * k_out),), width=9, joint='curve')
            canvas.alpha_composite(ov)
    # person stays in front
    m = soft(masks[i]) * k + (1 - k)
    comp = np.asarray(canvas.convert('RGB')).astype(np.float32) * (1 - m) + frames[i].astype(np.float32) * m
    enc.stdin.write(np.clip(comp, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print('behind ok', n, 'frames, head_top', head_top, 'head_cx', head_cx)
