"""Ponta a ponta em um estúdio vazio: instala o Kokoro e o Whisper, gera um projeto, monta, confere legenda, tempos e ZIP.

Uso: python tests/teste_projeto.py --porta 8766   (o servidor já deve estar aberto nessa porta)
"""
import argparse
import io
import json
import subprocess
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--porta", default="8765")
A = ap.parse_args()
URL = f"http://127.0.0.1:{A.porta}/api"
ROTEIRO = "# Abertura\nEra 1 noite comum. Até que o telefone tocou, às 23h15.\n\n# Virada\nEla respirou fundo e atendeu. Do outro lado, uma voz conhecida: \"Eu voltei\"."


def api(metodo, rota, corpo=None, cru=False):
    r = urllib.request.Request(URL + rota, method=metodo, data=json.dumps(corpo).encode() if corpo is not None else None, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=120) as f:
        return f.read() if cru else json.load(f)


def esperar(t):
    while not t["fim"]:
        time.sleep(0.5)
        t = api("GET", f"/tarefas/{t['id']}")
    assert t["estado"] == "pronta", t["erro"]
    return t


def ok(nome, cond, extra=""):
    print(("ok    " if cond else "FALHA ") + nome, extra, flush=True)
    assert cond, nome


for m in ("kokoro", "whisper"):
    if not next(x for x in api("GET", "/modelos")["modelos"] if x["id"] == m)["instalado"]:
        t = esperar(api("POST", f"/modelos/{m}/instalar"))
        ok(f"instalou {m} do zero", True, f"{t['segundos']} s")

p = api("POST", "/projetos", dict(nome="Teste ponta a ponta", texto=ROTEIRO, opcoes=dict(modelo="kokoro", voz_id="kokoro.pm_alex")))
pid = p["id"]
esperar(api("POST", f"/projetos/{pid}/gerar", dict(montar=True, conferir=True, formatos=["wav", "mp3", "flac"])))
p = api("GET", f"/projetos/{pid}")
ts = [t for c in p["cenas"] for t in c["trechos"]]
ok("todos os trechos prontos", all(t["estado"] == "pronto" for t in ts), len(ts))
ok("texto da tela não muda, só a leitura", ts[0]["texto"] == "Era 1 noite comum." and "uma noite" in ts[0]["preparado"])
z = zipfile.ZipFile(io.BytesIO(api("GET", f"/projetos/{pid}/arquivos/{p['montagem']['zip']}", cru=True)))
nomes = z.namelist()
print("      ", nomes)
ok("ZIP íntegro", z.testzip() is None)
ok("ZIP com legenda, tempos e áudio por cena", any(n.endswith("legendas.srt") for n in nomes) and any(n.endswith("manifesto.json") for n in nomes) and sum("cenas/" in n and not n.endswith("/") for n in nomes) >= 2)
M = json.loads(z.read(next(n for n in nomes if n.endswith("manifesto.json"))))
with tempfile.TemporaryDirectory() as d:
    z.extractall(d)
    for f in sorted(Path(d).rglob("*")):
        if f.parent.name != "cenas" and f.parent.name != "trechos" and f.suffix in (".wav", ".mp3", ".flac"):
            r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_rate:format=duration", "-of", "json", f], capture_output=True, text=True).stdout)
            ok(f"abre {f.name}", abs(float(r["format"]["duration"]) - M["duracao"]) < 0.1, f"{r['streams'][0]['codec_name']} {r['streams'][0]['sample_rate']} Hz {float(r['format']['duration']):.2f} s")
            if f.suffix == ".wav":
                import numpy as np
                o = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, "float32")
                onda = o
trechos = [t for c in M["cenas"] for t in c["trechos"]]
# sincronização medida no áudio: há som dentro de cada trecho e silêncio entre eles
rms = lambda a, b: float((onda[int(a * 48000):int(b * 48000)] ** 2).mean() ** 0.5)
for a, b in zip(trechos, trechos[1:]):
    ok(f"pausa real entre {a['fim']:.2f} e {b['inicio']:.2f}", b["inicio"] > a["fim"] and rms(a["fim"] + .02, b["inicio"] - .02) < rms(a["inicio"], a["fim"]) * 0.06, f"{rms(a['fim'] + .02, b['inicio'] - .02):.5f} contra {rms(a['inicio'], a['fim']):.3f}")
leg = z.read(next(n for n in nomes if n.endswith("legendas.srt"))).decode()
print(leg)
# refazer um trecho não mexe nos outros
antes = [t["gen"] for t in ts]
esperar(api("POST", f"/projetos/{pid}/gerar", dict(trechos=[ts[1]["id"]], refazer=True)))
depois = [t["gen"] for c in api("GET", f"/projetos/{pid}")["cenas"] for t in c["trechos"]]
ok("refez só o trecho pedido", antes[1] != depois[1] and antes[0] == depois[0] and antes[2:] == depois[2:])
# cancelar
t = api("POST", f"/projetos/{pid}/gerar", dict(trechos=[x["id"] for x in ts], refazer=True))
api("POST", f"/tarefas/{t['id']}/cancelar", {})
while not t["fim"]:
    time.sleep(0.3)
    t = api("GET", f"/tarefas/{t['id']}")
ok("cancelamento", t["estado"] == "cancelada", t["estado"])
api("DELETE", f"/projetos/{pid}")
print("TUDO CERTO")
