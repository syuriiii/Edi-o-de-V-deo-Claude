"""24 horas (devocional FJU) — estilo Vox. VOX_PROJ=pasta com img/ e rec/."""
import os, sys
V = os.environ.get('VOX_SCRIPTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../scripts')); sys.path.insert(0, V)
from vox import *
from vox import _desenha
P = os.environ.get('VOX_PROJ', '.'); I = lambda n: abrir(os.path.join(P, n)); C = Camada; DUR = 42.55
INTER = os.path.join(V, '../../estilo-tac/fontes/Inter-600.ttf'); DOURADO = (238, 190, 92); NOITE = (34, 44, 82)
def degrade(c1, c2, h=2500, w=1500, s=9):
    k = np.linspace(0, 1, h)[:, None, None]; a = rgba((255, 255, 255), h, w, s).astype('float32'); a[..., :3] *= (np.float32(c1)*(1-k)+np.float32(c2)*k)/255; return a.clip(0, 255).astype('uint8')
def raios(c1, c2, n=14, tam=2700):
    y, x = np.mgrid[-tam//2:tam//2, -tam//2:tam//2].astype('float32'); k = (np.sin(np.arctan2(y, x)*n)*np.hypot(x, y)/n/1.2+.5).clip(0, 1)[..., None]
    a = np.empty((tam, tam, 4), 'float32'); a[..., :3] = (np.float32(c1)*k+np.float32(c2)*(1-k))*tex_papel(tam, tam, 5)[..., None]; a[..., 3] = 255; return a.clip(0, 255).astype('uint8')
def brilho(r, c, f=.8):
    y, x = np.mgrid[-r:r, -r:r]; a = np.empty((2*r, 2*r, 4), 'uint8'); a[..., :3] = c; a[..., 3] = 255*f*np.clip(1-np.hypot(x, y)/r, 0, 1)**1.7; return a
def disco(r, c): return recorte(np.dstack([rgba(c, 2*r, 2*r)[..., :3], ((r-np.hypot(*np.mgrid[-r:r, -r:r])).clip(0, 1)*255).astype('uint8')]), 9)
def caixa(w, h, r, c, borda=None, bw=0):
    im = Image.new('RGBA', (w*2, h*2), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((1, 1, 2*w-2, 2*h-2), r*2, fill=(*c, 255), outline=(*borda, 255) if borda else None, width=bw*2); return np.array(im.resize((w, h), Image.LANCZOS))
def nota(s, tam=50, c=PRETO, papel=PAPEL, seed=4, px=50, py=26):
    x = aparar(texto(s, tam, c)); a = rasgado(x.shape[0]+2*py+14, x.shape[1]+2*px, papel, seed, 5); return sombra(colar(a, x, a.shape[1]/2, a.shape[0]/2), 6, 10, 12, .5)
def digitado(s, t0, t1, tam=46, seed=4, c=PRETO):
    ft = fonte('CourierPrime-Bold.ttf', tam); w = int(ft.getlength(s)); base = sombra(rasgado(tam*2+22, w+110, PAPEL, seed, 5), 6, 10, 12, .5)
    def f(t):
        a = base.copy(); n = int(lim((t-t0)/(t1-t0))*len(s)); u = s[:n]+('|' if n < len(s) else '')
        if u: x = texto(u, tam, c); colar(a, x, a.shape[1]/2-w/2+x.shape[1]/2-tam*.35, a.shape[0]/2+tam*.06)
        return a
    return f
def T(s, w, h, x, y, t0, t1=99, de=700, d=2., c=VERMELHO, seed=3, rot=0, **k):   # título: sobe por trás, sai pra cima
    return C(titulo(s, w, h, c, seed), x, lambda t: y+(1-mola((t-t0)/.42))*de-entra((t-t1)/.22, 2)*1500, d, ini=t0, fim=t1+.25, foco=False, rot=lambda t: rot+(1-mola((t-t0)/.45))*5, **k)
def M(s, tam, x, y, t0, dt=.45, fim=99, c=(244, 232, 212), d=1.6, rot=-3): return C(texto(s, tam, c, 'MrsSaintDelafield-Regular.ttf', pad=.55), x, y, d, rot=rot, ini=t0, fim=fim, foco=False, escreve=kf((t0, 0), (t0+dt, 1, lim)))
def ponteiro(l, w, c=(32, 28, 34)):
    a = np.zeros((2*l+20, 2*l+20, 4), 'uint8'); a[..., :3] = c; m = l+10; cv2.fillPoly(a, [np.int32([[m-w, m+l*.18], [m+w, m+l*.18], [m+w*.55, m-l*.82], [m, 12], [m-w*.55, m-l*.82]])], (*c, 255), cv2.LINE_AA); cv2.circle(a, (m, m), int(w*2.1), (*c, 255), -1, cv2.LINE_AA); return a
def relogio(raio):
    """relógio de bolso sem os ponteiros originais; devolve sprite e deslocamento do centro do mostrador"""
    a = I('rec/relogio.png'); cx, cy = 501, 898; m = np.zeros(a.shape[:2], 'uint8')
    for (x, y), e in (((240, 805), 13), ((610, 1045), 30), ((572, 860+72), 12), ((575, 925), 8)): cv2.line(m, (cx, cy), (x, y), 255, e)
    cv2.circle(m, (cx, cy), 24, 255, -1); cv2.ellipse(m, (510, 750), (66, 40), 0, 0, 360, 255, -1); cv2.circle(m, (606, 1040), 34, 255, -1)
    a[..., :3] = cv2.inpaint(a[..., :3].copy(), m, 7, cv2.INPAINT_TELEA); y0, x0 = [q.min() for q in np.where(a[..., 3] > 12)]; b = aparar(a, 0); k = raio/388.
    dx, dy = (cx-x0-b.shape[1]/2)*k, (cy-y0-b.shape[0]/2)*k; return sombra(recorte(largura(b, b.shape[1]*k), 13), 16, 22, 26, .5), dx, dy
def telefone(w=640, h=1330):
    a = caixa(w, h, 78, (24, 25, 31), (92, 94, 104), 7); return a
def coracao(s, c=(214, 22, 62)):
    t = np.linspace(0, 2*np.pi, 90); x = 16*np.sin(t)**3; y = -(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)); a = np.zeros((s, s, 4), 'uint8'); a[..., :3] = c
    cv2.fillPoly(a, [np.int32(np.stack([s/2+x*s/42, s*.47+y*s/42], 1))], (*c, 255), cv2.LINE_AA); return sombra(recorte(a, 7), 4, 7, 9, .4)
def nuvem(p):   # tapa os furos do recorte
    a = I(p); c, _ = cv2.findContours((a[..., 3] > 90).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros(a.shape[:2], 'uint8'); cv2.drawContours(m, c, -1, 255, -1); f = ((m > 0) & (a[..., 3] < 200)).astype('uint8')
    a[..., :3] = cv2.inpaint(a[..., :3].copy(), cv2.dilate(f, np.ones((7, 7), 'uint8')), 9, cv2.INPAINT_TELEA); a[..., 3] = np.maximum(a[..., 3], cv2.GaussianBlur(m, (0, 0), 1)*(m > 0)); return a
def porta(w, h, c=(142, 74, 52)):
    a = rgba(c, h, w, 6); a[..., :3] = (a[..., :3]*(1+.10*(cv2.resize(np.random.RandomState(4).rand(h//90+2, w).astype('float32'), (w, h))-.5))[..., None]).clip(0, 255); m = w*.13
    for y0, y1 in ((.06, .44), (.52, .93)):
        for x0, x1 in ((m, w/2-m*.4), (w/2+m*.4, w-m)):
            p = np.int32([x0, y0*h, x1, y1*h]); a[p[1]:p[3], p[0]:p[2], :3] = a[p[1]:p[3], p[0]:p[2], :3]*.82
            e = max(3, w//110); cv2.rectangle(a, p[:2].tolist(), p[2:].tolist(), (70, 34, 24, 255), e, cv2.LINE_AA); cv2.line(a, (int(p[0]), int(p[3])), (int(p[2]), int(p[3])), (190, 118, 88, 255), e); cv2.line(a, (int(p[2]), int(p[1])), (int(p[2]), int(p[3])), (190, 118, 88, 255), e)
    r = w//22; cv2.circle(a, (int(w*.91), int(h*.5)), r, (112, 76, 20, 255), -1, cv2.LINE_AA); cv2.circle(a, (int(w*.908), int(h*.497)), int(r*.8), (232, 184, 84, 255), -1, cv2.LINE_AA); return a
def girada(img, ang, gancho='esq'):
    """porta em perspectiva; ang em graus (0 = fechada), dobradiça à esquerda"""
    h, w = img.shape[:2]; q = math.radians(ang); X = w*math.cos(q); e = 1-.24*math.sin(q); e = (1-e)*h/2
    H_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[0, 0], [X, e], [X, h-e], [0, h]])); pm = img.astype('float32'); pm[..., :3] *= pm[..., 3:]/255*(1-.45*math.sin(q))
    b = cv2.warpPerspective(pm, H_, (w, h), flags=cv2.INTER_LINEAR); b[..., :3] /= np.maximum(b[..., 3:]/255, 1/255); return b.clip(0, 255).astype('uint8')
def ceu_noite():
    a = degrade((22, 30, 64), (70, 84, 128)); r = np.random.RandomState(3)
    for _ in range(170): cv2.circle(a, (r.randint(1500), r.randint(2000)), r.choice([1, 1, 2, 3]), (232, 232, 240, 255), -1, cv2.LINE_AA)
    return a
def lua(w):
    a = largura(I('img/lua.jpg'), w); h = a.shape[0]; y, x = np.mgrid[0:h, 0:w]; a = pb(a, 1.35, 75, (1, 1, 1.02)); a[..., 3] = ((w*.466-np.hypot(x-w/2, y-h/2)).clip(0, 1)*255).astype('uint8'); return recorte(a, 6)
def menina(h):
    a = I('rec/menina.png'); k = a.shape[0]/800; m = np.zeros(a.shape[:2], 'uint8'); cv2.fillPoly(m, [np.int32(np.array([[95, 45], [130, 45], [190, 85], [265, 170], [345, 610], [300, 720], [125, 700], [120, 420], [105, 330], [40, 200], [45, 140], [65, 110]])*k)], 255)
    a[..., 3] = np.minimum(a[..., 3], m); a = aparar(maior_pedaco(a)); return largura(a, a.shape[1]*h/a.shape[0])
def maos(w):   # mãos de um homem comum orando (Cleveland 1967.16), sem símbolo religioso
    a = I('img/idoso.jpg'); H0, W0 = a.shape[:2]; k = H0*.47/900; m = np.zeros((H0, W0), 'uint8')
    p = np.array([[652, 256], [688, 272], [735, 278], [752, 300], [778, 380], [802, 480], [770, 540], [700, 590], [655, 650], [590, 690], [530, 700], [495, 760], [470, 880], [120, 880], [150, 720], [170, 605], [250, 575], [340, 535], [400, 532], [440, 565], [470, 500], [500, 430], [565, 330]], 'float32')
    q = []
    for i in range(len(p)):   # contorno suave
        p0, p1, p2, p3 = p[i-1], p[i], p[(i+1) % len(p)], p[(i+2) % len(p)]
        for u in np.linspace(0, 1, 8, endpoint=False): q.append(.5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    cv2.fillPoly(m, [np.int32(np.array(q)*k+[W0*.25, H0*.38])], 255, cv2.LINE_AA); a[..., 3] = m; a = aparar(a, 0)
    return cor(largura(a, w), 1.1, 1.75, (1.03, 1, .95))
def biblia(w):   # Bíblia simples e atual, sem cruz nem ornamento
    h = int(w*1.36); a = caixa(w, h, w//22, (74, 34, 30)); g = np.random.RandomState(5).rand(h//5, w//5).astype('float32'); a[..., :3] = (a[..., :3]*(.86+.28*cv2.resize(g, (w, h)))[..., None]).clip(0, 255)
    a[:, int(w*.075):int(w*.09), :3] = a[:, int(w*.075):int(w*.09), :3]//2; b = caixa(w+w//26, h, w//22, (240, 230, 206)); b[int(h*.015)::max(3, w//110), w:, :3] = (206, 192, 164); b[:, :w] = colar(b[:, :w].copy(), a, w/2, h/2)
    for y, s_, l in ((.36, 'BÍBLIA', .62), (.50, 'SAGRADA', .40)): colar(b, titulo(s_, int(w*l), int(h*(.13 if l > .5 else .065)), (228, 188, 104), 4, .5), w*.54, h*y)
    f = np.int32([[w*.70, h*.985], [w*.76, h*.985], [w*.76, h*1.10], [w*.73, h*1.075], [w*.70, h*1.10]]); c = np.zeros((int(h*1.11), b.shape[1], 4), 'uint8'); cv2.fillPoly(c, [f], (*VERMELHO, 255), cv2.LINE_AA); c[:h] = colar(c[:h].copy(), b, b.shape[1]/2, h/2); return c

# ---------- 1. RELÓGIO: gancho (0 – 5,1) ----------
def c1():
    rel, dx, dy = relogio(400); hh, mm = ponteiro(230, 13), ponteiro(345, 9); cx, cy = 540, 1160
    ang = lambda t: 2600*sai(t/3.4, 2)+t*34      # dispara e desacelera
    orb = lambda t, f: math.radians(-150+t*105+f)
    folhas = [C(sombra(colar(rasgado(210, 180, PAPEL, 20+i, 4), titulo(str(7+i*3), 100, 110, seed=i, gasto=.4), 90, 110), 6, 10, 12, .45), kf((i*.13, 540+(i % 3-1)*90), (i*.13+1.5, (-250 if i % 2 else 1330), sai)), kf((i*.13, 1090), (i*.13+1.5, 120+i*215, sai)), .55+.05*i, rot=lambda t, i=i: t*(170 if i % 2 else -150)+i*40, ini=.02+i*.13, fim=i*.13+1.9) for i in range(8)]
    L = [C(raios((196, 22, 52), (150, 4, 38)), 540, 1090, 3, rot=lambda t: t*9, foco=False),
         C(sombra(disco(80, DOURADO), 6, 10, 14, .4), lambda t: 540+490*math.cos(orb(t, 0)), lambda t: 1000+760*math.sin(orb(t, 0)), 1.8, ini=.9), C(sombra(lua(170), 6, 10, 14, .4), lambda t: 540+490*math.cos(orb(t, 180)), lambda t: 1000+760*math.sin(orb(t, 180)), 1.8, ini=.9),
         T('SEM TEMPO?', 1000, 360, 540, 245, .06, 1.95, 700, 1.7, (246, 234, 212), 5), M('as mesmas', 200, 420, 125, 2.12, .4), T('24', 900, 640, 540, 590, 2.62, de=900, d=1.6, c=(246, 234, 212), seed=9),
         C(rel, cx-dx, cy-dy, 1, tremor=.1), C(hh, cx, cy, 1, rot=lambda t: ang(t)/6), C(mm, cx, cy, 1, rot=ang),
         *folhas, T('HORAS', 860, 330, 540, 1690, 3.2, de=600, d=.92, c=(30, 26, 24), seed=12)]
    imp = lambda t, t0: 14*math.exp(-(t-t0)*9)*math.sin((t-t0)*60) if t > t0 else 0
    def cam(t):
        z = kf((0, .72), (.55, 0, sai), (4.55, .07, lim), (5.2, .74, entra))(t); return (imp(t, .28)+imp(t, 2.95), 0+imp(t, 2.95)*1.4+imp(t, 3.5)+kf((4.5, 0), (5.2, 90))(t), z, kf((0, -14), (.6, 0, sai))(t))
    return Cena(L, cam, 1., 6)

# ---------- 2. ANTES x HOJE (4,8 – 10,5) ----------
def c2():
    X = 1500; hoje = rgba((116, 126, 142), 2700, 1900, 14); hoje = sombra(np.dstack([hoje[..., :3], rasgado(2700, 1900, seed=15, amp=14)[..., 3]]), -14, 0, 24, .5)
    n = [sombra(recorte(largura(nuvem(f'img/n{i}.png'), w), 7, (250, 248, 240)), 5, 9, 12, .25) for i, w in ((1, 430), (2, 360), (4, 1300))]
    mao = sombra(recorte(maos(800), 12), 14, 16, 24, .45); mao2 = sombra(recorte(cor(maos(760), .15, .72), 12, (190, 194, 200)), 14, 16, 24, .45)
    itens = [('trabalho', 300, 760, 8.42, -7), ('estudo', 760, 850, 8.62, 5), ('trânsito', 340, 1010, 8.82, 4), ('série', 770, 1090, 9.0, -6), ('feed', 330, 1250, 9.16, -5), ('grupo do zap', 720, 1330, 9.32, 6), ('só mais 5 min', 450, 1500, 9.5, -3)]
    L = [C(degrade((244, 196, 104), (250, 232, 190)), 540, 960, 5, foco=False), C(raios((255, 226, 150), (246, 198, 104), 11), 540, 1000, 4.5, rot=lambda t: t*5, alfa=.55, foco=False),
         C(n[0], kf((5, 170), (9, 120), e=lim), 720, 3.2), C(n[1], kf((5, 930), (9, 980), e=lim), 800, 3), T('ANTES', 900, 480, 540, 420, 5.42, seed=17), C(brilho(620, (255, 244, 205), .9), 540, 1050, 1.5, modo='luz', alfa=lambda t: .6+.15*math.sin(t*3)),
         C(mao, 540, kf((4.9, 2300), (5.5, 1130, mola)), 1.05, tremor=.08), C(n[2], 540, kf((4.9, 2300), (5.4, 1640, sai)), .95), C(digitado('tempo pra conversar com Deus', 6.25, 7.85, 46), 540, 1735, .9, rot=-1.5, ini=6.1),
         C(hoje, X/1.35+930, 960, 1.35), T('HOJE', 880, 480, X/1.25+540, 390, 8.24, de=700, d=1.25, c=(28, 28, 34), seed=18), C(mao2, X/1.1+540, 1210, 1.1, foco=False)]
    for i, (s, x, y, t0, r) in enumerate(itens): L.append(C(nota(s, 62, seed=30+i), X+x, kf((t0, y-900), (t0+.2, y, sai)), 1, rot=kf((t0, r*5), (t0+.22, r, sai)), ini=t0))
    carimbo = colar(rasgado(300, 960, (250, 246, 236), 77, 7), titulo('NUNCA SOBRA', 860, 220, seed=19), 480, 150); L.append(C(sombra(carimbo, 6, 10, 10, .35), X/.95+540, 1170, .95, rot=-6, ini=9.42, esc=kf((9.42, 2.6), (9.6, 1, entra)), alfa=kf((9.42, 0), (9.52, 1)), foco=False))
    return Cena(L, kf((4.8, (0, 0, -.4, 0)), (5.5, (0, 0, 0, 0), sai), (8.0, (10, 0, .05, 0), lim), (8.45, (X, 0, 0, 0), lambda k: entrasai(k, 3)), (9.6, (X, 0, .02, 0), lim), (9.68, (X+12, 16, .05, .8), lim), (10.7, (X, 0, .07, 0), lim)), 1.05, 7)

# ---------- 3. CELULAR (10,45 – 18,2) ----------
def c3():
    base = telefone(); SW, SH = 584, 1240; mask = caixa(SW, SH, 54, (255, 255, 255))[..., 3]; ft = lambda s, n, c: texto(s, n, c, INTER)
    msgs = [('oi, sumido(a)!', 0, 11.3), ('kkkkk', 1, 11.55), ('viu o que postaram?', 0, 11.82), ('manda o link', 1, 12.35), ('3 áudios novos', 0, 12.55), ('já respondo todos', 1, 12.75), ('+27 mensagens', 0, 12.95)]
    bal = []
    for s, eu, t0 in msgs: x = aparar(ft(s, 38, (255, 255, 255) if eu else (30, 30, 36))); b = caixa(x.shape[1]+56, 84, 34, VERMELHO if eu else (232, 228, 220)); bal.append((colar(b, x, b.shape[1]/2, 42), eu, t0))
    qs = [cv2.resize(I(f'img/{n}.jpg'), (SW, 700), interpolation=cv2.INTER_AREA) if 0 else largura(I(f'img/{n}.jpg'), SW) for n in ('bebem', 'barco', 'jardim', 'berceuse', 'bebem')]
    tri = np.zeros((170, 170, 4), 'uint8'); cv2.circle(tri, (85, 85), 80, (255, 255, 255, 225), -1, cv2.LINE_AA); cv2.fillPoly(tri, [np.int32([[62, 45], [62, 125], [130, 85]])], (*VERMELHO, 255), cv2.LINE_AA)
    tira = np.vstack([np.vstack([colar(q[:430].copy(), tri, SW/2, 215), rgba((24, 24, 30), 26, SW, tex=False)]) for q in qs+qs]); cap = cv2.imread(os.path.join(P, 'img/vg.jpg')); vg = largura(I('img/vg.jpg'), SW)[60:640]
    perfil = rgba((250, 248, 244), SH, SW, 3, False); perfil[150:150+len(vg)] = vg; perfil = colar(perfil, ft('alguém que você', 42, PRETO), SW/2, 85); perfil = colar(perfil, ft('nunca viu na vida', 42, VERMELHO), SW/2, 1070)
    def tela(t):
        s = np.empty((SH, SW, 4), 'uint8'); s[..., 3] = 255
        if t < 13.38:
            s[..., :3] = (208, 218, 214); cv2.rectangle(s, (0, 0), (SW, 120), (44, 66, 72, 255), -1); colar(s, ft('Mensagens', 44, (255, 255, 255)), 170, 74)
            for i, (b, eu, t0) in enumerate(bal):
                if t > t0: k = mola((t-t0)/.2); colar(s, b, (SW-24-b.shape[1]/2) if eu else 24+b.shape[1]/2, 205+i*138+(1-k)*60, lim((t-t0)/.1))
        elif t < 15.0: o = int(sum(456*entrasai((t-a)/.3) for a in (13.75, 14.1, 14.4, 14.7))); s[:] = tira[o:o+SH]
        else:
            s[:] = perfil; n = int(12000*sai((t-15.2)/1.8, 2)); colar(s, ft(f'{n:,}'.replace(',', '.')+' curtidas', 40, (60, 60, 66)), SW/2, 800); colar(s, ft('seguindo', 38, (255, 255, 255)), SW/2, 2000)
            k = 1+.18*math.sin(max(0, t-15.2)*11); colar(s, largura(cor_, int(170*k)), SW/2, 925)
        a = base.copy(); s[..., 3] = mask; colar(a, s, 320, 665); cv2.ellipse(a, (320, 74), (62, 15), 0, 0, 360, (18, 18, 22, 255), -1, cv2.LINE_AA); return sombra_tel(a)
    cor_ = coracao(170); somb = sombra(base, 20, 30, 34, .5)
    def sombra_tel(a): b = somb.copy(); return colar(b, a, b.shape[1]/2, b.shape[0]/2)
    fig = [(sombra(recorte(largura(aparar(I(f'rec/{n}.png')), w), 11), 10, 14, 18, .45), x0, x1, y, t0, r) for n, w, x0, x1, y, t0, r in (('dama', 400, 1500, 900, 1010, 15.3, 7), ('berceuse', 520, -450, 190, 1500, 15.62, -6))]
    lista = [('mensagens', 16.62), ('vídeos', 16.82), ('estranhos', 17.02), ('Deus', None)]
    def bilhete(t):
        a = rasgado(640, 700, PAPEL, 12, 7); x = titulo('TEMPO PRA:', 400, 110, PRETO, 4, .5); colar(a, x, 350, 105)
        for i, (s, tt) in enumerate(lista):
            y = 235+i*100; cv2.rectangle(a, (100, y-28), (156, y+28), (50, 40, 36, 255), 5, cv2.LINE_AA); w = texto(s, 66, VERMELHO if tt is None else PRETO); colar(a, w, 160+w.shape[1]/2, y+2)
            if tt and t > tt: k = lim((t-tt)/.13); p = np.array([[100, y-8], [126, y+20], [182, y-52]]); q = lim(k*2); cv2.line(a, tuple(map(int, p[0])), tuple(map(int, p[0]+(p[1]-p[0])*q)), (*VERMELHO, 255), 11, cv2.LINE_AA); k > .5 and cv2.line(a, tuple(map(int, p[1])), tuple(map(int, p[1]+(p[2]-p[1])*(k*2-1))), (*VERMELHO, 255), 11, cv2.LINE_AA)
        if t > 17.3: cv2.ellipse(a, (240, 536), (205, 56), -3, -100, -100+375*suave((t-17.3)/.35), (*VERMELHO, 255), 8, cv2.LINE_AA)
        return sombra(a, 12, 18, 22, .55)
    cs = [C(largura(cor_, w), lambda t, x=x, t0=t0: x+40*math.sin((t-t0)*3+x), lambda t, t0=t0: 1750-(t-t0)*850, .8+.1*(i % 3), ini=t0, fim=t0+2.2, rot=(-1)**i*12) for i, (x, t0, w) in enumerate(((160, 15.25, 110), (900, 15.4, 150), (300, 15.65, 90), (980, 15.85, 120), (90, 16.05, 140), (820, 16.2, 100)))]
    L = [C(degrade((128, 196, 192), (182, 222, 212)), 540, 960, 5, foco=False), C(raios((170, 216, 208), (134, 198, 194), 16), 540, 1100, 4, rot=lambda t: -t*6, alfa=.7, foco=False), M('você encontra', 190, 420, 120, 10.62, .55, c=PRETO), T('TEMPO', 900, 400, 540, 420, 11.16, 11.9, seed=22),
         T('MENSAGENS', 1000, 400, 540, 420, 12.12, 13.2, seed=23), T('VÍDEOS', 940, 420, 540, 420, 13.4, 14.8, seed=24), T('A VIDA ALHEIA', 1010, 400, 540, 420, 15.1, seed=25),
         C(tela, 540, kf((10.45, 1350), (11.0, 1290, sai), (16.3, 1270, lim)), 1.05, rot=kf((10.45, 6), (11.1, -3, sai), (13.4, -2), (13.6, 3), (15.0, 3), (15.25, -2)), tremor=.1)]
    L += [C(a, kf((t0, x0), (t0+.4, x1, mola)), y, .98, rot=kf((t0, r*4), (t0+.4, r, mola)), ini=t0, tremor=.12, seed=i) for i, (a, x0, x1, y, t0, r) in enumerate(fig)]+cs
    L.append(C(bilhete, 540, kf((16.28, 2500), (16.7, 1290, mola)), .92, rot=kf((16.28, -12), (16.7, -3, mola)), ini=16.28))
    return Cena(L, kf((10.4, (0, 0, .12, 0)), (11.1, (0, 0, 0, 0), sai), (17.3, (0, 10, .06, 0), lim), (18.4, (0, 90, .14, 0), suave)), 1.03, 7)

# ---------- 4. PORTA DO QUARTO (17,8 – 24,6) ----------
def c4():
    q = I('img/quarto.jpg'); q = largura(q, 2650); q = np.dstack([(q[..., :3]*tex_papel(q.shape[0], q.shape[1], 5)[..., None]).clip(0, 255).astype('uint8'), q[..., 3]])
    p = porta(1130, 2120); placa = rasgado(330, 660, PAPEL, 44, 6); colar(placa, texto('não perturbe:', 58), 330, 95); colar(placa, texto('conversando', 70, VERMELHO), 330, 180); colar(placa, texto('com Deus', 70, VERMELHO), 330, 252); placa = sombra(placa, 8, 14, 16, .5)
    def folha_porta(t): return girada(p, kf((19.2, 84), (20.02, 0, lambda k: k**2.2))(t))
    j = largura(I('img/janela.jpg'), 1420); j = np.dstack([(j[..., :3]*tex_papel(j.shape[0], 1420, 6)[..., None]*1.06).clip(0, 255).astype('uint8'), j[..., 3]])
    rel = ponteiro(150, 9, (246, 234, 212)); fx = np.zeros((1900, 1300, 4), 'uint8'); fx[..., :3] = (190, 215, 255); m = np.zeros((1900, 1300), 'uint8'); cv2.fillPoly(m, [np.int32([[60, 60], [420, 60], [1150, 1850], [420, 1850]])], 255); fx[..., 3] = (cv2.GaussianBlur(m, (0, 0), 34)*np.linspace(.6, .1, 1900)[:, None]).astype('uint8')
    cr = [C(rel, x, y, 1.6, rot=lambda t, v=v: t*v, alfa=kf((21.3, 0), (21.8, .5), (23.2, .5), (23.8, .0)), esc=e, ini=21.2, foco=False) for x, y, v, e in ((210, 520, 500, 1), (900, 420, -380, .8), (880, 1000, 650, .55))]
    L = [C(j, 560, 1000, 1.7, ini=20.3, foco=False), C(fx, 520, 960, 1.5, modo='luz', alfa=lambda t: kf((21, 0), (22, .75))(t)*(1+.08*math.sin(t*2.3)), ini=20.9), *cr,
         T('SEM HORA', 960, 430, 540, 1560, 22.05, 23.36, seed=52, d=1.4, c=(246, 234, 212)), M('conversando com', 190, 470, 1240, 22.88, .6, d=1.4), T('DEUS', 860, 500, 540, 1580, 23.62, seed=53, d=1.35),
         C(q, 660, 960, 1.75, fim=20.05, foco=False), C(brilho(900, (255, 214, 130), .5), 700, 700, 1.6, modo='luz', fim=20.05), M('Mas...', 210, 280, 210, 18.08, .3, 20.05, (255, 248, 232)), T('LEMBRA?', 980, 480, 540, 480, 18.55, seed=51, fim_=0) if 0 else C(titulo('LEMBRA?', 980, 480, VERMELHO, 51), 540, lambda t: 500+(1-mola((t-18.52)/.42))*1200, 1.5, ini=18.52, fim=20.05, foco=False),
         C(folha_porta, 540, 960, .8, ini=19.2, foco=False), C(placa, 540, kf((20.28, -400), (20.55, 760, mola)), .8, rot=lambda t: 3+7*math.exp(-(t-20.5)*4)*math.sin((t-20.5)*14) if t > 20.5 else 3, ini=20.28, foco=False)]
    imp = lambda t, t0: 22*math.exp(-(t-t0)*10)*math.sin((t-t0)*55) if t > t0 else 0
    cam = kf((17.7, (-60, 0, 0, 0)), (19.3, (20, 0, .06, 0), lim), (21.0, (0, 0, .06, 0), lim), (21.62, (0, 0, .74, 0), entra), (24.8, (0, -20, .86, 0), lim))
    return Cena(L, lambda t: tuple(a+b for a, b in zip(cam(t), (imp(t, 20.02), imp(t, 20.02)*.6, 0, 0))), 1.3, 5)
def c4b():   # depois de atravessar a porta: mesma arte com câmera própria
    c = c4(); L = [x for x in c.camadas if x.ini >= 20.3 or x.ini in (21.2,)]; L = [x for x in L if x.ini != 20.28]
    return Cena(L, kf((21.0, (0, 60, -.5, 0)), (21.9, (0, 0, 0, 0), sai), (24.9, (-30, 0, .14, .6), lim)), 1.3, 5)

# ---------- 5. BALANÇA (24,3 – 31,9) ----------
def c5():
    b = I('rec/balanca.png'); s = b.shape[1]/460; k = 3.15; cut = lambda x0, y0, x1, y1: b[int(y0*s):int(y1*s), int(x0*s):int(x1*s)].copy()
    esq, dir_, viga = cut(72, 98, 197, 306), cut(262, 98, 392, 306), cut(124, 80, 341, 103); base = b.copy(); base[int(104*s):int(284*s), :int(214*s)] = 0; base[int(104*s):int(284*s), int(249*s):] = 0; base[:int(104*s), :int(219*s)] = 0; base[:int(104*s), int(244*s):] = 0; base[int(284*s):, :int(187*s)] = 0; base[int(284*s):, int(276*s):] = 0; base = maior_pedaco(base)[int(28*s):int(322*s), int(182*s):int(282*s)]
    dir_[int((284-98)*s):, :int((275.5-262)*s)] = 0; R_ = lambda a, w: sombra(recorte(largura(cor(a, 1.15, 1.12), int(w*k)), 7), 8, 12, 16, .35)
    esq[int((284-98)*s):, int((187-72)*s):] = 0; viga = maior_pedaco(viga); y_ = int((288-28)*s); base[:y_, :int((206-182)*s)] = 0; base[:y_, int((257-182)*s):] = 0; base = maior_pedaco(base)
    esq, dir_, viga, base = R_(esq, 125), R_(dir_, 130), R_(viga, 217), R_(base, 100); px, py = 540, 930; L_ = 95*k
    th = lambda t: math.radians(kf((24, 0), (28.5, 0), (29.9, 15, lambda q: mola(q, 2.2)), (31.6, 15.5))(t)+1.3*math.sin(t*2.1)*(1-lim((t-28.3)/.4)))
    e_ = lambda t: (px-L_*math.cos(th(t)), py+L_*math.sin(th(t))); d_ = lambda t: (px+L_*math.cos(th(t)), py-L_*math.sin(th(t)))
    cel = telefone(300, 600); colar(cel, caixa(262, 550, 26, (94, 170, 176)), 150, 300); colar(cel, largura(coracao(170), 170), 150, 250); colar(cel, texto('99+', 70, (255, 255, 255), INTER), 150, 400); cel = sombra(recorte(largura(cel, 165), 7), 6, 9, 12, .4)
    bib = sombra(recorte(largura(biblia(760), 235), 8), 6, 9, 12, .4); oy = (306-98)/2*k; ox1 = (72+197)/2-136; ox2 = (262+392)/2-327
    risco = np.zeros((420, 1040, 4), 'uint8'); cv2.polylines(risco, [np.int32([[40, 250], [980, 120], [70, 330], [1000, 210], [60, 400], [960, 300]])], False, (*PRETO, 255), 24, cv2.LINE_AA)
    cai = lambda t: entra((t-27.86)/.5, 2)
    L = [C(degrade((236, 222, 192), (222, 204, 168)), 540, 960, 5, foco=False), C(raios((244, 232, 206), (228, 212, 178), 12), 540, 1000, 4, rot=lambda t: t*4, alfa=.8, foco=False), M('talvez não seja', 175, 440, 110, 24.72, .8, 27.9, PRETO, 1.8), C(titulo('TEMPO', 900, 440, VERMELHO, 61), 540, lambda t: 460+(1-mola((t-26.22)/.42))*700+cai(t)*1900, 1.7, rot=lambda t: cai(t)*38, ini=26.22, fim=28.5, foco=False),
         C(risco, 540, lambda t: 460+cai(t)*1900, 1.65, rot=lambda t: cai(t)*38, ini=27.0, fim=28.5, escreve=kf((27.05, 0), (27.55, 1, lim)), foco=False), M('é a', 190, 250, 130, 28.2, .25, c=PRETO), T('PRIORIDADE', 1010, 440, 540, 460, 28.45, seed=62, d=1.7),
         C(viga, px, py, 1.02, rot=lambda t: -math.degrees(th(t))), C(base, 540, 930+(28+294/2-91)*k, 1.01),
         C(cel, lambda t: e_(t)[0]+ox1*k, lambda t: e_(t)[1]+oy+150+kf((25.0, -1500), (25.45, 0, sai))(t), 1.005), C(esq, lambda t: e_(t)[0]+ox1*k, lambda t: e_(t)[1]+oy+12*k-14, 1),
         C(brilho(430, (255, 236, 170), .95), lambda t: d_(t)[0], lambda t: d_(t)[1]+oy+100, 1.004, modo='mult', alfa=0), C(bib, lambda t: d_(t)[0]+ox2*k, lambda t: d_(t)[1]+oy+118+kf((25.3, -1500), (25.75, 0, sai))(t), 1.005), C(dir_, lambda t: d_(t)[0]+ox2*k, lambda t: d_(t)[1]+oy+12*k-14, 1),
         C(nota('celular', 58, seed=63), lambda t: e_(t)[0], lambda t: e_(t)[1]+oy*2+100, .97, rot=-4, ini=29.5, esc=kf((29.5, .3), (29.75, 1, mola))), C(nota('Deus', 64, VERMELHO, seed=64), lambda t: d_(t)[0], lambda t: d_(t)[1]+oy*2+100, .97, rot=4, ini=31.05, esc=kf((31.05, .3), (31.25, 1, mola)))]
    return Cena(L, kf((24.2, (0, 0, .2, 0)), (25.0, (0, 0, 0, 0), sai), (31.2, (0, 0, .05, 0), lim), (32.0, (200, -200, .5, 0), entra)), 1., 6)

# ---------- 6. DEIXE O CELULAR (31,5 – 36) ----------
def c6():
    r = np.random.RandomState(8); w = np.vstack([rgba(tuple(int(v*f) for v in (92, 62, 50)), 300, 1700, 70+i)*np.uint8([1]) for i, f in enumerate((1, .9, 1.06, .95, 1.02, .9, 1.05, .97))]).astype('float32')
    w[..., :3] *= (1+.22*(cv2.resize(r.rand(500, 6).astype('float32'), (1700, w.shape[0]), interpolation=cv2.INTER_CUBIC)-.5))[..., None]
    for i in range(1, 8): w[i*300-4:i*300+3, :, :3] *= .4
    w = w.clip(0, 255).astype('uint8'); bib = sombra(recorte(biblia(760), 14), 22, 30, 34, .6); ft = lambda s, n, c: texto(s, n, c, INTER)
    cel = telefone(560, 1150); tl = degrade((44, 92, 120), (24, 44, 78), 1070, 510, 3); tl[..., 3] = caixa(510, 1070, 46, (0, 0, 0))[..., 3]; colar(tl, ft('23:47', 128, (255, 255, 255)), 255, 190)
    for i, s in enumerate(('27 mensagens', '12 vídeos novos', '1 nova curtida')): c_ = caixa(440, 112, 26, (226, 232, 236)); colar(c_, ft(s, 38, (30, 34, 40)), 220, 58); colar(tl, c_, 255, 440+i*140)
    des = cel.copy(); colar(des, caixa(510, 1070, 46, (12, 13, 17)), 280, 575); colar(cel, tl, 280, 575); cel, des = [sombra(recorte(a, 9), 20, 28, 30, .6) for a in (cel, des)]
    x = kf((34.42, 540), (35.12, -620, lambda k: entrasai(k, 3))); y = kf((34.42, 1290), (35.12, 1450)); g = kf((31.7, 5), (34.42, 7, lim), (35.12, -46)); vib = lambda t: 5*math.sin(t*120)*(1 if (t % .9) < .28 and t < 34 else 0)
    L = [C(w, 540, 960, 1.3, foco=False), M('antes de dormir', 210, 480, 560, 32.42, .75, d=1.2), T('HOJE', 900, 390, 540, 285, 31.68, seed=71, d=1.25, c=(246, 234, 212)), C(bib, 540, 1300, 1.05, rot=-4),
         C(brilho(760, (255, 224, 150), .85), 540, 1230, 1.02, modo='luz', alfa=kf((34.7, 0), (35.3, 1)), ini=34.6), C(cel, lambda t: x(t)+vib(t), y, 1, rot=g, fim=34.2), C(des, x, y, 1, rot=g, ini=34.2, fim=35.3)]
    return Cena(L, kf((31.4, (0, 0, -.35, 0)), (32.1, (0, 0, 0, 0), sai), (35.2, (0, 20, .05, 0), lim), (36.0, (0, 260, .6, 0), entra)), 1., 5)

# ---------- 7. MELHOR AMIGO (35,5 – fim) ----------
def c7():
    pw, ph = 560, 1090; px, py = 430, 1290; p = porta(pw, ph); men = sombra(recorte(cor(menina(700), 1.1, 1.12), 11), 12, 14, 20, .5)
    ab = lambda t: kf((35.6, 6), (36.4, 38, suave), (39.4, 52, lim), (40.0, 74, sai))(t); lz = lambda t: math.sin(math.radians(ab(t)))
    parede = degrade((30, 38, 74), (48, 58, 100), 2700, 1700, 12)
    for x_ in range(0, 1700, 130): parede[:, x_:x_+5, :3] = parede[:, x_:x_+5, :3]*.86
    chao = sombra(rgba((84, 60, 66), 700, 1900, 13), 0, -8, 14, .4); marco = sombra(rgba((214, 196, 166), ph+90, pw+110, 14), 8, 10, 18, .5); luz = degrade((255, 250, 226), (255, 214, 128), ph, pw, 15)
    tap = np.zeros((760, 1500, 4), 'uint8'); tap[..., :3] = (255, 224, 150); m = np.zeros((760, 1500), 'uint8'); cv2.fillPoly(m, [np.int32([[480, 30], [1000, 30], [1440, 740], [60, 740]])], 255); tap[..., 3] = (cv2.GaussianBlur(m, (0, 0), 18)*np.linspace(.85, .15, 760)[:, None]).astype('uint8')
    ra = raios((255, 232, 170), (0, 0, 0), 9, 2700); y, x = np.mgrid[-1350:1350, -1350:1350]; ra[..., 3] = (np.clip(1-np.hypot(x, y)/1250, 0, 1)**1.3*150*(ra[..., 0] > 120)).astype('uint8'); ra[..., :3] = (255, 232, 170); ra = cv2.GaussianBlur(ra, (0, 0), 5)
    L = [C(parede, 540, 960, 1.6, foco=False), C(ra, px, py-120, 1.55, modo='luz', rot=lambda t: t*5, alfa=lambda t: .75*lz(t)*lim((t-35.7)/.8)+.25*lim((t-39.6)/.5), foco=False), C(chao, 540, 2110, 1.4), C(marco, px, py, 1.35, foco=False), C(luz, px, py+18, 1.33, foco=False), C(lambda t: girada(p, ab(t)), px, py+18, 1.32, foco=False),
         C(brilho(900, (255, 226, 150), .8), px+60, py, 1.3, modo='luz', alfa=lambda t: .85*lz(t)+.12*math.sin(t*2)), C(tap, px, py+ph/2+350, 1.25, modo='luz', alfa=lz), C(men, 850, 1520, 1.05, tremor=.06),
         M('volte a conversar', 200, 520, 250, 35.75, .9, 39.5, d=1.3), C(digitado('com quem você um dia', 36.75, 38.0, 54, 81), 540, 465, 1.1, rot=-1.5, ini=36.65, fim=39.55), C(digitado('já chamou de', 38.2, 39.2, 54, 82), 540, 610, 1.1, rot=1.2, ini=38.1, fim=39.55),
         T('MELHOR', 960, 290, 540, 235, 39.5, de=900, d=1.3, c=(246, 234, 212), seed=83), T('AMIGO', 960, 290, 540, 555, 39.8, de=900, d=1.25, c=(228, 34, 62), seed=84), C(digitado('hoje, antes de dormir.', 40.75, 41.55, 52, 85), 540, 1790, .95, rot=-1.5, ini=40.65)]
    imp = lambda t, t0: 12*math.exp(-(t-t0)*9)*math.sin((t-t0)*60) if t > t0 else 0; cam = kf((35.4, (0, 0, -.4, 0)), (36.3, (0, 0, 0, 0), sai), (42.6, (0, 0, .06, 0), lim))
    return Cena(L, lambda t: tuple(a+b for a, b in zip(cam(t), (0, imp(t, 40.05), 0, 0))), 1.2, 5)

_c = {}
def cena(i):
    if i not in _c: _c[i] = dict(a=c1, b=c2, c=c3, d=c4, e=c4b, f=c5, g=c6, h=c7)[i]()
    return _c[i]
def arvore():   # relógio gigante girando PARA TRÁS atravessa a tela (volta no tempo)
    if 'x' not in _c:
        a, _, _ = relogio(388); h, w = a.shape[:2]; y, x = np.mgrid[0:2400, 0:2400].astype('float32')
        src = I('rec/relogio.png'); cx, cy = 501, 898; R0 = 432; k = R0/1150
        d = cv2.remap(src, (x-1200)*k+cx, (y-1200)*k+cy, cv2.INTER_CUBIC); d[..., 3] = ((1150-np.hypot(x-1200, y-1200)).clip(0, 1)*255).astype('uint8')
        _c['x'] = C(sombra(d, 0, 18, 30, .5), kf((17.72, 2330), (18.5, -1260, lambda k: .5*k+.5*entrasai(k, 2))), 960, 1, fixa=True, rot=kf((17.72, 60), (18.5, -110), e=lim))
    return _c['x']
SEQ = [('a', 0, None, 0), ('b', 4.72, 'funde', .45), ('c', 10.3, 'sobe', .36), ('d', 17.72, 'arvore', .78), ('e', 21.35, 'funde', .3), ('f', 24.28, 'sobe', .38), ('g', 31.4, 'funde', .35), ('h', 35.4, 'funde', .5)]
def quadro(t):
    i = max(k for k, s in enumerate(SEQ) if t >= s[1]); n, t0, tr, d = SEQ[i]
    if not tr or t >= t0+d: return pinta(cena(n), t)
    a, k = cena(SEQ[i-1][0]), (t-t0)/d
    if tr == 'funde': k = suave(k); return pinta(a, t)*(1-k)+pinta(cena(n), t)*k
    if tr == 'sobe':
        k = int(H*(1-entrasai(k, 2))); q = pinta(a, t)
        if k < H:
            b = pinta(cena(n), t); q[k:] = b[:H-k]
            if k: q[max(0, k-40):k] *= np.linspace(1, .55, min(k, 40))[:, None, None]
        return q
    a_ = arvore(); xb = int(lim(a_.x(t)/W)*W); q = np.empty((H, W, 3), 'float32')
    if xb > 0: q[:, :xb] = pinta(a, t)[:, :xb]
    if xb < W: q[:, xb:] = pinta(cena(n), t)[:, xb:]
    _desenha(q, a_, t, (0, 0, 0, 0), 1, 0); return q
if __name__ == '__main__':
    if sys.argv[1] == 'folha': folha(quadro, [float(x) for x in sys.argv[3].split(',')], sys.argv[2], *(int(v) for v in sys.argv[4:]))
    else: render(__file__, float(sys.argv[4]) if len(sys.argv) > 4 else DUR, sys.argv[2], ini=float(sys.argv[3]) if len(sys.argv) > 3 else 0)
