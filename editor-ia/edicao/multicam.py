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
    jan, folga, finos = 6.0, 0.08, []
    medidas = []
    for frac in (0.1, 0.25, 0.5, 0.75, 0.9):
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
        medidas.append((c, finos[-1]))
    boas = [(c, f) for c, f in medidas if abs(f - grosso) < 0.075]
    if len(boas) >= 3:
        # relógios de celulares diferentes escorregam: offset(t) = a + deriva * t (ajuste robusto)
        cs, fs = np.array([b[0] for b in boas]), np.array([b[1] for b in boas])
        deriva, a = np.polyfit(cs, fs, 1)
        res = np.abs(fs - (a + deriva * cs))
        if res.max() > 0.004 and len(boas) >= 4:          # tira a pior medida e refaz
            k = np.argsort(res)[:-1]
            deriva, a = np.polyfit(cs[k], fs[k], 1)
        if abs(deriva) * (a1 - a0) < 0.004:               # menos de 4 ms no vídeo todo: ignora
            return round(float(np.median(fs)), 5), conf, 0.0
        return round(float(a), 5), conf, float(deriva)
    if finos:
        fino = float(np.median(finos))
        if abs(fino - grosso) < 0.025:
            return round(fino, 5), conf, 0.0
    return grosso, conf, 0.0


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


def trechos_ruins(img, offset_cam, janela=None):
    """Lista [ini, fim] em tempo MESTRE onde a imagem da câmera não deve ser usada."""
    t, luma, nit = img["t"], img["luma"], img["nitidez"]
    if len(t) == 0:
        return []
    # relativo à própria câmera: cena escura de propósito (low-key) não é imagem ruim
    ruim = (luma < min(18, 0.45 * np.median(luma))) | (nit < 0.45 * np.median(nit))
    out = []
    for i in np.where(ruim)[0]:
        a, b = t[i] - 0.6 - offset_cam, t[i] + 0.6 - offset_cam
        if janela and not (janela[0] <= a < janela[1]):
            continue
        if out and a <= out[-1][1]:
            out[-1][1] = b
        else:
            out.append([round(a, 2), round(b, 2)])
    return out


def _phat(x, y):
    n = len(x) + len(y)
    r = np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n))
    return np.fft.irfft(r / (np.abs(r) + 1e-9), n)[: len(y) - len(x) + 1]


def trechos_offset(mestre, outro, off0, sr=SR, jan=4.0, passo=2.0, busca=8.0):
    """Celular que perde/ganha uns segundos no meio da gravação (pausa, queda de quadro) muda o offset.
    Mede o offset local (GCC-PHAT, janelas de 4 s) e devolve [[t_ini_mestre, offset], ...] por trecho, mais as
    zonas de transição (tempo mestre) onde não se sabe o offset: ali a câmera não deve ser usada."""
    med = []
    for t in np.arange(0, len(mestre) / sr - jan, passo):
        x = mestre[int(t * sr): int((t + jan) * sr)]
        if np.sqrt((x ** 2).mean()) < 3e-3:
            continue
        a0 = int((t + off0 - busca) * sr)
        y = outro[max(0, a0): max(0, a0) + len(x) + int(2 * busca * sr)]
        if len(y) <= len(x):
            continue
        c = _phat(x, y)
        k = int(np.argmax(c))
        z = c[k] / (np.std(c) + 1e-9)
        if z > 14:
            med.append((float(t), round((max(0, a0) + k) / sr - t, 3)))
    # agrupa medidas seguidas com o mesmo offset (±10 ms); grupos com < 3 medidas são eco de retake (descarta)
    grupos = []
    for t, o in med:
        if grupos and abs(grupos[-1]["o"][-1] - o) < 0.01:
            grupos[-1]["t"].append(t), grupos[-1]["o"].append(o)
        else:
            grupos.append({"t": [t], "o": [o]})
    grupos = [g for g in grupos if len(g["t"]) >= 3]
    fundidos = []
    for g in grupos:
        if fundidos and abs(np.median(fundidos[-1]["o"]) - np.median(g["o"])) < 0.01:
            fundidos[-1]["t"] += g["t"]; fundidos[-1]["o"] += g["o"]
        else:
            fundidos.append(g)
    if len(fundidos) <= 1:
        return None, []
    trechos, zonas = [], []
    for i, g in enumerate(fundidos):
        ini = 0.0 if i == 0 else (fundidos[i - 1]["t"][-1] + jan + g["t"][0]) / 2
        if i:
            zonas.append([round(fundidos[i - 1]["t"][-1] + jan, 2), round(g["t"][0], 2)])
        trechos.append([round(ini, 2), round(float(np.median(g["o"])), 4)])
    return trechos, zonas


def tempo_cam(cam, t):
    """Tempo mestre → tempo dentro do arquivo da câmera (respeita saltos de offset e deriva)."""
    off = cam["offset"]
    for ini, o in cam.get("trechos") or []:
        if t >= ini:
            off = o
    return t + off + cam.get("deriva", 0.0) * t


def analisar(videos, pasta, mestre=None):
    """Sincroniza N câmeras. Retorna o dicionário gravado em trabalho/multicam.json."""
    wavs = [extrair_wav(v, os.path.join(pasta, f"cam{i}.wav")) for i, v in enumerate(videos)]
    sinais = [ler_wav(w)[0] for w in wavs]
    notas = [qualidade_voz(s) for s in sinais]
    m = int(np.argmax(notas)) if mestre is None else mestre
    cams = []
    for i, v in enumerate(videos):
        info = sonda(v)
        off, conf, der = (0.0, 99.0, 0.0) if i == m else offset(sinais[m], sinais[i])
        img = imagem_por_segundo(v, os.path.join(pasta, f"cam{i}_img.npz"))
        trechos, zonas = (None, []) if i == m else trechos_offset(sinais[m], sinais[i], off)
        if trechos:
            der = 0.0
        ruins = trechos_ruins(img, off) if not trechos else sum(
            (trechos_ruins(img, o, (ini, trechos[j + 1][0] if j + 1 < len(trechos) else 1e9))
             for j, (ini, o) in enumerate(trechos)), [])
        ruins = sorted(ruins + [[z[0] - 0.5, z[1] + 0.5] for z in zonas])
        fim_off = trechos[-1][1] if trechos else off
        cams.append({"arq": os.path.abspath(v), "offset": round(off if not trechos else trechos[0][1], 5),
                     "deriva": der, "trechos": trechos, "saltos": zonas, "confianca": round(conf, 1),
                     "cobre": [round(-(trechos[0][1] if trechos else off), 3), round(info["dur"] - fim_off, 3)],
                     "nota_voz": round(notas[i], 1),
                     "ruins": ruins, **{k: info[k] for k in ("w", "h", "fps", "hdr", "dur")}})
    return {"mestre": m, "audio_mestre": os.path.abspath(wavs[m]), "cameras": cams}
