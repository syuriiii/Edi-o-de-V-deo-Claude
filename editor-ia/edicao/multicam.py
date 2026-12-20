"""Multicâmera com o MESMO áudio: sincroniza as câmeras pelo som e mede onde cada imagem presta.

Convenção (vale para o projeto inteiro): existe UMA linha do tempo, a do ÁUDIO MESTRE.
  tempo_na_camera_k = tempo_mestre + offset_k
O áudio do vídeo final vem SEMPRE do mestre; as câmeras só emprestam imagem. Por isso trocar de
ângulo nunca dessincroniza a boca nem muda a ordem da fala.
"""
import os

import numpy as np

from .util import SR, extrair_wav, ler_wav, rms_quadros, sh, sonda

ENV_HZ = 200  # resolução do envelope de sincronia (5 ms)


def _envelope(x, sr):
    n = sr // ENV_HZ
    m = len(x) // n
    e = np.log(np.sqrt((x[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-5)
    on = np.maximum(np.diff(e, prepend=e[0]), 0)          # ataques (sílabas) — robusto a mic diferente
    return (on - on.mean()) / (on.std() + 1e-9)


def _xcorr(a, b):
    """Atraso d (amostras) que maximiza a[t] ~ b[t + d]. Via FFT."""
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)
    c = np.concatenate([c[-(len(a) - 1):], c[: len(b)]])
    lags = np.arange(-(len(a) - 1), len(b))
    i = int(np.argmax(c))
    pico = (c[i] - c.mean()) / (c.std() + 1e-9)          # confiança: quantos desvios o pico se destaca
    return int(lags[i]), float(pico)


def offset(mestre, outro, sr=SR):
    """Segundos tais que outro(t + off) == mestre(t). Grosso pelo envelope (5 ms), fino na amostra (1/16000 s),
    medido em 3 janelas (25/50/75% do trecho em comum) — a mediana descarta uma janela com ruído."""
    d, conf = _xcorr(_envelope(mestre, sr), _envelope(outro, sr))
    grosso = d / ENV_HZ
    a0 = max(0.0, -grosso)
    a1 = min(len(mestre) / sr, len(outro) / sr - grosso)
    jan, folga, finos = 6.0, 0.03, []
    for frac in (0.25, 0.5, 0.75):
        c = a0 + (a1 - a0) * frac
        ini_m = int((c - jan / 2) * sr)
        ini_o = int((c - jan / 2 + grosso - folga) * sr)
        if ini_m < 0 or ini_o < 0 or a1 - a0 < jan + 1:
            continue
        a = mestre[ini_m: ini_m + int(jan * sr)]
        b = outro[ini_o: ini_o + int((jan + 2 * folga) * sr)]
        if len(b) < len(a) + int(2 * folga * sr):
            continue
        cc = np.correlate(b, a, mode="valid")
        finos.append(grosso - folga + int(np.argmax(cc)) / sr)
    if finos:
        fino = float(np.median(finos))
        if abs(fino - grosso) < 0.025:
            return round(fino, 5), conf
    return grosso, conf


def qualidade_voz(x, sr=SR):
    """Quanto mais alto, mais perto/limpa a voz (p95 - p20 do nível em dB)."""
    r, _ = rms_quadros(x, sr)
    d = 20 * np.log10(r)
    return float(np.percentile(d, 95) - np.percentile(d, 20))


def imagem_por_segundo(video, saida_npz):
    """Luma média e nitidez por keyframe (rápido mesmo em 4K). Marca trechos ruins (preto, borrado, tampado)."""
    if os.path.exists(saida_npz):
        return dict(np.load(saida_npz))
    w, h = 96, 54
    raw = __import__("subprocess").run(
        ["ffmpeg", "-v", "error", "-skip_frame", "nokey", "-i", video, "-vf", f"scale={w}:{h},format=gray",
         "-vsync", "vfr", "-f", "rawvideo", "-frame_pts", "1", "-"], capture_output=True).stdout
    tempos = sh(["ffprobe", "-v", "error", "-skip_frame", "nokey", "-select_streams", "v:0", "-show_entries",
                 "frame=pts_time", "-of", "csv=p=0", video]).split()
    q = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    t = np.array([float(x.strip(",")) for x in tempos if x.strip(",")][: len(q)])
    q = q[: len(t)]
    luma = q.mean((1, 2))
    lap = np.abs(q[:, 1:-1, 1:-1] * 4 - q[:, :-2, 1:-1] - q[:, 2:, 1:-1] - q[:, 1:-1, :-2] - q[:, 1:-1, 2:]).mean((1, 2))
    np.savez(saida_npz, t=t, luma=luma, nitidez=lap)
    return {"t": t, "luma": luma, "nitidez": lap}


def trechos_ruins(img, offset_cam):
    """Lista [ini, fim] em tempo MESTRE onde a imagem da câmera não deve ser usada."""
    t, luma, nit = img["t"], img["luma"], img["nitidez"]
    if len(t) == 0:
        return []
    ruim = (luma < 18) | (nit < 0.45 * np.median(nit))
    out = []
    for i in np.where(ruim)[0]:
        a, b = t[i] - 0.6 - offset_cam, t[i] + 0.6 - offset_cam
        if out and a <= out[-1][1]:
            out[-1][1] = b
        else:
            out.append([round(a, 2), round(b, 2)])
    return out


def analisar(videos, pasta, mestre=None):
    """Sincroniza N câmeras. Retorna o dicionário gravado em trabalho/multicam.json."""
    wavs = [extrair_wav(v, os.path.join(pasta, f"cam{i}.wav")) for i, v in enumerate(videos)]
    sinais = [ler_wav(w)[0] for w in wavs]
    notas = [qualidade_voz(s) for s in sinais]
    m = int(np.argmax(notas)) if mestre is None else mestre
    cams = []
    for i, v in enumerate(videos):
        info = sonda(v)
        off, conf = (0.0, 99.0) if i == m else offset(sinais[m], sinais[i])
        img = imagem_por_segundo(v, os.path.join(pasta, f"cam{i}_img.npz"))
        cams.append({"arq": os.path.abspath(v), "offset": round(off, 4), "confianca": round(conf, 1),
                     "cobre": [round(-off, 3), round(info["dur"] - off, 3)], "nota_voz": round(notas[i], 1),
                     "ruins": trechos_ruins(img, off), **{k: info[k] for k in ("w", "h", "fps", "hdr", "dur")}})
    return {"mestre": m, "audio_mestre": os.path.abspath(wavs[m]), "cameras": cams}
