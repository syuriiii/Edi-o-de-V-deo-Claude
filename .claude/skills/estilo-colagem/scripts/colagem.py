#!/usr/bin/env python3
"""Estilo colagem 2.5D: renderiza o cena.json, aplica o acabamento e mixa o áudio.

  colagem.py --projeto P --quadros 0.8,2.1,5     -> PNGs com acabamento em P/quadros/ (conferir ANTES do render)
  colagem.py --projeto P                          -> P/final.mp4 (1080x1920, 24 fps, -14 LUFS)
  colagem.py --projeto P --so-audio               -> refaz só a mixagem (não renderiza imagem)

P/cena.json, P/pecas/*.png, P/audio/voz.*, P/audio/musica.* (ver MANUAL.md)
"""
import argparse, glob, json, math, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(AQUI)
MOTOR = os.path.expanduser("~/.cache/colagem-motor")


def run(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, text=True, **k)
    if r.returncode:
        sys.exit(f"ERRO em {cmd[0]}:\n{(r.stderr or r.stdout)[-2500:]}")
    return r


def motor():
    """Copia o motor para fora do repositório e instala as dependências uma vez."""
    shutil.copytree(f"{SKILL}/motor", MOTOR, dirs_exist_ok=True)
    if not os.path.isdir(f"{MOTOR}/node_modules/@remotion/renderer"):
        run(["npm", "install", "--no-audit", "--no-fund"], cwd=MOTOR)


def publico(p, cena):
    """Pasta servida ao navegador: só as peças usadas, reduzidas ao tamanho útil (acelera muito o render)."""
    pub = f"{p}/_publico"; shutil.rmtree(pub, ignore_errors=True); os.makedirs(pub)
    shutil.copy(f"{SKILL}/fontes/InstrumentSerif-Italic.ttf", f"{pub}/_fonte.ttf")
    imgs = {k["img"] for c in cena["cenas"] for k in c["camadas"] if k.get("img")} | ({cena["marca"]["img"]} if cena.get("marca") else set())
    for f in imgs:
        if not os.path.exists(f"{p}/{f}"):
            sys.exit(f"peça não encontrada: {f}")
        os.makedirs(os.path.dirname(f"{pub}/{f}"), exist_ok=True)
        i = Image.open(f"{p}/{f}"); i.thumbnail((2400, 2400)); i.save(f"{pub}/{f}")


def placas(p, w, h):
    """Placas do acabamento. mult = vinheta x retícula x linhas; pó = 6 quadros de poeira/riscos."""
    d = f"{p}/_placas"; os.makedirs(d, exist_ok=True)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    e = w / 1080
    r = np.sqrt(((x - w / 2) / (w * .5)) ** 2 + ((y - h / 2) / (h * .5)) ** 2) / math.sqrt(2)
    vin = 1 - .40 * np.clip((r - .30) / .70, 0, 1) ** 1.7
    per = 4.43 * e; a = math.radians(35)                       # retícula medida na referência
    u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    ret = 1 + .115 * (np.cos(2 * math.pi * u / per) * .5 + np.cos(2 * math.pi * v / per) * .5)
    lin = 1 + .012 * np.cos(2 * math.pi * x / (7.2 * e))
    m = vin * ret * lin / 1.13
    Image.fromarray((np.clip(m, 0, 1) * 255).astype("uint8")).convert("RGB").save(f"{d}/mult.png")
    g = np.random.default_rng(7)
    for n in range(6):
        i = Image.new("L", (w, h)); dr = ImageDraw.Draw(i)
        for _ in range(26):
            a0, b0, t = g.integers(0, w), g.integers(0, h), g.uniform(.8, 2.2) * e
            dr.ellipse([a0 - t, b0 - t, a0 + t, b0 + t], fill=int(g.integers(50, 150)))
        for _ in range(3):
            a0, b0, k = g.integers(0, w), g.integers(0, h), g.uniform(8, 34) * e
            dr.arc([a0, b0, a0 + k, b0 + k * 2], int(g.integers(0, 180)), int(g.integers(200, 330)), fill=95, width=max(1, round(1.4 * e)))
        i.filter(ImageFilter.GaussianBlur(.6 * e)).convert("RGB").save(f"{d}/po{n}.png")
    return d


