"""Render a result-print motion clip (RGBA, qtrle .mov): full screenshot enters, camera zooms
onto the value, a hand-drawn circle animates around it."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import math, subprocess, sys, random
from PIL import Image, ImageDraw, ImageFilter

SRC = PROJ + '/prints/comissoes/IMG-20261127-WA%s.jpg'
BOX = {  # value box in source pixels (x0,y0,x1,y1)
    '0016': (440, 912, 610, 950),    # CONSULTORIA PEGASUS R$ 40.000,00
    '0013': (203, 1155, 365, 1195),  # Hubla R$ 22.656,24
    '0011': (675, 1265, 905, 1310),  # Shinka R$ 15.000,00
    '0019': (350, 210, 645, 262),    # R$ 12.586,80 (+ stack of sales)
}
FPS = 30000 / 1001
RED = (255, 59, 48)

def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def lerp(a, b, t): return a + (b - a) * t

def render(pid, mode, dur, out, src_path=None, box=None, zoom_box_w=None):
    src = Image.open(src_path or SRC % pid).convert('RGBA'); w, h = src.size
    bx0, by0, bx1, by1 = box or BOX[pid]; bw, bh = bx1 - bx0, by1 - by0; bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    # rounded corners on the screenshot
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.06), fill=255)
    src.putalpha(m)
    if mode == 'full':
        CW, CH = 1080, 1920
        s0 = min(0.80 * CW / w, 1500 / h); c0 = (w / 2, h / 2); p0 = (540, 900)   # whole print visible
        s1 = max(s0 * 1.3, 1.12 * CW / w); p1 = (540, 860)                          # zoom: card fills width
    else:
        CW, CH = 1080, 960
        s0 = 0.9 * CW / w; c0 = (w / 2, bcy); p0 = (540, 480)
        s1 = max(s0 * 1.25, 1.12 * CW / w); p1 = (540, 470)
    if zoom_box_w: s1 = max(s1, zoom_box_w / bw)
    half = CW / (2 * s1); tcx = min(max(bcx, half), w - half)   # keep view inside the screenshot horizontally
    tcy = bcy if mode == 'full' else max(bcy, p1[1] / s1 - 20)  # split: no empty space above the print
    rnd = random.Random(pid)
    wob = [rnd.uniform(-1, 1) for _ in range(6)]
    n = int(round(dur * FPS))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{CW}x{CH}',
                            '-r', '30000/1001', '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS
        a_in = ease_out(t / 0.35)
        z = ease_io((t - 0.45) / 0.8)
        s = lerp(s0 * lerp(0.93, 1, a_in), s1, z)
        cx, cy = lerp(c0[0], tcx, z), lerp(c0[1], tcy, z)
        px, py = lerp(p0[0], p1[0], z), lerp(p0[1] + 50 * (1 - a_in), p1[1], z)
        # canvas = src * s, src point (cx,cy) -> canvas (px,py); affine inverse: src = (canvas - p)/s + c
        inv = (1 / s, 0, cx - px / s, 0, 1 / s, cy - py / s)
        frame = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
        layer = src.transform((CW, CH), Image.AFFINE, inv, resample=Image.BICUBIC)
        # soft drop shadow (only noticeable while zoomed out)
        sh_a = int(150 * (1 - z) * a_in)
        if sh_a > 4:
            al = layer.getchannel('A').resize((CW // 4, CH // 4)).point(lambda v: v * sh_a // 255)
            sh = al.filter(ImageFilter.GaussianBlur(10)).resize((CW, CH))
            shadow = Image.new('RGBA', (CW, CH), (0, 0, 0, 255)); shadow.putalpha(sh)
            frame = Image.alpha_composite(frame, shadow.transform((CW, CH), Image.AFFINE, (1, 0, 0, 0, 1, -18)))
        frame = Image.alpha_composite(frame, layer)
        # hand-drawn circle around the value
        cp = ease_io((t - 1.2) / 0.55)
        if cp > 0:
            ex, ey = (bcx - cx) * s + px, (bcy - cy) * s + py
            rx, ry = bw * s / 2 + 40, bh * s / 2 + 34
            SS = 2; pad = 30
            ov = Image.new('RGBA', (int(2 * (rx + pad)) * SS, int(2 * (ry + pad)) * SS), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            sweep = 380 * cp; a0 = -110; pts = []
            for i in range(int(sweep / 3) + 2):
                ang = math.radians(a0 + min(sweep, i * 3))
                k = 1 + 0.035 * math.sin(ang * 2 + wob[0] * 3) + 0.05 * (min(sweep, i * 3) / 380)  # spiral overlap
                x = (rx + pad + rx * k * math.cos(ang) + 4 * wob[1]) * SS
                y = (ry + pad + ry * k * math.sin(ang + 0.06 * wob[2])) * SS
                pts.append((x, y))
            d.line(pts, fill=RED + (255,), width=9 * SS, joint='curve')
            for p in (pts[0], pts[-1]):
                d.ellipse((p[0] - 4.5 * SS, p[1] - 4.5 * SS, p[0] + 4.5 * SS, p[1] + 4.5 * SS), fill=RED + (255,))
            ov = ov.resize((ov.width // SS, ov.height // SS), Image.LANCZOS)
            frame.alpha_composite(ov, (int(ex - rx - pad), int(ey - ry - pad)))
        # global fade out
        fo = min(1, (dur - t) / 0.22)
        if fo < 1:
            frame.putalpha(frame.getchannel('A').point(lambda v: int(v * fo)))
        enc.stdin.write(frame.tobytes())
    enc.stdin.close(); enc.wait()
    return CW, CH

if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4])
