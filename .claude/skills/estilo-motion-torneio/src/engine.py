"""
Festival FJU - motor de composicao 2.5D (Python + NumPy + OpenCV).

- Camera virtual em perspectiva (equivalente a ~45 mm) com dolly/pan/roll.
- Camadas planas posicionadas em profundidade (parallax real pela projecao).
- Rotacao 3D de cada camada (rx, ry, rz) via homografia.
- Extrusao a partir da silhueta alpha (copias deslocadas na normal do plano),
  com sombreamento por luz direcional, rim light e sombra de contato.
- Motion blur por amostragem temporal (media de sub-quadros, shutter 180 graus).
Tudo em float32, RGB pre-multiplicado, espaco BGR do OpenCV.
"""
import math, os, json
import numpy as np, cv2

W, H, FPS = 1080, 1920, 30
F = 2290.0                                   # focal em px (~45 mm equivalente no 9:16)
ROOT = os.environ.get('MOTION_PROJ') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # pasta do projeto (assets/ e render/)
A = os.path.join(ROOT, 'assets')

# ----------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, p): return a + (b - a) * p
def prog(t, t0, t1): return clamp((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)
def smooth(p): p = clamp(p); return p * p * (3 - 2 * p)
def expo_out(p): p = clamp(p); return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)
def expo_in(p): p = clamp(p); return 0.0 if p <= 0 else 2 ** (10 * (p - 1))
def cubic_out(p): p = clamp(p); return 1 - (1 - p) ** 3
def cubic_in(p): p = clamp(p); return p ** 3
def quad_in(p): p = clamp(p); return p * p
def inout(p): p = clamp(p); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def spring(p, zeta=0.65, w=10.0):
    """mola amortecida normalizada: 0->1, overshoot ~7% (zeta .65), assenta em p=1"""
    if p <= 0: return 0.0
    if p >= 1: return 1.0
    wd = w * math.sqrt(1 - zeta * zeta)
    return 1 - math.exp(-zeta * w * p) * (math.cos(wd * p) + zeta / math.sqrt(1 - zeta * zeta) * math.sin(wd * p))
def decay_shake(t, t0, amp, dur=0.16, freq=38.0, seed=0):
    """camera shake amortecido (2-5 quadros), retorna (dx, dy)"""
    dt = t - t0
    if dt < 0 or dt > dur: return 0.0, 0.0
    k = amp * (1 - dt / dur) ** 2
    return (k * math.sin(dt * freq * 6.283 + seed), k * math.cos(dt * freq * 5.1 * 1.0 + seed * 1.7))

# ----------------------------------------------------------------- sprites
class Sprite:
    def __init__(self, bgra, name=''):
        bgra = bgra.astype(np.float32) / 255.0
        a = bgra[..., 3:4]
        self.rgba = np.dstack([bgra[..., :3] * a, a]).astype(np.float32)   # premultiplicado
        self.h, self.w = bgra.shape[:2]
        self.name = name
        self._sil = None; self._edge = None; self._lum = None
    @property
    def sil(self):
        if self._sil is None: self._sil = np.ascontiguousarray(self.rgba[..., 3])
        return self._sil
    @property
    def edge(self):
        if self._edge is None:
            a = self.sil
            er = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
            self._edge = cv2.GaussianBlur(np.clip(a - er, 0, 1), (0, 0), 1.5)
        return self._edge
    @property
    def lum(self):
        """mascara das areas claras (para light sweep sem lavar fundo/sombras)"""
        if self._lum is None:
            a = np.maximum(self.rgba[..., 3], 1e-4)
            l = (self.rgba[..., :3] / a[..., None]).mean(axis=2)
            self._lum = (np.clip((l - 0.35) / 0.45, 0, 1) * self.rgba[..., 3]).astype(np.float32)
        return self._lum

