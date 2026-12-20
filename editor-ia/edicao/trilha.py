"""Som do testemunho: voz do mestre (emendada sem estalo), trilha com ARCO dramático e efeitos sonoros.

Arco (perfil → "trilha.atos", em dB da trilha já nivelada):
  antes (calma, contida) → luta (sobe um pouco) → respiro (trilha quase some ~1,5 s antes da virada)
  → riser → VIRADA (impacto + brilho, troca para a trilha de esperança) → clímax (mais cheia) → mensagem (assenta).
Ducking leve: a trilha baixa poucos dB quando ele fala e respira cheia nas pausas. Começa cheia no 1º quadro.
"""
import hashlib
import os
import subprocess

import numpy as np

from .util import ASSETS, SR_MIX, gravar_wav, ler_wav, sh


def _carregar(arq, sr=SR_MIX):
    cache = os.path.expanduser("~/.cache/editor-ia")
    os.makedirs(cache, exist_ok=True)
    tmp = os.path.join(cache, f"{hashlib.md5(os.path.abspath(arq).encode()).hexdigest()[:12]}_{os.path.getsize(arq)}_{sr}.wav")
    if not os.path.exists(tmp):
        sh(["ffmpeg", "-y", "-v", "error", "-i", arq, "-ac", "1", "-ar", str(sr), tmp])
    return ler_wav(tmp)[0]


def voz(peds, audio48, fps, destino, limpar=True):
    x = _carregar(audio48)
    partes = []
    for p in peds:
        a = int(round(p["ini"] * SR_MIX))
        n = int(round(p["quadros"] / fps * SR_MIX))
        q = np.zeros(n, np.float32)
        seg = x[a: a + n]
        q[: len(seg)] = seg
        f = int(0.006 * SR_MIX)
        q[:f] *= np.linspace(0, 1, f)
        q[-f:] *= np.linspace(1, 0, f)
        partes.append(q)
    v = np.concatenate(partes)
    bruto = destino.replace(".wav", "_bruta.wav")
    gravar_wav(bruto, v, SR_MIX)
    fonte = bruto
    if limpar:
        try:  # DeepFilterNet3 limitado a 25 dB (limpeza total deixa as pausas "secas" e soa estalo)
            from df.enhance import enhance, init_df, load_audio, save_audio
            m, st, _ = init_df()
            au, _ = load_audio(bruto, sr=st.sr())
            fonte = destino.replace(".wav", "_df.wav")
            save_audio(fonte, enhance(m, st, au, atten_lim_db=25), st.sr())
        except Exception as e:  # noqa: BLE001
            print(f"  (sem DeepFilterNet: {e}) — seguindo com a voz original")
    sh(["ffmpeg", "-y", "-v", "error", "-i", fonte, "-af",
        "highpass=f=80,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,"
        "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120", "-ar", str(SR_MIX), "-ac", "1", destino])
    y = ler_wav(destino)[0]
    return y[: len(v)] if len(y) >= len(v) else np.pad(y, (0, len(v) - len(y)))


def _nivelar(m, alvo_db=-19.0):
    r = np.sqrt((m ** 2).mean()) + 1e-9
    return m * 10 ** (alvo_db / 20) / r


def _loop(m, n):
    if len(m) >= n:
        return m[:n]
    reps = int(np.ceil(n / len(m)))
    f = int(0.5 * SR_MIX)
    out = m.copy()
    for _ in range(reps):  # emenda com crossfade de 0,5 s
        out = np.concatenate([out[:-f], out[-f:] * np.linspace(1, 0, f) + m[:f] * np.linspace(0, 1, f), m[f:]])
    return out[:n]


def _envelope_db(pontos, n):
    """pontos: [(t, dB)] → curva suave por amostra."""
    t = np.arange(n) / SR_MIX
    ts, vs = zip(*sorted(pontos))
    return 10 ** (np.interp(t, ts, vs) / 20)


