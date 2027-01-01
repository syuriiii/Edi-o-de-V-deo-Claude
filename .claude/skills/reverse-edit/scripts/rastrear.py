"""Gruda o texto no cenário: segue um pedaço do fundo e devolve os pontos para o campo "segue" (estilo letreiro-seriado).
uso: rastrear.py video.mp4 inicio duracao --area x0,y0,x1,y1 [--em 0.0] [--recorte pessoa.webm] [--so-move]
  --area: pedaço do cenário atrás do texto (fração) · --em: segundo do VÍDEO PRONTO em que a cena começa · --recorte: ignora pontos em cima da pessoa
Saída: JSON com x,y (desvio em fração do quadro), s (escala) e r (graus). Se avisar que perdeu o fundo, use "anda" em vez de "segue"."""
import argparse, json, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("ini", type=float); ap.add_argument("dur", type=float)
ap.add_argument("--area", required=True); ap.add_argument("--em", type=float, default=0); ap.add_argument("--recorte"); ap.add_argument("--so-move", action="store_true"); a = ap.parse_args()
cap = cv2.VideoCapture(a.video); fps = cap.get(5); W, H = int(cap.get(3)), int(cap.get(4)); k = 960 / max(W, H); w, h = int(W*k), int(H*k)
cap.set(cv2.CAP_PROP_POS_FRAMES, round(a.ini * fps)); x0, y0, x1, y1 = map(float, a.area.split(","))
alfa = None
if a.recorte:
    import subprocess
    b = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-ss", str(a.ini), "-i", a.recorte, "-vf", f"alphaextract,scale={w}:{h},format=gray", "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(b) >= w*h: alfa = np.frombuffer(b[:w*h], np.uint8).reshape(h, w)
def novos(g, M):
    m = np.zeros((h, w), np.uint8); c = np.array([[x0*w, y0*h], [x1*w, y0*h], [x1*w, y1*h], [x0*w, y1*h]]); c = c @ M[:, :2].T + M[:, 2]
    cv2.fillConvexPoly(m, c.astype(np.int32), 255)
    if alfa is not None: m[cv2.dilate(alfa, np.ones((25, 25))) > 40] = 0
    p = cv2.goodFeaturesToTrack(g, 220, .006, 6, mask=m); return p
M = np.array([[1., 0, 0], [0, 1, 0]]); ok, q = cap.read(); g = cv2.cvtColor(cv2.resize(q, (w, h)), cv2.COLOR_BGR2GRAY); p = novos(g, M)
if p is None or len(p) < 8: raise SystemExit("fundo liso demais nessa área: escolha outra, ou use \"anda\"")
cx, cy = (x0+x1)/2*w, (y0+y1)/2*h; S = [(0, 0, 0, 1, 0)]; perdeu = 0
for i in range(1, round(a.dur * fps)):
    ok, q = cap.read()
    if not ok: break
    g2 = cv2.cvtColor(cv2.resize(q, (w, h)), cv2.COLOR_BGR2GRAY)
    p2, s1, _ = cv2.calcOpticalFlowPyrLK(g, g2, p, None, winSize=(25, 25), maxLevel=4); p0, s0, _ = cv2.calcOpticalFlowPyrLK(g2, g, p2, None, winSize=(25, 25), maxLevel=4)
    bom = (s1.ravel() == 1) & (s0.ravel() == 1) & (np.abs(p - p0).max(-1).ravel() < 1)
    T = cv2.estimateAffinePartial2D(p[bom], p2[bom], ransacReprojThreshold=1.5)[0] if bom.sum() >= 6 else None
    if T is None: perdeu += 1; T = np.array([[1., 0, 0], [0, 1, 0]])
    M = np.vstack([T, [0, 0, 1]])[:2] @ np.vstack([M, [0, 0, 1]]); g = g2; p = p2[bom]
    if i % 8 == 0 or len(p) < 40:
        n = novos(g, M); p = n if n is not None and len(n) >= 8 else p
    if len(p) < 6: perdeu += 1; break
    c = M[:, :2] @ [cx, cy] + M[:, 2]; S.append((i / fps, (c[0]-cx)/w, (c[1]-cy)/h, 1 if a.so_move else float(np.hypot(M[0, 0], M[1, 0])), 0 if a.so_move else float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))))
A = np.array(S); K = np.array([1, 2, 3, 2, 1]) / 9
if len(A) > 6: A[:, 1:] = np.stack([np.convolve(np.pad(A[:, j], 2, mode="edge"), K, "valid") for j in range(1, 5)], 1)
if perdeu: print(f"# aviso: perdeu o fundo em {perdeu} quadro(s); confira o resultado", flush=True)
print(json.dumps([{"t": round(a.em + t, 3), "x": round(x, 4), "y": round(y, 4), "s": round(s, 4), "r": round(r, 2)} for t, x, y, s, r in A[::2]] + ([] if len(A) % 2 else [{"t": round(a.em + A[-1][0], 3), "x": round(A[-1][1], 4), "y": round(A[-1][2], 4), "s": round(A[-1][3], 4), "r": round(A[-1][4], 2)}])))
