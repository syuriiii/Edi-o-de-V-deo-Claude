#!/usr/bin/env python3
"""B-roll de internet: pesquisa em várias fontes, mostra, acha o segundo exato e entrega o trecho pronto.

  broll.py buscar P --id dinheiro --q "wolf of wall street money scene" --q "money aesthetic" [--fontes youtube,pinterest,dailymotion,gif,banco]
  broll.py plano  P plano.json              vários de uma vez: [{"id":"b1","fala":"...","q":["...","..."],"fontes":"youtube,pinterest"}]
  broll.py link   P --id b1 URL [URL...]    TikTok, reel, pin, YouTube, clipe: qualquer link que o yt-dlp aceite, ou .mp4 direto/arquivo
  broll.py frase  P --id b1 "you can't handle the truth" --filme "A Few Good Men" [--lingua pt]    acha a cena em HD e o segundo em que a frase é dita
  broll.py ver    P --id b1 1,4,7 [--de 40 --ate 50]   abre os candidatos por dentro: quadros com o tempo + cortes de cena
  broll.py pegar  P --id b1 4 --de 12.5 --dur 3 [--formato auto|cheia|metade|deitado|original] [--baixa] [--foco 0.5] [--som] [--nome b1a]
  broll.py montar P video.mp4 entradas.json --saida novo.mp4     a cena entra no meio da fala; áudio da pessoa copiado, duração igual
      [{"clipe":"b1","palavra":"dinheiro"}, {"clipe":"b2","t":7.4,"ate":10.0}]   clipe 1080x960 vira tela dividida (cena em cima, pessoa embaixo)

P = pasta do projeto (fora do repositório). Saída: P/broll/<nome>.mp4 (30 fps, sem áudio, sem barra preta) e P/broll/creditos.txt.
Link que pede login, idade ou "não sou robô" é pulado: use o próximo candidato. Não contorna bloqueio."""
import difflib, glob, hashlib, time, argparse, json, os, re, shutil, subprocess, sys, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor as TP
import cv2, numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
TAM = {"cheia": (1080, 1920), "metade": (1080, 960), "deitado": (1920, 1080)}
YT = ["yt-dlp", "--no-warnings", "-q", "--no-playlist", "--js-runtimes", "node", "--socket-timeout", "20", "--retries", "2"]


def sh(c, t=90):
    try: return subprocess.run(c, capture_output=True, timeout=t)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(c, 124, b"", b"demorou demais")


def http(u, t=25): return sh(["curl", "-sL", "-A", UA, "--max-time", str(t), u], t + 5).stdout


def motivo(e):
    e = e.decode("utf8", "ignore")
    for k, m in (("not a bot", "o site pediu login (robô)"), ("confirm your age", "vídeo com idade restrita"), ("429", "o site limitou os acessos"), ("ogin", "precisa de login"),
                 ("unavailable", "vídeo fora do ar"), ("rivate", "vídeo privado"), ("demorou", "demorou demais"), ("403", "o site recusou")):
        if k in e: return m
    return (re.findall(r"ERROR:.*", e) or ["falhou"])[-1][:120]


# ---------- pesquisa
def f_youtube(qs, n):
    def um(q):
        r = sh(YT + [f"ytsearch{n}:{q}", "--flat-playlist", "--print", "%(id)s\t%(duration)s\t%(channel)s\t%(title)s"]).stdout.decode()
        for l in r.splitlines():
            i, d, c, t = (l.split("\t") + [""] * 4)[:4]
            yield {"fonte": "youtube", "url": f"https://www.youtube.com/watch?v={i}", "capa": f"https://i.ytimg.com/vi/{i}/mqdefault.jpg", "dur": float(d) if re.match(r"^[\d.]+$", d) else 0, "autor": c, "titulo": t}
    return [x for q in qs for x in um(q)]


def f_dailymotion(qs, n):
    o = []
    for q in qs:
        try: L = json.loads(http("https://api.dailymotion.com/videos?" + urllib.parse.urlencode({"search": q, "limit": n, "fields": "url,title,duration,owner.screenname,thumbnail_360_url,available_formats,width,height"})))["list"]
        except Exception: continue
        o += [{"fonte": "dailymotion", "url": x["url"], "capa": x["thumbnail_360_url"], "dur": x["duration"], "autor": x.get("owner.screenname", ""), "titulo": x["title"], "alt": classe(x.get("width"), x.get("height")) if "hd720" in (x.get("available_formats") or []) else 480} for x in L]
    return o


