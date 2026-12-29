#!/usr/bin/env python3
"""Linha de comando do Voice Studio AI para o Claude (e para qualquer script). Só biblioteca padrão.

  vozes.py estado                                       modelos, vozes e máquina
  vozes.py instalar kokoro                              instala um modelo gratuito
  vozes.py escolher --objetivo storytelling             motor recomendado e o porquê
  vozes.py narrar roteiro.md --saida ~/projetos/x/voz   roteiro → narração, cenas, SRT, tempos e ZIP
  vozes.py refazer PROJETO N [N...] --saida pasta       refaz só alguns trechos (números do tempos.md)
  vozes.py frase "texto" --saida a.wav                  uma frase avulsa
  vozes.py fechar                                       fecha o servidor que este script abriu
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
APP = Path(os.environ.get("VOICE_STUDIO_APP", RAIZ / "voice-studio-ai"))
CASA = Path(os.environ.get("VOICE_STUDIO_HOME", Path.home() / ".voice-studio-ai"))
PORTA = int(os.environ.get("VOICE_STUDIO_PORTA", "8765"))
URL = f"http://127.0.0.1:{PORTA}/api"
PID = CASA / f"servidor-{PORTA}.pid"
abrir = urllib.request.build_opener(urllib.request.ProxyHandler({})).open   # endereço local: nunca passa por proxy


def api(metodo, rota, corpo=None, cru=False):
    r = urllib.request.Request(URL + rota, method=metodo, data=json.dumps(corpo).encode() if corpo is not None else None, headers={"Content-Type": "application/json"})
    try:
        with abrir(r, timeout=120) as f:
            return f.read() if cru else json.load(f)
    except urllib.error.HTTPError as e:
        d = json.loads(e.read() or b"{}").get("detail", e.reason)
        sys.exit(f"ERRO: {d}")


def vivo():
    try:
        with abrir(URL + "/tarefas", timeout=3):
            return True
    except OSError:
        return False


def servidor():
    if vivo():
        return
    if not (APP / "iniciar.sh").exists():
        sys.exit(f"ERRO: não achei o aplicativo em {APP}. Defina VOICE_STUDIO_APP com a pasta voice-studio-ai.")
    (CASA / "logs").mkdir(parents=True, exist_ok=True)
    cmd = [str(APP / "iniciar.bat")] if os.name == "nt" else ["bash", str(APP / "iniciar.sh")]
    log = open(CASA / "logs" / "servidor.log", "w")
    p = subprocess.Popen(cmd + ["--sem-navegador", "--porta", str(PORTA)], stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    PID.write_text(str(p.pid))
    for _ in range(240):
        if vivo():
            return
        if p.poll() is not None:
            break
        time.sleep(0.5)
    sys.exit("ERRO: o estúdio não abriu.\n" + (CASA / "logs" / "servidor.log").read_text()[-1500:])


def esperar(t):
    ant = None
    while not t["fim"]:
        linha = f"{t.get('item', '')}{'/' + str(t['itens']) if t.get('itens') else ''} {t['fase']}".strip()
        if linha != ant:
            print(f"  [{t['segundos'] or 0:.0f}s] {linha}", file=sys.stderr, flush=True)
            ant = linha
        time.sleep(1)
        t = api("GET", f"/tarefas/{t['id']}")
    if t["estado"] != "pronta":
        sys.exit(f"ERRO: {t['erro'] or t['estado']}")
    return t["resultado"]


def escolher(a):
    r = api("POST", "/recomendar", dict(objetivo=a.objetivo, comercial=not a.pessoal, permitir_online=a.online))
    if not r["escolhido"]:
        sys.exit("ERRO: nenhum modelo instalado serve. Rode: vozes.py instalar kokoro")
    return r


def voz_de(modelo, nome=None):
    vs = [v for v in api("GET", "/vozes") if modelo in v["modelos"] and v["disponivel"]]
    if nome:
        a = [v for v in vs if nome.lower() in (v["nome"].lower(), v["id"].lower())]
        if not a:
            sys.exit(f"ERRO: a voz “{nome}” não existe neste modelo. Opções: " + ", ".join(v["nome"] for v in vs))
        return a[0]
    ordem = sorted(vs, key=lambda v: (not v["favorito"], v["origem"] != "pronta"))
    if not ordem:
        sys.exit("ERRO: este modelo precisa de uma voz criada ou clonada na biblioteca.")
    return ordem[0]


def entregar(pid, saida):
    p, saida = api("GET", f"/projetos/{pid}"), Path(saida).expanduser()
    saida.mkdir(parents=True, exist_ok=True)
    z = saida / p["montagem"]["zip"]
    z.write_bytes(api("GET", f"/projetos/{pid}/arquivos/{p['montagem']['zip']}", cru=True))
    with zipfile.ZipFile(z) as f:
        f.extractall(saida)
    man = next(saida.rglob("manifesto.json"))
    m, n = json.loads(man.read_text(encoding="utf-8")), 0
    acerto = {t["id"]: next((g.get("conferencia") or {} for g in t["audios"] if g["id"] == t["gen"]), {}) for c in p["cenas"] for t in c["trechos"]}
    ids = [t["id"] for c in p["cenas"] for t in c["trechos"]]
    linhas = [f"# {p['nome']}", "", f"Projeto: `{pid}`. Duração: {m['duracao']:.2f} s.", "", "| Nº | Cena | Início (s) | Fim (s) | Fala reconhecida | Texto |", "|---|---|---|---|---|---|"]
    ruins = []
    for c in m["cenas"]:
        for t in c["trechos"]:
            k = acerto[ids[n]]
            n += 1
            q = f"{round(k['acerto'] * 100)}%" if k else "não conferida"
            if k and k["acerto"] < 0.88:
                ruins.append((n, k))
            linhas.append(f"| {n} | {c.get('titulo', c.get('numero'))} | {t['inicio']:.2f} | {t['fim']:.2f} | {q} | {t['texto']} |")
    (saida / "tempos.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    print(f"\nArquivos em {saida}\nManifesto: {man}")
    for n, k in ruins:
        print(f"OUÇA o trecho {n}: o reconhecedor ouviu “{k['ouvido']}”. Para refazer: vozes.py refazer {pid} {n} --saida {saida}")
    for x in p["montagem"]["avisos"]:
        print("AVISO:", x)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("estado")
    sub.add_parser("fechar")
    sub.add_parser("instalar").add_argument("modelo")

    def comum(x):
        x.add_argument("--objetivo", default="storytelling")
        x.add_argument("--pessoal", action="store_true", help="aceita modelo sem uso comercial")
        x.add_argument("--online", action="store_true", help="aceita o Edge TTS, que envia o texto pela internet")
    comum(sub.add_parser("escolher"))
    n = sub.add_parser("narrar")
    n.add_argument("roteiro")
    f = sub.add_parser("frase")
    f.add_argument("texto")
    for x in (n, f):
        comum(x)
        x.add_argument("--saida", required=True)
        x.add_argument("--modelo")
        x.add_argument("--voz")
    n.add_argument("--nome")
    n.add_argument("--elenco", help='diálogo: "ANA=Dora,LÉO=Alex"')
    n.add_argument("--pausa", type=float, help="segundos entre frases")
    n.add_argument("--sem-emocao", action="store_true")
    n.add_argument("--sem-conferir", action="store_true")
    n.add_argument("--tempos-srt", action="store_true", help="encaixa a fala nos tempos do SRT importado")
    n.add_argument("--formatos", default="wav,mp3")
    f.add_argument("--emocao")
    r = sub.add_parser("refazer")
    r.add_argument("projeto")
    r.add_argument("trechos", type=int, nargs="+")
    r.add_argument("--saida", required=True)
    a = ap.parse_args()

    if a.cmd == "fechar":
        if PID.exists():
            try:
                os.kill(int(PID.read_text()), signal.SIGTERM)
                print("Estúdio fechado.")
            except ProcessLookupError:
                print("Já estava fechado.")
            PID.unlink()
        else:
            print("Este script não abriu nenhum servidor.")
        return
    servidor()
    ms = api("GET", "/modelos")
    if a.cmd == "estado":
        h = api("GET", "/sistema")["hardware"]
        print(f"{h['processador']}, {h['ram_livre_gb']} de {h['ram_total_gb']} GB de RAM livres, vídeo: {h['gpus'][0]['nome'] if h['gpus'] else 'nenhuma'}, disco: {h['disco_livre_gb']} GB")
        for m in ms["modelos"]:
            print(f"- {m['id']}: {'INSTALADO' if m['instalado'] else 'não instalado (' + str(m['download_mb']) + ' MB)'}; {m['compatibilidade']['estado']}; {m['licenca']['rotulo']}")
        print("Objetivos:", ", ".join(o["id"] for o in ms["objetivos"]))
        print("Suas vozes:", ", ".join(f"{v['nome']} ({v['origem']})" for v in api("GET", "/vozes") if v["origem"] != "pronta") or "nenhuma")
        return
    if a.cmd == "instalar":
        m = next((m for m in ms["modelos"] if m["id"] == a.modelo), None) or sys.exit("ERRO: modelo desconhecido")
        print(f"{m['nome']}: {m['licenca']['nome']} ({m['licenca']['rotulo']}), {m['download_mb']} MB de modelo e cerca de {m['ambiente_mb']} MB de bibliotecas.")
        if not m["instalado"]:
            esperar(api("POST", f"/modelos/{a.modelo}/instalar"))
        print("Instalado.")
        return
    if a.cmd == "escolher":
        r = escolher(a)
        e = r["escolhido"]
        print(f"{e['modelo']} ({e['nome']})\n+ " + "\n+ ".join(e["a_favor"]) + "".join("\n- " + c for c in e["contra"]))
        return
    if a.cmd == "refazer":
        p = api("GET", f"/projetos/{a.projeto}")
        ts = [t["id"] for c in p["cenas"] for t in c["trechos"]]
        if max(a.trechos) > len(ts) or min(a.trechos) < 1:
            sys.exit(f"ERRO: o projeto tem {len(ts)} trechos")
        w = next(m for m in ms["modelos"] if m["id"] == "whisper")["instalado"]
        esperar(api("POST", f"/projetos/{a.projeto}/gerar", dict(trechos=[ts[i - 1] for i in a.trechos], refazer=True, conferir=w, montar=True)))
        entregar(a.projeto, a.saida)
        return
    modelo = a.modelo
    if not modelo:
        r, vs = escolher(a), api("GET", "/vozes")
        # o primeiro da ordem que já tem uma voz para usar (alguns modelos só falam com voz criada ou clonada)
        prontos = [x for x in r["ordem"] if x["instalado"] and any(x["modelo"] in v["modelos"] and v["disponivel"] and (not a.voz or a.voz.lower() in (v["nome"].lower(), v["id"].lower())) for v in vs)]
        if not prontos:
            sys.exit("ERRO: nenhum modelo instalado tem essa voz. Veja: vozes.py estado")
        e = prontos[0]
        modelo = e["modelo"]
        print(f"Motor: {e['nome']} ({'; '.join(e['a_favor'][:3])})")
    if not next((m for m in ms["modelos"] if m["id"] == modelo), {}).get("instalado"):
        sys.exit(f"ERRO: {modelo} não está instalado. Rode: vozes.py instalar {modelo}")
    voz = voz_de(modelo, a.voz)
    print("Voz:", voz["nome"])
    if a.cmd == "frase":
        r = esperar(api("POST", "/gerar", dict(modelo=modelo, voz_id=voz["id"], texto=a.texto, preparar=True, **({"emocao": a.emocao} if a.emocao else {}))))
        d = Path(a.saida).expanduser()
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(api("GET", f"/geracoes/{r['geracao']}/audio?formato={d.suffix[1:] or 'wav'}&tratado=true", cru=True))
        print("Salvo em", d)
        return
    arq = Path(a.roteiro).expanduser()
    op = dict(modelo=modelo, voz_id=voz["id"], objetivo=a.objetivo, usar_emocao=not a.sem_emocao, comercial=not a.pessoal, manter_tempos_srt=a.tempos_srt)
    if a.pausa is not None:
        op["pausa_padrao"] = a.pausa
    if a.elenco:
        op["elenco"] = {k.strip(): dict(modelo=modelo, voz_id=voz_de(modelo, v.strip())["id"]) for k, v in (x.split("=", 1) for x in a.elenco.split(","))}
    fmt = {".srt": "srt", ".md": "md", ".markdown": "md"}.get(arq.suffix.lower(), "txt")
    p = api("POST", "/projetos", dict(nome=a.nome or re.sub(r"[-_]+", " ", arq.stem), texto=arq.read_text(encoding="utf-8-sig"), formato=fmt, dialogo=True if a.elenco else None, opcoes=op))
    w = next(m for m in ms["modelos"] if m["id"] == "whisper")["instalado"]
    if not w:
        print("O Whisper não está instalado: a fala não será conferida e a legenda sai por frase.")
    esperar(api("POST", f"/projetos/{p['id']}/gerar", dict(montar=True, conferir=w and not a.sem_conferir, formatos=a.formatos.split(","))))
    entregar(p["id"], a.saida)


if __name__ == "__main__":
    main()
