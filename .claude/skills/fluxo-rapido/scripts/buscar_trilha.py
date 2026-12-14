#!/usr/bin/env python3
"""Busca trilha instrumental na internet (Mixkit: licença livre, uso comercial em vídeo, sem crédito obrigatório).

Substitui a geração de música no Magnific (a chave passou a ser recusada).

  # 1) listar faixas por estilo (tags do Mixkit: fashion, corporate, beauty, lifestyle, relaxation, christmas, ...)
  python3 buscar_trilha.py listar --tags fashion,lifestyle
  # 2) baixar e conferir as candidatas (voz cantada? bpm? onde entra o groove cheio?)
  python3 buscar_trilha.py conferir 132 131 288 --saida ~/projetos/x/musica
  # 3) render com a escolhida:  --musica musica/mk_132.mp3 --musica-ini <groove> --musica-db -6 --duck 2 (RB) --musica-fade-in 0.05

O "groove" é o ponto em que a faixa já está cheia (depois da introdução): use em --musica-ini para a
música começar cheia no 1º quadro.
"""
import argparse
import html
import os
import re
import subprocess
import urllib.request

import numpy as np

UA = {"User-Agent": "Mozilla/5.0"}


def baixar(url, dest=None):
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    if dest:
        open(dest, "wb").write(r)
    return r


def listar(tags):
    vistos = {}
    for t in tags:
        try:
            s = baixar(f"https://mixkit.co/free-stock-music/tag/{t}/").decode("utf-8", "ignore")
        except Exception as e:
            print(f"(tag {t}: {e})")
            continue
        for m in re.finditer(r"https://assets\.mixkit\.co/music/(\d+)/\d+\.mp3", s):
            bloco = s[m.start():m.start() + 6000]
            ti = re.search(r"item-grid-card__title[^>]*>\s*([^<]+)", bloco)
            du = re.search(r'data-test-id="duration"[^>]*>\s*([^<]+)', bloco)
            if not ti:
                continue
            tg = list(dict.fromkeys(re.findall(r"/free-stock-music/tag/([a-z-]+)/", bloco)))[:4]
            vistos.setdefault(m.group(1), (html.unescape(ti.group(1).strip()), du.group(1).strip() if du else "", tg, t))
    for i, (ti, du, tg, t) in vistos.items():
        print(f"{i:>5}  {ti:<32} {du:>5}  [{t}] {', '.join(tg)}")


def pcm(f, sr, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss else []) + (["-t", str(t)] if t else [])
    cmd += ["-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)


def bpm(x, sr=11025, hop=256):
    fr = len(x) // hop - 4
    S = np.abs(np.array([np.fft.rfft(x[i * hop:i * hop + 1024] * np.hanning(1024)) for i in range(fr)]))
    on = np.maximum(np.diff(np.log1p(S), axis=0), 0).sum(1)
    on -= on.mean()
    ac = np.correlate(on, on, "full")[len(on) - 1:]
    lag = np.arange(len(ac)) / (sr / hop)
    sel = (lag > 60 / 180) & (lag < 60 / 70)
    return 60 / lag[sel][np.argmax(ac[sel])]


def groove(f):
    """1º segundo em que o volume chega perto do nível 'cheio' da faixa, ajustado para a batida forte."""
    x = pcm(f, 8000)
    r = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 8000] ** 2)) + 1e-9) for i in range(0, len(x) - 8000, 8000)])
    cheio = np.percentile(r, 70)
    s0 = int(np.argmax(r >= cheio - 2.5))
    y = pcm(f, 11025, ss=max(0, s0 - 0.8), t=1.8)
    e = np.array([np.sum(y[i:i + 128] ** 2) for i in range(0, len(y) - 128, 128)])
    on = np.maximum(np.diff(e), 0)
    k = int(np.argmax(on >= 0.6 * on.max()))  # 1ª batida forte (não a maior, que pode ser a do meio do compasso)
    return max(0.0, max(0.0, s0 - 0.8) + k * 128 / 11025 - 0.02)


def conferir(ids, saida):
    os.makedirs(saida, exist_ok=True)
    from faster_whisper import WhisperModel
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    for i in ids:
        f = os.path.join(saida, f"mk_{i}.mp3")
        if not os.path.exists(f):
            baixar(f"https://assets.mixkit.co/music/{i}/{i}.mp3", f)
        segs, _ = m.transcribe(f, vad_filter=True)
        voz = " ".join(s.text.strip() for s in segs if s.no_speech_prob < 0.5)
        print(f"{f}: bpm~{bpm(pcm(f, 11025, t=60)):.0f} | groove em {groove(f):.2f}s | "
              f"voz cantada: {('SIM: ' + voz[:60]) if voz else 'não'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("listar")
    a1.add_argument("--tags", default="fashion,lifestyle")
    a2 = sp.add_parser("conferir")
    a2.add_argument("ids", nargs="+")
    a2.add_argument("--saida", default="musica")
    a = ap.parse_args()
    listar(a.tags.split(",")) if a.cmd == "listar" else conferir(a.ids, a.saida)