def f_pinterest(qs, n):
    r = sh(["node", os.path.join(AQUI, "pinterest.js"), *qs], 60)
    try: R = json.loads(r.stdout)
    except Exception: print("  pinterest não respondeu:", r.stderr.decode()[-120:]); return []
    return [{"fonte": "pinterest", "url": x["mp4"], "capa": x["capa"], "dur": x["dur"], "autor": "Pinterest", "titulo": x["titulo"] or q, "alt": classe(x.get("w"), x.get("h"))} for q in qs for x in R.get(q, [])[:n]]


def f_gif(qs, n):
    o = []
    for q in qs:           # Tenor: melhor para cena de filme e reação
        h = http("https://tenor.com/search/" + urllib.parse.quote(re.sub(r"\s+", "-", q)) + "-gifs").decode("utf8", "ignore")
        L = list(dict.fromkeys(re.findall(r"media\d*\.tenor\.com/([\w-]{11})AAAA\w/([\w-]+)\.\w+", h)))[:n]
        o += [{"fonte": "gif", "url": f"https://media.tenor.com/{i}AAAPo/{s}.mp4", "capa": f"https://media.tenor.com/{i}AAAAM/{s}.gif", "dur": 0, "alt": 240, "autor": "Tenor", "titulo": s.replace("-", " ")} for i, s in L]
        if L: continue
        h = http("https://giphy.com/search/" + urllib.parse.quote(re.sub(r"\s+", "-", q))).decode("utf8", "ignore")
        ids = list(dict.fromkeys(re.findall(r"giphy\.com/media/(?:v1\.[^/\"]+/)?([A-Za-z0-9]{10,24})/", h)))[:n]
        o += [{"fonte": "gif", "url": f"https://media.giphy.com/media/{i}/giphy.mp4", "capa": f"https://media.giphy.com/media/{i}/200_s.gif", "dur": 0, "alt": 240, "autor": "Giphy", "titulo": q} for i in ids]
    return o


def f_banco(qs, n):
    o = []
    for q in qs:
        d = os.path.join(os.environ.get("TMPDIR", "/tmp"), f"banco_{os.getpid()}_{abs(hash(q))}")
        sh([sys.executable, os.path.join(AQUI, "../../estilo-tac/scripts/broll_stock.py"), "busca", d, q])
        try: L = json.load(open(d + "/itens.json"))[:n]
        except Exception: L = []
        o += [{"fonte": "banco", "url": x["mp4"], "capa": x["thumb"], "dur": 0, "autor": x["src"], "titulo": x["titulo"], "pagina": x["pagina"]} for x in L]
        shutil.rmtree(d, ignore_errors=True)
    return o


FONTES = {"youtube": f_youtube, "pinterest": f_pinterest, "dailymotion": f_dailymotion, "gif": f_gif, "banco": f_banco}


def pasta(P, i): d = os.path.join(P, "broll", "_" + i); os.makedirs(d, exist_ok=True); return d
def ler(P, i):
    try: return json.load(open(pasta(P, i) + "/candidatos.json"))
    except FileNotFoundError: return []


def imagem(dado, w, h):
    im = cv2.imdecode(np.frombuffer(dado, np.uint8), cv2.IMREAD_COLOR) if dado else None
    t = np.full((h, w, 3), 40, np.uint8)
    if im is None:   # GIF parado: o OpenCV pode não abrir
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], input=dado or b"", capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None
    if im is None: return t
    k = min(w / im.shape[1], h / im.shape[0]); im = cv2.resize(im, (max(1, int(im.shape[1] * k)), max(1, int(im.shape[0] * k))), interpolation=cv2.INTER_AREA)
    y, x = (h - im.shape[0]) // 2, (w - im.shape[1]) // 2; t[y:y + im.shape[0], x:x + im.shape[1]] = im
    return t


