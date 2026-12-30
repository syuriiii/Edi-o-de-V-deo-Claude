#!/usr/bin/env python3
"""Som do estilo caderno amarelo, igual ao da referência:
  antes da virada: quase silêncio, só UMA nota grave a cada 1,59 s (tirada da própria música) + sons das ações
  1,5 s antes da virada: subida; 0,2 s de silêncio; na virada a batida entra cheia.
mixar.py <projeto> --musica faixa.mp3 --entrada 14.0 [--abaixo 9] [--voz voz.wav] [--video imagem.mp4]
  --entrada = segundo da música em que a batida já está cheia (o programa acerta no tempo forte mais perto)"""
import argparse, json, os, subprocess, sys, numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--musica", required=True); ap.add_argument("--entrada", type=float, required=True); ap.add_argument("--abaixo", type=float, default=9); ap.add_argument("--voz"); ap.add_argument("--video", default="imagem.mp4"); ap.add_argument("--saida", default="final.mp4"); ap.add_argument("--efeitos", type=float, default=0, help="dB a mais ou a menos nos efeitos")
a = ap.parse_args(); P = os.path.abspath(os.path.expanduser(a.projeto)); SR = 48000; BIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "efeitos-sonoros", "biblioteca")
def ler(p, ss=0, t=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True); 
    if r.returncode: sys.exit(r.stderr.decode()[:300])
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
E = json.load(open(f"{P}/eventos.json")); V = json.load(open(f"{P}/video.json")); N = round(E["duracao"] * SR); vi = E["virada"]
voz = ler(a.voz and os.path.join(P, a.voz) or (f"{P}/voz.wav" if os.path.exists(f"{P}/voz.wav") else f"{P}/{V.get('fala', 'fala.mp4')}")); voz = np.pad(voz, ((0, max(0, N - len(voz))), (0, 0)))[:N]
def fala_rms(x):  # volume só de onde há fala
    b = x[:len(x) // 4800 * 4800].reshape(-1, 4800, 2); r = np.sqrt((b ** 2).mean((1, 2)) + 1e-12); return np.sqrt((r[r > r.max() * .1] ** 2).mean())
voz *= 10 ** (-17 / 20) / fala_rms(voz); ref = 10 ** (-17 / 20); db = lambda d: 10 ** (d / 20)
F = np.zeros((N, 2), np.float32); M = np.zeros((N, 2), np.float32)
def poe(D, x, t, pico=None):
    i = round((t - (pico or 0)) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; D[i:i + len(x)] += x
def fade(x, i=.004, o=.05): n, m = max(1, min(len(x) // 3, int(i * SR))), max(1, min(len(x) // 2, int(o * SR))); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-m:] *= np.linspace(1, 0, m)[:, None]; return x
# ---- música: acerta a entrada no ataque mais forte perto do ponto pedido
mu = ler(a.musica if os.path.isabs(a.musica) else os.path.join(P, a.musica)); vir = vi if vi is not None else 0.0
j = slice(int(max(0, a.entrada - .35) * SR), int((a.entrada + .35) * SR)); esp = np.fft.rfft(mu[j].mean(1)); fr = np.fft.rfftfreq(j.stop - j.start, 1 / SR); esp[fr > 150] = 0
g = np.abs(np.fft.irfft(esp)); en = np.convolve(g ** 2, np.ones(480) / 480, "same") ** .5; at = np.diff(en[::240]); ent = j.start + (int(np.argmax(at)) + 1) * 240 - 480
corpo = mu[max(0, ent):]; falta = N - round(vir * SR)
if len(corpo) < falta: sys.exit(f"a música acaba antes do vídeo: sobram {len(corpo)/SR:.1f}s depois da entrada e preciso de {falta/SR:.1f}s")
corpo = corpo[:falta]; gm = ref * db(-a.abaixo) / np.sqrt((corpo ** 2).mean() + 1e-12); corpo = corpo * gm; fade(corpo, .002, min(.6, len(corpo) / SR / 4)); poe(M, corpo, vir)
if vi is not None and vi > 3:
    # nota grave solta: um pedaço da própria faixa, abafado, caindo rápido
    n = mu[ent:ent + int(.5 * SR)].copy(); e = np.fft.rfft(n, axis=0); f = np.fft.rfftfreq(len(n), 1 / SR); e *= (1 / (1 + (f / 900) ** 4))[:, None]; n = np.fft.irfft(e, len(n), 0).astype(np.float32); n *= np.exp(-np.arange(len(n)) / SR / .16)[:, None]; n *= ref * db(-3) / (np.abs(n).max() + 1e-9); fade(n, .003, .1)
    t = vi - 2.2
    while t > 0: poe(M, n, t); t -= 1.59
    poe(M, n, .02) if t + 1.59 > .5 else None
SONS = {"desenho": ("interface/tique_1", -9, .25), "recorte": ("whoosh/papel_1", -8, .7), "estica": ("whoosh/curto_3", -14, .5), "zoom": ("whoosh/curto_1", -14, .6), "atras": ("impacto/seco_1", -12, .6), "icone": ("interface/pop_1", -11, .4), "topo": ("transicao/pagina_1", -13, .8)}
SONS.update({k: tuple(v) for k, v in V.get("sons", {}).items()}); meta = {m["id"]: m for m in json.load(open(f"{BIB}/biblioteca.json"))}; rel = []
def efeito(nome, t, d, dur):
    x = ler(f"{BIB}/{nome}.ogg", t=dur + 1); q = np.abs(x).max(1); pk = int(np.argmax(np.convolve(q, np.ones(240) / 240, "same"))); ini = max(0, pk - int((.18 if "whoosh" in nome else .012) * SR)); x = x[ini:ini + int(dur * SR)]; x = fade(x * ref * db(d + 9 + a.efeitos) / (np.abs(x).max() + 1e-9), .002, min(.12, dur / 3)); poe(F, x, t, (pk - ini) / SR); rel.append(f"{t:6.2f}s {nome} {d:+.0f} dB")
for ev in E["eventos"] + V.get("sons_extras", []):
    if "som" in ev: efeito(ev["som"], ev["t"], ev.get("db", -9), ev.get("dur", .8))
    elif ev["tipo"] in SONS: efeito(SONS[ev["tipo"]][0], ev["t"], *SONS[ev["tipo"]][1:])
if vi is not None and vi > 3:
    s = ler(f"{BIB}/{V.get('subida', 'riser/subida_2')}.ogg"); q = np.convolve(np.abs(s).max(1), np.ones(2400) / 2400, "same"); pk = int(np.argmax(q)); s = s[max(0, pk - int(1.5 * SR)):pk]; s = s * np.linspace(0, 1, len(s))[:, None] ** 1.5; s = fade(s * ref * db(-1) / (np.abs(s).max() + 1e-9), .01, .01); poe(F, s, vi - .2, len(s) / SR); rel.append(f"{vi-.2-len(s)/SR:6.2f}s subida até {vi-.2:.2f}s, silêncio, batida em {vi:.2f}s")
x = voz + M + F; sf.write(f"{P}/mix.wav", x, SR, subtype="FLOAT")
m = json.loads(subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{P}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("{", 1)[1].join(["{", ""]))
gn = -14 - float(m["input_i"]); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/{a.video}", "-i", f"{P}/mix.wav", "-map", "0:v", "-map", "1:a", "-af", f"volume={gn:.2f}dB,alimiter=limit=0.86:attack=3:release=60:level=0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{P}/{a.saida}"], check=True)
r = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9); k = round(vir * SR); print(f"entrada da música em {ent/SR:.3f}s; depois da virada: música {r(M[k:]) - 20*np.log10(ref):+.1f} dB em relação à voz; ganho final {gn:+.1f} dB"); print("\n".join(sorted(rel)))