def load(rel, name=None):
    im = cv2.imread(os.path.join(A, rel), cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return Sprite(im, name or rel)

def load_layout():
    with open(os.path.join(A, '05_Instrucoes', 'Posicoes_e_camadas.json')) as f:
        js = json.load(f)
    return {os.path.basename(l['file']).rsplit('.', 1)[0]: l for l in js['layers']}

# ----------------------------------------------------------------- camera
class Cam:
    def __init__(self, x=0., y=0., z=0., roll=0., f=F):
        self.x, self.y, self.z, self.roll, self.f = x, y, z, roll, f
    def project(self, P):
        """P: Nx3 mundo -> Nx2 tela. z da camera positivo = dolly-in."""
        cz = -self.f + self.z
        d = P[:, 2] - cz
        s = self.f / np.maximum(d, 1.0)
        u = (P[:, 0] - (W / 2 + self.x)) * s
        v = (P[:, 1] - (H / 2 + self.y)) * s
        if self.roll:
            c, sn = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
            u, v = u * c - v * sn, u * sn + v * c
        return np.stack([u + W / 2, v + H / 2], 1).astype(np.float32), d

def rotm(rx, ry, rz):
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

LIGHT = np.array([-0.45, -0.55, -0.70]); LIGHT /= np.linalg.norm(LIGHT)

class Xf:
    """estado de transformacao de uma camada num instante"""
    __slots__ = ('dx', 'dy', 'dz', 'rx', 'ry', 'rz', 's', 'sx', 'sy', 'op', 'pivot')
    def __init__(self, dx=0., dy=0., dz=0., rx=0., ry=0., rz=0., s=1., sx=1., sy=1., op=1., pivot=None):
        self.dx, self.dy, self.dz, self.rx, self.ry, self.rz = dx, dy, dz, rx, ry, rz
        self.s, self.sx, self.sy, self.op, self.pivot = s, sx, sy, op, pivot

class Layer:
    """sprite posicionado na tela (pose de repouso) e numa profundidade Z."""
    def __init__(self, spr, x, y, z=0.0, anchor=None):
        self.spr, self.x, self.y, self.z = spr, float(x), float(y), float(z)
        self.anchor = anchor if anchor is not None else (spr.w / 2, spr.h / 2)
    def geometry(self, xf, extra=0.0):
        """quatro cantos 3D (TL,TR,BR,BL), normal e matriz de rotacao"""
        k = (F + self.z) / F                                  # escala de mundo p/ casar com a pose de repouso
        ax, ay = self.anchor if xf.pivot is None else xf.pivot
        sw, sh = self.spr.w, self.spr.h
        loc = np.array([[0 - ax, 0 - ay], [sw - ax, 0 - ay], [sw - ax, sh - ay], [0 - ax, sh - ay]], np.float64)
        loc[:, 0] *= xf.s * xf.sx * k; loc[:, 1] *= xf.s * xf.sy * k
        R = rotm(xf.rx, xf.ry, xf.rz)
        pts = np.c_[loc, np.zeros(4)] @ R.T
        cxw = W / 2 + (self.x + ax - W / 2) * k + xf.dx
        cyw = H / 2 + (self.y + ay - H / 2) * k + xf.dy
        pts += np.array([cxw, cyw, self.z + xf.dz])
        n = R @ np.array([0, 0, -1.0])
        return pts, n, R

# ----------------------------------------------------------------- raster
SRC_CACHE = {}
def _src_quad(w, h): return np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)

