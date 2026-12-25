"""
Cenas do Festival FJU: principal (10 s), variacao A "Arena reveal" (9 s),
variacao B "Impacto tipografico" (9 s). Cada cena desenha um quadro em funcao de t
e declara a lista de eventos sonoros sincronizados.
"""
import math
import numpy as np, cv2
from engine import *

LETTERS_FEST = ['FESTIVAL_01_F', 'FESTIVAL_02_E', 'FESTIVAL_03_S', 'FESTIVAL_04_T',
                'FESTIVAL_05_I', 'FESTIVAL_06_V', 'FESTIVAL_07_A', 'FESTIVAL_08_L']
LETTERS_FJU = ['FJU_01_F', 'FJU_02_J', 'FJU_03_U']
GOLD = (0.25, 0.78, 1.0); PURPLE = (1.0, 0.35, 0.80); WARM = (0.75, 0.9, 1.0)

def wobble(dt, amp, freq=3.0, decay=6.0):
    if dt < 0: return 0.0
    return amp * math.sin(dt * freq * 2 * math.pi) * math.exp(-dt * decay)

class Assets:
    """carrega e prepara todos os PNGs do kit uma unica vez"""
    def __init__(self):
        lay = load_layout(); self.lay = lay
        self.official = load('00_Referencia/Arte_oficial_1080x1920.png').rgba[..., :3].copy()
        # fundo estendido p/ baixo (espelho suave) para permitir pan/tilt de camera
        bg = cv2.imread(os.path.join(A, '01_Fundo/Quadra_limpa_recriada.png')).astype(np.float32) / 255
        pad = 700
        ext = np.vstack([bg, bg[-1:-pad - 1:-1] * 0.9])
        seam = np.clip((np.arange(ext.shape[0]) - 1920 + 60) / 120.0, 0, 1)[:, None, None]
        blur = cv2.GaussianBlur(ext, (0, 0), 18)
        ext = ext * (1 - seam * (1 - np.abs(seam - 0.5) * 2)) + blur * seam * (1 - np.abs(seam - 0.5) * 2)
        self.bg = Sprite(np.dstack([np.clip(ext, 0, 1) * 255, np.full(ext.shape[:2], 255.0)]).astype(np.uint8), 'bg')
        self.bg_lamps = [(120, 520), (990, 465)]
        self.bg_anchor = (540.0, 520.0)
        def L(name, z=0.0):
            l = lay[name]
            return Layer(self.spr(l['file']), l['x'], l['y'], z)
        self._cache = {}
        self.player = L('01_Jogador_visivel', 0.0)
        self.ball = L('02_Bola_visivel', 0.0)
        self.title = L('03_Titulo_completo_3D')
        self.band = L('05_Domingo_as_16h'); self.apos = L('06_Apos_a_FJU'); self.addr = L('07_Endereco')
        self.swoosh = L('08_Swoosh_amarelo')
        self.fest = [L(n) for n in LETTERS_FEST]
        self.fju = [L(n) for n in LETTERS_FJU]
        # borda inferior do jogador e da bola: fade (partes ocultas nao existem no arquivo)
        self._fade_bottom(self.player.spr, 70)
        self._fade_ball(self.ball.spr)
        # mascaras para separar 16H da faixa sem destruir o desenho
        w, h = self.band.spr.w, self.band.spr.h
        xx = np.arange(w, dtype=np.float32)[None, :].repeat(h, 0)
        self.m16 = np.clip((xx - 624) / 12.0, 0, 1)
        self.mDom = 1 - self.m16
        # fumaca procedural
        self.smoke = []
        for i, (seed, col) in enumerate([(3, (0.85, 0.30, 0.62)), (11, (0.95, 0.40, 0.75)), (21, (0.70, 0.22, 0.55))]):
            m = make_smoke(seed)
            m = cv2.resize(m, (1300, 2300), interpolation=cv2.INTER_CUBIC)
            rgb = np.ones((2300, 1300, 3), np.float32) * np.array(col, np.float32)
            self.smoke.append(Sprite(np.dstack([rgb * 255, m * 255 * 0.55]).astype(np.uint8), f'smoke{i}'))
        # faixa de fumaca para o entrelacamento das letras
        m = make_smoke(41, 700, 260, 0.6)
        prof = np.exp(-((np.arange(260) - 130) / 70.0) ** 2)[:, None]
        m = cv2.resize(m * prof, (1500, 520), interpolation=cv2.INTER_CUBIC)
        rgb = np.ones((520, 1500, 3), np.float32) * np.array((0.92, 0.42, 0.78), np.float32)
        self.band_smoke = Sprite(np.dstack([rgb * 255, np.clip(m * 1.4, 0, 1) * 255 * 0.75]).astype(np.uint8), 'bsmoke')
        # overlays do kit
        self.ov = {}
        for n in ('Glow_dourado', 'Glow_roxo', 'Particulas_brancas', 'Particulas_douradas', 'Particulas_roxas'):
            self.ov[n] = load(f'04_Overlays/{n}.png')
        self.flare = flare_sprite(26)
        self.glow_big = gauss_sprite(110)
        self.spark = {s: gauss_sprite(s) for s in (1.5, 2.5, 3.5)}
        self.vig = vignette(0.30)
        self.sweep_title = [sweep_mask(self.title.spr, p) for p in np.linspace(0, 1, 46)]

    def spr(self, rel):
        return load(rel)

    @staticmethod
    def _fade_bottom(spr, px):
        h = spr.h
        ramp = np.clip((h - 1 - np.arange(h)) / float(px), 0, 1).astype(np.float32)[:, None, None]
        spr.rgba *= ramp; spr._sil = None; spr._edge = None
    @staticmethod
    def _fade_ball(spr):
        # esconde a borda reta inferior (parte oculta) com mascara eliptica suave
        h, w = spr.h, spr.w
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w * 0.52) / (w * 0.50)) ** 2 + ((yy - h * 0.47) / (h * 0.50)) ** 2)
        m = np.clip((1.0 - d) / 0.10, 0, 1)
        spr.rgba *= m[..., None]; spr._sil = None


