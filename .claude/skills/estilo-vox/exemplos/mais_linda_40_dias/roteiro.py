import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts'))
from vox import *
from vox import _desenha
P = os.environ.get('VOX_PROJ', os.path.dirname(os.path.abspath(__file__))); I = lambda n: abrir(os.path.join(P, n)); C = Camada; DUR = 22.8
ROXO, ROXO2, TEAL, OURO, CRE = (92, 38, 120), (52, 20, 76), (0, 174, 182), (250, 226, 150), (252, 242, 218); MAG = (206, 40, 190); ANT = 'Anton-Regular.ttf'
def degrade(c1, c2, h=2500, w=1600):
    k = np.linspace(0, 1, h)[:, None, None]; a = rgba((255, 255, 255), h, w, 9).astype('float32'); a[..., :3] *= (np.float32(c1)*(1-k)+np.float32(c2)*k)/255; return a.clip(0, 255).astype('uint8')
def halo(r, c, f=1.):
    y, x = np.mgrid[-r:r, -r:r]; a = np.empty((2*r, 2*r, 4), 'uint8'); a[..., :3] = c; a[..., 3] = (255*f*np.exp(-(np.hypot(x, y)/(r*.42))**2)*(1-(np.hypot(x, y)/r).clip(0, 1)**4)).astype('uint8'); return a
def raios(c1, c2, n=18, r=1300):
    y, x = np.mgrid[-r:r, -r:r]; k = (np.sin(np.arctan2(y, x)*n)*np.hypot(x, y)*.12+.5).clip(0, 1)[..., None]; a = np.empty((2*r, 2*r, 4), 'uint8'); a[..., :3] = ((np.float32(c1)*k+np.float32(c2)*(1-k))*tex_papel(2*r, 2*r, 6)[..., None]).clip(0, 255); a[..., 3] = 255; return a
def T(s, w, h, x, y, t0, d=2., c=CRE, de=700, rot=0, seed=5, g=.7):
    im = sombra(titulo(s, w, h, c, seed, g), 6, 9, 9, .35)
    return C(im, x, kf((t0-.06, y+de), (t0+.4, y, mola)), d, rot=kf((t0-.06, rot+5), (t0+.42, rot, mola)), ini=t0-.06, foco=False)
def mao_esc(s, tam, x, y, t0, c=CRE, d=1.7, dur=.45):
    return C(sombra(texto(s, tam, c, 'MrsSaintDelafield-Regular.ttf', pad=.6), 3, 5, 5, .4), x, y, d, foco=False, ini=t0, escreve=kf((t0, 0), (t0+dur, 1, lim)))
def tira(s, tam, w, h=120, c=PRETO, seed=4, cor_=PAPEL):
    a = rasgado(h, w, cor_, seed); return sombra(colar(a, texto(s, tam, c), w/2, h/2-2), 6, 10, 12, .45)
def cor_pts(r, n=200):
    k = np.linspace(0, 2*math.pi, n); return np.stack([16*np.sin(k)**3, -(13*np.cos(k)-5*np.cos(2*k)-2*np.cos(3*k)-np.cos(4*k))], 1)*r/16
def coracao(r, c=(214, 38, 84), s=3):
    n = int(r*2.4); a = rgba(c, n, n, s); m = np.zeros((n, n), 'uint8'); p = cor_pts(r)+(n/2, n/2-r*.06); cv2.fillPoly(m, [np.int32(p*16)], 255, cv2.LINE_AA, 4); a[..., 3] = m
    y, x = np.mgrid[0:n, 0:n]; l = np.exp(-(((x-n*.34)/(n*.16))**2+((y-n*.3)/(n*.12))**2))*46-np.exp(-(((x-n*.7)/(n*.3))**2+((y-n*.75)/(n*.3))**2))*36
    a[..., :3] = (a[..., :3]+l[..., None]).clip(0, 255); return a
def rr(w, h, r, c, seed=0):
    a = rgba(c, h, w, seed); m = np.zeros((h, w), 'uint8'); cv2.rectangle(m, (r, 0), (w-r-1, h-1), 255, -1); cv2.rectangle(m, (0, r), (w-1, h-r-1), 255, -1)
    for x in (r, w-r-1):
        for y in (r, h-r-1): cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    a[..., 3] = m; return a
def cil(a, f=.55):   # luz de cilindro
    w = a.shape[1]; x = np.linspace(-1, 1, w); k = (1-f*np.abs(x)**2.2+.35*np.exp(-((x+.42)/.13)**2))[None, :, None]; a = a.copy(); a[..., :3] = (a[..., :3]*k).clip(0, 255); return a
