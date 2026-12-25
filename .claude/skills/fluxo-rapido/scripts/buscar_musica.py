"""Busca música de fundo PRONTA na internet (nada de gerar, nada de Magnific) e baixa as candidatas.

Fonte: Mixkit (mixkit.co) — licença gratuita para uso comercial em vídeo, sem crédito obrigatório
(não pode revender/redistribuir a música sozinha). Pixabay e Chosic bloqueiam acesso automático daqui.

  python3 buscar_musica.py --estilo lofi --saida ~/projetos/x/trilha [--n 8] [--sem-voz]

Estilos (categorias/tags do Mixkit): lofi, chill, ambient, calm, piano, corporate, jazz, pop, ou qualquer
caminho do site (ex.: "tag/relaxing"). Para cada faixa: duração, bpm aproximado, se tem voz (Whisper) e o
ponto onde o groove entra cheio (use em --musica-ini, para a música começar cheia no 1º quadro).
Grava candidatas.md na pasta. Escolha a que combina com o clima do vídeo e passe em --musica.
"""
import argparse
import html
import os
import re
import subprocess
import urllib.request

import numpy as np

ESTILOS = {
    "lofi": ["lo-fi-beats", "chillout"],
    "chill": ["chillout", "lo-fi-beats"],
    "ambient": ["ambient", "tag/calm"],
    "calm": ["tag/calm", "ambient"],
    "piano": ["instrument/piano", "tag/calm"],
    "corporate": ["corporate-music", "tag/business"],
    "jazz": ["jazz", "smooth-jazz"],
    "pop": ["pop", "indie-pop"],
}
UA = {"User-Agent": "Mozilla/5.0"}


def pagina(caminho):
    url = f"https://mixkit.co/free-stock-music/{caminho.strip('/')}/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as f:
            s = f.read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"  (sem acesso a {url}: {e})")
        return []
    ids = list(dict.fromkeys(re.findall(r"assets\.mixkit\.co/music/(\d+)/", s)))
    tit = [html.unescape(t.strip()) for t in re.findall(r"<h2[^>]*>\s*([^<]{2,60})</h2>", s)]
    return list(zip(ids, tit + [""] * (len(ids) - len(tit))))


def carregar(arq, sr=11025):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", arq, "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16) / 32768.0, sr


def analisar(arq):
    y, sr = carregar(arq)
    hop = 256
    e = np.array([np.sqrt((y[i:i + 512] ** 2).mean()) for i in range(0, len(y) - 512, hop)])
    on = np.maximum(np.diff(e), 0)
    on = on - on.mean()
    n = min(len(on), 6000)
    ac = np.correlate(on[:n], on[:n], "full")[n - 1:]
    fr = sr / hop
    lo, hi = int(fr * 60 / 160), int(fr * 60 / 60)
    bpm = 60 * fr / (lo + int(np.argmax(ac[lo:hi])))
    # ponto onde a música fica "cheia": 1ª janela de 2 s com energia >= 80% da mediana da faixa
    jan = int(2 * fr)
    db = 20 * np.log10(np.convolve(e, np.ones(jan) / jan, "valid") + 1e-9)
    alvo = np.median(db) - 2
    cheia = next((i for i, v in enumerate(db) if v >= alvo), 0) / fr
    return len(y) / sr, bpm, cheia


def tem_voz(arq):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return "?"
    global _M
    if "_M" not in globals():
        _M = WhisperModel("large-v3-turbo", compute_type="int8")
    segs, _ = _M.transcribe(arq, vad_filter=True, no_speech_threshold=0.5)
    txt = " ".join(s.text.strip() for s in segs if s.no_speech_prob < 0.5 and len(s.text.split()) >= 3)
    return txt[:60] or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estilo", default="lofi")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--sem-voz", action="store_true", help="pula a checagem de voz (mais rápido)")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    faixas = []
    for c in ESTILOS.get(a.estilo, [a.estilo]):
        for fid, t in pagina(c):
            if fid not in [f[0] for f in faixas]:
                faixas.append((fid, t))
    faixas = faixas[:a.n]
    if not faixas:
        raise SystemExit("nenhuma faixa encontrada (sem acesso ao Mixkit?). Peça a trilha ao cliente.")
    linhas = ["# Candidatas (Mixkit, licença livre p/ uso comercial em vídeo)", "",
              "| arquivo | título | duração | bpm~ | entra cheia em | voz? | link |", "|---|---|---|---|---|---|---|"]
    for fid, t in faixas:
        nome = re.sub(r"[^a-z0-9]+", "_", (t or fid).lower()).strip("_") + f"_{fid}.mp3"
        dest = os.path.join(a.saida, nome)
        if not os.path.exists(dest):
            urllib.request.urlretrieve(f"https://assets.mixkit.co/music/{fid}/{fid}.mp3", dest)
        dur, bpm, cheia = analisar(dest)
        voz = "-" if a.sem_voz else (tem_voz(dest) or "não")
        linhas.append(f"| {nome} | {t} | {dur:.0f}s | {bpm:.0f} | {cheia:.1f}s | {voz} | https://mixkit.co/free-stock-music/ |")
        print(f"{nome:40s} {dur:5.0f}s bpm~{bpm:4.0f} cheia em {cheia:5.1f}s voz: {voz}", flush=True)
    open(os.path.join(a.saida, "candidatas.md"), "w").write("\n".join(linhas) + "\n")
    print(f"\n→ {a.saida}/candidatas.md. Use: --musica <arquivo> e --musica-ini <entra cheia em>")


if __name__ == "__main__":
    main()
