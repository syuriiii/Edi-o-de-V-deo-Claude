"""Demo do estilo Vox. Rodar: VOX_PROJ=<pasta com img/ e rec/> python3 santos_dumont.py [folha|render]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from vox import *
P = os.environ.get('VOX_PROJ', '.'); I = lambda n: abrir(os.path.join(P, n)); C = Camada; DUR = 15.2
def cartao(a, w, b=16, tom=(1.03, .97, .86)):   # foto impressa com margem de papel
    a = largura(a, w); a = pb(a, 1.1, 6, tom); f = rgba(PAPEL, a.shape[0]+2*b, w+2*b, 5); f[b:-b, b:-b, :3] = a[..., :3]; return sombra(f, 8, 14, 16, .5)
def degrade(c1, c2, h=2500, w=1500):
    k = np.linspace(0, 1, h)[:, None, None]; a = rgba((255, 255, 255), h, w, 9).astype('float32'); a[..., :3] *= (np.float32(c1)*(1-k)+np.float32(c2)*k)/255; return a.clip(0, 255).astype('uint8')
def disco(r, c, brilho=60):
    n = r+brilho*3; y, x = np.mgrid[-n:n, -n:n]; d = np.hypot(x, y); a = np.empty((2*n, 2*n, 4), 'uint8'); a[..., :3] = c
    a[..., 3] = (255*np.maximum((r-d).clip(0, 1), .45*np.exp(-((d-r).clip(0)/brilho)**1.3))).astype('uint8'); return a

# ---------- CENA 1: Paris, 1906 ----------
def cena1():
    n1, n2, n3, n4 = [largura(I(f'rec/n{i}.png'), w) for i, w in ((1, 460), (2, 330), (3, 380), (4, 1150))]
    n1, n2, n3, n4 = [sombra(recorte(x, 7, (250, 250, 250)), 5, 9, 12, .22) for x in (n1, n2, n3, n4)]
    torre = aparar(maior_pedaco(I('rec/torreB.png'))); torre = torre[:int(torre.shape[0]*.9)]
    torre = sombra(recorte(largura(pb(torre, 1.1, 28, (1, .97, .9)), 640), 9), 10, 12, 16, .35)
    expo = sombra(recorte(largura(cor(I('rec/expo.png'), 1.1, 1.06), 1720), 9), 0, -6, 18, .35)
    cip = aparar(maior_pedaco(I('rec/cipA.png'))); cip = sombra(recorte(largura(cor(cip, 1.35, 1.45, (1.05, 1.05, .8)), 430), 13), 12, 14, 22, .4)
    dirg = sombra(recorte(largura(pb(aparar(maior_pedaco(I('rec/dir6.png'))), 1.15, 10, (1.04, .98, .86)), 860), 9), 12, 20, 18, .35)
    tira = rasgado(118, 700, PAPEL, 4); tira = colar(tira, disco(30, VERMELHO, 1), 640, 58)
    tira = colar(tira, texto('↑', 40, (255, 255, 255), '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'), 640, 56); tira = sombra(tira, 6, 10, 12, .45)
    frase = 'Paris, 1906.'
    def digita(t):
        n = int(lim((t-.15)/.75)*len(frase)); s = frase[:n]+('|' if int(t*5) % 2 == 0 and t < 1.6 else ' '); a = np.zeros((130, 560, 4), 'uint8')
        x = texto(s or ' ', 54); return colar(a, x, x.shape[1]/2, 65)
    par = titulo('PARIS', 640, 620, seed=5)
    L = [C(degrade((118, 158, 208), (222, 226, 226)), d=5, foco=False), C(disco(105, (248, 226, 170)), 800, 330, 4.5, foco=False),
         C(n4, kf((0, 260), (5, 330), e=lim), 850, 4.2, alfa=.9), C(n1, kf((0, 190), (5, 250), e=lim), 300, 3.4, tremor=.15), C(n2, kf((0, 930), (5, 850), e=lim), 420, 3.2, tremor=.15, seed=2),
         C(par, 445, kf((.25, 1500), (.85, 830, mola)), 2.2, rot=kf((.25, 5), (.9, -1.5, mola)), ini=.25, foco=False),
         C(torre, 880, kf((0, 1040), (.6, 850, sai)), 1.75, tremor=.12, seed=3), C(n3, kf((0, 700), (5, 560), e=lim), 1010, 1.6, alfa=.0),
         C(expo, 540, 1405, 1.25), C(dirg, kf((2.0, -560), (3.3, 500, sai), (4.4, 620, lim)), kf((2., 560), (3.3, 430, sai), (4.4, 400, lim)), .95, rot=kf((2, -9), (3.4, 2, sai)), ini=2.0, tremor=.25, seed=4),
         C(cip, -65, 1010, .62, tremor=.1, seed=5), C(cip[:, ::-1], 1165, 1060, .58, tremor=.1, seed=6),
         C(tira, 540, 1690, 1, rot=-1.6, fixa=True, tremor=.2, alfa=kf((1.75, 1), (1.95, 0))), C(digita, 520, 1690, 1, rot=-1.6, fixa=True, alfa=kf((1.75, 1), (1.95, 0)))]
    return Cena(L, kf((0, (0, 260, .36, -2.5)), (1.0, (0, 0, 0, 0), sai), (3.45, (0, -25, .05, 0), lim), (4.25, (-60, -900, .62, 2), entra)), 1.5, 8)

# ---------- CENA 2: Alberto Santos Dumont ----------
def cena2():
    ceu = degrade((44, 56, 96), (92, 104, 142)); r = np.random.RandomState(3)
    for _ in range(130): cv2.circle(ceu, (r.randint(1500), r.randint(1500)), r.choice([1, 1, 2]), (225, 228, 240, 255), -1, cv2.LINE_AA)
    lua = largura(I('img/luaN.jpg'), 290); y, x = np.mgrid[0:lua.shape[0], 0:290]; lua = pb(lua, 1.35, 75, (1, 1, 1.02))
    lua[..., 3] = ((135-np.hypot(x-145, y-lua.shape[0]/2)).clip(0, 1)*255).astype('uint8'); base = disco(140, (205, 215, 240), 45); lua = colar(base, lua, base.shape[1]/2, base.shape[0]/2)
    fx = np.zeros((1900, 1500, 4), 'uint8'); fx[..., :3] = (190, 205, 240); m = np.zeros((1900, 1500), 'uint8'); cv2.fillPoly(m, [np.int32([[1060, 60], [1240, 60], [1130, 1850], [180, 1850]])], 255)
    fx[..., 3] = (cv2.GaussianBlur(m, (0, 0), 22)*np.linspace(.62, .16, 1900)[:, None]).astype('uint8')
    def morro(c, amp, s, h=1100, w=1900):
        a = rgba(c, h, w, s); X = np.arange(w); Y = 60+amp*np.sin(X/w*5+s)+amp*.4*np.sin(X/w*13+s*2); a[..., 3] = ((np.arange(h)[:, None]-Y[None]).clip(0, 1)*255).astype('uint8'); return sombra(a, 0, -8, 18, .3)
    cip = aparar(maior_pedaco(I('rec/cipA.png'))); cip = recorte(largura(cor(cip, .9, .62), 250), 13, (150, 152, 160))
    velho = rgba(CREME, 820, 640, 8); y, x = np.mgrid[0:820, 0:640]; b = np.minimum.reduce([x, y, 639-x, 819-y]); velho[..., :3] = (velho[..., :3]*(1-.28*np.exp(-b/38.))[..., None]).astype('uint8')
    pl = largura(pb(aparar(maior_pedaco(I('rec/nov12.png'))), 1.3, 20, (.95, .85, .7)), 520); velho = colar(velho, pl, 320, 250, .85)
    for i in range(9): cv2.line(velho, (70, 430+i*38), (570-(i*97) % 210, 430+i*38), (120, 100, 78, 255), 2, cv2.LINE_AA)
    velho[..., 3] = rasgado(820, 640, seed=6, amp=5)[..., 3]; velho = sombra(velho, 10, 16, 18, .5)
    sd = I('rec/sd2.png'); sd = sombra(recorte(largura(pb(sd, 1.12, 8), 1090), 12), 14, 10, 24, .55)
    def nota(t):
        a = rasgado(400, 370, PAPEL, 12, 5); a = colar(a, titulo('14-BIS', 150, 78, seed=3, gasto=.5), 185, 84)
        for i, (s, tt) in enumerate((('asas', 5.62), ('motor', 6.25), ('coragem', 6.85))):
            y = 172+i*70; cv2.rectangle(a, (48, y-17), (82, y+17), (50, 40, 36, 255), 3, cv2.LINE_AA); w = texto(s, 40); colar(a, w, 100+w.shape[1]/2-14, y)
            k = sai((t-tt)/.16, 2)
            if k > 0:
                p = [(46, y-6), (62, y+12), (96, y-32)]; q = lim(k*2); cv2.line(a, p[0], (int(p[0][0]+16*q), int(p[0][1]+18*q)), (*VERMELHO, 255), 7, cv2.LINE_AA)
                if k > .5: q = k*2-1; cv2.line(a, p[1], (int(p[1][0]+34*q), int(p[1][1]-44*q)), (*VERMELHO, 255), 7, cv2.LINE_AA)
        return colar(sombra(a, 8, 12, 14, .5), disco(15, (200, 24, 52), 2), 222, 44)
    T = lambda s, sd_: titulo(s, 930, 330, seed=sd_)
    L = [C(ceu, d=5, foco=False), C(lua, 905, 215, 4, foco=False), C(morro((70, 98, 92), 30, 2), 540, 1560, 2.4), C(cip, 95, 1080, 2.0), C(cip[:, ::-1], 1010, 1110, 1.9),
         C(morro((52, 92, 70), 40, 5), 540, 1780, 1.6), C(velho, kf((4.75, -420), (5.2, 235, mola)), 1130, 1.35, rot=kf((4.75, 22), (5.2, 7, mola)), ini=4.75, tremor=.12),
         C(texto('Alberto', 230, (240, 226, 206), 'MrsSaintDelafield-Regular.ttf', pad=.5), 350, 215, 1.8, foco=False, ini=4.05, escreve=kf((4.08, 0), (4.5, 1, lim))),
         C(T('SANTOS', 21), 520, kf((4.42, 1250), (4.85, 500, mola)), 1.7, ini=4.42, foco=False), C(T('DUMONT', 22), 520, kf((4.72, 1400), (5.15, 848, mola)), 1.6, ini=4.72, foco=False),
         C(fx, 560, 1000, 1.5, modo='luz', alfa=kf((3.9, 0), (4.5, .55))),
         C(sd, 575, kf((3.75, 2300), (4.35, 1370, sai)), 1.0, rot=kf((3.75, 5), (4.4, 0, sai)), tremor=.08, seed=7),
         C(nota, 835, kf((5.35, 2300), (5.75, 1600, mola)), .85, rot=kf((5.35, -14), (5.8, 4, mola)), ini=5.35, tremor=.12, seed=8)]
    return Cena(L, kf((3.7, (0, 0, -.45, 0)), (4.5, (0, 0, 0, 0), sai), (7.3, (22, -14, .07, .5), lim), (8.3, (60, -14, .1, .5), lim)), 1.0, 7)

# ---------- CENA 3: 14-BIS ----------
def cena3():
    c = I('img/tempB.jpg')[0:800, 250:900]; ceu = pb(cv2.resize(c, (1700, 2100), interpolation=cv2.INTER_CUBIC), 1.25, -28); ceu[..., :3] = (ceu[..., :3]*tex_papel(2100, 1700, 4)[..., None]).clip(0, 255)
    f = I('img/nov12.jpg'); campo = f[262:580, 18:980]; campo = largura(pb(campo, 1.15, -4, (1.02, 1, .93)), 2100); h, w = campo.shape[:2]
    campo = np.vstack([campo, campo[::-1][:330]]); X = np.arange(w); Y = 26+14*np.sin(X/210.)+7*np.sin(X/61.); campo[..., 3] = ((np.arange(campo.shape[0])[:, None]-Y[None]).clip(0, 1)*255).astype('uint8'); campo = sombra(recorte(campo, 8), 0, -8, 18, .4)
    av = aparar(maior_pedaco(I('rec/nov12.png'))); av = sombra(recorte(largura(pb(av, 1.2, 30, (1.03, 1, .92)), 980), 9), 14, 26, 20, .4)
    cx = kf((7.8, 150), (9.55, 470, entra), (10.45, 560, sai), (11.4, 640, lim)); cy = kf((9.5, 1330), (10.55, 455, entrasai), (11.4, 400, lim)); cr = kf((9.4, 11), (9.9, -3, suave), (10.7, 6, suave), (11.4, 4, suave))
    def pulo(t): return cy(t)+(7*math.sin(t*31) if t < 9.6 else 0)
    def placa(t):
        a = rasgado(118, 300, PAPEL, 15, 5); return sombra(colar(a, texto(f'{int(220*sai((t-9.75)/.95, 2)):d} m', 62, VERMELHO), 155, 62), 6, 10, 12, .5)
    pom = [C(sombra(recorte(largura(I(f'rec/n{i}.png'), 420), 6, (235, 235, 235)), 4, 8, 12, .3), kf((7.5, x), (11.5, x-90), e=lim), y, 3.2, alfa=.85) for i, x, y in ((2, 960, 250), (3, 260, 380))]
    L = [C(ceu, 540, 900, 5, foco=False), *pom, C(titulo('14-BIS', 960, 640, seed=31), 540, kf((8.1, 1750), (8.65, 885, mola)), 2., ini=8.1, foco=False),
         C(campo, 900, 1650, 1.25), C(av, cx, pulo, 1., rot=cr, tremor=.1), C(placa, lambda t: cx(t)+150, lambda t: cy(t)+265, .95, rot=-4, ini=9.75, esc=kf((9.75, .3), (9.95, 1, mola)))]
    return Cena(L, kf((7.4, (-120, 40, .1, -1)), (8.5, (0, 0, 0, 0), sai), (9.5, (0, 20, .06, 0), lim), (10.6, (0, -90, .02, 1.2), entrasai), (11.4, (0, -110, 0, 1.2), lim)), 1.1, 7)

# ---------- CENA 4: manchete ----------
def cena4():
    au = I('img/aurore.jpg'); fundo = rgba((120, 118, 114), 4600, 1900, 3)
    for x, y, g, w in ((300, 500, 9, 1050), (1500, 700, -12, 1100), (450, 1900, -7, 1100), (1450, 2250, 8, 1080), (300, 3300, 11, 1100), (1400, 3700, -9, 1150), (800, 2950, 3, 900)):
        fundo = colar(fundo, sombra(girar(pb(largura(au[int(.02*au.shape[0]):], w), .85, 5), g), 8, 14, 20, .6), x, y)
    fundo = cor(fundo, 1, .8); rec = I('img/nov12.jpg'); rec = sombra(cv2.copyMakeBorder(largura(rec, 960), 18, 18, 18, 18, cv2.BORDER_CONSTANT, value=(236, 224, 190, 255)), 12, 22, 26, .6)
    b1 = cartao(I('img/bis.jpg')[84:400, 108:600], 620); b2 = cartao(I('img/foto06.jpg')[420:1200, 350:1650], 640); b3 = cartao(I('img/dir6.jpg')[60:1150, 60:1860], 560)
    pap = rgba((236, 222, 190), 1560, 1010, 11); y, x = np.mgrid[0:1560, 0:1010]; e = np.minimum.reduce([x, y, 1009-x, 1559-y]); pap[..., :3] = (pap[..., :3]*(1-.22*np.exp(-e/45.)-.10*np.exp(-((y-800)/14.)**2))[..., None]).astype('uint8')
    pap = colar(pap, titulo('O HOMEM VOOU.', 900, 400, PRETO, seed=41, gasto=.8), 505, 270); cv2.line(pap, (50, 580), (960, 580), (60, 50, 44, 255), 3)
    col = pb(largura(au[int(.45*au.shape[0]):int(.96*au.shape[0]), 40:-40], 900), 1.0, 0); cc = col[:900, :, :3].astype('float32')/200; cc = np.vstack([cc, cc])[:900]; reg = pap[610:610+len(cc), 55:955, :3]; reg[:] = (reg*cc.clip(.25, 1)).astype('uint8')
    ft = largura(pb(I('img/bis.jpg')[84:400, 108:620], 1.1, 4, (1.0, .93, .8)), 660); pap[640:640+ft.shape[0], 175:835, :3] = ft[..., :3]; pap = sombra(pap, 14, 24, 28, .6)
    tr = np.zeros((60, 960, 4), 'uint8'); xs = np.arange(20, 940); pts = np.int32(np.stack([xs, 30+3*np.sin(xs/130.)+2*np.sin(xs/37.)], 1)); cv2.polylines(tr, [pts], False, (*VERMELHO, 255), 13, cv2.LINE_AA)
    cai = lambda t0, v0, v1: kf((t0, v0), (t0+.32, v1, sai))
    Q = 1700
    L = [C(fundo, 540, 1900, 1.12), C(b2, cai(11.75, 1500, 960), cai(11.75, 1500, 1560), 1, rot=cai(11.75, 40, 8), ini=11.75), C(b1, cai(11.95, -500, 170), cai(11.95, 200, 330), 1, rot=cai(11.95, -40, -9), ini=11.95),
         C(rec, 540, 960, .98, rot=-3), C(b3, cai(12.15, 1600, 900), cai(12.15, 100, 330), .96, rot=cai(12.15, 35, 7), ini=12.15),
         C(pap, 540, 960+Q, 1, rot=2.2), C(tr, 545, 960+Q-255, 1, esc=.93, rot=2.2, escreve=kf((13.3, 0), (13.75, 1, suave)), ini=13.3)]
    z = kf((10.9, (-120, 250, .5, 4)), (11.75, (0, 0, 0, 0), sai), (12.3, (0, 10, .02, 0), lim), (12.95, (10, Q-30, 0, -1), lambda k: entrasai(k, 3)), (15.3, (6, Q-60, .07, -.4), lim))
    return Cena(L, z, 1., 10)

_c = {}
def cena(i):
    if i not in _c: _c[i] = (cena1, cena2, cena3, cena4)[i]()
    return _c[i]
def arvore():
    if 'a' not in _c:
        cip = aparar(maior_pedaco(I('rec/cipA.png'))); cip = cor(cip, 1.15, 1.6, (1.12, 1.05, .62)); g = largura(cip, 560); h = g.shape[0]; b = np.zeros((h+260, 1330, 4), 'uint8')
        for x, y, f in ((330, 200, 0), (1000, 160, 1), (665, 60, 0)): b = colar(b, g[:, ::-1] if f else g, x, h/2+y)
        _c['a'] = C(sombra(recorte(b, 22), 0, 18, 30, .5), kf((7.38, 1900), (8.3, -900, lambda k: .5*k+.5*entrasai(k, 2))), 1010, 1, esc=1.13, fixa=True, rot=kf((7.38, 3), (8.3, -3), e=lim), tremor=.15)
    return _c['a']
def quadro(t):
    if t < 3.75: return pinta(cena(0), t)
    if t < 4.25: k = suave((t-3.75)/.5); return pinta(cena(0), t)*(1-k)+pinta(cena(1), t)*k
    if t < 7.38: return pinta(cena(1), t)
    if t < 8.3:
        a = arvore(); xb = int(lim(a.x(t)/W)*W); q = np.empty((H, W, 3), 'float32')
        if xb > 0: q[:, :xb] = pinta(cena(1), t)[:, :xb]
        if xb < W: q[:, xb:] = pinta(cena(2), t)[:, xb:]
        _desenha(q, a, t, (0, 0, 0, 0), 1, 0); return q
    if t < 10.95: return pinta(cena(2), t)
    if t < 11.3:
        k = int(H*(1-entrasai((t-10.95)/.35, 2))); q = pinta(cena(2), t)
        if k < H: b = pinta(cena(3), t); q[k:] = b[:H-k]; q[max(0, k-40):k] *= np.linspace(1, .55, min(k, 40))[:, None, None] if k else 1
        return q
    return pinta(cena(3), t)
from vox import _desenha
if __name__ == '__main__':
    if sys.argv[1] == 'folha': folha(quadro, [float(x) for x in sys.argv[3].split(',')], sys.argv[2])
    else: render(__file__, DUR, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