def batom():
    a = np.zeros((760, 260, 4), 'uint8'); colar(a, cil(rr(190, 330, 14, (72, 30, 100), 1)), 130, 580); colar(a, cil(rr(166, 170, 6, (232, 190, 96), 2)), 130, 350)
    b = cil(rr(126, 260, 8, (214, 28, 86), 3), .4); m = np.zeros(b.shape[:2], 'uint8'); cv2.fillPoly(m, [np.int32([[0, 120], [40, 40], [92, 4], [126, 14], [126, 260], [0, 260]])], 255, cv2.LINE_AA); b[..., 3] = np.minimum(b[..., 3], cv2.GaussianBlur(m, (0, 0), 2)); colar(a, b, 130, 145)
    cv2.line(a, (47, 425), (213, 425), (170, 120, 50, 255), 4); return sombra(recorte(a, 10), 12, 16, 16, .45)
def pincel():
    a = np.zeros((900, 250, 4), 'uint8'); colar(a, cil(rr(56, 470, 26, (92, 38, 120), 4)), 125, 640); colar(a, cil(rr(84, 150, 8, (232, 190, 96), 5)), 125, 350)
    b = rgba((236, 142, 170), 300, 230, 6); y, x = np.mgrid[0:300, 0:230]; w = 40+72*np.sin(np.clip((300-y)/300*2.35, 0, math.pi)); b[..., 3] = ((w-abs(x-115)).clip(0, 1)*255*(y > 6)).astype('uint8'); r = np.random.RandomState(1); b[..., :3] = (b[..., :3]*(1+.10*cv2.GaussianBlur(r.randn(1, 230).astype('float32'), (0, 0), 1.2)[..., None]*2)).clip(0, 255); colar(a, b, 125, 155); return sombra(recorte(a, 10), 12, 16, 16, .45)
def blush():
    a = np.zeros((420, 420, 4), 'uint8')
    for r, c in ((200, (92, 38, 120)), (176, (232, 190, 96)), (164, (240, 128, 150))): cv2.circle(a, (210, 210), r, (*c, 255), -1, cv2.LINE_AA)
    a[..., :3] = (a[..., :3]*tex_papel(420, 420, 8)[..., None]).clip(0, 255); h = coracao(70, (226, 104, 132)); colar(a, h, 210, 214); return sombra(recorte(a, 10), 12, 16, 16, .45)
def espelho():
    a = np.zeros((1290, 780, 4), 'uint8'); colar(a, cil(rr(104, 520, 50, (92, 38, 120), 3)), 390, 1010); colar(a, cil(rr(150, 74, 20, (232, 190, 96), 4)), 390, 775)
    for (rx, ry), c in (((352, 372), (92, 38, 120)), ((330, 350), (238, 200, 110)), ((312, 332), (120, 60, 150)), ((296, 316), (206, 236, 240))): cv2.ellipse(a, (390, 395), (rx, ry), 0, 0, 360, (*c, 255), -1, cv2.LINE_AA)
    y, x = np.mgrid[0:1290, 0:780]; d = np.hypot((x-390)/296, (y-395)/316); v = (d < 1)[..., None]; s = ((np.sin((x+y*.75)/118.)*.5+.5) > .72)[..., None]*20; a[..., :3] = np.where(v, (a[..., :3]+s-28*(d**3)[..., None].clip(0, 1)).clip(0, 255), a[..., :3])
    for i in range(20): k = i*math.pi/10; cv2.circle(a, (int(390+340*math.cos(k)), int(395+360*math.sin(k))), 8, (255, 246, 214, 255), -1, cv2.LINE_AA)
    return sombra(recorte(a, 14), 16, 22, 24, .5)
def caixa(lbl, seed=1, w=400):
    h = int(w*.72); a = np.zeros((h+110, w+20, 4), 'uint8'); f = rgba((196, 148, 96), h, w, seed); r = np.random.RandomState(seed); f[..., :3] = (f[..., :3]*(1+.05*np.sin(np.arange(h)/2.6))[:, None, None]).clip(0, 255); colar(a, f, w/2+10, 100+h/2)
    for q, c in (([[10, 100], [w+10, 100], [w-30, 52], [50, 52]], (120, 82, 48)), ([[10, 100], [50, 52], [18, 6], [-20, 60]], (214, 168, 114)), ([[w+10, 100], [w-30, 52], [w+2, 6], [w+40, 60]], (180, 132, 82))): cv2.fillPoly(a, [np.int32(q)], (*c, 255), cv2.LINE_AA)
    e = rasgado(int(h*.52), int(w*.86), PAPEL, seed+20, 4); colar(e, titulo(lbl, int(w*.72), int(h*.36), VERMELHO, seed, .7), w*.43, h*.26); colar(a, girar(e, (-1)**seed*2), w/2+10, 100+h*.5); return sombra(recorte(a, 9), 12, 18, 18, .5)