class Scene:
    T = 10.0
    dissolve = (7.60, 7.767)
    safe = (0.94, 720.0)          # reducao centralizada p/ area segura dos Stories (texto em y<=1660)

    def __init__(self, assets):
        self.a = assets
        self.events = []          # (tempo, tipo, intensidade)
        self.bursts = []          # (t, x, y)
        self.flashes = []         # (t, k)
        self.env_shakes = []      # (t, amp)
        self.cam_shakes = []      # (t, amp)
        self.p_back = Particles(70, 5, (200, 900))
        self.p_front = Particles(26, 9, (-1300, -600), colors=((0.3, 0.8, 1.0), (1.0, 0.5, 0.9)))
        rng = np.random.default_rng(77)
        self.burst_dirs = [(rng.uniform(0, 6.283, 22), rng.uniform(250, 900, 22), rng.integers(0, 3, 22)) for _ in range(20)]

    # -------------------------------------------------- utilidades
    def subsamples(self, t):
        return 1

    def env_offset(self, t):
        dx = dy = 0.0
        for i, (t0, amp) in enumerate(self.env_shakes):
            a, b = decay_shake(t, t0, amp, 0.15, 30, i); dx += a; dy += b
        return dx, dy

    def cam_shake(self, t):
        dx = dy = 0.0
        for i, (t0, amp) in enumerate(self.cam_shakes):
            a, b = decay_shake(t, t0, amp, 0.15, 32, i + 3); dx += a; dy += b
        return dx, dy

    def world_pt(self, L, lx, ly, xf):
        pts, n, R = L.geometry(xf)
        u, v = lx / L.spr.w, ly / L.spr.h
        top = pts[0] + (pts[1] - pts[0]) * u; bot = pts[3] + (pts[2] - pts[3]) * u
        return top + (bot - top) * v

    # -------------------------------------------------- camadas comuns
    def draw_bg(self, c, cam, t, level, env=(0, 0), extra_y=0.0):
        a = self.a
        L = Layer(a.bg, 0 - 0.0, 235 - a.bg_anchor[1], 900.0, anchor=a.bg_anchor)
        xf = Xf(dx=env[0], dy=env[1] + extra_y, s=1.14)
        draw_layer(c, cam, L, xf, mul=0.10 + 0.90 * level)
        return L, xf

    def draw_lamps(self, c, cam, t, L, xf, lv):
        for (lx, ly), k in zip(self.a.bg_lamps, lv):
            if k <= 0.01: continue
            p = self.world_pt(L, lx, ly, xf)
            q, d = cam.project(p[None])
            fk = 0.92 + 0.08 * math.sin(t * 11 + lx)
            add_sprite(c, self.a.glow_big, q[0, 0], q[0, 1], (1.0, 0.55, 0.85), 0.22 * k)
            add_sprite(c, self.a.flare, q[0, 0], q[0, 1], (1.0, 0.92, 0.97), 0.55 * k * fk)

    def draw_smoke(self, c, cam, t, idx, z, k, drift=(30, -10), env=(0, 0), y0=0):
        if k <= 0.01: return
        L = Layer(self.a.smoke[idx], (W - 1300) / 2, (H - 2300) / 2 + y0, z)
        xf = Xf(dx=drift[0] * math.sin(t * 0.35 + idx) + env[0] + t * drift[1], dy=env[1] + 12 * math.sin(t * .27 + idx), op=k)
        draw_layer(c, cam, L, xf)

    def draw_overlay(self, c, cam, name, z, k, dy=0.0, dx=0.0):
        if k <= 0.01: return
        L = Layer(self.a.ov[name], 0, 0, z)
        pts, n, R = L.geometry(Xf(dx=dx, dy=dy))
        q, d = cam.project(pts)
        r = warp_to(c.shape, L.spr.rgba, q)
        if r is None: return
        img, X0, Y0 = r
        add_img(c, img, X0, Y0, k)

    def burst(self, c, cam, t, i, t0, x, y, k=1.0):
        dt = t - t0
        if dt < 0 or dt > 0.8: return
        ang, sp, ci = self.burst_dirs[i % len(self.burst_dirs)]
        r = sp * (1 - math.exp(-dt * 5)) / 5 * 1.4
        kk = (1 - dt / 0.8) ** 1.6 * k
        cols = (GOLD, PURPLE, (1, 1, 1))
        for j in range(len(ang)):
            add_sprite(c, self.a.spark[(1.5, 2.5, 3.5)[j % 3]], x + math.cos(ang[j]) * r[j],
                       y + math.sin(ang[j]) * r[j] + 260 * dt * dt, cols[ci[j]], 1.1 * kk)

    def flash(self, c, t):
        k = 0.0
        for t0, a in self.flashes:
            if t >= t0: k += a * math.exp(-(t - t0) / 0.05)
        if k > 0.004:
            c += k * (c * 0.8 + 0.06) * np.array(WARM, np.float32)

    def letter_fest(self, c, cam, i, xf, rim_k=0.0):
        rim = GOLD if i % 2 == 0 else PURPLE
        draw_extruded(c, cam, self.a.fest[i], xf, depth=24, steps=8, rim=rim, rim_k=rim_k, shadow=0.45)

    def letter_fju(self, c, cam, i, xf, rim_k=0.0, rim=PURPLE):
        draw_extruded(c, cam, self.a.fju[i], xf, depth=42, steps=11, side=(0.45, 0.10, 0.35),
                      back=(0.08, 0.02, 0.12), rim=rim, rim_k=rim_k, shadow=0.5)

    def draw_title(self, c, cam, t, wipe=None, sweep_p=None, sweep_k=0.55, xf=None):
        a = self.a; xf = xf or Xf()
        mask = None
        if wipe is not None:
            p, ang = wipe
            if p <= 0: return
            if p < 1: mask = lambda w, h: wipe_mask(w, h, p, ang, 0.05)
        q = draw_layer(c, cam, a.title, xf, mask_fn=mask)
        if q is None: return
        if wipe is not None and 0 < wipe[0] < 1:
            p, ang = wipe
            e = wipe_mask(a.title.spr.w, a.title.spr.h, p, ang, 0.012) - wipe_mask(a.title.spr.w, a.title.spr.h, p - 0.04, ang, 0.012)
            g = (np.clip(e, 0, 1) * a.title.spr.sil)
            r = warp_to(c.shape, g, q)
            if r: add_img(c, r[0], r[1], r[2], 0.5)
        if sweep_p is not None and 0 < sweep_p < 1:
            g = a.sweep_title[int(sweep_p * (len(a.sweep_title) - 1))]
            r = warp_to(c.shape, g, q)
            if r: add_img(c, r[0][..., None] * np.array((0.85, 0.95, 1.0), np.float32), r[1], r[2], sweep_k)

    def draw_band(self, c, cam, xf_dom, xf_16, glow16=0.0):
        a = self.a
        if xf_dom.op > 0: draw_layer(c, cam, a.band, xf_dom, mask_fn=lambda w, h: a.mDom)
        if xf_16.op > 0:
            q = draw_layer(c, cam, a.band, xf_16, mask_fn=lambda w, h: a.m16)
            if glow16 > 0.01 and q is not None:
                cx, cy = q[:, 0].mean() + 150, q[:, 1].mean()
                add_sprite(c, a.glow_big, cx, cy, GOLD, 0.45 * glow16)

    def draw_apos(self, c, cam, p, ang=0.7):
        if p <= 0: return
        a = self.a
        mask = None if p >= 1 else (lambda w, h: wipe_mask(w, h, p, ang, 0.06))
        q = draw_layer(c, cam, a.apos, Xf(), mask_fn=mask)
        if 0 < p < 1 and q is not None:
            e = wipe_mask(a.apos.spr.w, a.apos.spr.h, p, ang, 0.01) - wipe_mask(a.apos.spr.w, a.apos.spr.h, p - 0.05, ang, 0.01)
            r = warp_to(c.shape, np.clip(e, 0, 1) * a.apos.spr.sil, q)
            if r: add_img(c, r[0], r[1], r[2], 0.8)

    def draw_addr(self, c, cam, p, dx_amp=-170):
        if p <= 0: return
        e = expo_out(p)
        mask = None if p >= 1 else (lambda w, h: wipe_mask(w, h, min(1, e * 1.05), 0.0, 0.08))
        draw_layer(c, cam, self.a.addr, Xf(dx=dx_amp * (1 - e)), mask_fn=mask)

    def draw_swoosh(self, c, cam, p):
        if p <= 0: return
        mask = None if p >= 1 else (lambda w, h: wipe_mask(w, h, p, -0.25, 0.05))
        draw_layer(c, cam, self.a.swoosh, Xf(), mask_fn=mask)

    # -------------------------------------------------- final oficial
    def official_hold(self, t):
        c = self.a.official.copy()
        t0 = self.dissolve[1]
        sp = prog(t, t0 + 0.55, t0 + 1.15)
        if 0 < sp < 1:
            g = self.a.sweep_title[int(sp * (len(self.a.sweep_title) - 1))]
            l = self.a.title
            add_img(c, g[..., None] * np.array((0.85, 0.95, 1.0), np.float32), int(l.x), int(l.y), 0.35)
        k = (1 - prog(t, self.T - 1.6, self.T - 0.75)) * prog(t, t0, t0 + 0.4)
        if k > 0:
            self.p_back.draw(c, Cam(), t, 0.5 * k)
        return c

    def frame(self, t):
        d0, d1 = self.dissolve
        if t >= d1: return self.official_hold(t)
        c = self.draw(t)
        c *= self.a.vig
        if t > d0:
            p = smooth(prog(t, d0, d1))
            c = c * (1 - p) + self.a.official * p
        return c


