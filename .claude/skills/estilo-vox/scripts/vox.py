"""Motor da colagem de papel estilo Vox (2.5D, 1080x1920, 30 fps). Ver MANUAL.md.
Coordenadas: posição na TELA com a câmera neutra (centro do quadro = 540,960 no 9:16; 540,720 no 3:4 com VOX_H=1440). d = profundidade
(1 = plano da ação; >1 fundo, anda menos; <1 primeiro plano, anda mais e desfoca)."""
import cv2, numpy as np, os, subprocess, math
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, int(os.environ.get('VOX_H', 1920)), 30   # VOX_H=1440 = feed 3x4
CY = H/2
AQUI = os.path.dirname(os.path.abspath(__file__)); FONTES = os.path.join(AQUI, '..', 'fontes')
VERMELHO, PRETO, PAPEL, CREME = (178, 0, 46), (30, 26, 24), (238, 232, 220), (233, 216, 180)
_r = np.random.RandomState(7)

# ---------- tempo ----------
def lim(x): return max(0., min(1., x))
def suave(x): x = lim(x); return x*x*(3-2*x)
def sai(x, p=4): return 1-(1-lim(x))**p            # chega rápido e assenta
def entra(x, p=3): return lim(x)**p
def entrasai(x, p=4): x = lim(x); return .5*(2*x)**p if x < .5 else 1-.5*(2-2*x)**p
def mola(x, s=1.4): x = lim(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2   # passa um pouco e volta
def kf(*pts, e=entrasai):
    """kf((t,v),(t,v,ease),...) -> função do tempo. v pode ser número ou tupla."""
    def f(t):
        if t <= pts[0][0]: return pts[0][1]
        for a, b in zip(pts, pts[1:]):
            if t <= b[0]:
                k = (b[2] if len(b) > 2 else e)((t-a[0])/(b[0]-a[0]))
                if isinstance(a[1], tuple): return tuple(p+(q-p)*k for p, q in zip(a[1], b[1]))
                return a[1]+(b[1]-a[1])*k
        return pts[-1][1]
    return f
def val(v, t): return v(t) if callable(v) else v

# ---------- texturas ----------
def ruido(h, w, esc, seed=0):
    r = np.random.RandomState(seed); a = r.rand(max(2, int(h/esc)+2), max(2, int(w/esc)+2)).astype('float32')
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
def tex_papel(h, w, seed=0):
    """multiplicador ~1: fibra horizontal + manchas + grão"""
    r = np.random.RandomState(seed)
    f = cv2.resize(r.randn(h, w//24+2).astype('float32'), (w, h), interpolation=cv2.INTER_LINEAR)
    return 1+.012*f+.022*r.randn(h, w).astype('float32')+.07*(ruido(h, w, 260, seed)-.5)
def rgba(cor, h, w, seed=0, tex=True):
    a = np.empty((h, w, 4), 'float32'); a[..., :3] = cor; a[..., 3] = 255
    if tex: a[..., :3] *= tex_papel(h, w, seed)[..., None]
    return a.clip(0, 255).astype('uint8')

# ---------- imagens (tudo em RGBA) ----------
def abrir(p):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a is None: raise FileNotFoundError(p)
    if a.ndim == 2: a = cv2.cvtColor(a, cv2.COLOR_GRAY2BGR)
    if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, 'uint8')])
    return cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)
def aparar(a, m=2):
    y, x = np.where(a[..., 3] > 12); return a[max(0, y.min()-m):y.max()+m+1, max(0, x.min()-m):x.max()+m+1]