# ---------- 1. espelho e maquiagem ----------
def c1():
    par = I('img/parede.png'); e = espelho(); h = sombra(recorte(coracao(165), 9), 6, 10, 10, .35)
    def risca(t):
        a = rasgado(150, 780, PAPEL, 4); colar(a, texto('MAQUIAGEM', 104, ROXO2), 390, 72); k = lim((t-2.86)/.22)
        if k > 0: cv2.line(a, (50, 96), (int(50+680*k), int(96-44*k)), (*VERMELHO, 255), 15, cv2.LINE_AA)
        return sombra(a, 8, 12, 14, .5)
    cai = lambda t0, y: kf((t0, y-1500), (t0+.5, y, mola))
    L = [C(par, 540, 960, 3.4, esc=1.18, foco=False), C(halo(1000, (190, 250, 250), .55), 540, 900, 3, modo='luz', foco=False),
         T('MAIS', 560, 220, 540, 345, .40, 2.1, seed=5, de=900), T('LINDA', 920, 360, 540, 650, .68, 1.9, seed=6, de=900),
         C(e, 540, kf((-.1, 2500), (.62, 1375, sai)), 1., esc=.88, rot=kf((0, 9), (.7, -3, mola), (3.4, 1, lim)), tremor=.08), C(h, 528, 1158, .985, ini=1.7, esc=lambda t: (.02+.98*mola((t-1.78)/.3))*(1+.05*max(0, math.sin((t-1.9)*9))), foco=False),
         C(batom(), 150, cai(.95, 1400), .86, rot=kf((.95, -40), (1.45, -13, mola)), ini=.95, tremor=.15, seed=2), C(pincel(), 935, cai(1.15, 1350), .84, rot=kf((1.15, 44), (1.65, 14, mola)), ini=1.15, tremor=.15, seed=3), C(blush(), 890, cai(1.45, 1660), .78, esc=.8, rot=-8, ini=1.45, tremor=.15, seed=4),
         C(risca, 500, kf((2.2, 2300), (2.55, 1530, mola)), .8, rot=kf((2.2, 10), (2.55, -4, mola)), ini=2.2, tremor=.12, foco=False)]
    return Cena(L, kf((0, (0, 120, .30, -2)), (.9, (0, 0, 0, 0), sai), (3.1, (0, 10, .05, .6), lim), (3.62, (-12, 192, .84, 0), entra)), 1., 6)

# ---------- 2. o armário do coração ----------
KW, KH, KP = 1553, 1700, 520; LX, MX, RX, Y0, Y1 = 277, 828, 1257, 204, 1127
def armario():
    s = .62; k = I('rec/kast.png'); k = cor(k, 1.1, 1.12); q = lambda v: int(v*s); base = margem(recorte(largura(k, q(KW)), 8), 0); p = (base.shape[1]-q(KW))//2; full = largura(k, q(KW))
    PX = 330; hh, ww = base.shape[0], base.shape[1]+2*PX; ox, oy = p+PX, (base.shape[0]-full.shape[0])//2; corpo = np.zeros((hh, ww, 4), 'uint8'); corpo[:, PX:PX+base.shape[1]] = base; corpo = corpo
    w, h = q(RX-LX), q(Y1-Y0); d = degrade((86, 34, 66), (40, 14, 48), h, w); y, x = np.mgrid[0:h, 0:w]; g = np.exp(-(np.hypot((x-w/2)/(w*.42), (y-h*.42)/(h*.42)))**2)[..., None]; d[..., :3] = (d[..., :3]*(1-g*.85)+np.float32((255, 196, 120))*g*.85).clip(0, 255)
    for yy in (h*.80,): cv2.rectangle(d, (0, int(yy)), (w, int(yy)+16), (96, 54, 34, 255), -1); cv2.rectangle(d, (0, int(yy)+16), (w, int(yy)+30), (40, 16, 30, 255), -1)
    for i in range(26): z = 1-(26-i)/26*.55; d[i, :, :3] = d[i, :, :3]*z; d[:, i, :3] = d[:, i, :3]*z; d[:, -1-i, :3] = d[:, -1-i, :3]*z
    co = sombra(recorte(coracao(150), 7), 4, 8, 12, .5); E_, D_ = full[q(Y0):q(Y1), q(LX):q(MX)].copy(), full[q(Y0):q(Y1), q(MX):q(RX)].copy()
    def f(t):
        a = corpo.copy(); u = lim((t-4.62)/.75); ang = mola(u, .9)*math.radians(112) if u > 0 else 0
        if ang > .01:
            n = d.copy(); b = co if t < 4.9 else largura(co, int(co.shape[1]*(1+.05*max(0, math.sin((t-4.9)*8))))); colar(n, b, w/2, h*.43); a[oy+q(Y0):oy+q(Y0)+h, ox+q(LX):ox+q(LX)+w] = n
        for im, hx, sg in ((E_, ox+q(LX), 1), (D_, ox+q(RX), -1)):
            dw, dh = im.shape[1], im.shape[0]; X = math.cos(ang)*dw; Z = math.sin(ang)*dw; e = 1+Z/1500; yt = oy+q(Y0); cy = yt+dh*.45; far = hx+sg*X*e
            ys = (cy+(yt-cy)*e, cy+(yt+dh-cy)*e); src = np.float32([[0, 0], [dw, 0], [dw, dh], [0, dh]])
            dst = np.float32([[hx, yt], [far, ys[0]], [far, ys[1]], [hx, yt+dh]]) if sg > 0 else np.float32([[far, ys[0]], [hx, yt], [hx, yt+dh], [far, ys[1]]])
            if abs(far-hx) < 3: continue
            g2 = im.copy()
            if ang > math.pi/2: g2 = cor(cv2.GaussianBlur(g2, (0, 0), 7), .8, .62)      # verso da porta: madeira lisa
            elif ang > .01: g2 = cor(g2, 1, 1-.3*math.sin(ang))
            M = cv2.getPerspectiveTransform(src, dst); pm = g2.astype('float32'); pm[..., 3] = 255; z = cv2.warpPerspective(pm, M, (ww, hh), flags=cv2.INTER_LINEAR); al = z[..., 3:]/255; a[..., :3] = (a[..., :3]*(1-al)+z[..., :3]).clip(0, 255) if al.max() <= 1 else a[..., :3]; a[..., 3] = np.maximum(a[..., 3], z[..., 3].clip(0, 255).astype('uint8'))
        return a
    return f
