# Complemento do 24_horas.py (salve aquele como roteiro.py na mesma pasta). Precisa de img/logo.png e fin/fNNN.png (finalização do cliente em 1080x1920, 30 fps).
# DIA=SÁBADO troca o dia do convite.
"""Versões com logo FJU + (v2) convite Encontro Jovem Retro + finalização da FJU por último. VERSAO=1|2"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roteiro as R, vox
from roteiro import *
DIA = os.environ.get('DIA', 'DOMINGO'); V2 = os.environ.get('VERSAO', '1') == '2'; AZUL = (30, 32, 112)
T0 = 42.5; O1 = 42.42; OFF1 = .2; O2 = 47.0; O = O2 if V2 else O1-OFF1; FIM = O+3.5+.55   # O = instante do quadro 0 da finalização
def fim_fju(t): return cv2.cvtColor(cv2.imread(os.path.join(P, f'fin/f{int(min(104, max(0, (t-O)*30+.01)))+1:03d}.png')), cv2.COLOR_BGR2RGB)
def limpo(q, k, t):   # desconta grão/vinheta do acabamento: a finalização sai com a cor original
    if vox._GR is None: vox.acabamento(np.zeros((H, W, 3), 'float32'), 0)
    g = vox._GR[(int(t*30+.01)//4) % 3][..., None]; return q*(1-k)+q/g*k

# ---------- logo só "FJU": pomba e letras entram uma a uma numa etiqueta azul rasgada ----------
def etiqueta():
    a = I('img/logo.png')[:, :520]; n, lb, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 90).astype('uint8')); g = {k: np.zeros(a.shape[:2], 'uint8') for k in 'pfju'}
    for i in range(1, n): x, y, w, h, ar = st[i]; g['p' if x < 8 else 'u' if x >= 362 else 'j' if x+w > 340 else 'f'][lb == i] = 255
    k = 1.2; pc = {}
    for c, m in g.items():
        b = a.copy(); b[..., :3] = 255; b[..., 3] = np.minimum(a[..., 3], cv2.dilate(m, np.ones((3, 3), 'uint8'))); pc[c] = largura(b, int(520*k))
    base = rasgado(330, 800, (250, 244, 230), 91, 9); az = rasgado(296, 766, AZUL, 92, 8); colar(base, az, 400, 165); base = sombra(base, 12, 18, 22, .55); cx, cy = base.shape[1]/2, base.shape[0]/2
    def f(t):
        b = base.copy()
        for i, c in enumerate('fju'):
            u = (t-.62-i*.12)/.32
            if u > 0: colar(b, pc[c], cx, cy+(1-mola(u))*150, lim(u*4))
        u = (t-.95)/.45
        if u > 0: v = 1-sai(u, 3); colar(b, girar(pc['p'], v*18) if v > .02 else pc['p'], cx-v*330, cy-v*70+math.sin(u*9)*6*v, lim(u*3))
        return b
    return f
_c1 = R.c1
def c1_logo():
    c = _c1(); c.camadas.append(C(etiqueta(), 540, kf((.4, 2250), (.8, 1500, mola), (3.12, 1500), (3.35, 1345, sai)), .95, esc=kf((3.12, 1), (3.35, .84, sai)), rot=kf((.4, 14), (.85, -3, mola)), ini=.4, tremor=.08, foco=False)); return c
R.c1 = c1_logo

# ---------- final: a câmera entra na luz da porta ----------
_c7 = R.c7
def c7_luz():
    c = _c7(); o = c.cam; m = kf((41.95, 0), (42.62, 1, lambda k: entra(k, 2.2)))
    def cam(t): a = o(t); k = m(t); al = (-146, 463, 1.2, 0); s = lim(k*1.6); return (a[0]*(1-s)+al[0]*s, a[1]*(1-s)+al[1]*s, a[2]*(1-k)+al[2]*k, 0)
    c.cam = cam; c.foco = lambda t: max(1.2, cam(t)[2]+.5); return c
R.c7 = c7_luz

# ---------- 8. ENCONTRO JOVEM RETRO (voz em 42,6) ----------
VZ = 42.6; LAR, MOS, CRE, TEA, VIN = (232, 96, 44), (246, 184, 66), (250, 234, 200), (32, 134, 130), (120, 26, 48)
def extrudado(s, w, h, cores, passo=13):
    m = titulo(s, w, h, CRE, 7, .35); n = len(cores)*passo; a = np.zeros((h+12+n, w+12+n, 4), 'uint8')
    for i in range(n, 0, -1): b = m.copy(); b[..., :3] = cores[(i-1)//passo]; b[..., 3] = (m[..., 3] > 60)*255; colar(a, b, (w+12)/2+i, (h+12)/2+i)
    return sombra(recorte(colar(a, m, (w+12)/2, (h+12)/2), 12), 12, 18, 22, .5)
def madeira(w, h, c, seed=4):
    a = rgba(c, h, w, seed).astype('float32'); r = np.random.RandomState(seed); v = cv2.resize(r.rand(h//5+2, 5).astype('float32'), (w, h), interpolation=cv2.INTER_CUBIC); a[..., :3] *= (.78+.42*v)[..., None]; return a.clip(0, 255).astype('uint8')
SWT, SHT = 640, 500
def tv():
    w, h = 960, 660; a = madeira(w, h, (150, 84, 44)); a[..., 3] = caixa(w, h, 46, (0, 0, 0))[..., 3]; p = caixa(w-50, h-50, 36, (44, 32, 30)); colar(a, p, w/2, h/2); colar(a, caixa(SWT+44, SHT+44, 86, (206, 196, 176)), 375, h/2); colar(a, caixa(SWT+16, SHT+16, 72, (20, 18, 20)), 375, h/2)
    for y, r in ((150, 62), (310, 62)):
        for q, c in ((r, (206, 196, 176)), (r-9, (70, 56, 50)), (r-24, (222, 178, 92))): cv2.circle(a, (822, y), q, (*c, 255), -1, cv2.LINE_AA)
        cv2.line(a, (822, y), (822+int(.6*r), y-int(.6*r)), (40, 28, 26, 255), 8, cv2.LINE_AA)
    for i in range(8): cv2.line(a, (762, 430+i*20), (882, 430+i*20), (176, 160, 134, 255), 6, cv2.LINE_AA)
    b = np.zeros((1010, w, 4), 'uint8')
    for x1 in (250, 700): cv2.line(b, (475, 262), (x1, 22), (170, 166, 164, 255), 10, cv2.LINE_AA); cv2.circle(b, (x1, 22), 15, (232, 96, 44, 255), -1, cv2.LINE_AA)
    cv2.ellipse(b, (475, 270), (95, 48), 0, 180, 360, (60, 44, 40, 255), -1, cv2.LINE_AA)
    for x in (150, 810): cv2.fillPoly(b, [np.int32([[x-28, 900], [x+28, 900], [x+(34 if x > 400 else -6), 1000], [x+(6 if x > 400 else -34), 1000]])], (96, 50, 28, 255), cv2.LINE_AA)
    b[255:255+h] = colar(b[255:255+h].copy(), a, w/2, h/2); return sombra(recorte(b, 12), 16, 24, 28, .5)
def vinil(d=560):
    r = d//2; a = np.zeros((d, d, 4), 'uint8'); cv2.circle(a, (r, r), r-2, (26, 24, 28, 255), -1, cv2.LINE_AA)
    for q in range(int(r*.42), r-10, 7): cv2.circle(a, (r, r), q, (50, 47, 54, 255), 1, cv2.LINE_AA)
    y, x = np.mgrid[-r:r, -r:r]; br = np.maximum(0, np.cos(2*(np.arctan2(y, x)-.7)))**14*55*(np.hypot(x, y) > r*.4); a[..., :3] = (a[..., :3]+br[..., None]).clip(0, 255)
    cv2.circle(a, (r, r), int(r*.37), (*LAR, 255), -1, cv2.LINE_AA); cv2.circle(a, (r, r), int(r*.31), (*MOS, 255), 5, cv2.LINE_AA); x = texto('RETRO', 44, CRE, 'Anton-Regular.ttf'); colar(a, x, r, r-48); cv2.circle(a, (r, r), 10, (*CRE, 255), -1, cv2.LINE_AA); return a
def fita(w=560):
    h = int(w*.63); a = caixa(w, h, 24, (38, 38, 44)); e = rgba(CRE, int(h*.62), int(w*.88), 8); colar(a, e, w/2, h*.40)
    for i, c in enumerate((VIN, LAR, MOS, TEA)): cv2.rectangle(a, (int(w*.06), int(h*(.36+.075*i))), (int(w*.94), int(h*(.435+.075*i))), (*c, 255), -1)
    colar(a, texto('as melhores', 46, PRETO), w*.5, h*.22); cv2.rectangle(a, (int(w*.24), int(h*.40)), (int(w*.76), int(h*.62)), (30, 28, 32, 255), -1)
    for x in (.34, .66):
        c = (int(w*x), int(h*.51)); cv2.circle(a, c, int(h*.095), (240, 236, 226, 255), -1, cv2.LINE_AA)
        for k in range(6): q = k*math.pi/3; cv2.line(a, c, (int(c[0]+h*.085*math.cos(q)), int(c[1]+h*.085*math.sin(q))), (60, 56, 60, 255), 5, cv2.LINE_AA)
        cv2.circle(a, c, int(h*.045), (30, 28, 32, 255), -1, cv2.LINE_AA)
    cv2.fillPoly(a, [np.int32([[w*.2, h-1], [w*.25, h*.79], [w*.75, h*.79], [w*.8, h-1]])], (62, 62, 70, 255), cv2.LINE_AA); return sombra(recorte(a, 11), 12, 18, 20, .5)
TX, TY = 540, 1330   # centro da caixa da TV na tela
def c8():
    corpo = tv(); hh, ww = corpo.shape[:2]; scx, scy = ww/2-480+375, None
    oy = np.where(corpo[..., 3] > 200)[0]; y0 = (hh-1010)/2; scy = y0+255+330; mk = caixa(SWT, SHT, 66, (0, 0, 0))[..., 3]
    vi = np.clip(1.12-.5*((np.linspace(-1, 1, SWT)[None]**2+np.linspace(-1, 1, SHT)[:, None]**2)/2)**1.6, 0, 1)[..., None]; lin = (1-.10*(np.arange(SHT) % 4 < 2))[:, None, None]
    msg = np.zeros((SHT, SWT, 4), 'uint8'); msg[:] = (18, 62, 66, 255); tx = [texto(s, n, CRE, 'Anton-Regular.ttf') for s, n in (('AGUARDAMOS', 118), ('POR VOCÊ', 150))]
    barras = np.zeros((SHT, SWT, 4), 'uint8'); barras[..., 3] = 255
    for i, c in enumerate((CRE, MOS, LAR, VERMELHO, VIN, TEA, (24, 60, 84))): barras[:, i*SWT//7:(i+1)*SWT//7, :3] = c
    def tela(t):
        r = np.random.RandomState(int(t*30))
        if t >= O2:
            f = fim_fju(t); f = cv2.resize(f, (LF, HF), interpolation=cv2.INTER_AREA); s = np.dstack([cv2.copyMakeBorder(f, (SHT-HF)//2+0, SHT-HF-(SHT-HF)//2, (SWT-LF)//2, SWT-LF-(SWT-LF)//2, cv2.BORDER_REPLICATE), np.full((SHT, SWT), 255, 'uint8')])
            k = lim((t-O2-.1)/.3); s = s.astype('float32'); s[..., :3] *= (vi*lin)*(1-k)+k
        elif t < VZ+2.62 or t > O2-.12:
            est = np.repeat(np.repeat(r.randint(20, 235, (SHT//4, SWT//4)), 4, 0), 4, 1)[..., None]; s = barras.astype('float32'); k = .85 if (t < VZ+.12 or t > O2-.12 or VZ+2.5 < t) else .10; s[..., :3] = s[..., :3]*(1-k)+est*k; s[..., :3] *= vi*lin
        else:
            s = msg.copy()
            for i, (x, y, ta) in enumerate(((tx[0], 165, VZ+2.62), (tx[1], 335, VZ+3.3))):
                if t > ta: j = 5*math.exp(-(t-ta)*9)*math.sin(t*90); colar(s, x, SWT/2+j*3, y, lim((t-ta)/.06))
            s = s.astype('float32'); s[..., :3] *= vi*lin
        s = s.clip(0, 255).astype('uint8'); s[..., 3] = mk; a = corpo.copy(); colar(a, s, scx, scy); return a
    bx, by = TX, TY-120; sx, sy = bx+scx-ww/2, by+scy-hh/2   # centro da tela em pixels de vídeo
    arcos = np.zeros((1900, 1900, 4), 'uint8')
    for r, c in ((940, VIN), (840, LAR), (740, MOS), (640, CRE), (540, TEA)): cv2.circle(arcos, (950, 950), r, (*c, 255), -1, cv2.LINE_AA)
    arcos[..., :3] = (arcos[..., :3]*tex_papel(1900, 1900, 21)[..., None]).clip(0, 255); arcos = sombra(arcos, 0, 6, 22, .4); vin = vinil(); r = VZ
    L = [C(raios((250, 206, 108), (242, 178, 70), 16), 540, 1300, 4, esc=1.45, rot=lambda t: t*7, foco=False), C(arcos, 540, lambda t: 1525+(1-mola((t-T0)/.6))*900, 2.4, foco=False), C(vin, kf((r+.9, 1500), (r+1.35, 890, sai)), 1010, 2.3, rot=lambda t: t*200, ini=r+.9, foco=False),
         T(DIA, 1000, *((640, 540, 400) if DIA != 'DOMINGO' else (560, 540, 420)), r+.06, r+.76, 700, 1.6, seed=71), T('ENCONTRO', 1000, 235, 540, 165, r+1.0, de=600, d=1.6, seed=72), T('JOVEM', 1000, 235, 540, 430, r+1.38, de=600, d=1.5, c=VIN, seed=73),
         C(tela, bx, lambda t: by+(1-mola((t-T0)/.5))*1300, 2.2, foco=False), C(extrudado('RETRO', 880, 262, (LAR, VIN, TEA)), 530, 795, 1.12, rot=-3, ini=r+1.9, esc=kf((r+1.9, 2.4), (r+2.08, 1, entra)), alfa=kf((r+1.9, 0), (r+1.98, 1)), foco=False),
         C(fita(), kf((r+.3, -500), (r+.75, 235, sai)), 1725, .95, rot=kf((r+.3, -60), (r+.75, -10, sai)), ini=r+.3, tremor=.12, foco=False)]
    K = 1080/LF; zf = 2.2*(1-1/K); X, Y = (sx-540)*2.2, (sy-960)*2.2; m = kf((O2-.35, 0), (O2+.3, 1, lambda k: entrasai(k, 2.4))); base = kf((T0, (0, 0, -.5, 0)), (T0+.55, (0, 0, 0, 0), sai), (O2-.3, (0, 0, .04, 0), lim))
    imp = lambda t, t0: 16*math.exp(-(t-t0)*10)*math.sin((t-t0)*60) if t > t0 else 0
    def cam(t):
        a = base(t); k = m(t); z = a[2]*(1-k)+zf*k; s = lim(k*1.5)   # mira a tela e mergulha até ela virar o quadro inteiro
        return (X*s+a[0]*(1-s)+imp(t, r+2.06), Y*s+a[1]*(1-s)+imp(t, r+2.06)*.7, z, 0)
    return Cena(L, cam, 2.6, 4)
LF, HF = 252, 448   # finalização dentro da tela da TV
_o = R.cena
def cena(i):
    if i == 'r':
        if 'r' not in R._c: R._c['r'] = c8()
        return R._c['r']
    return _o(i)
def quadro(t):
    if t < 41.9: return R.quadro(t)
    br = np.float32((255, 250, 236))
    if not V2:
        if t >= O1+.3: return limpo(fim_fju(t).astype('float32'), 1, t)
        q = R.quadro(t); w = lim((t-42.2)/.24)**1.5; q = q*(1-w)+br*w
        if t >= O1: k = suave((t-O1)/.3); q = limpo(q*(1-k)+fim_fju(t).astype('float32')*k, k, t)
        return q
    if t < T0: q = R.quadro(t); w = lim((t-42.2)/.26)**1.5; return q*(1-w)+br*w
    if t >= O2+.38: return limpo(fim_fju(t).astype('float32'), 1, t)
    q = pinta(cena('r'), t); w = 1-lim((t-T0)/.22); q = q*(1-w)+br*w; k = lim((t-O2-.29)/.08)
    return limpo(q*(1-k)+fim_fju(t).astype('float32')*k, k, t) if k > 0 else q
if __name__ == '__main__': folha(quadro, [float(x) for x in sys.argv[2].split(',')], sys.argv[1], *(int(v) for v in sys.argv[3:]))