# ======================================================================
class MainScene(Scene):
    """Storyboard principal (briefing secao 4)."""
    T = 10.0
    dissolve = (7.60, 7.80)
    IMP_F, IMP_J, IMP_U = 91 / 30, 102 / 30, 113 / 30
    KICK = 1.25

    def __init__(self, a):
        super().__init__(a)
        self.fest_t = [1.50 + i * 4 / 30 for i in range(8)]
        self.env_shakes = [(self.IMP_F, 8), (self.IMP_J, 7), (self.IMP_U, 9), (5.12, 4)]
        self.cam_shakes = [(self.KICK, 8)]
        self.flashes = [(self.KICK, 0.22), (self.IMP_F, 0.10), (self.IMP_J, 0.08), (self.IMP_U, 0.12), (4.12, 0.06)]
        ev = [(0.0, 'drone', 0.7), (0.12, 'lamp', 0.5), (0.38, 'lamp', 0.55), (0.2, 'riser', 1.05),
              (0.72, 'whoosh_s', 0.45), (0.80, 'whoosh', 0.8), (self.KICK, 'kick', 1.0)]
        ev += [(t + 0.42, 'tick', 0.35 + 0.05 * (i % 2)) for i, t in enumerate(self.fest_t)]
        ev += [(1.48, 'whoosh_s', 0.4), (2.82, 'whoosh', 0.7), (self.IMP_F, 'impact', 1.0), (3.12, 'whoosh_s', 0.6),
               (self.IMP_J, 'impact', 0.9), (3.42, 'whoosh_r', 0.8), (self.IMP_U, 'impact', 1.0),
               (3.80, 'swish', 0.5), (4.12, 'shimmer', 0.6), (4.62, 'whoosh_s', 0.55), (5.12, 'gold_hit', 0.9),
               (5.60, 'swish', 0.55), (5.95, 'swish', 0.45), (6.35, 'pad_swell', 0.6), (7.62, 'final', 0.9),
               (8.30, 'shimmer', 0.35), (self.KICK, 'beat_start', 1.0)]
        self.events = ev
        self.beat = (1.25, 7.6, 0.5)     # inicio, fim, intervalo (120 bpm)

    def subsamples(self, t):
        if 0.74 <= t <= 1.35 or 2.78 <= t <= 3.85: return 6
        if 0.6 <= t <= 7.62: return 4
        return 1

    def cam(self, t):
        z = lerp(-140, 70, inout(prog(t, 0.0, 1.6))) + 40 * smooth(prog(t, 1.6, 6.3))
        z = lerp(z, 0.0, inout(prog(t, 6.3, 7.45)))
        x = lerp(-18, 12, smooth(prog(t, 0, 5))) ; x = lerp(x, 0, inout(prog(t, 6.3, 7.45)))
        y = lerp(35, 0, smooth(prog(t, 0, 2.0)))
        roll = lerp(0.7, -0.35, smooth(prog(t, 0, 5.0))); roll = lerp(roll, 0, inout(prog(t, 6.3, 7.45)))
        sx, sy = self.cam_shake(t)
        return Cam(x + sx, y + sy, z, roll)

    def lamps(self, t):
        def lamp(t0):
            if t < t0: return 0.0
            dt = t - t0
            if dt < 0.05: return 0.9
            if dt < 0.09: return 0.15
            if dt < 0.13: return 1.0
            if dt < 0.16: return 0.4
            return 1.0
        return [lamp(0.12), lamp(0.38)]

    def draw(self, t):
        a = self.a
        c = np.zeros((H, W, 3), np.float32)
        cam = self.cam(t)
        env = self.env_offset(t)
        lv = self.lamps(t)
        level = 0.18 + 0.82 * (sum(lv) / 2) * smooth(prog(t, 0.1, 0.7))
        Lb, xb = self.draw_bg(c, cam, t, level, env)
        self.draw_lamps(c, cam, t, Lb, xb, lv)
        self.draw_smoke(c, cam, t, 0, 650, 0.55, env=env)
        self.p_back.draw(c, cam, t, 0.6 * smooth(prog(t, 0.4, 1.4)))
        self.draw_overlay(c, cam, 'Glow_roxo', 300, 0.35 * smooth(prog(t, 0.3, 1.2)) + 0.15 * smooth(prog(t, 2.9, 3.8)))
        # ---- jogador (parallax 90 px, escala .92 -> 1)
        pp = prog(t, 0.70, 1.50)
        if pp > 0:
            e = expo_out(pp)
            draw_layer(c, cam, a.player, Xf(dx=-90 * (1 - e), dy=20 * (1 - e), s=lerp(0.92, 1.0, e), op=smooth(pp * 2.2)))
        # ---- bola: trajetoria curva na frente da camera ate o pe (impacto 1.25 s)
        pb = prog(t, 0.78, self.KICK)
        if pb > 0:
            u = pb
            P0 = np.array([520., -560., -1150.]); P1 = np.array([-560., 420., -650.]); P2 = np.zeros(3)
            off = (1 - u) ** 2 * P0 + 2 * (1 - u) * u * P1 + u * u * P2
            rz = -35 * (1 - u) + wobble(t - self.KICK, 3, 4, 9)
            draw_layer(c, cam, a.ball, Xf(dx=off[0], dy=off[1], dz=off[2], rz=rz, op=smooth(pb * 5)))
        # ---- impacto do chute
        self.burst(c, cam, t, 0, self.KICK, 760, 640, 1.0)
        # ---- FESTIVAL letra por letra, entrelacando com a fumaca
        rz0 = [14, -10, 17, -8, 12, -15, 9, -18]; s0 = [1.35, 0.65, 1.3, 0.7, 1.25, 0.68, 1.32, 0.66]
        dz0 = [-480, 700, -420, 650, -450, 720, -500, 640]; ry0 = [28, -24, 30, -22, 26, -30, 24, -28]
        swap = 4.10
        band_k = smooth(prog(t, 1.35, 1.8)) * (1 - smooth(prog(t, 3.0, 3.6)))
        drawn_band = False
        if t < swap + 0.17:
            for i in range(8):
                if i % 2 == 1 and not drawn_band:
                    self._band(c, cam, t, band_k); drawn_band = True
                p = prog(t, self.fest_t[i], self.fest_t[i] + 0.62)
                if p <= 0: continue
                e = spring(p, 0.66, 10)
                dy0 = -230 if i % 2 == 0 else 230
                xf = Xf(dy=dy0 * (1 - e), dz=dz0[i] * (1 - e), rz=rz0[i] * (1 - e), ry=ry0[i] * (1 - e),
                        s=lerp(s0[i], 1, e), op=smooth(p * 4))
                xf.dx += env[0] * 0.4; xf.dy += env[1] * 0.4
                self.letter_fest(c, cam, i, xf, rim_k=0.9 * (1 - smooth(p)) + 0.12)
            if not drawn_band: self._band(c, cam, t, band_k)
            # ---- FJU: tres blocos com peso
            self._fju(c, cam, t, env)
            self.draw_swoosh(c, cam, cubic_out(prog(t, 3.80, 4.06)))
        # ---- troca curta (wipe diagonal 5 quadros) para o titulo 3D completo + light sweep
        pw = prog(t, swap, swap + 0.17)
        if pw > 0:
            self.draw_title(c, cam, t, wipe=(pw, 0.55), sweep_p=prog(t, 4.28, 4.78),
                            xf=Xf(dx=env[0] * 0.4, dy=env[1] * 0.4))
        for j, (ti, x, y) in enumerate([(self.IMP_F, 280, 1130), (self.IMP_J, 510, 1090), (self.IMP_U, 810, 1040)]):
            self.burst(c, cam, t, j + 1, ti, x, y, 0.9)
        # ---- horario (de baixo, com angulo) e enfase em 16H
        ph = prog(t, 4.60, 5.18)
        if ph > 0:
            e = spring(ph, 0.72, 9)
            xd = Xf(dy=260 * (1 - e), rx=72 * (1 - e), op=smooth(ph * 3), pivot=(472, 221))
            p16 = prog(t, 4.95, 5.40)
            e16 = spring(p16, 0.6, 10)
            x16 = Xf(dy=260 * (1 - e), rx=72 * (1 - e), s=lerp(1.4, 1.0, e16), op=smooth(p16 * 4), pivot=(760, 110))
            glow = math.exp(-max(0, t - 5.12) / 0.35) * prog(t, 5.0, 5.12)
            self.draw_band(c, cam, xd, x16, glow)
        self.draw_apos(c, cam, cubic_out(prog(t, 5.60, 5.93)))
        self.draw_addr(c, cam, prog(t, 5.95, 6.32))
        # ---- particulas na frente + fumaca frontal
        self.draw_smoke(c, cam, t, 1, -180, 0.22 * (1 - smooth(prog(t, 6.0, 7.4))), drift=(40, 12), env=env, y0=500)
        self.p_front.draw(c, cam, t, 0.8 * smooth(prog(t, 6.2, 6.6)) * (1 - smooth(prog(t, 7.3, 7.6))), big=1.0)
        self.draw_overlay(c, cam, 'Particulas_douradas', -100, 0.5 * smooth(prog(t, 1.2, 2.0)), dy=-40 * t)
        self.flash(c, t)
        return c

    def _band(self, c, cam, t, k):
        if k <= 0.01: return
        L = Layer(self.a.band_smoke, (W - 1500) / 2, 600, 0.0)
        draw_layer(c, cam, L, Xf(dx=-120 + 70 * t, op=k))

    def _fju(self, c, cam, t, env):
        # F cai de cima
        pF = prog(t, 2.80, self.IMP_F)
        if pF > 0:
            dt = t - self.IMP_F
            e = quad_in(pF)
            xf = Xf(dy=-1500 * (1 - e), rx=wobble(dt, -9, 2.6, 7), sy=1 - (0.07 * math.exp(-dt / 0.06) if dt > 0 else 0),
                    pivot=(191, 389), op=smooth(pF * 6))
            xf.dx += env[0] * 0.3; xf.dy += env[1] * 0.3
            self.letter_fju(c, cam, 0, xf, rim_k=0.55 * (1 - prog(t, self.IMP_F, self.IMP_F + 0.4)) + 0.08, rim=GOLD)
        # J gira de tras
        pJ = prog(t, 3.02, self.IMP_J)
        if pJ > 0:
            dt = t - self.IMP_J
            xf = Xf(ry=-170 * (1 - cubic_out(pJ)) + wobble(dt, 6, 2.5, 7), dz=1100 * (1 - quad_in(pJ)),
                    rx=wobble(dt, -6, 2.6, 7), op=smooth(pJ * 5))
            xf.dx += env[0] * 0.3; xf.dy += env[1] * 0.3
            self.letter_fju(c, cam, 1, xf, rim_k=0.7 * (1 - prog(t, self.IMP_J, self.IMP_J + 0.4)) + 0.08, rim=PURPLE)
        # U avanca em Z
        pU = prog(t, 3.30, self.IMP_U)
        if pU > 0:
            dt = t - self.IMP_U
            xf = Xf(dz=4200 * (1 - quad_in(pU)) + wobble(dt, -45, 2.2, 6), rx=wobble(dt, 7, 2.6, 7), op=smooth(pU * 4))
            xf.dx += env[0] * 0.3; xf.dy += env[1] * 0.3
            self.letter_fju(c, cam, 2, xf, rim_k=0.6 * (1 - prog(t, self.IMP_U, self.IMP_U + 0.4)) + 0.08, rim=GOLD)


