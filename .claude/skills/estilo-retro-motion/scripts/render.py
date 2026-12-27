"""Render do estilo retrô.
  render.py roteiro.json --stills 1,3.5,8     (folha de conferência rápida)
  render.py roteiro.json [--rapido]           (vídeo final; --rapido = 540x960)
Caminhos do roteiro são relativos ao arquivo do roteiro."""
import sys, os, json, subprocess, argparse, pathlib, shutil
A = argparse.ArgumentParser(); A.add_argument("roteiro"); A.add_argument("--stills"); A.add_argument("--rapido", action="store_true"); a = A.parse_args()
AQ = pathlib.Path(__file__).resolve().parent; rot = pathlib.Path(a.roteiro).resolve(); D = rot.parent; T = D / "tmp"; T.mkdir(exist_ok=True)
cfg = json.loads(rot.read_text())
def img(v):  # caminhos de imagem -> file://
    if isinstance(v, dict): return {k: (img(x) if k not in ("img", "fundo", "mao") else (D / x).as_uri()) for k, x in v.items()}
    return [img(x) for x in v] if isinstance(v, list) else v
faltam = []
def confere(v):
    if isinstance(v, dict):
        for k, x in v.items():
            if k in ("img", "fundo", "mao", "video") and not (D / x).exists(): faltam.append(x)
            else: confere(x)
    elif isinstance(v, list): [confere(x) for x in v]
confere(cfg["cenas"])
if faltam: sys.exit(f"faltam imagens: {sorted(set(faltam))}")
if not (T / "tex/trama.png").exists() or (T / "tex/trama.png").stat().st_mtime < (AQ / "texturas.py").stat().st_mtime: subprocess.check_call([sys.executable, AQ / "texturas.py", T / "tex"])
dv = lambda p: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
cfg.setdefault("dur", round(dv(D / cfg["voz"]) + cfg.get("respiro", 1.0), 2)); 
def quadros(v):  # {"video": arq, "de": s} -> pasta de quadros 30 fps 1080x1920 (só o trecho que pode aparecer)
    if isinstance(v, list): [quadros(x) for x in v]
    elif isinstance(v, dict):
        if "video" in v:
            p = D / v["video"]; P = T / "clipes" / f'{p.stem}_{int(p.stat().st_mtime)}_{v.get("de", 0)}_{v.get("dur", 8)}'
            if not P.exists():
                q = P.with_name(P.name + ".tmp"); shutil.rmtree(q, ignore_errors=True); q.mkdir(parents=True)
                subprocess.check_call(["ffmpeg", "-v", "error", "-ss", str(v.get("de", 0)), "-t", str(v.get("dur", 8)), "-i", p, "-vf", "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-q:v", "3", q / "%04d.jpg"]); q.rename(P)
            v["quadros"] = P.as_uri(); v["n"] = len(list(P.glob("*.jpg")))
        for x in list(v.values()): quadros(x)
quadros(cfg["cenas"]); cfg["cenas"] = img(cfg["cenas"])
cfg["palavras"] = json.loads((D / cfg["palavras"]).read_text()); cfg["tex"] = (T / "tex").as_uri()
c = T / "cfg.json"; c.write_text(json.dumps(cfg)); N = ["node", AQ.parent / "motor/render.cjs", c]
if a.stills:
    P = T / "stills"; shutil.rmtree(P, ignore_errors=True); P.mkdir()
    subprocess.check_call(N + [P, "stills", a.stills, "", "0.35"]); n = len(a.stills.split(","))
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", P / "*.jpg", "-vf", f"tile={min(n,7)}x{-(-n//7)}", "-frames:v", "1", D / "stills.jpg"]); print(D / "stills.jpg"); sys.exit()
q = round(cfg["dur"] * 30); n = min(4, os.cpu_count()); e = "0.5" if a.rapido else "1"
subprocess.check_call(N + [T / "eventos.json", "eventos"])
# blocos por cena (até 90 quadros), em paralelo; bloco cuja cena não mudou é reaproveitado
import hashlib
from concurrent.futures import ThreadPoolExecutor
info = json.loads(subprocess.check_output(N + ["-", "tempos"])); H = lambda o: hashlib.md5(json.dumps(o, sort_keys=True).encode()).hexdigest()[:14]
arq = lambda v: [[str(p), p.stat().st_mtime] for p in sorted({pathlib.Path(x[7:]) for x in json.dumps(v).replace("\\", "").split('"') if x.startswith("file://")}) if p.is_file()]
motor = [(AQ.parent / "motor" / f).read_text() for f in ("motor.js", "index.html", "render.cjs")] + [(AQ / "texturas.py").read_text()]
C = T / "cache"; C.mkdir(exist_ok=True); blocos = []; qs = [round(x * 30) for x in info] + [q]
for i in range(len(info)):
    viz = [cfg["cenas"][j] for j in range(max(0, i - 1), min(len(info), i + 2))]; tv = info[max(0, i - 1):i + 3]
    ws = [w for w in cfg["palavras"] if tv[0] - .5 <= w["i"] <= (info + [cfg["dur"]] * 3)[i + 2] + .5]
    for f in range(qs[i], qs[i + 1], 90): blocos.append((f, min(f + 90, qs[i + 1]), H([motor, viz, tv, ws, arq(viz), e, cfg["dur"] if i > len(info) - 3 else 0, i])))
def faz(b):
    p = C / f"{b[2]}_{b[0]}_{b[1]}.mp4"
    if not p.exists():
        t = p.with_suffix(".tmp.mp4"); subprocess.check_call(N + [t, "frames", "", json.dumps(b[:2]), e]); t.rename(p); return p, 1
    return p, 0
with ThreadPoolExecutor(n) as ex: feitos = list(ex.map(faz, blocos))
print(f"{sum(x[1] for x in feitos)} de {len(blocos)} blocos renderizados (o resto veio do cache)")
(T / "l.txt").write_text("".join(f"file '{p}'\n" for p, _ in feitos))
subprocess.check_call([sys.executable, AQ / "mix.py", D / cfg["voz"], D / cfg["musica"], T / "eventos.json", str(cfg["dur"]), T / "mix.wav", str(cfg.get("musica_db", -8)), str(cfg.get("sfx_db", -6))])
fim = D / ("previa.mp4" if a.rapido else "final.mp4")
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", T / "l.txt", "-i", T / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "18M", "-bufsize", "36M", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(cfg["dur"]), fim])
print(fim, cfg["dur"], "s")
