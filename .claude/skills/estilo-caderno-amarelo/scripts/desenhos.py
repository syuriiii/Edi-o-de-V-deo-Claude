"""Desenhos à mão (traço de caneta) usados dentro do círculo e atrás da pessoa. Coordenadas: círculo de raio 1, y para baixo.
python3 desenhos.py folha.png  -> folha com todos. Desenho novo = uma função que devolve a lista de traços.
Regra do usuário (30/12/2026): nada de diabinho, demônio, chifre, caveira ou boneco "do mal"."""
import sys, math, cv2, numpy as np
C = lambda x=0, y=0, r=1, a=0, b=360, ry=None, n=40: [(x + r * math.cos(math.radians(t)), y + (ry or r) * math.sin(math.radians(t))) for t in np.linspace(a, b, n)]
ARO = C(n=90)
def vazio(): return [ARO]
def globo(): return [ARO, [(-.62,-.78),(-.35,-.62),(-.05,-.72),(.1,-.55),(-.1,-.35),(-.28,-.15),(-.45,.02),(-.3,.2),(-.12,.38),(-.2,.65),(-.35,.85)], [(-.62,-.78),(-.72,-.45),(-.5,-.2),(-.45,.02)],
    [(.28,-.95),(.2,-.7),(.45,-.62),(.3,-.42),(.55,-.3),(.8,-.42),(.9,-.4)], [(.35,.05),(.6,-.05),(.85,.1),(.75,.4),(.5,.6),(.35,.35),(.35,.05)]]
def relogio():
    s = [ARO, [(0,0),(.27,-.5)], [(0,0),(-.3,.62)], C(r=.05, n=8)]
    for i in range(12):
        a = math.radians(i * 30); r0 = .74 if i % 3 else .66; s.append([(r0 * math.sin(a), -r0 * math.cos(a)), (.86 * math.sin(a), -.86 * math.cos(a))])
    return s
