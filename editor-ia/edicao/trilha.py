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
    for k, p in enumerate(peds):
        a = int(round(p["ini"] * SR_MIX))
        n = int(round(p["quadros"] / fps * SR_MIX))
        q = np.zeros(n, np.float32)
        seg = x[a: a + n] if "cartela" not in p else np.zeros(0, np.float32)
        q[: len(seg)] = seg
        f = int(0.006 * SR_MIX)
        if not p.get("costura"):                                   # costura = fala contínua: sem fade na emenda
            q[:f] *= np.linspace(0, 1, f)
        if not (k + 1 < len(peds) and peds[k + 1].get("costura")):
            q[-f:] *= np.linspace(1, 0, f)
        partes.append(q)
    v = np.concatenate(partes)
    bruto = destino.replace(".wav", "_bruta.wav")
    gravar_wav(bruto, v, SR_MIX)
    fonte = bruto
    if limpar:
        try:  # DeepFilterNet3 limitado a 25 dB (limpeza total deixa as pausas "secas" e soa estalo)
            import torch
            from df.enhance import enhance, init_df
            m, st, _ = init_df()
            # leitura/gravação pelo próprio projeto (torchaudio novo não tem mais info/load do jeito que o df usa)
            fonte_sr = st.sr()
            tmp48 = destino.replace(".wav", "_df_in.wav")
            sh(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-ac", "1", "-ar", str(fonte_sr), tmp48])
            arr, _ = ler_wav(tmp48)
            limpo = enhance(m, st, torch.from_numpy(np.asarray(arr, np.float32))[None], atten_lim_db=25)
            fonte = destino.replace(".wav", "_df.wav")
            gravar_wav(fonte, limpo.squeeze(0).numpy().astype(np.float32), fonte_sr)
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
    # trilha por fase: musicas = ["a.mp3", "b.mp3"] (troca na virada) ou
    # [{"arq": "a.mp3", "ato": "antes"}, {"arq": "b.mp3", "ato": "luta"}, {"arq": "c.mp3", "ato": "virada"}]
    # Cada faixa entra quando começa o ato dela. Troca SUAVE (crossfade de 4 s) em todo ato; na virada a troca
    # cai dentro do respiro (trilha quase muda), então a nova entra limpa junto com o impacto.
    m = np.zeros(n, np.float32)
    faixas = []
    for i, mu in enumerate(musicas or []):
        if isinstance(mu, str):
            mu = {"arq": mu, "ato": None if i == 0 else "virada"}
        t0 = 0.0 if i == 0 else next((t for t, at in marcos["atos"] if at == mu.get("ato")), None)
        if t0 is not None:
            faixas.append((mu["arq"], t0, mu.get("inicio", 0.0), mu.get("loop", True)))
    faixas = [f for f in faixas if f]
    faixas.sort(key=lambda f: f[1])
    for j, f in enumerate(faixas):
        arq, t0 = f[0], f[1]
        ofs = f[2] if len(f) > 2 else 0.0
        t1 = faixas[j + 1][1] if j + 1 < len(faixas) else total
        na_virada = virada is not None and abs(t0 - virada) < 0.05
        cf = 0.25 if na_virada else (4.0 if j else 0.0)            # crossfade de entrada
        cf_sai = 0.25 if (j + 1 < len(faixas) and virada is not None and abs(t1 - virada) < 0.05) else (4.0 if j + 1 < len(faixas) else 0.0)
        k0, k1 = int(max(0.0, t0 - cf / 2) * SR_MIX), min(n, int((t1 + cf_sai / 2) * SR_MIX))
        sinal = _nivelar(_carregar(arq))[int(ofs * SR_MIX):]
        trecho = _loop(sinal, k1 - k0) if (len(f) < 4 or f[3]) else np.pad(sinal, (0, max(0, k1 - k0 - len(sinal))))[: k1 - k0]
        # "loop": false = a faixa termina no final dela (com o acorde final), nunca recomeça no fim do vídeo
        g = np.ones(k1 - k0, np.float32)
        fi, fo = int(cf * SR_MIX), int(cf_sai * SR_MIX)
        if fi:
            g[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 2           # potência constante
        if fo:
            g[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        m[k0:k1] += trecho * g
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

    # efeitos CINEMATOGRÁFICOS e discretos (assunto sério): máquina de escrever no texto, impacto grave nas
    # telas de frase, papel nas fotos, swell + impacto grave na virada, vento grave por baixo da abertura.
    # Nada de pop/swoosh de interface. Volumes no perfil (trilha.sfx).
    sons = cfg["sfx"]
    cin = lambda nome: _sfx(os.path.join("cinema", nome))
    tec = [cin(f"tecla_{i}.mp3") for i in (1, 2)]
    vol_tecla = {"cima": sons["tecla_cima"], "baixo": sons["tecla"], "palavra": sons["tecla_cima"],
                 "dcima": sons["tecla_destaque"] - 2, "dbaixo": sons["tecla_destaque"]}
    for i, (t, tipo) in enumerate(sorted(marcos.get("teclas", []))):
        poe(tec[(i * 7 + int(t * 13)) % 2], t, vol_tecla.get(tipo, sons["tecla"]) + ((i * 5) % 3 - 1) * 0.8, 0.02)
    for t in marcos.get("tracos", []):
        poe(cin("rabisco.mp3"), t, sons["rabisco"], 0.05)
    for t in marcos.get("cartelas", []):
        poe(cin("impacto_grave.mp3"), t + 0.05, sons["impacto_tela"], 0.61)
        poe(cin("whoosh_cinema.mp3"), t, sons["whoosh"], 2.91)      # o pico do whoosh cai no corte para a tela
    for a, b in marcos.get("fotos", []):
        poe(cin("papel.mp3"), a + 0.1, sons["papel"], 0.36)
    for t in marcos.get("brolls", []):
        poe(cin("whoosh_cinema.mp3"), t + 0.2, sons["whoosh"] - 3, 2.91)
    for t in marcos.get("passagens", []):    # saída das telas: o mesmo whoosh de cinema (aprovado), pico no clarão
        poe(cin("whoosh_cinema.mp3"), t, sons["whoosh"] - 1, 2.91)
    for t in marcos.get("destaques", []):   # a frase sai de trás dele: whoosh de cinema com o pico na saída
        poe(cin("whoosh_cinema.mp3"), t + 0.05, sons["whoosh_destaque"], 2.91)   # pico quando a linha grande começa a sair
    if virada:
        poe(cin("swell.mp3"), virada, sons["swell"], 3.86)
        poe(cin("impacto_grave.mp3"), virada, sons["impacto_virada"], 0.55)
    poe(cin("vento_grave.mp3"), 0.0, sons["vento_abertura"])
    final = np.stack([v + trilha + fx] * 2, 1).astype(np.float32)
    tmp = destino.replace(".wav", "_pre.wav")
    gravar_wav(tmp, final.reshape(-1), SR_MIX, canais=2)
    sh(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"loudnorm=I=-14:TP=-2:LRA=11,aresample={SR_MIX},apad=whole_dur={total:.6f}",
        destino])   # loudnorm come o fim: completa até o tamanho exato da linha do tempo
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