def _riser(dur=2.2):
    n = int(dur * SR_MIX)
    t = np.arange(n) / SR_MIX
    ruido = np.random.default_rng(3).normal(0, 1, n)
    # ruído filtrado que sobe de tom (passa-banda móvel simples) + seno subindo
    from numpy.fft import irfft, rfft
    out = np.zeros(n)
    blocos = 16
    for b in range(blocos):
        s = slice(b * n // blocos, (b + 1) * n // blocos)
        F = rfft(ruido[s])
        fr = np.fft.rfftfreq(len(ruido[s]), 1 / SR_MIX)
        c = 300 * (2 ** (b / blocos * 4))
        F *= np.exp(-((fr - c) / (c * 0.6)) ** 2)
        out[s] = irfft(F, len(ruido[s]))
    out = out / (np.abs(out).max() + 1e-9) * 0.6 + 0.25 * np.sin(2 * np.pi * np.cumsum(200 * 2 ** (t / dur * 2.5)) / SR_MIX)
    return (out * (t / dur) ** 2.2).astype(np.float32)


def _sfx(nome):
    return _carregar(os.path.join(ASSETS, "sons", nome))


def mix(voz_arr, total, marcos, musicas, cfg, destino):
    """marcos: {"atos": [(t, ato)], "virada": t|None, "fotos": [(ini, fim)], "destaques": [t], "fim_fala": t}."""
    n = int(round(total * SR_MIX))
    v = np.zeros(n, np.float32)
    v[: min(n, len(voz_arr))] = voz_arr[:n]
    tv = cfg["atos"]
    virada = marcos.get("virada")
    # trilha: 1 ou 2 faixas (dor → esperança, trocando na virada)
    m = np.zeros(n, np.float32)
    if musicas:
        a = _nivelar(_carregar(musicas[0]))
        if len(musicas) > 1 and virada:
            b = _nivelar(_carregar(musicas[1]))
            k = int(virada * SR_MIX)
            f = int(0.08 * SR_MIX)
            m[:k] = _loop(a, k)
            m[k - f: k] *= np.linspace(1, 0, f)
            m[k:] = _loop(b, n - k)
            m[k: k + f] *= np.linspace(0, 1, f)
        else:
            m = _loop(a, n)
    pts = [(0.0, tv.get(marcos["atos"][0][1] if marcos["atos"] else "antes", -17))]
    for t, ato in marcos["atos"]:
        pts += [(max(0, t - 0.01), pts[-1][1]), (t + 2.0, tv.get(ato, -16))]
    if virada:  # respiro antes da virada: a trilha quase some e volta com tudo
        antes = [p for p in pts if p[0] < virada - 1.8]
        depois = [p for p in pts if p[0] > virada + 0.3]
        pts = antes + [(virada - 1.8, antes[-1][1]), (virada - 1.2, cfg["respiro_db"]), (virada - 0.02, cfg["respiro_db"]),
                       (virada, tv.get("virada", -13))] + depois
    pts.append((total - 1.6, pts[-1][1]))
    pts.append((total, -60))
    env = _envelope_db(pts, n)
    # ducking leve pela voz (ataque 50 ms, soltura 400 ms)
    a_env = np.abs(v)
    blk = int(0.01 * SR_MIX)
    nb = n // blk
    e = a_env[: nb * blk].reshape(nb, blk).max(1)
    e = (20 * np.log10(e + 1e-6) > -38).astype(np.float32)
    s = np.zeros_like(e)
    for i in range(1, nb):
        k = 0.2 if e[i] > s[i - 1] else 0.025
        s[i] = s[i - 1] + k * (e[i] - s[i - 1])
    duck = 10 ** (-cfg["duck_db"] * np.repeat(s, blk) / 20)
    duck = np.pad(duck, (0, n - len(duck)), constant_values=1.0)
    trilha = m * env * duck
    # efeitos sonoros
    fx = np.zeros(n, np.float32)

    def poe(sinal, t, db, pico=0.0):
        k = int((t - pico) * SR_MIX)
        if k < 0:
            sinal, k = sinal[-k:], 0
        sinal = sinal[: max(0, n - k)]
        fx[k: k + len(sinal)] += sinal * 10 ** (db / 20)

    sons = cfg["sfx"]
    for i, (a, b) in enumerate(marcos.get("fotos", [])):
        poe(_sfx("whoosh.mp3" if i % 2 == 0 else "sobe_1.mp3"), a, sons["foto_entra"], 0.15)
    if virada:
        r = _riser()
        poe(r, virada, sons["riser"], len(r) / SR_MIX)
        poe(_sfx("impacto.mp3"), virada, sons["impacto"], 0.05)
        poe(_sfx("brilho.mp3"), virada + 0.05, sons["brilho"])
    for t in marcos.get("destaques", []):
        if not virada or abs(t - virada) > 0.5:
            poe(_sfx("swoosh_up.mp3"), t, sons["destaque"], 0.12)
    final = np.stack([v + trilha + fx] * 2, 1).astype(np.float32)
    tmp = destino.replace(".wav", "_pre.wav")
    gravar_wav(tmp, final.reshape(-1), SR_MIX, canais=2)
    sh(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-2:LRA=11", "-ar", str(SR_MIX),
        "-t", f"{total:.6f}", destino])
    return destino


def medir_lufs(arq):
    r = subprocess.run(["ffmpeg", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr.split("Summary:")[-1]
    try:
        i = float(txt.split("I:")[1].split("LUFS")[0])
        p = float(txt.split("Peak:")[1].split("dBFS")[0])
        return i, p
    except Exception:  # noqa: BLE001
        return None, None