# ======================================================================
class ArenaScene(MainScene):
    """Variacao A - Arena reveal: abertura de baixo, bola como wipe, placas em perspectiva, FJU para a camera."""
    T = 9.0
    dissolve = (6.90, 7.10)
    BALL_END = 2.05; FJU_IMP = 4.05

    def __init__(self, a):
        Scene.__init__(self, a)
        self.fest_t = [2.10 + i * 3 / 30 for i in range(8)]
        self.env_shakes = [(self.FJU_IMP, 10), (5.05, 4)]
        self.cam_shakes = [(self.BALL_END, 6)]
        self.flashes = [(self.BALL_END, 0.15), (self.FJU_IMP, 0.16), (4.52, 0.05)]
        ev = [(0.0, 'drone', 0.8), (0.0, 'riser', 0.9), (0.95, 'lamp', 0.55), (1.15, 'lamp', 0.55),
              (1.45, 'whoosh', 0.9), (self.BALL_END, 'kick', 0.9)]
        ev += [(t + 0.30, 'thud', 0.35) for t in self.fest_t]
        ev += [(3.25, 'riser_s', 0.8), (self.FJU_IMP, 'impact', 1.1), (4.30, 'swish', 0.5), (4.52, 'shimmer', 0.6),
               (4.85, 'whoosh_s', 0.5), (5.05, 'gold_hit', 0.85), (5.45, 'swish', 0.5), (5.80, 'swish', 0.45),
               (6.92, 'final', 0.9), (7.60, 'shimmer', 0.3), (self.BALL_END, 'beat_start', 1.0)]
        self.events = ev
        self.beat = (2.05, 6.9, 0.5)

    def subsamples(self, t):
        if 1.4 <= t <= 2.15 or 3.3 <= t <= 4.2: return 6
        if 0.0 <= t <= 6.92: return 4
        return 1

    def cam(self, t):
        y = lerp(760, 0, inout(prog(t, 0.0, 2.0)))
        z = lerp(260, 60, inout(prog(t, 0.0, 2.2)))
        z = lerp(z, 0, inout(prog(t, 5.6, 6.75)))
        roll = lerp(-1.2, 0.3, inout(prog(t, 0, 2.2))); roll = lerp(roll, 0, inout(prog(t, 5.6, 6.75)))
        x = lerp(30, 0, inout(prog(t, 0, 6.75)))
        sx, sy = self.cam_shake(t)
        return Cam(x + sx, y + sy, z, roll)

    def lamps(self, t):
        return [smooth(prog(t, 0.95, 1.1)) * (0.6 + 0.4 * smooth(prog(t, 1.1, 1.4))),
                smooth(prog(t, 1.15, 1.3)) * (0.6 + 0.4 * smooth(prog(t, 1.3, 1.6)))]

    def draw(self, t):
        a = self.a
        c = np.zeros((H, W, 3), np.float32)
        cam = self.cam(t); env = self.env_offset(t); lv = self.lamps(t)
        level = 0.30 + 0.70 * (sum(lv) / 2)
        Lb, xb = self.draw_bg(c, cam, t, level, env)
        self.draw_lamps(c, cam, t, Lb, xb, lv)
        self.draw_smoke(c, cam, t, 2, 600, 0.6, drift=(50, -15), env=env, y0=350)
        self.p_back.draw(c, cam, t, 0.55)
        self.draw_overlay(c, cam, 'Glow_roxo', 300, 0.3 + 0.15 * smooth(prog(t, 3.4, 4.1)))
        # ---- bola-wipe: atravessa grande perto da camera e revela o jogador no rastro
        pb = prog(t, 1.40, self.BALL_END)
        u = pb
        P0 = np.array([-900., 900., -1250.]); P1 = np.array([500., 700., -700.]); P2 = np.zeros(3)
        off = (1 - u) ** 2 * P0 + 2 * (1 - u) * u * P1 + u * u * P2
        bp = self.world_pt(a.ball, 126, 107, Xf(dx=off[0], dy=off[1], dz=off[2]))
        bq, _ = cam.project(bp[None])
        bx = bq[0, 0] if pb < 1 else 9999
        if pb > 0:
            pl = a.player
            pq, _ = cam.project(pl.geometry(Xf())[0])
            x0s, x1s = pq[:, 0].min(), pq[:, 0].max()
            def pmask(w, h, bx=bx, x0s=x0s, x1s=x1s):
                lx = (bx - x0s) / max(1, (x1s - x0s)) * w
                xx = np.arange(w, dtype=np.float32)[None, :].repeat(h, 0)
                return np.clip((lx - xx) / 60.0 + 0.5, 0, 1)
            draw_layer(c, cam, pl, Xf(dx=-40 * (1 - expo_out(pb)), s=lerp(0.95, 1, expo_out(pb))),
                       mask_fn=None if pb >= 1 else pmask)
            draw_layer(c, cam, a.ball, Xf(dx=off[0], dy=off[1], dz=off[2], rz=40 * (1 - u)))
        self.burst(c, cam, t, 0, self.BALL_END, 760, 640)
        # ---- FESTIVAL como placas: deitadas no gramado, levantam em perspectiva
        swap = 4.30
        if t < swap + 0.17:
            for i in range(8):
                p = prog(t, self.fest_t[i], self.fest_t[i] + 0.55)
                if p <= 0: continue
                e = spring(p, 0.7, 10)
                l = a.fest[i]
                xf = Xf(rx=-88 * (1 - e), dz=260 * (1 - cubic_out(p)), dy=40 * (1 - e), pivot=(l.spr.w / 2, l.spr.h),
                        op=smooth(p * 5))
                xf.dx += env[0] * .4; xf.dy += env[1] * .4
                self.letter_fest(c, cam, i, xf, rim_k=0.5 * (1 - p) + 0.1)
            # ---- FJU avanca para a camera, passa do ponto e assenta
            for i in range(3):
                t0 = 3.25 + i * 0.07
                p = prog(t, t0, self.FJU_IMP)
                if p <= 0: continue
                dt = t - self.FJU_IMP
                zz = 3800 * (1 - quad_in(p))
                if dt > 0: zz = -170 * math.exp(-dt * 7) * math.cos(dt * 9)
                xf = Xf(dz=zz, ry=(-12 + 12 * i) * (1 - p), op=smooth(p * 4))
                xf.dx += env[0] * .3; xf.dy += env[1] * .3
                self.letter_fju(c, cam, i, xf, rim_k=0.5 * (1 - prog(t, self.FJU_IMP, self.FJU_IMP + .4)) + .08,
                                rim=GOLD if i != 1 else PURPLE)
            self.draw_swoosh(c, cam, cubic_out(prog(t, 4.10, 4.32)))
        pw = prog(t, swap, swap + 0.17)
        if pw > 0:
            self.draw_title(c, cam, t, wipe=(pw, -0.5), sweep_p=prog(t, 4.48, 4.98), xf=Xf(dx=env[0] * .4, dy=env[1] * .4))
        self.burst(c, cam, t, 3, self.FJU_IMP, 540, 1080, 1.2)
        # ---- informacoes fecham a cena (horario desce, apos entra pela direita, endereco sobe)
        ph = prog(t, 4.80, 5.30)
        if ph > 0:
            e = spring(ph, 0.72, 9)
            xd = Xf(dy=-220 * (1 - e), rx=-65 * (1 - e), op=smooth(ph * 3), pivot=(472, 0))
            p16 = prog(t, 4.92, 5.35); e16 = spring(p16, 0.6, 10)
            x16 = Xf(dy=-220 * (1 - e), rx=-65 * (1 - e), s=lerp(1.35, 1, e16), op=smooth(p16 * 4), pivot=(760, 110))
            glow = math.exp(-max(0, t - 5.05) / 0.35) * prog(t, 4.95, 5.05)
            self.draw_band(c, cam, xd, x16, glow)
        self.draw_apos(c, cam, cubic_out(prog(t, 5.45, 5.78)), ang=-0.7)
        self.draw_addr(c, cam, prog(t, 5.80, 6.15), dx_amp=170)
        self.draw_smoke(c, cam, t, 1, -200, 0.25 * (1 - smooth(prog(t, 5.0, 6.6))), drift=(40, 10), env=env, y0=650)
        self.p_front.draw(c, cam, t, 0.7 * smooth(prog(t, 5.6, 6.0)) * (1 - smooth(prog(t, 6.6, 6.9))))
        self.flash(c, t)
        return c


