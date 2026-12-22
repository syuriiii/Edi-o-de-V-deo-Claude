#!/usr/bin/env python3
"""Tratamento de voz: limpa (MossFormer2 48 kHz), iguala o timbre dos takes e NIVELA cada fala no mesmo volume.

Uso: python3 tratar_voz.py final/decupado.mp4 --cortes final/decupado_relatorio.json --saida audio/voz_tratada.wav [--palavras trabalho/final/palavras.json]
Sem --cortes trata o arquivo como um clipe só. 1ª vez: instala o ClearVoice num ambiente separado (~/.venvs/clearvoice).
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
SR = 48000
VENV = os.path.expanduser("~/.venvs/clearvoice"); PY = VENV + "/bin/python"; ALVO = -16.0

LIMPAR = """
import sys, os, torch, numpy as np
torch.set_num_threads(os.cpu_count() or 4)
from clearvoice import ClearVoice
c = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
c.write(c(input_path=sys.argv[1], online_write=False), output_path=sys.argv[2])
"""

def instalar():
    if os.path.exists(VENV + "/ok"): return
    print("instalando ClearVoice (só na 1ª vez)...", flush=True)
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", VENV], check=True)
    pip = [PY, "-m", "pip", "install", "-q", "--disable-pip-version-check"]
    subprocess.run(pip + ["--no-deps", "clearvoice==0.1.2", "rotary_embedding_torch==0.8.3"], check=True)
    subprocess.run(pip + ["einops", "huggingface_hub", "yamlargparse", "python_speech_features", "pydub", "torchinfo", "soundfile", "librosa", "scipy", "joblib", "tqdm",
                          "scikit-learn", "opencv-python-headless", "scenedetect", "gdown", "packaging", "torchvision"] + (["audioop-lts"] if sys.version_info >= (3, 13) else []), check=True)
    subprocess.run([PY, "-c", "from clearvoice import ClearVoice"], check=True, stdout=subprocess.DEVNULL)
    open(VENV + "/ok", "w").close()

def ler(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()

def gravar(f, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", f], input=x.astype(np.float32).tobytes(), check=True)

def rms(x, n=int(.05 * SR)):
    m = len(x) // n
    return 10 * np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12) if m else np.array([-120.])

def nivel(x):                       # volume só do que é voz (ignora pausas)
    r = rms(x); v = r[r > np.percentile(r, 95) - 20]
    return 10 * np.log10(np.mean(10 ** (v / 10)))

BANDAS = [100, 200, 400, 800, 1600, 3000, 5000, 8000, 12000]
def espectro(x):
    n = 4096; m = len(x) // n
    q = x[:m * n].reshape(m, n) * np.hanning(n); r = (q ** 2).mean(1); q = q[r > r.max() * .01]
    P = (np.abs(np.fft.rfft(q)) ** 2).mean(0); f = np.fft.rfftfreq(n, 1 / SR)
    e = np.array([10 * np.log10(P[(f >= a) & (f < b)].mean() + 1e-14) for a, b in zip(BANDAS[:-1], BANDAS[1:])])
    return e - e[1:5].mean()

def eq(x, ganho):                   # aproxima o timbre da média da mesma pessoa/vídeo, com limite de ±5 dB
    c = np.sqrt(np.array(BANDAS[:-1]) * np.array(BANDAS[1:])); N = len(x)
    f = np.fft.rfftfreq(N, 1 / SR); g = np.interp(np.log(np.maximum(f, 20)), np.log(c), ganho)
    return np.fft.irfft(np.fft.rfft(x) * 10 ** (g / 20), N)

def nivelar(x):                     # ganho lento dentro da fala: levanta o trecho baixo, segura o alto (±6 dB)
    n = int(.05 * SR); r = rms(x, n); alvo = nivel(x); voz = r > alvo - 20
    if voz.sum() < 6: return x
    i = np.arange(len(r)); r2 = np.interp(i, i[voz], r[voz]); k = np.hanning(25); k /= k.sum()
    p = np.pad(10 ** (r2 / 10), 12, mode="edge"); lento = 10 * np.log10(np.convolve(p, k, "valid"))
    g = np.clip((alvo - lento) * .75, -6, 6)
    return x * 10 ** (np.interp(np.arange(len(x)), i * n + n / 2, g) / 20)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("entrada"); ap.add_argument("--cortes"); ap.add_argument("--saida", required=True); ap.add_argument("--respiros", help="trabalho/respiros.json: trechos que ficam sem som"); a = ap.parse_args()
    instalar(); tmp = tempfile.mkdtemp(); x = ler(a.entrada)
    # iguala o volume de cada take ANTES da limpeza (o modelo trabalha melhor com nível parecido)
    ts, t = [], 0.0
    if a.cortes:
        for s in json.load(open(a.cortes))["segmentos_detalhe"]:
            d = s["fim"] - s["ini"]; ts.append((int(round(t * SR)), int(round((t + d) * SR)))); t += d
        ts[-1] = (ts[-1][0], len(x))
    else: ts = [(0, len(x))]
    antes = [nivel(x[i:j]) for i, j in ts]
    for (i, j), n in zip(ts, antes): x[i:j] *= 10 ** ((-24 - n) / 20)
    gravar(tmp + "/a.wav", np.clip(x, -1, 1))
    cache = os.path.expanduser("~/.cache/clearvoice"); os.makedirs(cache, exist_ok=True)   # pesos baixados uma vez
    subprocess.run([PY, "-c", LIMPAR, tmp + "/a.wav", tmp + "/b.wav"], check=True, cwd=cache, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    y = ler(tmp + "/b.wav"); y = np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
    c = np.correlate(y[:SR * 8:4], x[:SR * 8:4], "full") if len(x) > SR else None
    if c is not None and abs((np.argmax(c) - (len(x[:SR * 8:4]) - 1)) * 4) > 480: raise SystemExit("ERRO: a limpeza deslocou o áudio; não usar")
    y = .96 * y + .04 * x           # um fio do original para não soar robótico
    masc = np.ones(len(x))
    if a.respiros:                  # respiros viram silêncio (com entrada e saída suaves)
        for u, v in json.load(open(a.respiros))["mudo"]: masc[int(u * SR):int(v * SR)] = 0
        k = np.hanning(int(.02 * SR)); masc = np.convolve(masc, k / k.sum(), "same"); y = y * masc
    E = [espectro(y[i:j]) for i, j in ts]; ref = np.median(E, axis=0)
    f = int(.008 * SR); out = np.zeros_like(y)
    for (i, j), e in zip(ts, E):
        s = nivelar(eq(y[i:j], np.clip((ref - e) * .7, -5, 5)))
        s = s * 10 ** ((-20 - nivel(s)) / 20)
        s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); out[i:j] = s
    gravar(tmp + "/c.wav", out)
    # cadeia de estúdio: corta grave inútil, tira o abafado, dá presença/ar, segura o "s", comprime leve
    fx = ("highpass=f=75,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=0.9:g=2.5,highshelf=f=9000:g=2.5,deesser=i=0.35:m=0.5:f=0.5,"
          "acompressor=threshold=-21dB:ratio=2.5:attack=8:release=140:makeup=1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp + "/c.wav", "-af", fx, "-ar", str(SR), "-c:a", "pcm_s24le", tmp + "/d.wav"], check=True)
    z = ler(tmp + "/d.wav"); z = np.pad(z, (0, max(0, len(x) - len(z))))[:len(x)]
    for i, j in ts:                 # acerto final: todas as falas no mesmo nível
        z[i:j] *= 10 ** ((-20 - nivel(z[i:j])) / 20)
    z = z * masc; gravar(tmp + "/e.wav", z)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp + "/e.wav", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    g = ALVO - float(json.loads(r[r.rindex("{"):])["input_i"])
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp + "/e.wav", "-af", f"volume={g}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=0,aresample={SR}", "-c:a", "pcm_s24le", a.saida], check=True)
    z = ler(a.saida); dep = [nivel(z[i:j]) for i, j in ts]
    print("fala | volume antes → depois (dB)")
    for (i, j), u, v in zip(ts, antes, dep): print(f"{i / SR:6.1f}s | {u:6.1f} → {v:6.1f}")
    print(f"diferença entre a fala mais alta e a mais baixa: {max(antes) - min(antes):.1f} dB → {max(dep) - min(dep):.1f} dB | ruído de fundo {np.percentile(rms(x), 3):.0f} → {np.percentile(rms(z), 3):.0f} dB")
if __name__ == "__main__": main()