def fundo_noite():
    a = degrade((74, 30, 104), (40, 14, 62)); p = I('img/parede.png'); g = p[..., :3].astype('float32').max(2)-182; k = (g/60).clip(0, 1)[..., None]; k = cv2.resize(k, (1600, 2500))[..., None]; a[..., :3] = (a[..., :3]*(1-k*.22)+np.float32((230, 200, 240))*k*.22).clip(0, 255); return a
def voa(t0, x, y): return dict(x=kf((t0, 540), (t0+.42, x, sai)), y=kf((t0, 1150), (t0+.18, y-330, sai), (t0+.42, y, entra), (t0+.5, y-14, sai), (t0+.58, y, entra)), esc=kf((t0, .2), (t0+.4, 1, sai)), rot=kf((t0, -30), (t0+.42, (-1)**int(x)*3, sai)), ini=t0)
def tremida(ts, t, f=13):
    return sum(f*math.exp(-(t-q)*11)*math.sin((t-q)*62) for q in ts if t > q)
def c2():
    ch = degrade((92, 46, 60), (50, 20, 40), 900, 1900)
    L = [C(fundo_noite(), 540, 960, 4, foco=False), C(halo(900, (255, 170, 120), .9), 540, 1150, 2.6, modo='luz', alfa=kf((4.6, .15), (5.3, .8)), foco=False),
         mao_esc('Começa no', 180, 690, 262, 3.55, OURO, 1.9), T('ARMÁRIO', 900, 270, 540, 440, 4.02, 2.0, seed=11, de=900), T('DO SEU CORAÇÃO', 900, 190, 540, 690, 4.62, 1.9, c=(255, 120, 130), seed=12, de=700),
         C(ch, 540, 2050, 1.05, foco=False), C(armario(), 540, kf((3.3, 1380), (3.9, 1300, sai)), 1., tremor=.05),
         C(caixa('MEDOS', 1), **voa(6.14, 240, 1560), d=.92, tremor=.12, seed=2), C(caixa('TRAUMAS', 2), **voa(6.82, 838, 1555), d=.9, tremor=.12, seed=3), C(caixa('MÁGOAS', 3, 470), **voa(7.52, 540, 1285), d=.85, tremor=.12, seed=4)]
    b = kf((3.3, (0, 0, -.5, 0)), (4.0, (0, 0, 0, 0), sai), (6.0, (0, 20, .05, 0), lim), (8.9, (0, 30, .10, -.8), lim))
    def cam(t): a = b(t); s = tremida((4.4, 6.54, 7.22, 7.92), t); return (a[0]+s, a[1]+s*.8, a[2], a[3])
    return Cena(L, cam, 1., 5)