def roda(): return [ARO, C(r=.9, n=60), C(r=.16, n=20)] + [[(.16 * math.cos(a), .16 * math.sin(a)), (.9 * math.cos(a + .05), .9 * math.sin(a + .05))] for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
def sorriso(): return [ARO, C(-.35, -.25, .09, n=14), C(.35, -.25, .09, n=14), C(0, .08, .55, 20, 160), [(-.58,.2),(-.48,.27),(-.42,.2)], [(.42,.2),(.48,.27),(.58,.2)]]
def basquete(): return [ARO, [(0,-1),(.03,0),(0,1)], [(-1,0),(0,.05),(1,0)], [(-.68,-.73),(-.33,-.3),(-.33,.3),(-.68,.73)], [(.68,-.73),(.33,-.3),(.33,.3),(.68,.73)]]
def urso(): return [ARO, C(-.78, -.82, .32, 100, 345), C(.78, -.82, .32, 195, 440), C(-.32, -.15, .09, n=14), C(.32, -.15, .09, n=14), C(0, .32, .36, ry=.28), C(0, .2, .11, ry=.07, n=16), [(0,.27),(0,.4),(-.14,.46)], [(0,.4),(.14,.46)]]
def pizza(): return [ARO, C(r=.84, n=70), [(0,0),(.1,-.83)], [(0,0),(.78,.3)], [(0,0),(-.5,.67)], [(0,0),(-.76,-.35)], C(.42,-.35,.12,n=16), C(.12,.45,.12,n=16), C(-.42,.15,.11,n=16), C(-.25,-.5,.12,n=16)]
def sol(): return [ARO, C(r=.32, n=30)] + [[(.44 * math.cos(a), .44 * math.sin(a)), (.68 * math.cos(a + .06), .68 * math.sin(a + .06))] for a in np.linspace(0, 2 * math.pi, 10)[:-1]] + [C(0,.02,.15,20,160,n=12), C(-.1,-.07,.03,n=8), C(.1,-.07,.03,n=8)]
def gato(): return [ARO, [(-.8,-.6),(-.78,-1.25),(-.3,-.95)], [(.3,-.95),(.78,-1.25),(.8,-.6)], C(-.35,-.12,.09,ry=.14,n=16), C(.35,-.12,.09,ry=.14,n=16), [(-.08,.18),(.08,.18),(0,.27),(-.08,.18)], [(-.24,.36),(-.1,.45),(0,.27),(.1,.45),(.24,.36)],
    [(-.5,.2),(-.95,.1)], [(-.5,.32),(-.95,.38)], [(.5,.2),(.95,.1)], [(.5,.32),(.95,.38)]]
def flor(): return [ARO, C(0,-.12,.16,n=20)] + [C(.34 * math.cos(a), -.12 + .34 * math.sin(a), .18, n=22) for a in np.linspace(-math.pi/2, 1.5 * math.pi, 7)[:-1]] + [[(0,.42),(.03,.65),(0,.92)], [(.02,.72),(.25,.55),(.3,.68),(.02,.8)]]
def lampada(): return [ARO, C(0,-.18,.42,125,415,n=40), [(-.24,.17),(-.18,.4),(.18,.4),(.24,.17)], [(-.17,.5),(.17,.5)], [(-.11,.6),(.11,.6)], [(-.14,.15),(-.1,-.12),(0,-.02),(.1,-.12),(.14,.15)]]
def foguete(): return [ARO, [(0,-.78),(.24,-.4),(.24,.25),(-.24,.25),(-.24,-.4),(0,-.78)], C(0,-.22,.11,n=18), [(.24,0),(.46,.35),(.24,.25)], [(-.24,0),(-.46,.35),(-.24,.25)], [(-.12,.33),(-.06,.7),(0,.45),(.06,.7),(.12,.33)]]
def coracao(): return [ARO, [(0,.55),(-.5,.05),(-.52,-.3),(-.25,-.45),(0,-.2),(.25,-.45),(.52,-.3),(.5,.05),(0,.55)]]
def planeta(): return [C(r=.62, n=60), C(0, 0, 1.0, -35, 215, ry=.3, n=50), C(-.2,-.2,.1,n=14), C(.22,.2,.13,n=16), C(.12,-.35,.07,n=12)]
def alvo(): return [ARO, C(r=.66,n=60), C(r=.33,n=40), C(r=.07,n=12), [(0,0),(.9,-.9)], [(.75,-.75),(.78,-1.0)], [(.75,-.75),(1.0,-.78)]]
def moeda(): return [ARO, C(r=.84,n=70), [(.26,-.3),(0,-.42),(-.26,-.26),(-.18,-.06),(.16,.06),(.27,.26),(0,.42),(-.27,.3)], [(0,-.6),(0,.6)]]
def cerebro(): return [[(-.05,-.6),(-.35,-.7),(-.62,-.45),(-.8,-.1),(-.65,.3),(-.35,.55),(-.05,.5),(-.05,-.6)], [(.05,-.6),(.35,-.7),(.62,-.45),(.8,-.1),(.65,.3),(.35,.55),(.05,.5),(.05,-.6)], [(-.6,-.1),(-.4,-.2),(-.3,0),(-.15,-.1)], [(-.45,.25),(-.3,.2),(-.2,.3)], [(.6,-.1),(.4,-.2),(.3,0),(.15,-.1)], [(.45,.25),(.3,.2),(.2,.3)]]
_urso, _gato = urso, gato
cabe = lambda T: [[(x * .84, y * .84 + .12) for x, y in t] for t in T]  # cabeça menor para a orelha não bater na palavra de cima
def urso(): return cabe(_urso())
def gato(): return cabe(_gato())
LISTA = {k: f for k, f in list(globals().items()) if callable(f) and k not in ("C", "_urso", "_gato", "cabe") and getattr(f, "__module__", 0) == __name__ and k != "mascara"}
_c = {}
def mascara(nome, raio, esp, semente=0):
    """alfa (float 0..1) quadrada, centro no meio, com folga para orelhas; traço levemente irregular."""
    k = (nome, round(raio), esp)
    if k in _c: return _c[k]
    if nome not in LISTA: sys.exit(f"desenho não existe: {nome}. Tem: {', '.join(LISTA)}")
    ss = 3; L = int(raio * 2.7); im = np.zeros((L * ss, L * ss), np.uint8); rng = np.random.default_rng(len(nome) + semente)
    for i, t in enumerate(LISTA[nome]()):
        p = np.array(t, float)
        if len(p) <= 12 and len(p) > 2:  # curva suave (Catmull-Rom) nos traços soltos
            q = np.vstack([p[:1], p, p[-1:]]); o = []
            for j in range(1, len(q) - 2):
                a, b, c, d = q[j - 1:j + 3]
                for u in np.linspace(0, 1, 14): o.append(.5 * ((2*b) + (-a+c)*u + (2*a-5*b+4*c-d)*u*u + (-a+3*b-3*c+d)*u**3))
            p = np.array(o)
        if not (len(t) == 90): p = p + np.cumsum(rng.normal(0, .0022, p.shape), 0)  # mão tremendo; o aro fica limpo
        cv2.polylines(im, [np.round((p * raio + L / 2) * ss * 16).astype(np.int32)], False, 255, max(1, round(esp * ss * (1 if len(t) == 90 else rng.uniform(.8, 1.05)))), cv2.LINE_AA, 4)
    _c[k] = cv2.resize(im, (L, L), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return _c[k]
if __name__ == "__main__":
    ns = list(LISTA); f = []
    for n in ns:
        m = mascara(n, 100, 5); q = (np.array([24, 187, 254]) * (1 - m[..., None]) + 38 * m[..., None]).astype(np.uint8); cv2.putText(q, n, (6, 262), 0, .6, (0, 0, 160), 2); f.append(q)
    while len(f) % 6: f.append(f[0] * 0 + 255)
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(f[i:i + 6]) for i in range(0, len(f), 6)])); print(", ".join(ns))