# cor medida na referência: preto esverdeado (~4,14,9), branco rosado baixo (~236,219,224), saturação contida
COR = ("eq=saturation=0.92:contrast=1.05:gamma=1.04,"
       "curves=r='0/0.012 0.25/0.235 0.5/0.53 0.75/0.79 1/0.965':"
       "g='0/0.052 0.25/0.245 0.5/0.495 0.75/0.735 1/0.90':"
       "b='0/0.034 0.25/0.235 0.5/0.475 0.75/0.73 1/0.915'")


# "viva": mesma textura, mas com branco limpo e cor cheia (para marca colorida, ex.: Luau FJU)
COR_VIVA = ("eq=saturation=1.14:contrast=1.06:gamma=1.05,"
            "curves=r='0/0.02 0.5/0.52 1/0.985':g='0/0.025 0.5/0.505 1/0.965':b='0/0.045 0.5/0.505 1/0.955'")

# voz na frente: corta grave que embola, firma os trechos fracos e abre a dicção
VOZ_CHEIA = ("highpass=f=80,acompressor=threshold=0.09:ratio=2.5:attack=8:release=140:makeup=1.5,"
             "equalizer=f=280:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.1:g=2.5")


def filtro_acab(cor="padrao"):
    return (f"[0:v]scale=out_range=pc,format=gbrp,{COR_VIVA if cor == 'viva' else COR},format=gbrp[c];"
            "[1:v]format=gbrp[m];[2:v]format=gbrp[p];"
            "[c][m]blend=all_mode=multiply:shortest=1,colorchannelmixer=rr=1.13:gg=1.13:bb=1.13,format=gbrp[cm];"
            "[cm][p]blend=all_mode=screen:shortest=1,noise=alls=5:allf=t")


