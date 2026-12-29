"""Sugere a cor do letreiro a partir da própria cena (estilo letreiro-seriado): miolo + contorno tirados da roupa, do objeto ou do cenário.
uso: paleta_cena.py video.mp4 inicio [fim] [--area x0,y0,x1,y1] [--onde x0,y0,x1,y1] [--folha saida.jpg]
  --area: pedaço do quadro de onde tirar a cor (fração, ex.: a blusa) · --onde: onde o texto vai ficar (mede o contraste contra esse fundo)
Imprime pares prontos ("cor","contorno") do melhor para o pior. A escolha final é olhando: prefira a cor de algo que a pessoa vê e reconhece."""
import argparse, colorsys, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("ini", type=float); ap.add_argument("fim", type=float, nargs="?")
ap.add_argument("--area", default="0,0,1,1"); ap.add_argument("--onde", default="0,0,1,1"); ap.add_argument("--folha"); a = ap.parse_args()
cap = cv2.VideoCapture(a.video); Q = []
for t in np.linspace(a.ini, a.fim or a.ini, 3 if a.fim else 1):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, q = cap.read()
    if ok: Q.append(q)
if not Q: raise SystemExit("não consegui ler esse trecho")
def corta(q, s): x0, y0, x1, y1 = map(float, s.split(",")); h, w = q.shape[:2]; return q[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]
px = np.concatenate([cv2.resize(corta(q, a.area), (160, 90), interpolation=cv2.INTER_AREA).reshape(-1, 3) for q in Q])[:, ::-1].astype(np.float32)
fundo = np.median(np.concatenate([corta(q, a.onde).reshape(-1, 3) for q in Q])[:, ::-1], 0)
hsv = cv2.cvtColor(px[None].astype(np.uint8), cv2.COLOR_RGB2HSV)[0].astype(int)
viva = (hsv[:, 1] > 75) & (hsv[:, 2] > 45); cores = []
if viva.sum() > 60:
    k = min(7, max(2, int(viva.sum() // 60))); cv2.setRNGSeed(1)
    _, lab, C = cv2.kmeans(px[viva], k, None, (3, 30, .5), 4, cv2.KMEANS_PP_CENTERS); lab = lab.ravel()
    for i in range(k):
        r, g, b = C[i] / 255; h, l, s = colorsys.rgb_to_hls(r, g, b)
        if s > .2 and all(min(abs(h - c[0]), 1 - abs(h - c[0])) > .04 or abs(l - c[1]) > .2 for c in cores): cores.append((h, l, s, (lab == i).mean() * viva.mean()))
cores.sort(key=lambda c: -c[3] ** .5 * c[2])
hexa = lambda h, l, s: "#%02X%02X%02X" % tuple(round(255 * v) for v in colorsys.hls_to_rgb(h, l, s))
def lum(c): v = [x / 255 for x in c]; v = [x / 12.92 if x <= .04 else ((x + .055) / 1.055) ** 2.4 for x in v]; return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
rgb = lambda x: tuple(int(x[i:i+2], 16) for i in (1, 3, 5)); con = lambda p, q: (max(lum(p), lum(q)) + .05) / (min(lum(p), lum(q)) + .05)
P = []; escuro = lum(fundo) < .18
for i, (h, l, s, _) in enumerate(cores[:5]):
    claro, forte = hexa(h, .66 if .08 < h < .5 else .7, max(s, .85)), hexa(h, .4 if .08 < h < .5 else .45, max(s, .8))
    P += [(claro if escuro else forte, "#FFFBF9" if not escuro or l < .8 else forte, "cor da cena + branco"), (forte, claro, "tom sobre tom")]
    for h2, l2, s2, _ in cores[:5]:
        if min(abs(h - h2), 1 - abs(h - h2)) > .07: P.append((claro, hexa(h2, .4, max(s2, .8)), "duas cores da cena")); P.append((forte, hexa(h2, .75, max(s2, .8)), "duas cores da cena"))
if not cores: P = [("#FFFFFF", None, "cena sem cor viva: branco sem contorno"), ("#E7D4BB", "#596B24", "neutro da referência")]
R = []
for m, c, por in P:
    dentro, fora = con(rgb(m), rgb(c) if c else fundo), con(rgb(c), fundo) if c else 9
    if dentro >= 1.9: R.append((min(dentro, 5) + .6 * min(max(fora, con(rgb(m), fundo)), 4) + (1 if "duas" in por else 0), m, c, por, dentro, fora))
R.sort(key=lambda r: -r[0]); vistos = []; R = [r for r in R if not ((r[1], r[2]) in vistos or vistos.append((r[1], r[2])))][:6]
print("cores vivas da cena:", " ".join(hexa(*c[:3]) for c in cores[:6]) or "nenhuma", "| fundo do texto: #%02X%02X%02X" % tuple(int(v) for v in fundo))
for _, m, c, por, d, f in R: print(f'"cor":"{m}"' + (f',"contorno":"{c}"' if c else "") + f"   {por} · miolo/contorno {d:.1f} · contorno/fundo {f:.1f}")
if a.folha:
    import os; from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(Q[len(Q)//2][:, :, ::-1]); im.thumbnail((960, 960)); T = Image.new("RGB", (im.width, im.height + 100 * ((len(R) + 1) // 2)), tuple(int(v) for v in fundo)); T.paste(im, (0, 0)); D = ImageDraw.Draw(T)
    F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../remotion/public/fonts/Cooper-900.ttf"), 58)
    for i, (_, m, c, *_r) in enumerate(R): D.text((20 + (i % 2) * im.width // 2, im.height + 14 + 100 * (i // 2)), f"{i+1} cor da cena", font=F, fill=m, stroke_width=5 if c else 0, stroke_fill=c or m)
    T.save(a.folha, quality=90); print("folha:", a.folha)
