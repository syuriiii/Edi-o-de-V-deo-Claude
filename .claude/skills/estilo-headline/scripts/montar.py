#!/usr/bin/env python3
"""Render final do estilo-headline (corte com print + headline vermelha em cima e vídeo embaixo).

Entra o decupado (gancho já colado no começo pelo cortes.json) e sai o 9:16 final:
  - vídeo acelerado (1,2x padrão; 1,3x no máximo), som e imagem no mesmo filtro → sincronia garantida;
  - painel de cima = PRINT (quadro congelado do melhor take) + headline Bebas Neue branca em caixa vermelha;
  - painel de baixo = o vídeo;
  - gancho em preto e branco (os dois painéis) até `gancho_fim`, depois colorido;
  - legenda Bebas Neue branca, 1–3 palavras, MAIÚSCULA, sombra suave;
  - música começando cheia no 1º quadro, ducking leve sob a voz, -14 LUFS, respiro no final.

destaques.json (tempos no DECUPADO, como no falas.txt):
{
  "headline": "SHOPPING NO FIM DE SEMANA|É COISA DE POBRE",   # "|" = quebra de linha (2 linhas)
  "print": 12.30,          # quadro do decupado que vira a print de cima (olhos abertos, expressão forte)
  "gancho_fim": 2.80,      # fim do gancho (P&B até aqui)
  "print_y": 0.30,         # opcional: centro vertical do recorte da print (0 = topo, 1 = base)
  "video_y": 0.45,         # opcional: centro vertical do recorte do vídeo de baixo
  "velocidade": 1.2,       # opcional (padrão 1.2; máximo 1.3)
  "musica_db": -17         # opcional: volume da música (dB) antes do ducking
}
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(os.path.dirname(AQUI), "fontes")
FONTE = os.path.join(FONTES, "BebasNeue-Regular.ttf")
W, H = 1080, 1920
TOP_H = 684                 # painel de cima (35,6% — medido na referência)
BOT_H = H - TOP_H
VERMELHO = (234, 38, 28)    # caixa da headline (vermelho quente da referência)
HL_PX = 52                  # tamanho da headline
HL_PESO = 1                 # contorno da própria cor = letra mais encorpada (como na referência)
HL_RAIO = 14                # cantos arredondados da caixa
HL_PAD_X, HL_PAD_Y, HL_GAP = 42, 42, 27
HL_BASE = 738               # base da caixa (passa ~54 px do painel de cima, como na referência)
LEG_PX = 60                 # legenda
LEG_Y = 1447                # centro da legenda (75% da altura)
RESPIRO = 0.5


def sh(cmd):
    print("  $", " ".join(str(c) for c in cmd)[:240], flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def dur(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True).stdout.strip()
    return float(r or 0)


def cobrir(img, w, h, cy, cx=0.5):
    """escala para cobrir w×h e recorta com o centro em (cx, cy) (0..1)."""
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = int(min(max(cx * img.width - w / 2, 0), img.width - w))
    y = int(min(max(cy * img.height - h / 2, 0), img.height - h))
    return img.crop((x, y, x + w, y + h))


def painel_topo(video, t, cy, pasta, cx=0.5):
    png = os.path.join(pasta, "print_raw.png")
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", png])
    top = cobrir(Image.open(png).convert("RGB"), W, TOP_H, cy, cx)
    cor = os.path.join(pasta, "topo_cor.png"); pb = os.path.join(pasta, "topo_pb.png")
    top.save(cor); top.convert("L").convert("RGB").save(pb)
    return cor, pb


def headline_png(texto, pasta):
    """caixa vermelha de cantos arredondados + Bebas Neue branca encorpada com sombrinha (aprovado dez/2026)."""
    from PIL import ImageFilter
    f = ImageFont.truetype(FONTE, HL_PX)
    linhas = [x.strip().upper() for x in texto.split("|") if x.strip()]
    caixas = [f.getbbox(l) for l in linhas]
    lw = max(b[2] - b[0] for b in caixas)
    cap = f.getbbox("H")[3] - f.getbbox("H")[1]       # altura das maiúsculas (sem acento)
    passo = cap + HL_GAP                              # base a base
    bw = lw + 2 * HL_PAD_X
    bh = HL_PAD_Y * 2 + cap + passo * (len(linhas) - 1)
    x0 = (W - bw) // 2; y0 = HL_BASE - bh
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=HL_RAIO, fill=VERMELHO + (255,))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sombra)
    topo_h = f.getbbox("H")[1]
    for k, (l, b) in enumerate(zip(linhas, caixas)):
        x = (W - (b[2] - b[0])) // 2 - b[0]; y = y0 + HL_PAD_Y + k * passo - topo_h
        dt.text((x, y), l, font=f, fill=(255, 255, 255, 255), stroke_width=HL_PESO, stroke_fill=(255, 255, 255, 255))
        ds.text((x + 2, y + 3), l, font=f, fill=(60, 0, 0, 170), stroke_width=HL_PESO, stroke_fill=(60, 0, 0, 170))
    im = Image.alpha_composite(im, sombra.filter(ImageFilter.GaussianBlur(3.5)))
    im = Image.alpha_composite(im, txt)
    out = os.path.join(pasta, "headline.png"); im.save(out)
    return out


def corrigir(palavras, correcoes):
    """troca sequências de palavras da legenda (ex.: "no Macau" → "numa call"), mantendo os tempos."""
    norm = lambda x: re.sub(r"[^\wÀ-ÿ]", "", x).lower()  # noqa: E731
    for de, para in (correcoes or {}).items():
        a, b = de.split(), para.split()
        i = 0
        while i <= len(palavras) - len(a):
            if [norm(w["w"]) for w in palavras[i:i + len(a)]] == [norm(x) for x in a]:
                pont = re.sub(r"^.*?([.,!?;:]*)$", r"\1", palavras[i + len(a) - 1]["w"])
                ini, fim = palavras[i]["ini"], palavras[i + len(a) - 1]["fim"]
                passo = (fim - ini) / len(b)
                novos = [{"w": x + (pont if k == len(b) - 1 else ""), "ini": ini + k * passo, "fim": ini + (k + 1) * passo}
                         for k, x in enumerate(b)]
                palavras[i:i + len(a)] = novos
                i += len(b)
            else:
                i += 1
    return palavras


def agenda_ouvintes(palavras, gancho_fim, total, modo=True, fala=5.0, corte=2.0):
    """contraplanos nos mentorados: ~5 s no orador, ~2 s neles, sempre começando/terminando numa pausa entre palavras.
    Nunca no gancho nem nos 2 s finais. modo: True (automático), False (sem) ou lista [[a, b], ...] (tempos do decupado)."""
    if modo is False:
        return []
    if isinstance(modo, list):
        return [tuple(x) for x in modo]
    ws = [w for w in palavras if re.sub(r"\W", "", w["w"])]
    pausas = [ws[i]["ini"] - 0.03 for i in range(1, len(ws)) if ws[i]["ini"] - ws[i - 1]["fim"] >= 0.06]
    out, t = [], gancho_fim + 3.0
    while True:
        a = next((p for p in pausas if p >= t), None)
        if a is None or a > total - 2.0 - corte:
            break
        b = next((p for p in pausas if a + corte * 0.8 <= p <= a + corte * 1.4), a + corte)
        if b > total - 2.0:
            break
        out.append((round(a, 2), round(b, 2)))
        t = b + fala
    return out


def blocos(palavras, vel, t_max):
    """agrupa 1–3 palavras por legenda (quebra em pontuação, pausa ou > 16 caracteres)."""
    ws = [w for w in palavras if re.sub(r"\W", "", w["w"])]
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        prox = ws[i + 1] if i + 1 < len(ws) else None
        txt = " ".join(x["w"].strip() for x in cur)
        fecha = (prox is None or len(cur) >= 3 or re.search(r"[.,!?;:]$", w["w"].strip())
                 or prox["ini"] - w["fim"] > 0.30 or len(txt) + len(prox["w"]) > 16
                 or (prox["w"].strip()[:1].isupper() and prox["w"].strip() not in ("Eu", "São", "Paulo")))
        if fecha:
            ini = cur[0]["ini"] / vel
            fim = (prox["ini"] / vel) if prox else min(cur[-1]["fim"] / vel + 0.3, t_max)
            fim = min(fim, cur[-1]["fim"] / vel + 0.6)
            out.append((ini, max(fim, ini + 0.12), txt.upper()))
            cur = []
    return out


def ass(blocos_, pasta):
    def ts(t):
        t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
         "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
         "MarginR, MarginV, Encoding",
         f"Style: Leg,Bebas Neue,{LEG_PX},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,0,2.5,5,60,60,0,1",
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for a, b, t in blocos_:
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Leg,,0,0,0,,{{\\pos({W // 2},{LEG_Y})\\blur1}}{t}")
    p = os.path.join(pasta, "legenda.ass"); open(p, "w").write("\n".join(L) + "\n")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--transcricao", required=True); ap.add_argument("--destaques", required=True)
    ap.add_argument("--voz"); ap.add_argument("--saida", required=True); ap.add_argument("--musica")
    ap.add_argument("--velocidade", type=float); ap.add_argument("--so-frames")
    a = ap.parse_args()
    D = json.load(open(a.destaques))
    vel = a.velocidade or D.get("velocidade", 1.2)
    if not 1.0 <= vel <= 1.3:
        sys.exit("velocidade fora do padrão (1,0–1,3; o padrão é 1,2)")
    G = D["gancho_fim"] / vel
    pasta = tempfile.mkdtemp(prefix="headline_")
    # bruto horizontal: câmera virtual seguindo o orador (cache ao lado do decupado)
    original = a.video
    pal = corrigir(json.load(open(a.transcricao))["palavras"], D.get("correcoes"))
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip().split(",")
    if int(wh[0]) > int(wh[1]):
        rq = os.path.splitext(a.video)[0] + "_9x16.mp4"
        rel = os.path.join(os.path.dirname(a.video), "decupado_relatorio.json")
        cortes, t = [], 0.0
        if os.path.exists(rel):   # a câmera virtual recomeça em cada corte da decupagem
            for s_ in json.load(open(rel))["segmentos_detalhe"][:-1]:
                t += s_["fim"] - s_["ini"]; cortes.append(f"{t:.3f}")
        ouv = agenda_ouvintes(pal, D["gancho_fim"], dur(a.video), D.get("ouvintes", True))
        args = ["--zoom", str(D.get("zoom", 1.0)), "--cortes", ",".join(cortes),
                "--ouvintes", ",".join(f"{x:.2f}-{y:.2f}" for x, y in ouv)] + (
               ["--fixo", str(D["fixo_x"])] if "fixo_x" in D else [])
        assin = rq + ".args"
        if (not os.path.exists(rq) or os.path.getmtime(rq) < os.path.getmtime(a.video)
                or not os.path.exists(assin) or open(assin).read() != " ".join(args)):
            sh(["python3", os.path.join(AQUI, "reenquadrar.py"), a.video, rq] + args)
            open(assin, "w").write(" ".join(args))
        a.video = rq
    T = dur(a.video) / vel
    if D.get("print_largo"):   # print aberta: orador + mentorados no mesmo quadro (quadro original 16:9)
        topo_cor, topo_pb = painel_topo(original, D["print"], D.get("print_y", 0.5), pasta, D.get("print_x", 0.5))
    else:
        topo_cor, topo_pb = painel_topo(a.video, D["print"], D.get("print_y", 0.30), pasta)
    hl = headline_png(D["headline"], pasta)
    leg = ass(blocos(pal, vel, T), pasta)
    voz = a.voz if a.voz and os.path.exists(a.voz) else a.video
    vy = D.get("video_y", 0.45)
    total = T + RESPIRO
    fc = (
        f"[0:v]setpts=PTS/{vel},fps=30,scale={W}:{BOT_H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{BOT_H}:(iw-{W})/2:min(max(ih*{vy}-{BOT_H}/2\\,0)\\,ih-{BOT_H}),"
        f"hue=s=0:enable='lt(t,{G:.3f})',tpad=stop_mode=clone:stop_duration={RESPIRO}[bot];"
        f"color=black:s={W}x{H}:r=30:d={total:.3f}[bg];"
        f"[bg][bot]overlay=0:{TOP_H}[a1];"
        f"[a1][2:v]overlay=0:0:enable='lt(t,{G:.3f})'[a2];"
        f"[a2][3:v]overlay=0:0:enable='gte(t,{G:.3f})'[a3];"
        f"[a3][4:v]overlay=0:0,subtitles={leg}:fontsdir={FONTES},format=yuv420p[v];"
        f"[1:a]atempo={vel},apad=pad_dur={RESPIRO},aformat=channel_layouts=stereo:sample_rates=48000[voz]"
    )
    entradas = ["-i", a.video, "-i", voz, "-loop", "1", "-i", topo_pb, "-loop", "1", "-i", topo_cor, "-loop", "1", "-i", hl]
    if a.musica:
        db = D.get("musica_db", -17)
        entradas += ["-stream_loop", "-1", "-ss", f"{D.get('musica_ini', 0)}", "-i", a.musica]
        fc += (f";[5:a]aformat=channel_layouts=stereo:sample_rates=48000,volume={db}dB,"
               f"afade=t=out:st={max(total - 1.2, 0):.3f}:d=1.2[mus];"
               "[voz]asplit[v1][v2];"
               "[mus][v2]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=400:makeup=1[duck];"
               "[v1][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aud]")
    else:
        fc += ";[voz]loudnorm=I=-14:TP=-1.5:LRA=11[aud]"
    saida = a.saida
    if a.so_frames:
        saida = os.path.join(pasta, "prev.mp4")
    sh(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", fc, "-map", "[v]", "-map", "[aud]",
        "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "ultrafast" if a.so_frames else "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", saida])
    if a.so_frames:
        base = os.path.splitext(a.saida)[0]
        for t in a.so_frames.split(","):
            sh(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", saida, "-frames:v", "1", "-vf", "scale=540:-1",
                f"{base}_frame_{t}.png"])
        print("PNGs:", base + "_frame_*.png")
        return
    # 2ª passada só de áudio: o loudnorm de 1 passada fica abaixo do alvo em vídeo curto
    eb = subprocess.run(["ffmpeg", "-i", a.saida, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)
    if I and abs(float(I[-1]) + 14) > 0.4:
        tmp = os.path.join(pasta, "ajuste.mp4")
        sh(["ffmpeg", "-v", "error", "-y", "-i", a.saida, "-c:v", "copy", "-af",
            f"volume={-14 - float(I[-1]):.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=disabled",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", tmp])
        os.replace(tmp, a.saida)
    print(f"PRONTO: {a.saida} ({total:.1f}s, {vel}x)")


if __name__ == "__main__":
    main()