# ======================================================================
class ImpactScene(MainScene):
    """Variacao B - Impacto tipografico: F/J/U em planos com luz de recorte, FESTIVAL por tras,
    jogador com parallax e a bola motiva o ultimo impacto."""
    T = 9.0
    dissolve = (6.90, 7.10)
    IMPS = (0.50, 0.92, 1.34)
    BALL_IMP = 3.95

    def __init__(self, a):
        Scene.__init__(self, a)
        self.fest_t = [1.62 + (7 - i) * 3 / 30 for i in range(8)]       # monta da direita p/ esquerda, por tras
        self.env_shakes = [(self.IMPS[0], 7), (self.IMPS[1], 7), (self.IMPS[2], 9), (self.BALL_IMP, 9), (5.0, 4)]
        self.cam_shakes = [(self.BALL_IMP, 6)]
        self.flashes = [(self.IMPS[0], 0.08), (self.IMPS[1], 0.08), (self.IMPS[2], 0.10), (self.BALL_IMP, 0.2)]
        ev = [(0.0, 'drone', 0.8), (0.05, 'riser_s', 0.7)]
        for ti in self.IMPS: ev += [(ti - 0.22, 'whoosh_r', 0.7), (ti, 'impact', 1.0)]
        ev += [(t + 0.25, 'tick', 0.33) for t in self.fest_t]
        ev += [(2.35, 'lamp', 0.55), (2.5, 'lamp', 0.55), (2.75, 'whoosh_s', 0.5), (3.55, 'whoosh', 0.85),
               (self.BALL_IMP, 'kick', 1.0), (4.00, 'shimmer', 0.6), (4.70, 'whoosh_s', 0.55), (5.0, 'gold_hit', 0.9),
               (5.40, 'swish', 0.5), (5.75, 'swish', 0.45), (6.92, 'final', 0.9), (7.60, 'shimmer', 0.3),
               (self.IMPS[0], 'beat_start', 1.0)]
        self.events = ev
        self.beat = (0.5, 6.9, 0.42)

    def subsamples(self, t):
        if 0.2 <= t <= 1.45 or 3.5 <= t <= 4.05: return 6
        if t <= 6.92: return 4
        return 1

    def cam(self, t):
        z = lerp(380, 120, inout(prog(t, 1.45, 3.0)))
        z = lerp(z, 0, inout(prog(t, 5.6, 6.75)))
        y = lerp(140, 30, inout(prog(t, 1.45, 3.0))); y = lerp(y, 0, inout(prog(t, 5.6, 6.75)))
        x = lerp(-15, 15, smooth(prog(t, 0, 1.5))); x = lerp(x, 0, inout(prog(t, 1.5, 6.75)))
        roll = lerp(-1.5, 0.6, smooth(prog(t, 0, 1.5))); roll = lerp(roll, 0, inout(prog(t, 1.5, 6.75)))
        sx, sy = self.cam_shake(t)
        return Cam(x + sx, y + sy, z, roll)

    def lamps(self, t):
        return [smooth(prog(t, 2.35, 2.5)), smooth(prog(t, 2.5, 2.65))]

    def draw(self, t):
        a = self.a
        c = np.zeros((H, W, 3), np.float32)
        cam = self.cam(t); env = self.env_offset(t); lv = self.lamps(t)
        level = 0.07 + 0.93 * (sum(lv) / 2)
        Lb, xb = self.draw_bg(c, cam, t, level, env)
        self.draw_lamps(c, cam, t, Lb, xb, lv)
        self.draw_smoke(c, cam, t, 0, 650, 0.35 + 0.25 * smooth(prog(t, 2.3, 2.8)), env=env)
        self.draw_overlay(c, cam, 'Glow_roxo', 200, 0.55 - 0.2 * smooth(prog(t, 2.3, 3.0)))
        self.p_back.draw(c, cam, t, 0.35 + 0.25 * smooth(prog(t, 2.3, 3.0)))
        # ---- jogador com parallax (do escuro, vindo da direita)
        pp = prog(t, 2.75, 3.55)
        if pp > 0:
            e = expo_out(pp)
            draw_layer(c, cam, a.player, Xf(dx=110 * (1 - e), dy=-15 * (1 - e), s=lerp(1.07, 1, e), op=smooth(pp * 2)),
                       mul=lerp(0.4, 1.0, smooth(pp)))
        # ---- bola motiva o ultimo impacto: vem do fundo do campo ate o pe
        pb = prog(t, 3.55, self.BALL_IMP)
        if pb > 0:
            u = pb
            P0 = np.array([350., -250., 2600.]); P1 = np.array([500., 200., 900.]); P2 = np.zeros(3)
            off = (1 - u) ** 2 * P0 + 2 * (1 - u) * u * P1 + u * u * P2
            draw_layer(c, cam, a.ball, Xf(dx=off[0], dy=off[1], dz=off[2], rz=-30 * (1 - u), op=smooth(pb * 4)))
        self.burst(c, cam, t, 0, self.BALL_IMP, 760, 640, 1.1)
        swap = self.BALL_IMP + 0.03
        if t < swap + 0.17:
            # FESTIVAL monta por tras, vindo da profundidade
            for i in range(8):
                p = prog(t, self.fest_t[i], self.fest_t[i] + 0.6)
                if p <= 0: continue
                e = spring(p, 0.7, 10)
                xf = Xf(dz=1300 * (1 - expo_out(p)), dx=120 * (1 - e), ry=-40 * (1 - e), op=smooth(p * 4))
                xf.dx += env[0] * .4; xf.dy += env[1] * .4
                self.letter_fest(c, cam, i, xf, rim_k=0.45 * (1 - p) + 0.12)
            # F / J / U em planos separados, batendo da frente da camera para o lugar
            starts = [(-260, -120, 15), (40, 160, -12), (300, -60, 10)]
            for i in range(3):
                ti = self.IMPS[i]
                p = prog(t, ti - 0.32, ti)
                if p <= 0: continue
                dt = t - ti
                sx0, sy0, rz0 = starts[i]
                e = cubic_in(p)
                xf = Xf(dz=-1500 * (1 - e) + wobble(dt, 35, 2.4, 6), dx=sx0 * (1 - e), dy=sy0 * (1 - e),
                        rz=rz0 * (1 - e) + wobble(dt, 2.5, 2.5, 7), op=smooth(p * 6))
                xf.dx += env[0] * .3; xf.dy += env[1] * .3
                # luz de recorte que varre a letra (mais forte antes das luzes da quadra acenderem)
                rk = 0.85 * (1 - smooth(prog(t, 2.3, 3.0))) * (0.6 + 0.4 * math.sin(t * 4 + i * 2)) + 0.1
                self.letter_fju(c, cam, i, xf, rim_k=rk, rim=(GOLD, PURPLE, GOLD)[i])
            self.draw_swoosh(c, cam, cubic_out(prog(t, 3.70, 3.98)))
        pw = prog(t, swap, swap + 0.17)
        if pw > 0:
            self.draw_title(c, cam, t, wipe=(pw, 0.0), sweep_p=prog(t, 4.15, 4.65), xf=Xf(dx=env[0] * .4, dy=env[1] * .4))
        for j, ti in enumerate(self.IMPS):
            self.burst(c, cam, t, j + 1, ti, (280, 510, 810)[j], (1130, 1090, 1040)[j], 0.9)
        # ---- fechamento: horario bate de perto, 16H com luz dourada, apos e endereco
        ph = prog(t, 4.70, 5.10)
        if ph > 0:
            e = cubic_in(ph) if ph < 1 else 1.0
            dt = t - 5.10
            xd = Xf(dz=-900 * (1 - e) + wobble(dt, 25, 2.4, 7), op=smooth(ph * 4))
            p16 = prog(t, 4.85, 5.30); e16 = spring(p16, 0.6, 10)
            x16 = Xf(dz=-900 * (1 - e) + wobble(dt, 25, 2.4, 7), s=lerp(1.3, 1, e16), op=smooth(p16 * 4), pivot=(760, 110))
            glow = math.exp(-max(0, t - 5.0) / 0.35) * prog(t, 4.9, 5.0)
            self.draw_band(c, cam, xd, x16, glow)
        self.draw_apos(c, cam, cubic_out(prog(t, 5.40, 5.73)))
        self.draw_addr(c, cam, prog(t, 5.75, 6.10))
        self.p_front.draw(c, cam, t, 0.7 * smooth(prog(t, 5.5, 5.9)) * (1 - smooth(prog(t, 6.6, 6.9))))
        self.flash(c, t)
        return c


SCENES = {'principal': MainScene, 'variacao_A_arena': ArenaScene, 'variacao_B_impacto': ImpactScene}
