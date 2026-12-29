"""Tratamento de áudio. Tudo em memória (float32, mono, 48 kHz) para os tempos serem exatos na amostra."""
import re
import subprocess
from functools import lru_cache

import numpy as np
import soundfile as sf

from .config import TAXA

FORMATOS = {"wav": ["-c:a", "pcm_s24le"], "flac": ["-c:a", "flac", "-sample_fmt", "s32"], "mp3": ["-c:a", "libmp3lame", "-b:a", "320k"]}
MIME = {"wav": "audio/wav", "flac": "audio/flac", "mp3": "audio/mpeg"}
PADRAO = dict(lufs=-16.0, pico=-1.5, aparar=True, silencio_max=0.7, equalizar=False, comprimir=False, fade_in=0.0, fade_out=0.05, nivelar=True)


def _ff(args, entrada=None):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin" if entrada is None else "-y", *args], input=entrada, capture_output=True)
    if r.returncode:
        raise RuntimeError("FFmpeg: " + r.stderr.decode(errors="replace").strip()[-400:])
    return r


def ler(caminho, taxa=TAXA):
    r = _ff(["-v", "error", "-i", str(caminho), "-ac", "1", "-ar", str(taxa), "-f", "f32le", "pipe:1"])
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def filtrar(onda, filtros, taxa=TAXA):
    r = _ff(["-v", "error", "-f", "f32le", "-ar", str(taxa), "-ac", "1", "-i", "pipe:0", "-af", filtros,
             "-f", "f32le", "-ar", str(taxa), "-ac", "1", "pipe:1"], onda.astype(np.float32).tobytes())
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def _mesmo_tamanho(onda, n):
    return onda[:n] if onda.size >= n else np.pad(onda, (0, n - onda.size))