def escreve(t, s, x, y, k=.5, cor=(255, 255, 255)):
    s = s.encode("ascii", "ignore").decode()
    cv2.putText(t, s, (x, y), 0, k, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(t, s, (x, y), 0, k, cor, 1, cv2.LINE_AA)


def mosaico(T, col, saida):
    while len(T) % col: T.append(np.zeros_like(T[0]))
    cv2.imwrite(saida, np.vstack([np.hstack(T[i:i + col]) for i in range(0, len(T), col)]), [1, 82])


def folha(P, i, C):
    with TP(12) as ex: I = list(ex.map(lambda c: imagem(http(c["capa"], 12) if c.get("capa") else b"", 240, 200), C))
    for n, (c, t) in enumerate(zip(C, I), 1):
        escreve(t, f"{n}", 6, 26, .9, (80, 230, 255)); escreve(t, f"{c['fonte'][:9]} {int(c['dur'] // 60)}:{int(c['dur'] % 60):02d}" if c["dur"] else c["fonte"], 6, 192, .42)
        if c.get("alt"): escreve(t, f"{c['alt']}p", 186, 26, .5)
    s = pasta(P, i) + "/folha.jpg"; mosaico(I, 6, s); return s


def buscar(P, i, qs, fontes, n, baixa=False):
    fs = [f.strip() for f in fontes.split(",") if f.strip()]; ruim = [f for f in fs if f not in FONTES]
    if ruim: sys.exit(f"fonte desconhecida: {ruim}. Use: {', '.join(FONTES)} (TikTok e Instagram entram por link)")
    with TP(5) as ex: R = list(ex.map(lambda f: FONTES[f](qs, n), fs))
    C, vistos = ler(P, i), set(); vistos.update(c["url"] for c in C)
    for k in range(max(map(len, R), default=0)):       # intercala as fontes
        for r in R:
            if k < len(r) and r[k]["url"] not in vistos: vistos.add(r[k]["url"]); C.append(r[k])
    C = [c for c in C if c["dur"] <= 1500]   # filme inteiro, mix de horas
    if not baixa and "gif" not in fs:        # qualidade primeiro: abaixo de 540p nem aparece
        k = len(C); C = [c for c in C if not 0 < c.get("alt", 0) < 540]
        if k > len(C): print(f"[{i}] {k - len(C)} de baixa qualidade tirados da lista (--baixa mostra)")
    if not C: print(f"[{i}] nada encontrado; troque o termo (em inglês, dizendo o que a câmera vê)"); return
    json.dump(C, open(pasta(P, i) + "/candidatos.json", "w"), ensure_ascii=False, indent=1)
    print(f"[{i}] {len(C)} candidatos ({', '.join(f'{f} {len(r)}' for f, r in zip(fs, R))}) -> {folha(P, i, C)}")
    for k, c in enumerate(C, 1): print(f"  {k:2d} {c['fonte']:<11} {int(c['dur']):4d}s {c['titulo'][:70]} | {c['autor'][:24]}")


# ---------- download
def direto(u): return os.path.exists(u) or re.search(r"\.(mp4|webm|mov)(\?|$)", u)


def classe(w, h): w, h = w or 0, h or 0; return max(min(w, h), round(max(w, h) * 9 / 16))      # 1920x800 (cinema) conta como 1080p
def melhor(j): return max([classe(f.get("width"), f.get("height")) for f in j.get("formats") or [] if f.get("vcodec") != "none" and f.get("dynamic_range") in (None, "SDR")] or [0])


def info(c): return "info_" + hashlib.md5(c["url"].encode()).hexdigest()[:10] + ".json"


def baixar(c, d, nome, alta, de=0, dur=0):
    """devolve (arquivo, segundo em que o arquivo começa) ou (None, motivo)"""
    base = f"{d}/{nome}"
    for f in os.listdir(d):
        if f.startswith(nome + ".") and not f.endswith((".part", ".jpg", ".json")): return f"{d}/{f}", 0
    if os.path.exists(c["url"]): return c["url"], 0
    if direto(c["url"]):
        r = sh(["curl", "-sfL", "-A", UA, "--max-time", "120", "-o", base + ".mp4", c["url"]], 130)
        return (base + ".mp4", 0) if r.returncode == 0 else (None, "o arquivo não abriu")
    fmt = "bv*[dynamic_range=SDR][height<=1920][width<=1920]+ba/bv*[height<=1920][width<=1920]+ba/b" if alta else "bv*[height<=360]+ba/b[height<=360]/wv*+ba/w"
    longo = c.get("dur", 0) > (420 if alta else 1500)
    if longo and not alta: return None, "vídeo com mais de 25 min: procure um clipe da cena, ou use pegar com o tempo certo"
    op = ["-o", base + ".%(ext)s"]
    if alta and 0 < c.get("dur", 0) <= 300: fmt = "bv*[dynamic_range=SDR][protocol=https]+ba/bv*[dynamic_range=SDR]+ba/b"; op += ["-S", "res:2160,+size"]   # cena curta: até 4K, sem HDR
    if longo and re.search(r"youtu\.?be", c["url"]):     # trecho do YouTube vem quebrado: baixa inteiro, na versão mais leve em 1080p
        if c["dur"] > 1500: return None, "vídeo do YouTube com mais de 25 min: procure um clipe curto da cena"
        longo = False; fmt = "bv*[protocol=https]+ba/b"; op += ["-S", "res:1080,+size"]
    if longo: nome += f"_t{int(de * 10)}_{int(dur * 10)}"; base = f"{d}/{nome}"; op = ["-o", base + ".%(ext)s", "--download-sections", f"*{max(0, de - 2)}-{de + dur + 2}", "--force-keyframes-at-cuts"]
    inf = f"{d}/{info(c)}"; velho = os.path.exists(inf) and time.time() - os.path.getmtime(inf) < 4 * 3600     # já abriu antes: usa a mesma resposta do site
    r = sh(YT + ["-f", fmt, "--write-info-json", *op] + (["--load-info-json", inf] if velho else [c["url"]]), 240)
    A = [f for f in os.listdir(d) if f.startswith(nome + ".") and f.endswith((".mp4", ".webm", ".mkv", ".mov"))]
    if r.returncode or not A: return None, motivo(r.stderr)
    for f in os.listdir(d):
        if f.startswith(nome + ".") and f.endswith(".info.json"):
            j = json.load(open(f"{d}/{f}")); c["autor"] = j.get("uploader") or c.get("autor", ""); c["titulo"] = j.get("title") or c.get("titulo", ""); c["alt"] = melhor(j) or c.get("alt", 0); os.replace(f"{d}/{f}", inf)
    return f"{d}/{A[0]}", (max(0, de - 2) if longo else 0)


def quadros(v, w=160, fps=8, de=0, dur=None):
    h = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", v]).stdout)
    W, H = h["streams"][0]["width"], h["streams"][0]["height"]; hh = max(2, round(w * H / W / 2) * 2)
    c = ["ffmpeg", "-v", "error", "-ss", str(de), "-i", v] + (["-t", str(dur)] if dur else []) + ["-vf", f"fps={fps},scale={w}:{hh}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    b = sh(c, 180).stdout; k = w * hh * 3
    return np.frombuffer(b[:len(b) // k * k], np.uint8).reshape(-1, hh, w, 3), W, H, float(h["format"].get("duration") or 0)


def cortes(Q, fps):
    if len(Q) < 2: return []
    H = [cv2.normalize(cv2.calcHist([q], [0, 1, 2], None, [8] * 3, [0, 256] * 3), None, 1, 0, cv2.NORM_L1).flatten() for q in Q]
    d = [cv2.compareHist(a, b, cv2.HISTCMP_BHATTACHARYYA) + np.abs(p.astype(int) - q).mean() / 255 for a, b, p, q in zip(H, H[1:], Q, Q[1:])]
    m = float(np.median(d)); return [round((i + 1) / fps, 2) for i, x in enumerate(d) if x > min(max(.42, 3.5 * m), .6)]


def ver(P, i, nums, de=0, ate=None):
    C, d = ler(P, i), pasta(P, i)
    def um(n):
        if not 1 <= n <= len(C): return f"  {n}: não existe (vai de 1 a {len(C)})"
        c = dict(C[n - 1]); v, m = baixar(c, d, f"v{n:02d}", False)
        if not v: return f"  {n}: não abriu, {m}. Use outro."
        Q, W, H, D = quadros(v, 200, 4 if ate is None else 10, de, ate and ate - de); fq = 4 if ate is None else 10
        if not len(Q): return f"  {n}: arquivo sem imagem"
        K = [round(de + k, 2) for k in cortes(Q, fq)]; q = 30; T = []
        for k in np.linspace(0, len(Q) - 1, min(q, len(Q))).astype(int):
            t = imagem(cv2.imencode(".jpg", Q[k])[1].tobytes(), 200, 200); escreve(t, f"{de + k / fq:.1f}s", 5, 192, .5, (80, 230, 255)); T.append(t)
        s = f"{d}/ver_{n:02d}.jpg"; mosaico(T, 6, s); L = [de] + K + [round(ate or D, 2)]; nit = f" (baixa até {c['alt']}p)" if c.get("alt") else ""
        tk = sorted(((b - a, a) for a, b in zip(L, L[1:])), reverse=True)[:6]
        return f"  {n}: prévia {W}x{H}{nit}, {D:.1f}s, {len(K)} cortes. Tomadas mais longas: " + ", ".join(f"{a:.1f}-{a + x:.1f}" for x, a in tk) + f"\n     {s}"
    with TP(3) as ex: print(f"[{i}]"); [print(x) for x in ex.map(um, nums)]


def barras(Q):
    """recorte sem tarja preta (y0, y1, x0, x1 de 0 a 1), mesmo com logo ou texto dentro da tarja"""
    m = Q.max(axis=0).max(axis=2)
    def lado(eixo):
        for pc, sim in ((72, True), (90, False)):      # 72: ignora logo de até 28% da linha; só vale com tarjas iguais dos dois lados
            l = np.percentile(m, pc, axis=eixo) > 26
            if not l.any(): continue
            a, b = l.argmax() / len(l), 1 - l[::-1].argmax() / len(l)
            if b - a > .4 and (not sim or abs(a - (1 - b)) < .03): return (a + .006 if a > .01 else 0), (b - .006 if b < .99 else 1)
        return 0, 1
    return (*lado(1), *lado(0))


def foco(Q):
    """centro do assunto (0 a 1): rosto; sem rosto, onde há mais movimento e detalhe"""
    D = [cv2.CascadeClassifier(cv2.data.haarcascades + f"haarcascade_{n}.xml") for n in ("frontalface_default", "profileface")]; F = []
    for q in Q[:: max(1, len(Q) // 14)]:
        g = cv2.cvtColor(cv2.resize(q, None, fx=2, fy=2), cv2.COLOR_BGR2GRAY); L = g.shape[1]; m = (int(g.shape[0] * .12),) * 2
        r = list(D[0].detectMultiScale(g, 1.1, 6, minSize=m))
        if not r:       # rosto de lado, para a esquerda e para a direita
            r = list(D[1].detectMultiScale(g, 1.1, 5, minSize=m)) + [(L - x - w, y, w, h) for x, y, w, h in D[1].detectMultiScale(cv2.flip(g, 1), 1.1, 5, minSize=m)]
        if len(r): x, y, w, h = max(r, key=lambda a: a[2]); F.append(((x + w / 2) / L, (y + h / 2) / g.shape[0]))
    if len(F) >= 2: return float(np.median([f[0] for f in F])), float(np.median([f[1] for f in F])), "rosto"
    G = Q.astype(np.float32).mean(axis=3); e = np.abs(np.diff(G, axis=0)).mean(axis=0) if len(G) > 1 else np.zeros(G.shape[1:]); e = e + .35 * np.abs(cv2.Laplacian(G.mean(axis=0), cv2.CV_32F))
    cx, cy = e.sum(axis=0), e.sum(axis=1); f = lambda c: float((c * np.arange(len(c))).sum() / max(c.sum(), 1e-6) / len(c))
    return f(cx), f(cy), "movimento"


def pegar(P, i, n, a):
    C, d = ler(P, i), pasta(P, i)
    if not 1 <= n <= len(C): sys.exit(f"candidato {n} não existe (vai de 1 a {len(C)})")
    c = C[n - 1]; v, ini = baixar(c, d, f"a{n:02d}", True, a.de, a.dur)
    if not v: sys.exit(f"[{i}] {n}: não baixou, {ini}. Tente o próximo candidato da folha.")
    de = a.de - ini; Q, W, H, D = quadros(v, 320, 10, de, a.dur)
    if len(Q) < a.dur * 10 - 2: sys.exit(f"[{i}] {n}: o vídeo tem {D + ini:.1f}s; não cabe {a.de}s + {a.dur}s")
    y0, y1, x0, x1 = barras(Q); cw, ch = (x1 - x0) * W, (y1 - y0) * H; av = []
    if a.formato == "auto": a.formato = "cheia" if min(cw, ch * 1080 / 1920) >= 600 else "metade"     # tela cheia só com imagem que aguenta
    if a.formato == "original": w, h, X, Y, vf, q = cw, ch, x0 * W, y0 * H, "", "-"
    else:
        tw, th = TAM[a.formato]; r = tw / th; w, h = (cw, cw / r) if cw / ch < r else (ch * r, ch)
        q2 = Q[:, int(y0 * Q.shape[1]):max(1, int(y1 * Q.shape[1])), int(x0 * Q.shape[2]):max(1, int(x1 * Q.shape[2]))]; fx, fy, q = foco(q2)
        if a.foco is not None: fx, q = a.foco, "manual"
        X = x0 * W + min(max(fx * cw - w / 2, 0), cw - w); Y = y0 * H + min(max(fy * ch - h * .42, 0), ch - h)
        vf = f",scale={tw}:{th}:flags=lanczos,setsar=1"
        if w < tw * .4 and not a.baixa: sys.exit(f"[{i}] {n}: REPROVADO por qualidade, a imagem útil tem só {w:.0f} px de largura para {tw}. " + ("Use --formato metade ou outro candidato" if a.formato == "cheia" and min(cw, ch * 1080 / 960) >= 432 else "Use outro candidato") + " (--baixa só se o visual ruim combinar: meme, VHS, câmera antiga)")
        if w < tw * .55: av.append(f"qualidade média ({w:.0f} px esticados para {tw}): olhe o quadro_{a.nome or i}.jpg em tamanho real" + (" ou use --formato metade" if a.formato == "cheia" else ""))
    par = lambda z: int(z) // 2 * 2
    nome = a.nome or i; s = os.path.join(P, "broll", nome + ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{de:.3f}", "-i", v, "-t", str(a.dur), "-vf", f"fps=30,crop={par(w)}:{par(h)}:{par(X)}:{par(Y)}{vf},format=yuv420p", "-map", "0:v:0"]
    cmd += ["-map", "0:a:0?", "-c:a", "aac", "-b:a", "192k"] if a.som else ["-an"]
    r = sh(cmd + ["-c:v", "libx264", "-crf", "17", "-preset", "fast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", s], 180)
    if r.returncode: sys.exit("ffmpeg: " + r.stderr.decode()[-300:])
    K = [k for k in cortes(Q, 10) if .05 < k < a.dur - .05]
    if K: av.append("tem corte de cena dentro em " + ", ".join(f"{k:.1f}s" for k in K))
    T = [imagem(cv2.imencode(".jpg", x)[1].tobytes(), 200, 356) for x in quadros(s, 200, 6 / a.dur)[0][:6]]; mosaico(T, 6, f"{d}/pronto_{nome}.jpg"); sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a.dur / 2), "-i", s, "-frames:v", "1", "-q:v", "2", f"{d}/quadro_{nome}.jpg"])
    cr = os.path.join(P, "broll", "creditos.txt"); L = [l for l in (open(cr).read().splitlines() if os.path.exists(cr) else []) if not l.startswith(nome + ".mp4 |")]
    L.append(f"{nome}.mp4 | {c['fonte']} | {c.get('autor', '')} | {c.get('titulo', '')} | {a.de}s a {a.de + a.dur}s | {c.get('pagina') or c['url']}"); open(cr, "w").write("\n".join(L) + "\n")
    print(f"[{i}] pronto: {s} ({a.dur}s, {a.formato}, foco: {q})\n     {d}/pronto_{nome}.jpg" + "".join(f"\n     ATENÇÃO: {x}" for x in av))


# ---------- frase de filme (o que o Clip.Cafe faz, por fontes que abrem)
LIXO = re.compile(r"reaction|redubla|dublador|parody|lyrics|explained|remix|gameplay|cover\b|karaoke|ringtone|review|how to|tutorial|soundboard|green ?screen", re.I)
def norma(t): return re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", re.sub(r"[’']", "", t.lower()))).split()


def ouvir(m, arq, lingua, alvo):
    """(nota, começo, fim, texto) do trecho mais parecido com a frase"""
    seg, _ = m.transcribe(arq, language=lingua, word_timestamps=True, beam_size=1); W = [w for g in seg for w in g.words or []]; N = ["".join(norma(w.word)) for w in W]; b = (0, 0, 0, "")
    for k in range(len(W)):
        for z in range(max(1, len(alvo) - 2), len(alvo) + 3):
            if k + z > len(W): break
            x = difflib.SequenceMatcher(None, " ".join(N[k:k + z]), " ".join(alvo)).ratio()
            if x > b[0] + 1e-6: b = (x, W[k].start, W[k + z - 1].end, "".join(w.word for w in W[k:k + z]).strip())
    return b


def frase(P, i, q, filme, lingua, n):
    from faster_whisper import WhisperModel
    d, alvo, al = pasta(P, i), norma(q), set(norma(q + " " + filme)); sfx = "cena dublada" if lingua == "pt" else "movie clip"
    qs = [f'"{q}" {filme} {sfx}', f"{filme} {q} scene 4K" if lingua != "pt" else f"{filme} {q} dublado"]
    with TP(2) as ex: A, B = ex.map(lambda f: f(qs, 8), (f_youtube, f_dailymotion))
    V, tf = {}, set(norma(filme)) - {"the", "a", "an", "of", "and", "in", "to", "o", "os", "as", "de", "da", "do", "e", "um", "uma"}
    for k, c in enumerate(A + [b for b in B if b.get("alt", 0) >= 720]):
        if 3 <= c["dur"] <= 720 and not LIXO.search(c["titulo"]) and (not tf or len(tf & set(norma(c["titulo"]))) >= len(tf) / 2): c["nota"] = len(al & set(norma(c["titulo"]))) / len(al) - k * .004 - c["dur"] / 2500; V.setdefault(c["url"], c)
    C = sorted(V.values(), key=lambda c: -c["nota"])[:n]
    def som(c):
        b = f"{d}/som_{abs(hash(c['url']))}"; r = sh(YT + ["-f", "ba[ext=m4a]/ba/w", "--write-info-json", "-o", b + ".%(ext)s", c["url"]], 60); A = [f for f in glob.glob(b + ".*") if not f.endswith((".json", ".part"))]
        if r.returncode or not A: return None, motivo(r.stderr)
        c["alt"] = melhor(json.load(open(b + ".info.json"))); os.replace(b + ".info.json", f"{d}/{info(c)}"); return A[0], None
    ok, m1, m2, fila, fora = [], None, None, [], {}
    while C or fila:                       # de 4 em 4 até ter 2 cenas boas (o YouTube pede login em parte dos vídeos)
        if not fila:
            if len(ok) >= 2: break
            with TP(4) as ex: fila = list(zip(C[:4], ex.map(som, C[:4])))
            C = C[4:]
        c, (f, e) = fila.pop(0)
        if not f: fora[e] = fora.get(e, 0) + 1; continue
        m1 = m1 or WhisperModel("tiny", device="cpu", compute_type="int8"); x, a, b, t = ouvir(m1, f, lingua, alvo)
        if x >= .45:                       # confere só o pedaço, com o modelo melhor
            a0 = max(0, a - 5); w = f + ".wav"; sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a0), "-i", f, "-t", str(b - a + 10), "-ac", "1", "-ar", "16000", w])
            m2 = m2 or WhisperModel("small", device="cpu", compute_type="int8"); x, a, b, t = ouvir(m2, w, lingua, alvo); a, b = a + a0, b + a0
        if x >= .8 and c["alt"] >= 720: c.update(de=round(a, 2), ate=round(b, 2), dito=t, nota=round(x, 2)); ok.append(c)
        else: print(f"  pulei: {c['titulo'][:60]} (" + (f"só {c['alt']}p" if x >= .8 else "a frase não é dita") + ")")
    for f in glob.glob(d + "/som_*"): os.remove(f)
    if fora: print("  não abriram: " + ", ".join(f"{k} {e}" for e, k in fora.items()))
    if not ok: sys.exit(f"[{i}] não achei a frase falada em boa qualidade. Confira as palavras, diga o --filme, tente outra frase da mesma cena ou espere uns minutos se muitos pediram login")
    ok.sort(key=lambda c: (-min(c["alt"], 1080), -round(c["nota"], 1), -c["alt"])); T = ler(P, i); T = [c for c in T if c["url"] not in {o["url"] for o in ok}] + ok; k0 = len(T) - len(ok)
    json.dump(T, open(d + "/candidatos.json", "w"), ensure_ascii=False, indent=1); folha(P, i, T); print(f"[{i}] melhores primeiro -> {d}/folha.jpg")
    for k, c in enumerate(ok, k0 + 1): print(f"  {k:2d} {c['alt']}p  {c['de']:.1f}s a {c['ate']:.1f}s  \"{c['dito']}\" | {c['titulo'][:60]} | {c['autor']}")


def montar(P, v, mapa, saida):
    Q, W, H, D = quadros(v, 160, 8); fps = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", v]).stdout.decode().strip().strip(",")
    n, d = map(int, fps.split("/")); fps_n = n / d; W, H = int(W), int(H); PL = None; E = []
    for m in json.load(open(mapa)):
        c = m["clipe"] if m["clipe"].endswith(".mp4") else os.path.join(P, "broll", m["clipe"] + ".mp4")
        if not os.path.exists(c): sys.exit(f"clipe não existe: {c}")
        if "t" in m: t0 = m["t"]
        else:
            if PL is None:
                Z = os.path.join(AQUI, "../../zoom-enfase/scripts/zoom.py"); r = sh([sys.executable, Z, "palavras", v], 600)
                j = os.path.splitext(v)[0] + ".palavras.json"
                if not os.path.exists(j): sys.exit("não transcreveu: " + r.stderr.decode()[-200:])
                PL = json.load(open(j))
            nm = lambda x: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", x.lower()).encode("ascii", "ignore").decode()); p, _, k = m["palavra"].partition("#")
            L = [x for x in PL if nm(x["p"]) == nm(p)]
            if len(L) < int(k or 1): sys.exit(f"palavra não encontrada: {m['palavra']}")
            t0 = max(0, L[int(k or 1) - 1]["ini"] - .1)
        _, cw, ch, cd = quadros(c, 64, 1); t1 = min(m.get("ate", t0 + cd), t0 + cd, D); a, b = round(t0 * fps_n), round(t1 * fps_n)
        if b - a < fps_n * .6: sys.exit(f"{m['clipe']}: ficaria menos de 0,6 s na tela")
        E.append([a, b, c, cw / ch > W / H * 1.5, m["clipe"]])
    E.sort()
    for x, y in zip(E, E[1:]):
        if y[0] < x[1]:      # a próxima cena entra na palavra dela; a anterior acaba ali
            if y[0] - x[0] < fps_n * .6: sys.exit(f"{x[4]} e {y[4]} entram quase juntas ({x[0] / fps_n:.2f}s e {y[0] / fps_n:.2f}s): tire uma")
            x[1] = y[0]
        if y[0] - x[1] < fps_n * .7: x[1] = min(y[0], x[1] + round(sum(quadros(x[2], 64, 1)[3:]) * fps_n) - (x[1] - x[0]))   # pessoa por menos de 0,7 s pisca: emenda se o clipe tiver sobra
    f, u, ent = [], "0:v", []
    for k, (a, b, c, meia, _) in enumerate(E, 1):
        ent += ["-i", c]; h = H // 2 // 2 * 2 if meia else H; lig = f"enable='between(t,{(a - .5) / fps_n:.4f},{(b - .5) / fps_n:.4f})'"   # tempo, não 'n': o contador se perde depois do split
        if meia:
            fx, fy, _q = foco(Q[int(a / fps_n * 8):max(int(a / fps_n * 8) + 2, int(b / fps_n * 8))]); y = int(min(max(fy * H - h * .45, 0), H - h)) // 2 * 2
            f.append(f"[{u}]split[p{k}][q{k}];[q{k}]crop={W}:{h}:0:{y}[r{k}];[p{k}][r{k}]overlay=0:{H - h}:{lig}[s{k}]"); u = f"s{k}"
        f.append(f"[{k}:v]fps={fps},scale={W}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{h},setsar=1,setpts=PTS-STARTPTS+{a / fps_n:.5f}/TB[c{k}];[{u}][c{k}]overlay=0:0:eof_action=pass:{lig}[v{k}]"); u = f"v{k}"
    r = sh(["ffmpeg", "-v", "error", "-y", "-i", v, *ent, "-filter_complex", ";".join(f), "-map", f"[{u}]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", saida], 1500)
    if r.returncode: sys.exit("ffmpeg: " + r.stderr.decode()[-400:])
    for a, b, _, meia, nome in E: print(f"  {a / fps_n:6.2f}s a {b / fps_n:6.2f}s  {'dividida' if meia else 'tela cheia'}  {nome}")
    print(f"pronto: {saida} ({100 * sum(b - a for a, b, *_ in E) / fps_n / D:.0f}% do vídeo com cena)")


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
def novo(n, *pos):
    x = sp.add_parser(n); x.add_argument("P"); [x.add_argument(p, **k) for p, k in pos]
    if n not in ("plano", "montar"): x.add_argument("--id", required=True)
    return x
x = novo("buscar"); x.add_argument("--q", action="append", required=True); x.add_argument("--fontes", default="youtube,pinterest,dailymotion"); x.add_argument("--n", type=int, default=6)
x = novo("plano", ("plano", {})); x.add_argument("--n", type=int, default=5)
[y.add_argument("--baixa", action="store_true") for y in (sp.choices["buscar"], sp.choices["plano"])]
novo("link", ("urls", {"nargs": "+"})); x = novo("ver", ("nums", {})); x.add_argument("--de", type=float, default=0); x.add_argument("--ate", type=float)
x = novo("frase", ("texto", {})); x.add_argument("--filme", default=""); x.add_argument("--lingua", default="en"); x.add_argument("--n", type=int, default=12)
x = novo("pegar", ("num", {"type": int})); x.add_argument("--de", type=float, default=0); x.add_argument("--dur", type=float, default=3); x.add_argument("--formato", choices=["auto", *TAM, "original"], default="auto"); x.add_argument("--baixa", action="store_true")
x.add_argument("--foco", type=float); x.add_argument("--som", action="store_true"); x.add_argument("--nome")
x = novo("montar", ("video", {}), ("mapa", {})); x.add_argument("--saida", required=True)
a = ap.parse_args(); i = getattr(a, "id", None)
if i and not re.fullmatch(r"[\w-]+", i): sys.exit("--id: só letras, números, - e _")
if a.cmd == "buscar": buscar(a.P, i, a.q, a.fontes, a.n, a.baixa)
elif a.cmd == "plano":
    with TP(3) as ex: list(ex.map(lambda b: buscar(a.P, b["id"], b["q"], b.get("fontes", "youtube,pinterest,dailymotion"), a.n, a.baixa), json.load(open(a.plano))))
elif a.cmd == "link":
    C = ler(a.P, i); ex = {c["url"] for c in C}
    for u in a.urls:
        h = "arquivo" if os.path.exists(u) else re.sub(r"^(www|vm|vt|m|br)\.|\.com$|\.cafe$", "", urllib.parse.urlparse(u).netloc)
        if u not in ex: C.append({"fonte": h, "url": u, "capa": "", "dur": 0, "autor": "", "titulo": os.path.basename(u.rstrip("/"))[:60]})
        print(f"[{i}] {[c['url'] for c in C].index(u) + 1}: {h} {u}")
    json.dump(C, open(pasta(a.P, i) + "/candidatos.json", "w"), ensure_ascii=False, indent=1)
elif a.cmd == "montar": montar(a.P, a.video, a.mapa, a.saida)
elif a.cmd == "ver": ver(a.P, i, [int(z) for z in a.nums.split(",")], a.de, a.ate)
elif a.cmd == "frase": frase(a.P, i, a.texto, a.filme, a.lingua, a.n)
else: pegar(a.P, i, a.num, a)
