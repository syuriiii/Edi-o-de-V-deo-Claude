"""Teste real, sem simulação: gera o MESMO roteiro em cada modelo instalado, pela API, e mede o que saiu.

Uso (com o estúdio aberto):  python tests/teste_real.py [--saida pasta] [--modelos kokoro,edge]
"""
import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8765/api"
ROTEIRO = ("Em 25/12/2026, às 19h30, 2 mulheres voltaram para casa. O Dr. Paulo leu João 3:16 em voz alta. "
           "E, pela primeira vez em 10 anos, ninguém teve medo do amanhã.")


def api(metodo, rota, corpo=None):
    r = urllib.request.Request(URL + rota, method=metodo, data=json.dumps(corpo).encode() if corpo is not None else None, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(json.load(e).get("detail"))


def esperar(t):
    while not t["fim"]:
        time.sleep(1)
        t = api("GET", f"/tarefas/{t['id']}")
    if t["estado"] != "pronta":
        raise RuntimeError(t["erro"] or t["estado"])
    return t["resultado"]


def perfil_de_teste():
    """Cria uma voz original por descrição (nenhuma pessoa real) para testar também os modelos que só clonam."""
    for v in api("GET", "/vozes"):
        if v["nome"] == "Narrador de teste":
            return v["id"]
    inst = [m["id"] for m in api("GET", "/modelos")["modelos"] if m["instalado"] and "desenho" in m["recursos"]]
    if not inst:
        return None
    g = esperar(api("POST", "/gerar", dict(modelo=inst[0], semente=11, texto="Olá! Eu sou o narrador deste estúdio. Hoje vou contar uma história simples, daquelas que a gente leva para a vida.",
                descricao="A mature Brazilian man speaking Brazilian Portuguese, deep warm voice, calm documentary narrator")))["geracao"]
    return api("POST", "/vozes/de-geracao", dict(geracao=g, dados=dict(nome="Narrador de teste", genero="Masculina", idade="maduro", timbre="grave, caloroso")))["id"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default="relatorio-teste")
    ap.add_argument("--modelos")
    a = ap.parse_args()
    pasta = Path(a.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    voz, itens = perfil_de_teste(), []
    for m in api("GET", "/modelos")["modelos"]:
        if not m["instalado"] or m.get("auxiliar") or (a.modelos and m["id"] not in a.modelos.split(",")):
            continue
        if m["vozes"]:
            itens.append(dict(modelo=m["id"], voz_id=f"{m['id']}.{m['vozes'][5 if m['id'] == 'qwen-17-custom' else 0]['id']}", semente=11))
        elif "clonagem" in m["recursos"] and voz:
            itens.append(dict(modelo=m["id"], voz_id=voz, semente=11))
        elif "desenho" in m["recursos"]:
            itens.append(dict(modelo=m["id"], descricao="A mature Brazilian man, deep warm voice, calm documentary narrator", semente=11))
    r = api("POST", "/comparar", dict(texto=ROTEIRO, itens=itens, emocao="esperanca", intensidade=0.6))
    esperar(r["tarefa"])
    linhas = ["| Modelo | Voz | Fala (s) | Espera (s) | Espera por s de fala | RAM no pico (MB) | Palavras reconhecidas | Palavras por min |", "|---|---|---|---|---|---|---|---|"]
    dados = api("GET", f"/comparacoes/{r['comparacao']}")
    for i in dados["itens"]:
        g = i["dados"]
        if not g:
            linhas.append(f"| {i['modelo']} | falhou: {i['erro']} |||||||")
            continue
        with urllib.request.urlopen(f"{URL}/geracoes/{g['id']}/audio?formato=mp3&tratado=true") as f:
            (pasta / f"{g['modelo']}.mp3").write_bytes(f.read())
        c = g.get("conferencia") or {}
        linhas.append(f"| {g['modelo_nome']} | {g['voz_nome']} | {g['duracao']:.1f} | {g['segundos']:.1f} | {g['fator'] or 'cache'} | {(g['memoria'] or {}).get('ram_pico_mb', '')} | "
                      f"{round(c['acerto'] * 100) if c else '?'}% | {g['ppm']} |")
        if c.get("diferencas"):
            print(g["modelo"], c["diferencas"])
    (pasta / "comparacao.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    (pasta / "relatorio.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
