#!/usr/bin/env python3
"""CONFERÊNCIA DO VÍDEO FINAL (depois de B-roll, motion, legenda) — vale para qualquer cliente.

  conferir_final.py <projeto> --video final/NOME.mp4 [--base final/decupado.mp4] [--offset 0]

Compara o vídeo final com a base decupada, quadro a quadro: onde a imagem difere, há B-roll/motion/tela dividida.
Com isso acha sozinho cada entrada e saída e cruza com os cortes:
  - SOBRA NO TAKE SEGUINTE: B-roll/motion passa do corte e termina em cima da take nova
  - TERMINA ANTES: acaba um instante antes do corte e o apresentador pisca na tela
  - PISCA NA ENTRADA: a take nova aparece um instante antes de o B-roll/motion entrar
  - PISCA ENTRE DOIS: o apresentador aparece por um instante entre dois B-rolls/motions
  - COISA EM CIMA DO ROSTO: texto/motion cobrindo olhos-boca com o apresentador em tela
  - TELA PRETA, IMAGEM CONGELADA (com o apresentador em tela), RESOLUÇÃO/QUALIDADE baixa, FINAL SECO
Grava conferencia_final.json/.md e folha_final.jpg (por B-roll/motion: meio, fim, e os quadros logo depois da saída).
Texto cortado em card, erro de português e B-roll que não combina com a fala NÃO dão para medir: OLHE a folha.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "decupagem-profissional", "scripts"))
from fala import buracos  # noqa: E402
from medir_inclinacao import quadro, rosto  # noqa: E402

FPS, W, H = 30, 54, 96
MIN = 10          # B-roll/motion = diferença por 10+ quadros (transição curta não conta)
TOL = 0.30        # s: a transição de saída pode cobrir o corte por até isso
PISCA = 0.50      # s: apresentador em tela menos que isso = "pisca"


def ler(v):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", v, "-vf", f"fps={FPS},scale={W}:{H}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.float32)


def corr(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto"); ap.add_argument("--video", required=True)
    ap.add_argument("--base", default="final/decupado.mp4"); ap.add_argument("--offset", type=float, default=0.0)
    a = ap.parse_args()
    P = os.path.abspath(os.path.expanduser(a.projeto))
    cam = lambda x: x if os.path.isabs(x) else (os.path.join(P, x) if os.path.exists(os.path.join(P, x)) else os.path.abspath(x))
    V, B = cam(a.video), cam(a.base)
    rel = json.load(open(os.path.join(P, "final", "decupado_relatorio.json")))["segmentos_detalhe"]
    cortes, t = [], a.offset
    for i, s in enumerate(rel):
        t += s["fim"] - s["ini"]
        if i < len(rel) - 1:
            cortes.append(t)
    F, D = ler(V), ler(B)
    o = int(round(a.offset * FPS)); n = min(len(F) - o, len(D))
    top = int(H * 0.55)   # acima da faixa da legenda
    c = np.array([max(corr(F[i + o][:top], D[j][:top]) for j in range(max(0, i - 1), min(len(D), i + 2))) for i in range(n)])
    dif = c < 0.75
    if dif.mean() > 0.9:
        sys.exit("REVISÃO: o vídeo final não bate com a base decupada (passe --base com a base certa ou --offset)")
    runs, i = [], 0
    while i < n:
        if dif[i]:
            j = i
            while j < n and dif[j]:
                j += 1
            if j - i >= MIN:
                runs.append(((i + o) / FPS, (j + o) / FPS))
            i = j
        else:
            i += 1
    fim_base = (n + o) / FPS
    al = []
    for k, (s, e) in enumerate(runs):
        nome = f"B-roll/motion {k + 1} ({s:.2f}–{e:.2f}s)"
        prox = runs[k + 1][0] if k + 1 < len(runs) else None
        if e < fim_base - 0.1:
            if prox is not None and prox - e < PISCA:
                al.append((e, "PISCA ENTRE DOIS", f"o apresentador aparece só {prox - e:.2f}s entre {nome} e o seguinte — emende os dois"))
            else:
                antes = [x for x in cortes if s + 0.2 < x < e and e - x <= 1.0]
                depois = [x for x in cortes if 0.07 < x - e < PISCA]
                if antes and e - antes[-1] > TOL:
                    al.append((e, "SOBRA NO TAKE SEGUINTE", f"{nome} passa {e - antes[-1]:.2f}s do corte de {antes[-1]:.2f}s — termine no corte"))
                if depois:
                    al.append((e, "TERMINA ANTES", f"{nome} acaba {depois[0] - e:.2f}s antes do corte de {depois[0]:.2f}s: o apresentador "
                               "pisca — estenda até o corte"))
        ant = [x for x in cortes if TOL < s - x < PISCA]
        if ant and not (k and s - runs[k - 1][1] < PISCA):
            al.append((s, "PISCA NA ENTRADA", f"a take nova aparece {s - ant[-1]:.2f}s antes de entrar {nome} — entre no corte"))
    fora = lambda x, m=0.0: not any(s - m <= x <= e + m for s, e in runs)
    # rosto coberto: diferença entre final e base dentro do rosto, com o apresentador em tela
    x = 0.4 + a.offset
    while x < fim_base - 0.3:
        if fora(x, 0.3) and not any(abs(x - q) < 0.45 for q in cortes):
            bq = quadro(B, x - a.offset); r = rosto(bq)
            if r:
                fq = quadro(V, x).resize(bq.size); fx, fy, fw, fh = r
                cx = (int(fx + .2 * fw), int(fy + .2 * fh), int(fx + .8 * fw), int(fy + .9 * fh))
                d = np.abs(np.asarray(fq.convert("L").crop(cx), float) - np.asarray(bq.convert("L").crop(cx), float))
                if (d > 70).mean() > 0.12:
                    al.append((x, "COISA EM CIMA DO ROSTO", f"{(d > 70).mean() * 100:.0f}% dos olhos/boca cobertos — mude a posição"))
        x += 1.7
    # tela preta / congelada
    for i in np.nonzero(F.reshape(len(F), -1).max(1) < 24)[0][:1]:
        al.append((i / FPS, "TELA PRETA", "quadro preto no vídeo"))
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", V, "-vf", f"crop=iw:ih*0.55:0:0,freezedetect=n=0.002:d=0.5", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    for m in re.finditer(r"freeze_start: ([\d.]+)", r):
        x = float(m.group(1))
        if x < fim_base - 1.2 and fora(x + 0.25, 0.1):
            al.append((x, "IMAGEM CONGELADA", "apresentador parado ≥ 0,5 s"))
    # som
    for t, f in buracos(V):
        al.append((t, "FALHA NO SOM", f"buraco de {f * 1000:.0f} ms no áudio, e o resto sai atrasado da boca — renderize o áudio de novo"))
    # arquivo
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,bit_rate",
                                   "-of", "json", V], capture_output=True, text=True).stdout)["streams"][0]
    if min(q["width"], q["height"]) < 1080:
        al.append((0, "RESOLUÇÃO BAIXA", f"{q['width']}x{q['height']} — entregue em 1080x1920"))
    if int(q.get("bit_rate") or 9e9) < 5e6:
        al.append((0, "QUALIDADE BAIXA", f"{int(q['bit_rate']) / 1e6:.1f} Mbps — renderize com crf menor (≥ 6 Mbps)"))
    # respiro do fim
    pf = os.path.join(P, "trabalho", "final", "palavras.json")
    if os.path.exists(pf):
        ws = json.load(open(pf)); ws = ws["palavras"] if isinstance(ws, dict) else ws
        resto = len(F) / FPS - (ws[-1]["fim"] + a.offset)
        if resto < 0.3:
            al.append((len(F) / FPS, "FINAL SECO", f"só {resto:.2f}s depois da última palavra"))
    al.sort()
    # folha: por B-roll/motion → começo, meio, último quadro, +2 e +8 quadros
    tiles = []
    for k, (s, e) in enumerate(runs):
        for rot, x in (("entra", s + 0.1), ("meio", (s + e) / 2), ("fim", e - 0.35), ("saiu", e + 0.07), ("depois", e + 0.27)):
            im = quadro(V, min(x, len(F) / FPS - 0.1)).resize((270, 480))
            dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 270, 16], fill=(0, 0, 0)); dr.text((4, 2), f"#{k + 1} {rot} {x:.2f}s", fill=(255, 255, 0))
            tiles.append(im)
    folha = os.path.join(P, "folha_final.jpg")
    if tiles:
        cols = 10; rows = (len(tiles) + cols - 1) // cols
        fl = Image.new("RGB", (270 * cols, 480 * rows))
        for i, im in enumerate(tiles):
            fl.paste(im, (270 * (i % cols), 480 * (i // cols)))
        fl.save(folha, quality=85)

    def ident(tt, tp):   # estável: tipo + take + tempo no original
        x = a.offset
        for s in rel:
            d = s["fim"] - s["ini"]
            if x <= tt <= x + d:
                return f"FINAL {tp}|take{s['arq']}|{s['ini'] + tt - x:.1f}"
            x += d
        return f"FINAL {tp}|{tt:.1f}"
    json.dump({"video": V, "video_mtime": os.path.getmtime(V), "folha": folha, "brolls": runs, "cortes": cortes, "alertas":
               [{"id": ident(tt, tp), "tempo": round(tt, 2), "tipo": tp, "detalhe": dt} for tt, tp, dt in al]},
              open(os.path.join(P, "conferencia_final.json"), "w"), ensure_ascii=False, indent=1)
    md = [f"# Conferência do final — {os.path.basename(V)}", "", f"Folha (OLHE): `{folha}`", "",
          "B-roll/motion: " + ", ".join(f"{s:.2f}–{e:.2f}" for s, e in runs), "", f"## {len(al)} alerta(s)", ""]
    md += [f"- {tt:.2f}s **{tp}**: {dt}" for tt, tp, dt in al]
    open(os.path.join(P, "conferencia_final.md"), "w").write("\n".join(md) + "\n")
    print(f"final: {len(al)} alerta(s), {len(runs)} B-roll/motion(s) | folha: {folha}")
    for tt, tp, dt in al:
        print(f"  {tt:6.2f}s  {tp}: {dt}")


if __name__ == "__main__":
    main()