def warp_to(dst_shape, src, quad, pad=2):
    """warpPerspective de src para o retangulo envolvente de quad. retorna (img, X0, Y0) ou None"""
    Hh, Ww = dst_shape[:2]
    x0 = int(math.floor(quad[:, 0].min())) - pad; x1 = int(math.ceil(quad[:, 0].max())) + pad
    y0 = int(math.floor(quad[:, 1].min())) - pad; y1 = int(math.ceil(quad[:, 1].max())) + pad
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(Ww, x1), min(Hh, y1)
    if X1 - X0 < 2 or Y1 - Y0 < 2: return None
    if (x1 - x0) * (y1 - y0) > 30e6: return None
    h, w = src.shape[:2]
    M = cv2.getPerspectiveTransform(_src_quad(w, h), (quad - np.array([X0, Y0], np.float32)).astype(np.float32))
    out = cv2.warpPerspective(src, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return out, X0, Y0

def over(dst, img, X0, Y0, op=1.0):
    """composita RGBA premultiplicado (ou (rgb, a)) sobre dst"""
    h, w = img.shape[:2]
    reg = dst[Y0:Y0 + h, X0:X0 + w]
    a = img[..., 3:4] * op
    reg *= (1 - a); reg += img[..., :3] * op

def over_color(dst, alpha, X0, Y0, col, op=1.0):
    h, w = alpha.shape[:2]
    reg = dst[Y0:Y0 + h, X0:X0 + w]
    a = (alpha * op)[..., None]
    reg *= (1 - a); reg += a * np.asarray(col, np.float32)

def add_img(dst, img, X0, Y0, k=1.0):
    h, w = img.shape[:2]
    dst[Y0:Y0 + h, X0:X0 + w] += img[..., :3] * k if img.ndim == 3 else img[..., None] * k

def visible(d): return np.all(d > 60)

# ----------------------------------------------------------------- draw helpers
def draw_layer(dst, cam, L, xf, mask_fn=None, mul=1.0, tint=None):
    pts, n, R = L.geometry(xf)
    q, d = cam.project(pts)
    if not visible(d) or xf.op <= 0.002: return None
    src = L.spr.rgba
    if mask_fn is not None:
        m = mask_fn(L.spr.w, L.spr.h)
        src = src * m[..., None]
    r = warp_to(dst.shape, src, q)
    if r is None: return q
    img, X0, Y0 = r
    if mul != 1.0 or tint is not None:
        img = img.copy()
        if mul != 1.0: img[..., :3] *= mul
        if tint is not None:
            col, k = tint
            img[..., :3] = img[..., :3] * (1 - k) + img[..., 3:4] * np.asarray(col, np.float32) * k
    over(dst, img, X0, Y0, xf.op)
    return q

def draw_extruded(dst, cam, L, xf, depth=26.0, steps=9, side=(0.55, 0.12, 0.42), back=(0.10, 0.02, 0.16),
                  rim=None, rim_k=0.0, shadow=0.0, gloss=None, backface=(0.30, 0.06, 0.38)):
    """letra com volume: copias da silhueta ao longo da normal + face texturizada"""
    if xf.op <= 0.002: return
    pts, n, R = L.geometry(xf)
    k = (F + L.z) / F
    back_dir = R @ np.array([0, 0, 1.0]) * k
    sil = L.spr.sil
    # sombra de contato (silhueta desfocada projetada um pouco atras/abaixo)
    if shadow > 0:
        sp = pts + back_dir * (depth * 3.0) + np.array([14, 22, 0]) * k
        q, d = cam.project(sp)
        if visible(d):
            r = warp_to(dst.shape, sil, q, pad=24)
            if r is not None:
                img, X0, Y0 = r
                img = cv2.GaussianBlur(img, (0, 0), 9)
                over_color(dst, img, X0, Y0, (0.02, 0.0, 0.03), shadow * xf.op)
    # luz direcional na face
    lit = float(np.dot(n, LIGHT)) / float(np.dot(np.array([0, 0, -1.0]), LIGHT))
    facing = n[2] < 0
    # extrusao (de tras para frente)
    for i in range(steps, 0, -1):
        f = i / steps
        sp = pts + back_dir * (depth * f)
        q, d = cam.project(sp)
        if not visible(d): continue
        r = warp_to(dst.shape, sil, q)
        if r is None: continue
        img, X0, Y0 = r
        shade = clamp(0.55 + 0.45 * lit, 0.25, 1.3) * (1.0 - 0.55 * f)
        col = np.asarray(side) * (1 - f) + np.asarray(back) * f
        over_color(dst, img, X0, Y0, col * shade, xf.op)
    q, d = cam.project(pts)
    if not visible(d): return
    if facing:
        r = warp_to(dst.shape, L.spr.rgba, q)
        if r is None: return
        img, X0, Y0 = r
        img = img.copy()
        img[..., :3] *= clamp(0.78 + 0.22 * lit, 0.45, 1.18)
        over(dst, img, X0, Y0, xf.op)
        if rim is not None and rim_k > 0.01:
            r2 = warp_to(dst.shape, L.spr.edge, q)
            if r2 is not None:
                e, X0, Y0 = r2
                add_img(dst, e[..., None] * np.asarray(rim, np.float32), X0, Y0, rim_k * xf.op)
        if gloss is not None:
            r3 = warp_to(dst.shape, gloss, q)
            if r3 is not None:
                g, X0, Y0 = r3
                add_img(dst, g, X0, Y0, xf.op)
    else:   # verso: placa escura (nao inventa textura)
        r = warp_to(dst.shape, sil, q)
        if r is None: return
        img, X0, Y0 = r
        over_color(dst, img, X0, Y0, np.asarray(backface) * clamp(0.6 + 0.4 * abs(lit), 0.3, 1), xf.op)

def sweep_mask(spr, p, width=0.07, angle=0.45):
    """faixa diagonal de luz sobre as areas claras do sprite (p: 0..1)"""
    h, w = spr.h, spr.w
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pos = -0.25 * w + p * (1.5 * w + h * angle)
    band = np.exp(-(((xx + yy * angle) - pos) / (w * width)) ** 2)
    return (band * spr.lum).astype(np.float32)

def wipe_mask(w, h, p, angle=0.0, soft=0.06, reverse=False):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    coord = (xx / w + angle * yy / h) / (1 + abs(angle))
    if reverse: coord = 1 - coord
    edge = p * (1 + 2 * soft) - soft
    return np.clip((edge - coord) / soft + 0.5, 0, 1).astype(np.float32)

# ----------------------------------------------------------------- FX
def gauss_sprite(r):
    s = int(r * 3) | 1
    y, x = np.mgrid[-s:s + 1, -s:s + 1].astype(np.float32)
    return np.exp(-(x * x + y * y) / (2 * r * r))

def flare_sprite(r):
    s = int(r * 5)
    y, x = np.mgrid[-s:s + 1, -s:s + 1].astype(np.float32)
    d = np.sqrt(x * x + y * y)
    g = np.exp(-(d / r) ** 2) + 0.3 * np.exp(-(d / (r * 3.2)) ** 2)
    g += np.exp(-(y / (r * .07)) ** 2) * np.exp(-(np.abs(x) / (r * 3.0))) * .7
    g += np.exp(-(x / (r * .07)) ** 2) * np.exp(-(np.abs(y) / (r * 1.8))) * .35
    return g.astype(np.float32)

def add_sprite(dst, spr, cx, cy, col, k=1.0):
    h, w = spr.shape; x0 = int(round(cx)) - w // 2; y0 = int(round(cy)) - h // 2
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    dst[Y0:Y1, X0:X1] += s[..., None] * (np.asarray(col, np.float32) * k)

def make_smoke(seed, w=540, h=960, scale=1.0):
    """textura procedural de fumaca (ruido fractal), tileavel aproximadamente"""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for sig in (90, 45, 22, 11):
        n = rng.standard_normal((h, w)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), sig * scale, borderType=cv2.BORDER_REFLECT)
        n /= n.std() + 1e-6
        acc += n * amp; tot += amp; amp *= 0.5
    acc /= tot
    m = np.clip((acc + 0.2) / 1.4, 0, 1) ** 1.6
    return m.astype(np.float32)