def largura(a, w):
    s = w/a.shape[1]; pm = a.astype('float32'); pm[..., :3] *= pm[..., 3:]/255
    b = cv2.resize(pm, (int(w), max(1, int(a.shape[0]*s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).clip(0, 255)
    b[..., :3] /= np.maximum(b[..., 3:]/255, 1/255); return b.clip(0, 255).astype('uint8')
def margem(a, p): return cv2.copyMakeBorder(a, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
def pb(a, contraste=1.15, brilho=0, tom=(1, 1, 1)):
    g = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY).astype('float32'); g = ((g-128)*contraste+128+brilho)[..., None]*np.float32(tom)
    return np.dstack([g.clip(0, 255).astype('uint8'), a[..., 3]])
def cor(a, sat=1., brilho=1., tom=(1, 1, 1)):
    x = a[..., :3].astype('float32'); g = x.mean(2, keepdims=True)
    return np.dstack([((g+(x-g)*sat)*brilho*np.float32(tom)).clip(0, 255).astype('uint8'), a[..., 3]])
def maior_pedaco(a, n=1):
    m = (a[..., 3] > 90).astype('uint8'); k, l, st, _ = cv2.connectedComponentsWithStats(m)
    bons = 1+np.argsort(-st[1:, 4])[:n]; z = cv2.dilate(np.isin(l, bons).astype('uint8'), np.ones((5, 5)))
    b = a.copy(); b[..., 3] = b[..., 3]*z; return b
def recorte(a, borda=14, cor_borda=PAPEL, suav=None):
    """borda de papel de tesoura: dilata a silhueta e arredonda"""
    a = margem(a, borda*2+6); m = (a[..., 3] > 100).astype('uint8')*255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*borda+1,)*2); d = cv2.dilate(m, k)
    s = suav or borda*.55; d = cv2.GaussianBlur(cv2.morphologyEx(d, cv2.MORPH_CLOSE, k), (0, 0), s).astype('float32')
    e = ((d-118)*.12+.5).clip(0, 1); f = a[..., 3:].astype('float32')/255
    base = np.float32(cor_borda)*tex_papel(*m.shape, 3)[..., None]
    rgb = a[..., :3]*f+base*(1-f); al = np.maximum(e, f[..., 0])
    return np.dstack([rgb.clip(0, 255), al*255]).astype('uint8')
def sombra(a, dx=10, dy=16, blur=16, forca=.45):
    p = int(blur*2.2+max(abs(dx), abs(dy))); a = margem(a, p); al = a[..., 3].astype('float32')/255
    s = cv2.GaussianBlur(cv2.warpAffine(al, np.float32([[1, 0, dx], [0, 1, dy]]), al.shape[::-1]), (0, 0), blur)*forca
    o = al+s*(1-al); rgb = a[..., :3]*(al/np.maximum(o, 1e-4))[..., None]+np.float32((12, 12, 20))*(1-(al/np.maximum(o, 1e-4)))[..., None]
    return np.dstack([rgb, o*255]).clip(0, 255).astype('uint8')
def rasgado(h, w, cor_=PAPEL, seed=1, amp=7):
    """tira de papel com borda rasgada"""
    a = rgba(cor_, h, w, seed); r = np.random.RandomState(seed); p = amp+3
    def b(n): return p+cv2.resize(r.randn(1, n//16+2).astype('float32'), (n, 1), interpolation=cv2.INTER_LINEAR)[0]*amp*.4+r.randn(n)*.7
    y = np.arange(h)[:, None]; x = np.arange(w)[None]
    dist = np.minimum.reduce([y-b(w)[None], h-1-y-b(w)[None], x-b(h)[:, None]*.6, w-1-x-b(h)[:, None]*.6])
    a[..., 3] = (dist.clip(0, 1)*255).astype('uint8'); a[..., :3][dist < 3.5] = np.minimum(255, np.int32(a[..., :3][dist < 3.5])+14); return a

# ---------- texto ----------
def fonte(n, tam): return ImageFont.truetype(n if os.path.exists(n) else os.path.join(FONTES, n), tam)
def texto(s, tam, cor_=PRETO, f='CourierPrime-Bold.ttf', esp=0, pad=.35):
    ft = fonte(f, tam); w = sum(ft.getlength(c)+esp for c in s) if esp else ft.getlength(s); p = int(tam*pad)
    im = Image.new('L', (int(w)+2*p, int(tam*1.5)+2*p), 0); d = ImageDraw.Draw(im)
    if esp:
        x = p
        for c in s: d.text((x, p), c, 255, ft); x += ft.getlength(c)+esp
    else: d.text((p, p), s, 255, ft)
    m = np.array(im); a = np.empty((*m.shape, 4), 'uint8'); a[..., :3] = cor_; a[..., 3] = m; return a
def titulo(s, w, h, cor_=VERMELHO, seed=2, gasto=1., f='Anton-Regular.ttf', esp=-2):
    """palavra gigante condensada, esticada na vertical, com tinta gasta e vincos"""
    a = aparar(texto(s, 400, cor_, f, esp), 0); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); a = margem(a, 6); hh, ww = a.shape[:2]
    m = cv2.GaussianBlur(a[..., 3], (0, 0), 3.2).astype('float32'); m = ((m-128)*.09+.5).clip(0, 1)   # cantos macios de tinta
    r = np.random.RandomState(seed); g = cv2.GaussianBlur(r.randn(hh, ww).astype('float32'), (0, 0), 1.5); g /= g.std()
    z = ruido(hh, ww, 120, seed); fur = ((g+z*1.5-3.55)*3).clip(0, 1)
    for _ in range(5):
        y = r.randint(0, hh); c = (y+np.cumsum(r.randn(ww))*.35).astype(int).clip(0, hh-1); on = ruido(1, ww, 60, r.randint(999))[0] > .5
        fur[c[on], np.arange(ww)[on]] = .75
    a = a.astype('float32'); a[..., :3] *= (1+.05*(ruido(hh, ww, 9, seed+1)-.5)+.03*r.randn(hh, ww))[..., None]
    a[..., 3] = 255*m*(1-.8*gasto*fur)*.97; return a.clip(0, 255).astype('uint8')
def colar(base, a, x, y, alfa=1.):
    """cola a (centro x,y) sobre base; altera base"""
    h, w = a.shape[:2]; x0, y0 = int(x-w/2), int(y-h/2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(base.shape[1], x0+w), min(base.shape[0], y0+h)
    if X1 <= X0 or Y1 <= Y0: return base
    s = a[Y0-y0:Y1-y0, X0-x0:X1-x0].astype('float32'); d = base[Y0:Y1, X0:X1].astype('float32'); k = s[..., 3:]/255*alfa
    o = k+d[..., 3:]/255*(1-k); d[..., :3] = (s[..., :3]*k+d[..., :3]*(d[..., 3:]/255)*(1-k))/np.maximum(o, 1e-4); d[..., 3:] = o*255
    base[Y0:Y1, X0:X1] = d.clip(0, 255).astype('uint8'); return base
def girar(a, g):
    h, w = a.shape[:2]; c, s = abs(math.cos(math.radians(g))), abs(math.sin(math.radians(g))); nw, nh = int(w*c+h*s), int(w*s+h*c)
    M = cv2.getRotationMatrix2D((w/2, h/2), g, 1); M[0, 2] += (nw-w)/2; M[1, 2] += (nh-h)/2
    pm = a.astype('float32'); pm[..., :3] *= pm[..., 3:]/255; b = cv2.warpAffine(pm, M, (nw, nh), flags=cv2.INTER_CUBIC).clip(0, 255)
    b[..., :3] /= np.maximum(b[..., 3:]/255, 1/255); return b.clip(0, 255).astype('uint8')

# ---------- cena ----------
class Camada:
    """img: RGBA ou função(t)->RGBA. x,y,rot,esc,alfa: número ou kf(). d: profundidade.
    revela: kf 0..1 mostra de baixo p/ cima; escreve: kf 0..1 mostra da esquerda p/ direita. base: y (tela, câmera neutra)
    abaixo do qual a camada some (título que nasce atrás do horizonte). tremor: papel vivo (graus)."""
    def __init__(s, img, x=540, y=CY, d=1., rot=0, esc=1, alfa=1, ini=-9, fim=999, revela=None, escreve=None, tremor=0, fixa=False, modo='normal', foco=True, seed=0):
        s.__dict__.update(img=img, x=x, y=y, d=d, rot=rot, esc=esc, alfa=alfa, ini=ini, fim=fim, revela=revela, escreve=escreve, tremor=tremor, fixa=fixa, modo=modo, foco=foco, seed=seed); s.pir = None
    def piramide(s):
        if s.pir is None:
            a = s.img.astype('float32'); a[..., :3] *= a[..., 3:]/255; s.pir = [a]
            while min(s.pir[-1].shape[:2]) > 40 and len(s.pir) < 5: s.pir.append(cv2.resize(s.pir[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        return s.pir
class Cena:
    """cam: kf de (x, y, zoom_dolly, rot). z>0 entra na cena. foco: profundidade nítida. abertura: força do desfoque."""
    def __init__(s, camadas, cam=(0, 0, 0, 0), foco=1., abertura=9.): s.camadas, s.cam, s.foco, s.abertura = camadas, cam, foco, abertura
def _desenha(q, c, t, cam, foco, ab):
    if not (c.ini <= t < c.fim): return
    al = val(c.alfa, t)
    if al <= .004: return
    cx, cy, cz, cr = (0, 0, 0, 0) if c.fixa else cam
    D = c.d-cz
    if D < .12: return
    if D < .3: al *= (D-.12)/.18
    k = c.d/D; x = (val(c.x, t)-540)*c.d; y = (val(c.y, t)-CY)*c.d; sx = (x-cx)/D; sy = (y-cy)/D; r = val(c.rot, t)
    if c.tremor: j = np.random.RandomState(int(t*8)+c.seed*977); r += j.uniform(-1, 1)*c.tremor; sx += j.uniform(-1, 1)*c.tremor*2.2; sy += j.uniform(-1, 1)*c.tremor*2.2
    if cr: q_ = math.radians(cr); sx, sy = sx*math.cos(q_)-sy*math.sin(q_), sx*math.sin(q_)+sy*math.cos(q_)
    esc = val(c.esc, t)*k; r = r+cr
    if esc <= .003: return
    if callable(c.img): a = c.img(t).astype('float32'); a[..., :3] *= a[..., 3:]/255; pir = [a]
    else: pir = c.piramide()
    h0, w0 = pir[0].shape[:2]; n = 0; e = esc
    while e < .55 and n+1 < len(pir): e *= 2; n += 1
    a = pir[n]; h, w = a.shape[:2]; fx = esc*w0/w; fy = esc*h0/h
    if c.revela or c.escreve:
        a = a.copy()
        if c.revela: v = val(c.revela, t); a[:int(h*(1-v))] = 0
        if c.escreve:
            v = val(c.escreve, t)*(w+w*.12)-w*.06; a *= ((v-np.arange(w))/(w*.03)+.5).clip(0, 1).astype('float32')[None, :, None]
    co, si = math.cos(math.radians(r)), math.sin(math.radians(r)); X, Y = 540+sx, CY+sy
    M = np.float32([[co*fx, -si*fy, 0], [si*fx, co*fy, 0]]); M[:, 2] = np.float32([X, Y])-M[:, :2]@np.float32([w/2, h/2])
    pts = np.float32([[0, 0], [w, 0], [0, h], [w, h]])@M[:, :2].T+M[:, 2]
    bl = ab*abs(1/max(D, .12)-1/foco) if c.foco and not c.fixa else 0; bl = min(bl, 26) if bl > .8 else 0; p = int(bl*2.5)+2
    x0, y0 = np.floor(pts.min(0)-p).astype(int); x1, y1 = np.ceil(pts.max(0)+p).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] -= (x0, y0); s = cv2.warpAffine(a, M, (int(x1-x0), int(y1-y0)), flags=cv2.INTER_LINEAR)
    if bl:
        if bl > 5 and min(s.shape[:2]) > 8: z = cv2.resize(s, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); s = cv2.resize(cv2.GaussianBlur(z, (0, 0), bl/4), (s.shape[1], s.shape[0]))
        else: s = cv2.GaussianBlur(s, (0, 0), bl)
    s *= al; k = 1-s[..., 3:]/255; R = q[y0:y1, x0:x1]
    if c.modo == 'luz': R += s[..., :3]*(1-R/255)
    elif c.modo == 'mult': R *= 1-(1-s[..., :3]/255/np.maximum(s[..., 3:]/255, 1e-3))*s[..., 3:]/255
    else: R *= k; R += s[..., :3]
def pinta(cena, t):
    q = np.zeros((H, W, 3), 'float32'); cam = val(cena.cam, t); d = val(cena.foco, t)
    for c in cena.camadas: _desenha(q, c, t, cam, d-cam[2], cena.abertura)
    return q
_GR = None
def acabamento(q, n):
    """grão de papel + vinheta leve em tudo"""
    global _GR
    if _GR is None:
        y, x = np.mgrid[0:H, 0:W].astype('float32'); v = 1-.16*(((x/W-.5)*1.5)**2+((y/H-.5)*1.5)**2)**1.3
        _GR = [((tex_papel(H, W, 40+i)-1)*.7+1)*v for i in range(3)]
    return (q*_GR[(n//4) % 3][..., None]).clip(0, 255).astype('uint8')

# ---------- render ----------
_PROJ = None
def _ini(mod, args):
    global _PROJ; import importlib.util as u; sp = u.spec_from_file_location('roteiro', mod); m = u.module_from_spec(sp); sp.loader.exec_module(m); _PROJ = m.quadro
def _q(n):
    # borrão de movimento (obturador 180 graus): quanto mais o quadro muda, mais instantes na média
    a, b = _PROJ(n/FPS), _PROJ((n+.5)/FPS); dif = np.abs(a[::8, ::8]-b[::8, ::8]).mean(); k = 0 if dif < 1.2 else 1 if dif < 5 else 5 if dif < 11 else 11
    return acabamento((a+b+sum(_PROJ((n+.5*(i+1)/(k+1))/FPS) for i in range(k)))/(k+2), n).tobytes()
def render(roteiro, dur, saida, audio=None, procs=None, ini=0.):
    a, b = int(ini*FPS), int(dur*FPS)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio: cmd += ['-ss', str(ini), '-i', audio, '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', saida]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(procs or os.cpu_count(), _ini, (os.path.abspath(roteiro), None)) as pool:
        for i, f in enumerate(pool.imap(_q, range(a, b), chunksize=2)):
            p.stdin.write(f)
            if i % 60 == 0: print(f'{i}/{b-a}', flush=True)
    p.stdin.close(); p.wait(); print('ok', saida)
def folha(quadro, tempos, saida, w=270, cols=8):
    im = []
    for t in tempos:
        f = cv2.resize(acabamento(quadro(t), 0), (w, w*H//W), interpolation=cv2.INTER_AREA); cv2.putText(f, f'{t:.2f}', (6, 20), 0, .6, (255, 255, 0), 2); im.append(f)
    while len(im) % cols: im.append(im[0]*0)
    cv2.imwrite(saida, cv2.cvtColor(np.vstack([np.hstack(im[i:i+cols]) for i in range(0, len(im), cols)]), cv2.COLOR_RGB2BGR))
