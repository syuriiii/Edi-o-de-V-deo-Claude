#!/usr/bin/env python3
"""Renderiza o vídeo final a partir da decisão de cortes (cortes.json).

Faz automaticamente:
  - "snap" de cada corte no ponto mais silencioso perto da palavra (nunca corta sílaba);
  - compressão de mini-silêncios internos (deixa só um respiro natural);
  - micro-fades de áudio em cada corte (sem estalos);
  - zoom alternado (punch-in) nos jump cuts para dinamismo;
  - formato vertical/horizontal, normalização de volume (-14 LUFS);
  - legendas dinâmicas (palavra destacada) opcionais, SRT e EDL (Premiere/DaVinci).

cortes.json:
{
  "config": {"formato": "vertical", "legendas": true},          # opcional, sobrescreve CLI
  "clipes": [
    {"frase": "F003"},                                            # frase inteira
    {"frase": "F010", "de": 2, "ate": 14},                        # só palavras 2..14 (inclusive)
    {"frase": "F011", "pular": [[4, 6]]},                         # frase sem as palavras 4..6
    {"arq": 0, "ini": 83.20, "fim": 88.75},                       # tempo manual (s)
    {"arq": 0, "ini": 1.0, "fim": 5.2, "fim_exato": true},        # sem snap no fim (não come "s" final)
    {"arq": 0, "ini": 1.0, "fim": 5.2, "exato": true},            # sem snap nem compressão (cortes já precisos)
    ...
  ]
}

Uso:
  python3 renderizar.py cortes.json --frases trabalho/frases.json --saida final/video.mp4 \
      [--formato vertical|horizontal|original] [--zoom 1.08] [--legendas] [--rascunho]
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_util import Audio  # noqa: E402


# ---------------------------------------------------------------- resolução de clipes
def resolver(clipes, F):
    por_id = {f["id"]: f for f in F["frases"]}
    todas = {}  # palavras por arquivo, ordenadas (para saber onde começa a próxima fala)
    for f in F["frases"]:
        todas.setdefault(f["arq"], []).extend(f["palavras"])
    for v in todas.values():
        v.sort(key=lambda w: w["ini"])
    res = []
    for c in clipes:
        if "frase" in c:
            if c["frase"] not in por_id:
                raise SystemExit(f"ERRO: frase {c['frase']} não existe em frases.json")
            f = por_id[c["frase"]]
            if c.get("texto"):  # trava de segurança: o texto esperado precisa bater com a frase
                from rapidfuzz import fuzz
                if fuzz.partial_ratio(c["texto"].lower(), f["texto"].lower()) < 80:
                    raise SystemExit(f"ERRO: {c['frase']} agora é \"{f['texto']}\", não \"{c['texto']}\". "
                                     "O mapa foi refeito? Reescreva cortes.json com o mapa atual.")
            ws = f["palavras"]
            de, ate = c.get("de", 0), c.get("ate", len(ws) - 1)
            pular = [tuple(p) for p in c.get("pular", [])]
            # quebra em pedaços contínuos quando há palavras puladas
            pedacos, atual = [], []
            for k in range(de, ate + 1):
                if any(p0 <= k <= p1 for p0, p1 in pular):
                    if atual:
                        pedacos.append(atual)
                    atual = []
                else:
                    atual.append(ws[k])
            if atual:
                pedacos.append(atual)
            for p in pedacos:
                res.append({"arq": f["arq"], "arquivo": (F.get("arquivos") or {f["arq"]: f["arquivo"]})[f["arq"]], "audio": f["audio"],
                            "ini": p[0]["ini"], "fim": p[-1]["fim"], "palavras": p, "nota": c.get("nota", f["id"])})
        else:
            arq = c["arq"]
            ref = next(f for f in F["frases"] if f["arq"] == arq)
            ws = [w for w in todas[arq] if w["ini"] >= c["ini"] - 0.05 and w["fim"] <= c["fim"] + 0.05]
            res.append({"arq": arq, "arquivo": (F.get("arquivos") or {arq: ref["arquivo"]})[arq], "audio": ref["audio"], "ini": c["ini"],
                        "fim": c["fim"], "palavras": ws, "nota": c.get("nota", "manual"),
                        "fim_exato": c.get("fim_exato", False), "exato": c.get("exato", False),
                        **{k: c[k] for k in ("rot", "zx", "cx", "cy") if k in c}})
    return res, todas


def refinar(clipes, todas, cfg):
    """Snap em silêncio + padding + compressão de pausas → segmentos finais."""
    segs = []
    for c in clipes:
        if c.get("exato"):   # trecho já calculado com precisão (ex.: editar.py cortes-auto): entra como está
            segs.append({"arq": c["arq"], "arquivo": c["arquivo"], "ini": round(c["ini"], 3), "fim": round(c["fim"], 3),
                         "palavras": c["palavras"], "nota": c["nota"],
                         **{k: c[k] for k in ("rot", "zx", "cx", "cy") if k in c}})
            continue
        au = Audio.get(c["audio"])
        lista = todas[c["arq"]]
        prev_fim = max([w["fim"] for w in lista if w["fim"] <= c["ini"] + 0.01 and w not in c["palavras"]] or [0])
        prox_ini = min([w["ini"] for w in lista if w["ini"] >= c["fim"] - 0.01 and w not in c["palavras"]] or [au.dur])
        w0, w1 = c["palavras"][0] if c["palavras"] else None, c["palavras"][-1] if c["palavras"] else None
        s = au.snap(c["ini"], 0.22, 0.04, "antes")
        e = au.snap(c["fim"], 0.04, 0.35, "depois")
        # aperta até a fala real (Whisper às vezes deixa silêncio dentro da 1ª/última palavra)
        s = au.inicio_fala(s, w0["fim"] if w0 else c["fim"]) - cfg["pad_ini"]
        e = au.fim_fala(e, w1["ini"] if w1 else c["ini"]) + cfg["pad_fim"]
        if c.get("fim_exato"):   # final com som fraco (ex.: "s" de "líquidos") que o snap cortaria
            e = c["fim"]
        s = max(s, prev_fim + 0.02, 0)
        e = min(e, prox_ini - 0.02, au.dur)
        if e - s < 0.15:
            s, e = c["ini"] - 0.03, c["fim"] + 0.05
        # comprime silêncios internos
        cortes_internos = au.silencios(s + 0.05, e - 0.05, cfg["max_pausa"])
        pontos = [s]
        for a, b in cortes_internos:
            meio = cfg["respiro"] / 2
            pontos += [a + meio, b - meio]
        pontos.append(e)
        for k in range(0, len(pontos), 2):
            a, b = pontos[k], pontos[k + 1]
            if b - a > 0.08:
                ws = [w for w in c["palavras"] if w["ini"] >= a - 0.1 and w["fim"] <= b + 0.1]
                segs.append({"arq": c["arq"], "arquivo": c["arquivo"], "ini": round(a, 3), "fim": round(b, 3),
                             "palavras": ws, "nota": c["nota"]})
    return segs


# ---------------------------------------------------------------- vídeo
def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    st = json.loads(out)["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    w, h = st["width"], st["height"]
    rot = 0
    for sd in st.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    return w, h, fps


def alvo(formato, w, h, rascunho):
    if formato == "vertical":
        W, H = 1080, 1920
    elif formato == "horizontal":
        W, H = 1920, 1080
    elif formato == "quadrado":
        W, H = 1080, 1080
    else:
        W, H = w - w % 2, h - h % 2
    if rascunho:
        W, H = (W // 2) - (W // 2) % 2, (H // 2) - (H // 2) % 2
    return W, H


def filtro_video(W, H, zoom, fps, cx, cy, rot=0.0):
    # recorta para o aspecto alvo (cover), aplica zoom no centro escolhido, escala
    # rot (graus, + = horário) endireita take torto; o zoom compensa para não aparecer canto preto
    # rot também pode ser lista [[t, graus], ...] (t em s desde o início do trecho): ângulo varia no tempo
    # (take de câmera na mão que vai entortando); interpolação linear, zoom pelo maior ângulo
    import math
    ar = W / H
    pre = ""
    if isinstance(rot, (list, tuple)):
        pts = sorted((float(a), float(b)) for a, b in rot)
        mx = max(abs(b) for _, b in pts)
        if mx > 0.05:
            ex = f"{math.radians(pts[-1][1]):.6f}"
            for (t0, a0), (t1, a1) in reversed(list(zip(pts, pts[1:]))):
                r0, r1 = math.radians(a0), math.radians(a1)
                ex = f"if(lt(t\\,{t1:.3f})\\,{r0:.6f}+({r1 - r0:.6f})*(t-{t0:.3f})/{max(t1 - t0, 1e-3):.3f}\\,{ex})"
            ex = f"if(lt(t\\,{pts[0][0]:.3f})\\,{math.radians(pts[0][1]):.6f}\\,{ex})"
            t = math.radians(mx); r = max(H / W, W / H)
            fr = (math.cos(t) + r * math.sin(t)) * 1.005
            zoom = zoom * fr
            pre = f"rotate='{ex}':ow=iw:oh=ih:c=black,"
    elif abs(rot) > 0.05:
        t = math.radians(abs(rot)); r = max(H / W, W / H)
        fr = (math.cos(t) + r * math.sin(t)) * 1.005
        zoom = zoom * fr
        pre = f"rotate={math.radians(rot):.6f}:ow=iw:oh=ih:c=black,"
    if pre:   # com rotação, o recorte deslocado não pode sair da área sem canto preto
        def lim(c):
            folga = max(0.0, (1 / fr - 1 / zoom) / 2); amp = 1 - 1 / zoom
            return 0.5 if amp <= 0 else 0.5 + max(-folga, min(folga, (c - 0.5) * amp)) / amp
        cx, cy = lim(cx), lim(cy)
    f = pre + (f"crop='min(iw,ih*{ar})/{zoom}':'min(ih,iw/{ar})/{zoom}':"
         f"'(iw-min(iw,ih*{ar})/{zoom})*{cx}':'(ih-min(ih,iw/{ar})/{zoom})*{cy}',"
         f"scale={W}:{H}:flags=lanczos,setsar=1,"
         + ("unsharp=5:5:0.55:5:5:0," if zoom > 1.04 else "")   # zoom amolece: devolve a nitidez do original
         + f"fps={fps},format=yuv420p")
    return f


def ts(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def srt_ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def tc(t, fps):
    fr = int(round(t * fps))
    f = int(round(fps))
    return f"{fr // (3600 * f):02d}:{fr // (60 * f) % 60:02d}:{fr // f % 60:02d}:{fr % f:02d}"


def legendas(segs, W, H, caminho_ass, caminho_srt, max_palavras=3):
    palavras, off = [], 0.0
    for s in segs:
        for w in s["palavras"]:
            a = max(w["ini"], s["ini"]) - s["ini"] + off
            b = min(w["fim"], s["fim"]) - s["ini"] + off
            if b > a:
                palavras.append((a, b, w["w"]))
        off += s["fim"] - s["ini"]
    grupos, g = [], []
    for p in palavras:
        if g and (len(g) >= max_palavras or p[0] - g[-1][1] > 0.35 or g[-1][2][-1:] in ".?!,"):
            grupos.append(g)
            g = []
        g.append(p)
    if g:
        grupos.append(g)
    fs = int(H * (0.045 if H > W else 0.065))
    mv = int(H * (0.28 if H > W else 0.10))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,DejaVu Sans,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,{max(3, fs // 12)},2,2,60,60,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, srt = [], []
    limpa = lambda x: x.strip().strip(",.;:").upper()  # noqa: E731
    for n, g in enumerate(grupos, 1):
        fim_g = g[-1][1] if n == len(grupos) else min(grupos[n][0][0], g[-1][1] + 0.4)
        for i, (a, b, _) in enumerate(g):
            b2 = g[i + 1][0] if i + 1 < len(g) else fim_g
            txt = " ".join(("{\\c&H00E5FF&\\fscx108\\fscy108}" + limpa(x) + "{\\r}") if j == i else limpa(x)
                           for j, (_, _, x) in enumerate(g))
            ev.append(f"Dialogue: 0,{ts(a)},{ts(b2)},Leg,,0,0,0,,{txt}")
        srt.append(f"{n}\n{srt_ts(g[0][0])} --> {srt_ts(fim_g)}\n{' '.join(x.strip() for _, _, x in g)}\n")
    open(caminho_ass, "w").write(head + "\n".join(ev) + "\n")
    open(caminho_srt, "w").write("\n".join(srt))


def edl(segs, fps, caminho):
    L = ["TITLE: DECUPAGEM", "FCM: NON-DROP FRAME", ""]
    rec = 0.0
    for i, s in enumerate(segs, 1):
        d = s["fim"] - s["ini"]
        L.append(f"{i:03d}  AX       AA/V  C        {tc(s['ini'], fps)} {tc(s['fim'], fps)} "
                 f"{tc(rec, fps)} {tc(rec + d, fps)}")
        L.append(f"* FROM CLIP NAME: {os.path.basename(s['arquivo'])}")
        L.append("")
        rec += d
    open(caminho, "w").write("\n".join(L))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg falhou:\n" + " ".join(cmd) + "\n" + r.stderr[-3000:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cortes")
    ap.add_argument("--frases", default="trabalho/frases.json")
    ap.add_argument("--saida", default="final/video.mp4")
    ap.add_argument("--formato", default="original", choices=["original", "vertical", "horizontal", "quadrado"])
    ap.add_argument("--zoom", type=float, default=1.08, help="punch-in alternado nos jump cuts (1 = desliga)")
    ap.add_argument("--centro-x", type=float, default=0.5, help="0=esquerda 0.5=centro 1=direita (enquadramento)")
    ap.add_argument("--centro-y", type=float, default=0.4, help="0=topo 0.5=centro (0.4 favorece o rosto)")
    ap.add_argument("--legendas", action="store_true")
    ap.add_argument("--max-pausa", type=float, default=0.45, help="silêncio interno acima disso é encurtado")
    ap.add_argument("--respiro", type=float, default=0.20, help="quanto de pausa sobra num silêncio encurtado")
    ap.add_argument("--pad-ini", type=float, default=0.06, help="folga antes da 1ª palavra")
    ap.add_argument("--pad-fim", type=float, default=0.10, help="folga depois da última palavra")
    ap.add_argument("--loudnorm", type=float, default=-14.0, help="LUFS alvo (0 desliga)")
    ap.add_argument("--rascunho", action="store_true", help="meia resolução e encode rápido para revisar")
    ap.add_argument("--crf", type=int, default=14, help="qualidade do encode (menor = melhor; 10 = máxima)")
    a = ap.parse_args()

    D = json.load(open(a.cortes))
    for k, v in D.get("config", {}).items():
        setattr(a, k.replace("-", "_"), v)
    F = json.load(open(a.frases))
    cfg = {"pad_ini": a.pad_ini, "pad_fim": a.pad_fim, "max_pausa": a.max_pausa, "respiro": a.respiro}

    clipes, todas = resolver(D["clipes"], F)
    segs = refinar(clipes, todas, cfg)
    w, h, fps = probe(segs[0]["arquivo"])
    fps = round(fps, 3) if abs(fps - round(fps)) > 0.01 else round(fps)
    W, H = alvo(a.formato, w, h, a.rascunho)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="decup_")
    preset, crf = ("ultrafast", 26) if a.rascunho else ("slow", a.crf)

    # SINCRONIA: cada pedaço tem um número INTEIRO de quadros, e o áudio é montado amostra por amostra
    # a partir do original com exatamente essa duração. A imagem é juntada sem recomprimir e o áudio entra
    # inteiro de uma vez (sem AAC por pedaço: o "enchimento" do AAC em cada pedaço somava atraso, que
    # chegava a mais de 1 s num vídeo de 4–5 min com dezenas de cortes).
    import numpy as np
    import wave
    SR = 48000
    fps_f = float(fps)
    zoom_atual, lista, audios = 1.0, [], []
    for i, s in enumerate(segs):
        # alterna zoom só em jump cut (mesmo arquivo, sequencial); troca de arquivo = plano novo
        if i > 0 and a.zoom > 1 and s["arq"] == segs[i - 1]["arq"]:
            zoom_atual = a.zoom if zoom_atual == 1.0 else 1.0
        elif i > 0:
            zoom_atual = 1.0
        s["zoom"] = zoom_atual
        # por take (config rot/zx/cx/cy = {arq: valor}); um clipe pode sobrescrever com as mesmas chaves
        rot = s.get("rot", getattr(a, "rot", {}).get(str(s["arq"]), 0)) or 0
        rot = [[t - s["ini"], g] for t, g in rot] if isinstance(rot, list) else float(rot)
        zx = float(s.get("zx", getattr(a, "zx", {}).get(str(s["arq"]), 1)) or 1)
        cxa = float(getattr(a, "cx", {}).get(str(s["arq"]), a.centro_x)) if isinstance(getattr(a, "cx", None), dict) else a.centro_x
        cya = float(getattr(a, "cy", {}).get(str(s["arq"]), a.centro_y)) if isinstance(getattr(a, "cy", None), dict) else a.centro_y
        cxa, cya = float(s.get("cx", cxa)), float(s.get("cy", cya))
        s["_q"] = {"zx": zx, "cx": cxa, "cy": cya, "rot": rot}   # vai para o relatório (conferência)
        nq = max(1, int(round((s["fim"] - s["ini"]) * fps_f)))   # quadros inteiros
        s["fim"] = round(s["ini"] + nq / fps_f, 6)
        d = nq / fps_f
        out = os.path.join(tmp, f"{i:04d}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s['ini']:.4f}", "-i", s["arquivo"], "-frames:v", str(nq),
             "-vf", filtro_video(W, H, zoom_atual * zx, fps, cxa, cya, rot)
             + ",tpad=stop_mode=clone:stop=3", "-an",   # bruto acabou 1-3 quadros antes do corte: completa, senão a imagem adianta dali em diante
             "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-video_track_timescale", "90000", out])
        lista.append(out)
        # áudio do pedaço: exatamente d segundos (n amostras), com micro-fade (sem estalo)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s['ini']:.4f}", "-i", s["arquivo"], "-t", f"{d + 0.05:.4f}",
                            "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        pcm = np.frombuffer(r, np.float32).reshape(-1, 2)
        n = int(round(d * SR))
        pcm = np.pad(pcm, ((0, max(0, n - len(pcm))), (0, 0)))[:n].copy()
        f = max(1, min(int(0.015 * SR), n // 4))
        pcm[:f] *= np.linspace(0, 1, f)[:, None]
        pcm[-f:] *= np.linspace(1, 0, f)[:, None]
        audios.append(pcm)
        print(f"  seg {i + 1}/{len(segs)}  arq{s['arq']} {s['ini']:.2f}–{s['fim']:.2f}  zoom {zoom_atual}", flush=True)

    lst = os.path.join(tmp, "lista.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in lista))
    so_video = os.path.join(tmp, "so_video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", so_video])
    wav = os.path.join(tmp, "audio.wav")
    with wave.open(wav, "w") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(np.concatenate(audios), -1, 1) * 32767).astype(np.int16).tobytes())
    juntado = os.path.join(tmp, "juntado.mkv")
    run(["ffmpeg", "-y", "-v", "error", "-i", so_video, "-i", wav, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "pcm_s16le", juntado])

    base = os.path.splitext(a.saida)[0]
    legendas(segs, W, H, base + ".ass", base + ".srt")
    edl(segs, fps, base + ".edl")

    # apad+asetpts: o loudnorm sozinho deixa um buraco de ~60-90 ms no som perto do fim (falha e boca fora de sincronia)
    dur_af = sum(s["fim"] - s["ini"] for s in segs)
    af = f"apad=pad_dur=1,loudnorm=I={a.loudnorm}:TP=-1.5:LRA=11,asetpts=N/SR/TB,atrim=end={dur_af:.4f}" if a.loudnorm else "anull"
    if a.legendas:
        ass = base + ".ass"
        run(["ffmpeg", "-y", "-v", "error", "-i", juntado, "-vf", f"ass={ass}", "-af", af,
             "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-c:a", "aac", "-b:a", "192k",
             "-movflags", "+faststart", a.saida])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", juntado, "-af", af, "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.saida])
    shutil.rmtree(tmp, ignore_errors=True)

    final = sum(s["fim"] - s["ini"] for s in segs)
    rel = {"segmentos": len(segs), "clipes_escolhidos": len(clipes), "duracao_final_s": round(final, 2),
           "formato": f"{W}x{H}@{fps}", "saida": os.path.abspath(a.saida),
           "extras": [base + ".srt", base + ".ass", base + ".edl"],
           "segmentos_detalhe": [{**{k: s[k] for k in ("arq", "ini", "fim", "zoom", "nota", "arquivo")}, **s.get("_q", {})}
                                 for s in segs]}
    json.dump(rel, open(base + "_relatorio.json", "w"), ensure_ascii=False, indent=1)
    print(f"\nPRONTO: {a.saida}  ({final:.1f}s, {len(segs)} cortes, {W}x{H})")
    print(f"Extras: {base}.srt (legenda), {base}.edl (Premiere/DaVinci), {base}_relatorio.json")


if __name__ == "__main__":
    main()