class Particles:
    """faiscas/poeira geradas proceduralmente (pequenas e discretas)"""
    def __init__(self, n, seed, z_range=(-300, 600), colors=((0.25, 0.75, 1.0), (1.0, 0.45, 0.85), (1, 1, 1))):
        r = np.random.default_rng(seed)
        self.x = r.uniform(-200, W + 200, n); self.y = r.uniform(-200, H + 200, n)
        self.z = r.uniform(*z_range, n)
        self.vx = r.uniform(-30, 30, n); self.vy = r.uniform(-110, -30, n)
        self.ph = r.uniform(0, 6.28, n); self.sz = r.choice([1.5, 2.0, 2.5, 3.5], n)
        self.c = np.array(colors, np.float32)[r.integers(0, len(colors), n)]
        self.spr = {s: gauss_sprite(s) for s in (1.5, 2.0, 2.5, 3.5, 6, 10, 16)}
    def draw(self, dst, cam, t, k=1.0, big=1.0):
        if k <= 0.003: return
        P = np.stack([self.x + self.vx * t + 25 * np.sin(t * 1.3 + self.ph),
                      (self.y + self.vy * t) % (H + 400) - 200, self.z], 1)
        q, d = cam.project(P)
        fl = 0.55 + 0.45 * np.sin(t * 5 + self.ph * 3)
        for i in range(len(q)):
            if d[i] < 80: continue
            sc = F / d[i]
            s = self.sz[i] * sc * big
            key = min(self.spr.keys(), key=lambda kk: abs(kk - s))
            add_sprite(dst, self.spr[key], q[i, 0], q[i, 1], self.c[i], 0.65 * k * fl[i] / max(1, (s / 3.5)) )

def vignette(strength=0.28):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.62)) ** 2)
    return (1 - strength * np.clip(d - 0.55, 0, 1) ** 1.4 / 0.6).astype(np.float32)[..., None]

# ----------------------------------------------------------------- safe frame / output
def safe_frame(img, s, cy):
    """reducao centralizada leve p/ area segura dos Stories, borda preenchida com a propria imagem desfocada"""
    if s >= 0.9999: return img
    M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, cy * (1 - s)]])
    fg = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    m = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    small = cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 6)
    bg = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) * 0.55
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
    return fg + bg * (1 - m)