def audio(p, cena, dur):
    """Voz + música (sempre audível) + efeitos automáticos: swoosh nos movimentos, impacto no flash, clack no cartão/corte."""
    m = cena.get("audio", {}); S = f"{SKILL}/assets/sons"
    ev = []
    for n, c in enumerate(cena["cenas"]):
        fl = c.get("flashes", [])
        ev += [("impacto", f, .8) for f in fl]
        tipo = c.get("entra", {}).get("tipo", "corte")
        if n and tipo == "corte" and not any(abs(f - c["ini"]) < .3 for f in fl):
            ev.append(("clack", c["ini"], .75))
        ks = c["camera"]
        for a, b in zip(ks, ks[1:]):
            if b.get("ease", "chega") == "linear": continue
            mov = math.hypot(b.get("x", 0) - a.get("x", b.get("x", 0)), b.get("y", 0) - a.get("y", b.get("y", 0))) + abs(b.get("dist", 0) - a.get("dist", b.get("dist", 0)))
            if mov > 250: ev.append(("swoosh", a["t"], .5))
    if m.get("auto") is False: ev = []                          # só os efeitos escolhidos à mão em audio.sons
    ev += [(e["som"], e["t"], e.get("vol", .7)) for e in m.get("sons", [])]
    ultimo = {}; lim = []
    for s, t, v in sorted(ev, key=lambda z: z[1]):
        if t - ultimo.get(s, -9) >= (.35 if m.get("auto", True) else .05): lim.append((s, t, v)); ultimo[s] = t
    voz = (glob.glob(f"{p}/audio/voz.*") or [None])[0]; mus = (glob.glob(f"{p}/audio/musica.*") or [None])[0]
    cmd = ["ffmpeg", "-y", "-v", "error"]; fc = []; mix = []; n = 0
    def entra(*a):
        nonlocal n
        cmd.extend(a); n += 1; return n - 1
    if voz:
        i = entra("-i", voz); fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=1,loudnorm=I=-16:TP=-2:LRA=7,asetpts=N/SR/TB,aresample=48000,apad,atrim=0:{dur},asplit=2[vz][chave];[vz]{VOZ_CHEIA if m.get('voz_db') else 'anull'},volume={m.get('voz_db', 0)}dB[voz]"); mix.append("[voz]")
    if mus:
        i = entra("-stream_loop", "-1", "-ss", str(m.get("musica_ini", 0)), "-i", mus)
        # música nivelada, ~9 dB abaixo da voz e com ducking leve: precisa ser OUVIDA embaixo da voz
        fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=7,asetpts=N/SR/TB,aresample=48000,atrim=0:{dur},volume={m.get('musica_db', -7)}dB[mb]")
        if voz: fc.append(f"[mb][chave]sidechaincompress=threshold=0.06:ratio={m.get('duck', 1.7)}:attack=30:release=300[mu]")
        else: fc.append("[mb]anull[mu]")
        fc.append(f"[mu]afade=t=out:st={max(0, dur - .9)}:d=0.9[mf]"); mix.append("[mf]")
    elif voz: fc.append("[chave]anullsink")
    for k, (s, t, v) in enumerate(lim):
        f = s if os.path.exists(s) else (f"{p}/audio/{s}.mp3" if os.path.exists(f"{p}/audio/{s}.mp3") else f"{S}/{s}.mp3")
        i = entra("-i", f); fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,silenceremove=start_periods=1:start_threshold=-40dB,volume={v},volume={m.get('sons_db', 0)}dB,adelay={int(t * 1000)}:all=1[s{k}]"); mix.append(f"[s{k}]")
    if not mix: return None
    base = f"{p}/_mix.wav"; out = f"{p}/audio_final.wav"
    run(cmd + ["-filter_complex", ";".join(fc + ["".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{dur}[o]"]), "-map", "[o]", "-ar", "48000", base])
    med = run(["ffmpeg", "-hide_banner", "-i", base, "-af", "ebur128", "-f", "null", "-"]).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", med)[-1])
    run(["ffmpeg", "-y", "-v", "error", "-i", base, "-af", f"volume={m.get('lufs', -14) - lufs}dB,alimiter=limit=0.84:level=0,apad,atrim=0:{dur}", "-ar", "48000", out])
    print("efeitos:", ", ".join(f"{s}@{t:.2f}" for s, t, _ in lim))
    return out


EASE = {"chega": lambda n: 1 if n >= 1 else 1 - 2 ** (-10 * n), "vaivem": lambda n: 4 * n ** 3 if n < .5 else 1 - (-2 * n + 2) ** 3 / 2,
        "cai": lambda n: n * n, "salto": lambda n: float(n >= 1)}


def val(ks, p, t, padrao):
    l = [k for k in ks or [] if p in k]
    if not l: return padrao
    if t <= l[0]["t"]: return l[0][p]
    for a, b in zip(l, l[1:]):
        if t <= b["t"]:
            return a[p] + (b[p] - a[p]) * EASE.get(b.get("ease", "chega"), lambda n: n)((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
    return l[-1][p]


def confere_textos(cena):
    """Avisa quando um texto sai do quadro ou fica miúdo no momento em que a frase acaba de aparecer."""
    from PIL import ImageFont
    F = ImageFont.truetype(f"{SKILL}/fontes/InstrumentSerif-Italic.ttf", 100); W, H = cena["largura"], cena["altura"]; ruim = 0
    for c in cena["cenas"]:
        for k in c["camadas"]:
            if not k.get("texto"): continue
            t = min(c["fim"] - .05, max(w[1] for l in k["texto"] for w in l["p"]) + .2)
            s = 1000 / (val(c["camera"], "dist", t, 1000) + val(k.get("anim"), "z", t, k.get("z", 0)))
            larg = 0
            for l in k["texto"]:
                tam = l.get("tam", 84)
                larg = max(larg, sum((F.getlength(w[0] + " ") / 100 - .055 * (len(w[0]) + 1) + .07) * (w[2] if len(w) > 2 and w[2] else tam) for w in l["p"]) + .1 * tam)
            alt = sum(l.get("tam", 84) * .8 for l in k["texto"])
            x = (k["x"] + val(k.get("anim"), "dx", t, 0) - val(c["camera"], "x", t, W / 2)) * s + W / 2
            y = (k["y"] + val(k.get("anim"), "dy", t, 0) - val(c["camera"], "y", t, H / 2)) * s + H / 2
            x0 = x - larg * s * {"left": 0, "right": 1}.get(k.get("alinha"), .5); frase = " ".join(w[0] for l in k["texto"] for w in l["p"])
            if x0 < 30 or x0 + larg * s > W - 30 or y - alt * s / 2 < 60 or y + alt * s / 2 > H - 120:
                ruim += 1; print(f"AVISO texto fora do quadro em {t:.2f}s: '{frase}' (x {x0:.0f}..{x0 + larg * s:.0f}, y {y:.0f})")
            if min(l.get("tam", 84) for l in k["texto"]) * s < 58: ruim += 1; print(f"AVISO texto miúdo em {t:.2f}s: '{frase}'")
    print("textos: ok" if not ruim else f"textos: {ruim} aviso(s)")


def main():
    a = argparse.ArgumentParser(); a.add_argument("--projeto", required=True); a.add_argument("--quadros"); a.add_argument("--so-audio", action="store_true")
    a = a.parse_args(); p = os.path.abspath(os.path.expanduser(a.projeto))
    cena = json.load(open(f"{p}/cena.json")); w, h = cena["largura"], cena["altura"]
    dur = round(cena["dur"] * 12) / 12
    ant = 0
    for n, c in enumerate(cena["cenas"]):
        if abs(c["ini"] - ant) > .02: print(f"AVISO: buraco/sobreposição antes da cena {n} ({ant} -> {c['ini']})")
        ant = c["fim"]
    if abs(ant - cena["dur"]) > .1: print("AVISO: última cena não termina no fim do vídeo")
    confere_textos(cena)
    if a.so_audio:
        ff = audio(p, cena, dur); tmp = f"{p}/_tmp.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", f"{p}/final.mp4", "-i", ff, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp]); os.replace(tmp, f"{p}/final.mp4"); return
    motor(); publico(p, cena); d = placas(p, w, h)
    if a.quadros:
        q = f"{p}/quadros"; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
        run(["node", f"{MOTOR}/render.mjs", p, q, a.quadros], cwd=MOTOR)
        for f in glob.glob(f"{q}/q_*.png"):
            t = f + ".tmp.png"; run(["ffmpeg", "-y", "-v", "error", "-i", f, "-i", f"{d}/mult.png", "-i", f"{d}/po0.png", "-filter_complex", filtro_acab(cena.get("cor")), "-frames:v", "1", t]); os.replace(t, f)
        print("quadros em", q); return
    aud = audio(p, cena, dur)
    run(["node", f"{MOTOR}/render.mjs", p, f"{p}/_bruto.mp4"], cwd=MOTOR)
    # acabamento a 12 fps e só depois duplica para 24: grão e pó acompanham a cadência
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{p}/_bruto.mp4", "-loop", "1", "-framerate", "12", "-i", f"{d}/mult.png",
         "-stream_loop", "-1", "-framerate", "12", "-i", f"{d}/po%d.png"] + (["-i", aud] if aud else []) +
        ["-filter_complex", filtro_acab(cena.get("cor")) + ",fps=24,tpad=stop_mode=clone:stop_duration=0.2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]", "-map", "[v]"] + (["-map", "3:a", "-c:a", "aac", "-b:a", "256k"] if aud else []) +
        ["-t", str(dur), "-c:v", "libx264", "-crf", "20", "-maxrate", "18M", "-bufsize", "36M", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", f"{p}/final.mp4"])
    print("pronto:", f"{p}/final.mp4")


main()