def medir(onda, taxa=TAXA):
    """Volume (LUFS, EBU R128) e pico real medidos pelo FFmpeg."""
    if onda.size < taxa * 0.4:
        onda = np.pad(onda, (0, int(taxa * 0.45) - onda.size))  # a norma precisa de uma janela de 400 ms
    r = _ff(["-f", "f32le", "-ar", str(taxa), "-ac", "1", "-i", "pipe:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
            onda.astype(np.float32).tobytes()).stderr.decode(errors="replace")
    fim = r[r.rfind("Summary:"):]
    i, p = re.search(r"I:\s*(-?[\d.]+|-?inf) LUFS", fim), re.search(r"Peak:\s*(-?[\d.]+|-?inf) dBFS", fim)
    return dict(lufs=float(i[1]) if i else float("-inf"), pico=float(p[1]) if p else float("-inf"))


def _niveis(onda, taxa, passo=0.01):
    n = max(1, int(taxa * passo))
    q = onda[: onda.size // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((q ** 2).mean(1)) + 1e-9), n


def fala(onda, taxa=TAXA):
    """Máscara de quadros (10 ms) com voz: relativa ao volume da própria fala, para não comer sílaba fraca."""
    db, n = _niveis(onda, taxa)
    if not db.size:
        return np.zeros(0, bool), n
    limite = max(-62.0, np.percentile(db, 95) - 42)
    return db > limite, n


def aparar(onda, antes=0.05, depois=0.14, silencio_max=None, taxa=TAXA):
    """Tira silêncio das pontas com folga e, se pedido, encurta pausas internas maiores que `silencio_max`."""
    voz, n = fala(onda, taxa)
    if not voz.any():
        return onda
    q = np.flatnonzero(voz)
    ini, fim = max(0, q[0] * n - int(antes * taxa)), min(onda.size, (q[-1] + 1) * n + int(depois * taxa))
    if not silencio_max:
        return suavizar(onda[ini:fim], taxa)
    partes, cursor, meio = [], ini, int(silencio_max * taxa / 2)
    for a, b in zip(q[:-1], q[1:]):
        if (b - a - 1) * n > 2 * meio:
            partes.append(onda[cursor:(a + 1) * n + meio])
            cursor = b * n - meio
    partes.append(onda[cursor:fim])
    return suavizar(emendar(partes, taxa), taxa)


def emendar(partes, taxa=TAXA, s=0.008):
    """Junta com transição curta, sem estalo."""
    saida = partes[0]
    for p in partes[1:]:
        k = min(int(s * taxa), saida.size, p.size)
        if k > 1:
            r = np.linspace(0, 1, k, dtype=np.float32)
            saida = np.concatenate([saida[:-k], saida[-k:] * (1 - r) + p[:k] * r, p[k:]])
        else:
            saida = np.concatenate([saida, p])
    return saida


def suavizar(onda, taxa=TAXA, s=0.006):
    onda, k = onda.copy(), min(int(s * taxa), onda.size // 2)
    if k > 1:
        r = np.linspace(0, 1, k, dtype=np.float32)
        onda[:k] *= r
        onda[-k:] *= r[::-1]
    return onda


def silencio(s, taxa=TAXA):
    return np.zeros(max(0, round(s * taxa)), np.float32)


def tratar_trecho(caminho, cfg, velocidade=1.0):
    """Um trecho cru -> pronto para montar. Aqui o tempo pode mudar; depois da montagem, nunca mais."""
    onda = ler(caminho)
    if cfg.get("aparar", True):
        onda = aparar(onda, silencio_max=cfg.get("silencio_max") or None)
    if abs(velocidade - 1) > 0.005:
        onda = filtrar(onda, f"atempo={velocidade:.4f}")
    if cfg.get("nivelar", True):
        m = medir(onda)
        if np.isfinite(m["lufs"]) and m["lufs"] > -60:
            onda = onda * 10 ** (np.clip(-20 - m["lufs"], -18, 18) / 20)
    return onda.astype(np.float32)


def masterizar(onda, cfg):
    """Equalização e compressão opcionais, volume final e teto de pico. Não muda a duração."""
    cfg, n, filtros = {**PADRAO, **cfg}, onda.size, ["highpass=f=55"]
    if cfg["equalizar"]:
        filtros += ["equalizer=f=280:t=q:w=1.1:g=-1.5", "equalizer=f=3800:t=q:w=1:g=1.8", "highshelf=f=10000:g=1.2"]
    if cfg["comprimir"]:
        filtros += ["acompressor=threshold=-22dB:ratio=2:attack=12:release=160:knee=6:makeup=1"]
    onda = _mesmo_tamanho(filtrar(onda, ",".join(filtros)), n)
    antes = medir(onda)
    if np.isfinite(antes["lufs"]) and antes["lufs"] > -70:
        teto = cfg["pico"]
        ganho = cfg["lufs"] - antes["lufs"]
        for _ in range(3):  # confere o resultado: o limitador pode deixar passar pico entre amostras ou baixar o volume
            y = onda * 10 ** (ganho / 20)
            if antes["pico"] + ganho > teto:
                y = _mesmo_tamanho(filtrar(y, f"aresample=192000,alimiter=limit={10 ** ((teto - 0.2) / 20):.5f}:attack=4:release=60:level=false:latency=true,aresample={TAXA}"), n)
            d = medir(y)
            if d["pico"] <= teto + 0.05 and abs(d["lufs"] - cfg["lufs"]) < 0.4:
                break
            if d["pico"] > teto + 0.05:
                teto -= d["pico"] - teto + 0.1
            ganho += float(np.clip(cfg["lufs"] - d["lufs"], -2, 2))
        onda = y
    for chave, inv in (("fade_in", False), ("fade_out", True)):
        k = min(int(float(cfg[chave]) * TAXA), n)
        if k > 1:
            r = np.sin(np.linspace(0, np.pi / 2, k, dtype=np.float32))
            if inv:
                onda[-k:] *= r[::-1]
            else:
                onda[:k] *= r
    return onda


def gravar(caminho, onda, formato="wav", taxa=TAXA):
    _ff(["-v", "error", "-y", "-f", "f32le", "-ar", str(taxa), "-ac", "1", "-i", "pipe:0", *FORMATOS[formato], str(caminho)],
        np.clip(onda, -1, 1).astype(np.float32).tobytes())
    return caminho


def converter(origem, destino, formato):
    _ff(["-v", "error", "-y", "-i", str(origem), "-ar", str(TAXA), "-ac", "1", *FORMATOS[formato], str(destino)])
    return destino


def duracao(caminho):
    try:
        i = sf.info(str(caminho))
        return i.frames / i.samplerate
    except sf.LibsndfileError:
        return ler(caminho).size / TAXA


@lru_cache(maxsize=512)
def _onda_cache(caminho, mtime, pontos):
    o = ler(caminho, 16000)
    if not o.size:
        return []
    cortes = np.linspace(0, o.size, min(pontos, o.size) + 1).astype(int)
    return [round(float(np.abs(o[a:max(b, a + 1)]).max()), 4) for a, b in zip(cortes[:-1], cortes[1:])]


def picos(caminho, pontos=240):
    """Forma de onda real para desenhar na tela."""
    return _onda_cache(str(caminho), caminho.stat().st_mtime, pontos)


def preparar_referencia(origem, destino, inicio=0.0, maximo=20.0):
    """Amostra para clonagem: mono, sem silêncio nas pontas, volume estável. Avisa o que pode piorar o clone."""
    o, avisos = ler(origem), []
    o = o[int(inicio * TAXA):]
    if o.size < TAXA:
        raise ValueError("a amostra tem menos de 1 segundo")
    o = aparar(o, 0.1, 0.2)
    if o.size > maximo * TAXA:
        voz, n = fala(o)
        lim = int(maximo * TAXA)
        quietos = [i * n for i in np.flatnonzero(~voz) if 0.6 * lim < i * n < lim]
        o = o[: quietos[-1] if quietos else lim]
    s = o.size / TAXA
    if s < 5:
        avisos.append(f"Amostra curta ({s:.1f} s). O ideal é de 10 a 20 segundos.")
    if (np.abs(o) > 0.985).mean() > 0.0005:
        avisos.append("A gravação está estourada; o clone vai copiar a distorção.")
    db, _ = _niveis(o, TAXA)
    ruido = float(np.percentile(db, 95) - np.percentile(db, 5))
    if ruido < 25:
        avisos.append("Há bastante ruído ou música de fundo; uma gravação limpa melhora o clone.")
    m = medir(o)
    if np.isfinite(m["lufs"]):
        o = o * 10 ** (min(-20 - m["lufs"], -1.5 - m["pico"]) / 20)
    sf.write(str(destino), suavizar(o), TAXA, subtype="PCM_16")
    return dict(duracao=round(o.size / TAXA, 2), avisos=avisos)