# ---------- 3. 40 dias / perdoa / Deus arruma ----------
def c3():
    cb = degrade((250, 238, 214), (240, 214, 196)); r = np.random.RandomState(3)
    def cal(t):
        a = rgba((255, 252, 244), 760, 880, 7); a[:120, :, :3] = (np.float32(ROXO)*tex_papel(120, 880, 3)[..., None]).clip(0, 255); colar(a, texto('40 DIAS', 76, CRE, ANT), 440, 58); n = int(lim((t-8.75)/1.35)*40)
        for i in range(40):
            x, y = 58+(i % 8)*96, 146+(i//8)*118; cv2.rectangle(a, (x, y), (x+84, y+104), (196, 180, 200, 255), 2); a = colar(a, NUM[i], x+42, y+54)
            if i < n: cv2.line(a, (x+12, y+58), (x+34, y+86), (*VERMELHO, 255), 10, cv2.LINE_AA); cv2.line(a, (x+34, y+86), (x+76, y+22), (*VERMELHO, 255), 10, cv2.LINE_AA)
        for x in (170, 710): cv2.circle(a, (x, 24), 13, (40, 20, 50, 255), -1, cv2.LINE_AA)
        return sombra(a, 12, 20, 20, .45)
    NUM = [texto(str(i+1), 44, (120, 90, 130), ANT) for i in range(40)]
    foge = lambda t0, x0, y0, x1: dict(x=kf((8.5, x0), (t0, x0), (t0+.5, x1, entra)), y=kf((8.5, y0), (t0, y0), (t0+.14, y0+30, sai), (t0+.55, y0-1500, entra)), rot=kf((t0, 0), (t0+.55, (x1-x0)*.12, entra)), fim=t0+.6)
    hb = recorte(coracao(400), 13); n = hb.shape[0]; dw, dh = 210, 330; cx, cy = n//2, int(n*.47); HB = sombra(hb, 14, 22, 26, .45); off = (HB.shape[0]-n)//2
    dentro = degrade((255, 246, 206), (255, 206, 110), dh, 2*dw)
    for yy in (108, 216): cv2.rectangle(dentro, (0, yy), (2*dw, yy+10), (190, 120, 60, 255), -1)
    for i, (s, yy) in enumerate((('fé', 60), ('paz', 168), ('perdão', 278))): colar(dentro, colar(rasgado(76, 250, PAPEL, 40+i, 3), texto(s, 52, ROXO), 125, 37), dw, yy)
    pt = [hb[cy-dh//2:cy+dh//2, cx-dw:cx].copy(), hb[cy-dh//2:cy+dh//2, cx:cx+dw].copy()]
    def cor_f(t):
        a = HB.copy(); ang = mola((t-12.12)/.6, .8)*math.radians(118) if t > 12.12 else 0; X0, Y = cx+off, cy+off; cv2.rectangle(a, (X0-dw, Y-dh//2), (X0+dw, Y+dh//2), (140, 14, 50, 255), 5, cv2.LINE_AA)
        if ang <= .01: cv2.line(a, (X0, Y-dh//2), (X0, Y+dh//2), (140, 14, 50, 255), 5, cv2.LINE_AA); [cv2.circle(a, (X0+s*22, Y), 10, (*OURO, 255), -1, cv2.LINE_AA) for s in (-1, 1)]; return a
        a[Y-dh//2:Y+dh//2, X0-dw:X0+dw] = dentro
        for im, sg in zip(pt, (1, -1)):
            hx = X0-sg*dw; e = 1+math.sin(ang)*.22; far = hx+sg*math.cos(ang)*dw*e; yt, yb = Y-dh/2, Y+dh/2; src = np.float32([[0, 0], [dw, 0], [dw, dh], [0, dh]]); ya, yc = Y-dh/2*e, Y+dh/2*e
            dst = np.float32([[hx, yt], [far, ya], [far, yc], [hx, yb]]) if sg > 0 else np.float32([[far, ya], [hx, yt], [hx, yb], [far, yc]])
            if abs(far-hx) < 3: continue
            z = cv2.warpPerspective(cor(im, 1, .72 if ang > 1.57 else .88).astype('float32'), cv2.getPerspectiveTransform(src, dst), a.shape[1::-1]); al = z[..., 3:]/255; a[..., :3] = (a[..., :3]*(1-al)+z[..., :3]).clip(0, 255); a[..., 3] = np.maximum(a[..., 3], z[..., 3].astype('uint8'))
        return a
    luz = np.zeros((2300, 1500, 4), 'uint8'); luz[..., :3] = (255, 226, 140); m = np.zeros((2300, 1500), 'uint8'); cv2.fillPoly(m, [np.int32([[610, 0], [890, 0], [1480, 2280], [20, 2280]])], 255); luz[..., 3] = (cv2.GaussianBlur(m, (0, 0), 34)*np.linspace(.95, .25, 2300)[:, None]).astype('uint8')
    azul = degrade((30, 128, 146), (16, 70, 104)); V = 10.72
    saica = lambda y: kf((8.4, y), (V, y), (V+.45, y+1700, entra))
    qua = sombra(titulo('40', 860, 640, ROXO, 31, .8), 6, 9, 9, .3)
    L = [C(cb, 540, 960, 4, foco=False), C(raios((255, 246, 226), (246, 222, 196), 14), 540, 900, 3.6, esc=1.5, rot=lambda t: t*5, foco=False, alfa=.8), C(azul, 540, 960, 3.5, foco=False, alfa=kf((V, 0), (V+.4, 1))),
         C(qua, 540, kf((8.44, 1500), (8.95, 560, mola), (V, 560), (V+.4, -700, entra)), 2, foco=False, fim=V+.42), C(cal, 540, saica(1290), 1.1, rot=-2, tremor=.08, fim=V+.5),
         C(caixa('MEDOS', 1, 340), **foge(9.72, 210, 1610, -500), d=.9), C(caixa('TRAUMAS', 2, 340), **foge(9.96, 870, 1610, 1600), d=.88), C(caixa('MÁGOAS', 3, 380), **foge(10.2, 540, 1650, 700), d=.84),
         C(luz, 540, 900, 2.2, modo='luz', alfa=kf((11.9, 0), (12.25, .5), (13.9, .6)), foco=False), C(halo(900, (255, 220, 130), 1), 540, 1200, 1.6, modo='luz', alfa=kf((12.0, 0), (12.6, .8)), foco=False),
         T('PERDOA', 880, 400, 540, 500, 10.88, 2., c=CRE, seed=33, de=1000), mao_esc('e deixa Deus arrumar', 142, 540, 785, 11.55, (255, 250, 232), 1.8, .75),
         C(cor_f, 540, kf((V, 2500), (V+.5, 1310, mola)), 1., esc=lambda t: 1+.03*max(0, math.sin((t-11.2)*8))*(t < 12.1), rot=kf((V, 12), (V+.5, -2, mola), (13.5, 0)), ini=V, tremor=.06),
         C(tira('POR DENTRO', 74, 620, 130, ROXO2, 9), 540, kf((12.95, 2300), (13.28, 1590, mola)), .9, rot=-3, ini=12.95, foco=False)]
    b = kf((8.4, (0, 60, .2, 1.5)), (9.0, (0, 0, 0, 0), sai), (12.0, (0, 0, .04, 0), lim), (13.35, (0, 40, .10, 0), lim), (13.95, (0, 300, .84, 0), entra))
    return Cena(L, b, 1., 4)

# ---------- 4. o livro ----------
def c4():
    BW = 640; k = BW/1024; cp = largura(I('img/capa.png'), BW); bh = cp.shape[0]; ESP = 34
    a = np.zeros((bh+30, BW+ESP+10, 4), 'uint8'); pg = rgba((244, 236, 220), bh-8, ESP, 3)
    for x in range(0, ESP, 4): pg[:, x, :3] = (206, 194, 176)
    colar(a, pg, BW+ESP/2, bh/2+4); colar(a, cp, BW/2, bh/2); a[:bh, 14:18, :3] = (a[:bh, 14:18, :3]*.75).astype('uint8'); livro = sombra(recorte(a, 9), 22, 30, 32, .55)
    ofx, ofy = (BW+ESP+10)/2, (bh+30)/2
    cap = I('img/capa.png'); caixa_ = largura(cap[830:1434, 58:966], int(908*k)); nan = largura(I('rec/nanda.png'), int(630*k)); nan = recorte(nan, 7)   # Nanda sai da capa
    nx, ny = (190+315)*k-ofx, (170+332)*k-ofy; bx, by = (58+454)*k-ofx, (830+302)*k-ofy; CX, CY = 540, 1010
    sal = lambda t: mola((t-15.92)/.45, 1.6) if t > 15.92 else 0
    NH = nan.shape[0]
    pos = kf((13.6, 60), (14.2, CY, sai))
    def bloco(t):
        c = np.zeros((livro.shape[0]+260, livro.shape[1]+200, 4), 'uint8'); h, w = c.shape[:2]; colar(c, livro, w/2, h/2+60); s = sal(t)
        if s > .01: q = 1+.24*s; im = largura(nan, int(nan.shape[1]*q)); base = h/2+60+ny+NH/2-10; colar(c, sombra(im, 8, 12, 14, .5*min(1, s)), w/2+nx, base-NH*q/2+4*s); colar(c, caixa_, w/2+bx, h/2+60+by)
        return c
    def item(s, t0, seed):
        def f(t):
            a = rasgado(130, 640, PAPEL, seed, 5); cv2.rectangle(a, (52, 38), (106, 92), (*ROXO2, 255), 5, cv2.LINE_AA); w = texto(s, 74, ROXO2); colar(a, w, 140+w.shape[1]/2-20, 60); u = lim((t-t0-.18)/.18)
            if u > 0: cv2.line(a, (58, 62), (int(58+22*lim(u*2)), int(62+24*lim(u*2))), (*VERMELHO, 255), 12, cv2.LINE_AA)
            if u > .5: v = u*2-1; cv2.line(a, (80, 86), (int(80+48*v), int(86-68*v)), (*VERMELHO, 255), 12, cv2.LINE_AA)
            return sombra(a, 8, 12, 14, .5)
        return f
    des = lambda y: kf((13.6, y), (17.1, y), (17.65, y-140, entrasai))
    L = [C(raios((0, 176, 184), (0, 156, 170), 16), 540, 960, 4, esc=1.7, rot=lambda t: t*6, foco=False), C(halo(1000, (200, 255, 250), .8), 540, 960, 3, modo='luz', foco=False),
         T('MAIS LINDA', 940, 270, 540, 370, 13.86, 2., c=CRE, seed=41, de=700), C(bloco, 540, lambda t: pos(t)+60-60+(0 if t < 17.1 else -172*entrasai((t-17.1)/.5)), 1., rot=kf((13.6, -26), (14.25, 2.5, mola), (19.9, -1.5, lim)), esc=kf((13.6, 1.5), (14.25, 1.0, sai), (17.1, 1.0), (17.6, .78)), tremor=.05),
         C(coracao(70), 130, 1010, .8, rot=-14, ini=14.3, esc=lambda t: mola((t-14.3)/.35), tremor=.3), C(coracao(52, MAG), 960, 830, .85, rot=12, ini=14.7, esc=lambda t: mola((t-14.7)/.35), tremor=.3, seed=3), C(coracao(44, (250, 214, 120)), 985, 1180, .8, rot=-8, ini=15.0, esc=lambda t: mola((t-15.)/.35), tremor=.3, seed=5),
         *[C(item(s, t0, 60+i), kf((t0-.12, -700 if i % 2 == 0 else 1800), (t0+.25, x, mola)), y, .86, rot=ro, ini=t0-.12, tremor=.1, seed=i, foco=False) for i, (s, t0, x, y, ro) in enumerate((('o espírito', 17.94, 440, 1310, -2), ('a mente', 18.72, 620, 1432, 2), ('o corpo', 19.28, 450, 1554, -1.5)))]]
    b = kf((13.6, (0, 0, -.45, 2)), (14.3, (0, 0, 0, 0), sai), (17.1, (0, -10, .05, 0), lim), (20.4, (0, 14, .07, 0), lim))
    def cam(t): a = b(t); s = tremida((14.2,), t, 12); return (a[0]+s, a[1]+s, a[2], a[3])
    return Cena(L, cam, 1., 3)

# ---------- 5. clube do livro ----------
def c5():
    bg = degrade((255, 240, 222), (252, 204, 190)); y, x = np.mgrid[0:2500, 0:1600]; pt = (np.hypot(x % 34-17, y % 34-17) < 11*((y/2500.)**1.6))[..., None]; bg[..., :3] = np.where(pt, (bg[..., :3]*np.float32((1, .86, .88))).astype('uint8'), bg[..., :3])
    mao = sombra(recorte(largura(I('rec/maoF.png'), 1130), 11), 16, 20, 26, .5); cl = sombra(recorte(largura(aparar(I('rec/clubeF.png')), 610), 11, (255, 255, 255)), 14, 20, 24, .45)
    L = [C(bg, 540, 960, 4, foco=False), C(raios((255, 255, 255), (255, 226, 214), 14), 540, 800, 3.6, esc=1.6, rot=lambda t: -t*6, alfa=.55, foco=False),
         C(sombra(titulo('LEIA', 860, 430, VERMELHO, 51, .8), 6, 9, 9, .3), 540, kf((19.98, 1700), (20.42, 510, mola), (21.12, 510), (21.42, 335, sai)), 2., esc=kf((21.12, 1), (21.42, .5, sai)), rot=kf((19.98, 6), (20.42, -1.5, mola)), foco=False),
         C(sombra(texto('com a gente', 210, ROXO, 'MrsSaintDelafield-Regular.ttf', pad=.6), 3, 4, 4, .2), 560, 820, 1.8, ini=20.36, fim=21.3, escreve=kf((20.36, 0), (20.85, 1, lim)), foco=False),
         C(cl, 540, kf((21.08, -700), (21.42, 800, entra)), 1.25, rot=kf((21.08, -16), (21.42, 3, entra), (21.6, 0, sai)), esc=kf((21.4, 1), (21.46, 1.06, sai), (21.62, 1, sai)), ini=21.08, foco=False),
         C(mao, kf((19.9, 300), (20.4, 500, sai)), kf((19.9, 2700), (20.45, 1500, mola), (21.12, 1500), (21.5, 1800, entrasai)), 1., rot=kf((19.9, -14), (20.45, 0, mola), (22.8, 2, lim)), tremor=.05),
         C(tira('@clubedolivrofju', 60, 720, 124, ROXO2, 12), 540, kf((21.75, 2300), (22.05, 1235, mola)), .9, rot=-2.5, ini=21.75, tremor=.1, foco=False)]
    b = kf((19.8, (0, 0, .12, 0)), (20.5, (0, 0, 0, 0), sai), (23, (0, 0, .05, 0), lim))
    def cam(t): a = b(t); s = tremida((21.42,), t, 16); return (a[0]+s, a[1]+s, a[2], a[3])
    return Cena(L, cam, 1., 3)

_c = {}
def cena(i):
    if i not in _c: _c[i] = (c1, c2, c3, c4, c5)[i]()
    return _c[i]
def lombadas():   # fila de livros gigantes que varre a tela
    if 'l' not in _c:
        a = np.zeros((2300, 1500, 4), 'uint8'); x = 20; r = np.random.RandomState(4)
        for i, (w, h, c, s) in enumerate(((250, 2150, ROXO, 'MAIS LINDA'), (210, 2020, (238, 190, 40), 'LEIA'), (270, 2200, TEAL, 'EM 40 DIAS'), (220, 2080, VERMELHO, 'CLUBE DO LIVRO'), (250, 2180, (30, 40, 130), 'FORÇA JOVEM'), (200, 2050, MAG, 'LEIA'))):
            b = cil(rgba(c, h, w, i), .45)
            for y in (150, 176, h-200, h-174): cv2.line(b, (0, y), (w, y), (*OURO, 255), 7)
            m = titulo(s, min(1500, 150*len(s)), int(w*.55), CRE, 60+i, .5); colar(b, cv2.rotate(m, cv2.ROTATE_90_CLOCKWISE), w/2, h/2); colar(a, b, x+w/2, 2290-h/2); x += w+4
        _c['l'] = C(sombra(recorte(a[:, :x], 16), 0, 0, 40, .6), kf((19.52, 1950), (20.12, -900, lambda k: .6*k+.4*entrasai(k, 2))), 990, 1, fixa=True, rot=kf((19.52, 3), (20.12, -3), e=lim))
    return _c['l']
def quadro(t):
    if t < 3.42: return pinta(cena(0), t)
    if t < 3.66: k = suave((t-3.42)/.24); return pinta(cena(0), t)*(1-k)+pinta(cena(1), t)*k
    if t < 8.36: return pinta(cena(1), t)
    if t < 8.74:      # papel roxo da capa sobe e revela a cena 3
        u = entrasai((t-8.36)/.38, 2); q = pinta(cena(1), t); b = pinta(cena(2), t); r = _c.setdefault('rasgo', (np.cumsum(np.random.RandomState(5).randn(W))*.8)); r = r-np.linspace(r[0], r[-1], W); y = np.arange(H)[:, None]
        top = (H+130-u*(H+300)+r)[None]; m2 = (y-top).clip(0, 1)[..., None]; m3 = (y-top-150-r[::-1][None]*.4).clip(0, 1)[..., None]; sh = np.exp(-((top-y).clip(0)/40.))[..., None]*(1-m2)*.5
        pa = np.float32(ROXO)*tex_papel(H, W, 8)[..., None]; bd = ((y-top) < 9)[..., None]; pa = np.where(bd, np.float32(PAPEL), pa); q = q*(1-sh); q = q*(1-m2)+pa*m2; return q*(1-m3)+b*m3
    if t < 13.62: return pinta(cena(2), t)
    if t < 13.95:
        k = lim((t-13.62)/.16); w = np.float32((255, 240, 196))
        if t < 13.78: return pinta(cena(2), t)*(1-k)+w*k
        k = lim((t-13.78)/.17); return w*(1-k)+pinta(cena(3), t)*k
    if t < 19.52: return pinta(cena(3), t)
    if t < 20.12:
        a = lombadas(); xb = int(lim(a.x(t)/W)*W); q = np.empty((H, W, 3), 'float32')
        if xb > 0: q[:, :xb] = pinta(cena(3), t)[:, :xb]
        if xb < W: q[:, xb:] = pinta(cena(4), t)[:, xb:]
        _desenha(q, a, t, (0, 0, 0, 0), 1, 0); return q
    return pinta(cena(4), t)
if __name__ == '__main__':
    if sys.argv[1] == 'folha': folha(quadro, [float(x) for x in sys.argv[3].split(',')], sys.argv[2], *(int(v) for v in sys.argv[4:]))
    else: render(__file__, DUR, sys.argv[2], ini=0.)
