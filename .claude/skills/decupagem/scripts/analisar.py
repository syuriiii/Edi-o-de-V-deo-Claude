#!/usr/bin/env python3
"""DECUPAGEM AUTOMÁTICA: lê os brutos (já na cor padrão) e escreve os cortes com o motivo de cada decisão.

  python3 analisar.py sdr/*.mp4 --saida trabalho/ [--prompt "Serenari Spa, ofurô"] [--respiro 1.0] [--manter 3:0-2.1]

Saídas em --saida:
  cortes.json      clipes "exato" (início/fim medidos no SOM) na ordem do vídeo → renderizar.py / editar.py decupar
  decupagem.md     tabela para revisar: o que FICA, o que SAI e por quê, o que falta regravar
  analise.json     tudo o que foi medido (frases, palavras de cada clipe, níveis, voz, grupos)

Regras (ver ../SKILL.md): só a fala principal; voz de fundo sai; take quebrado sai; de cada fala fica UMA
tentativa (a última completa e limpa); repetição/gaguejo dentro do take sai; take começa ~0,04 s antes da 1ª sílaba
e termina ~0,08 s depois da última; pausa natural (<= 0,5 s) dentro do take NÃO é cortada (evita travada).
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nucleo as N  # noqa: E402


def t(s):
    return f"{int(s // 60)}:{s % 60:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--prompt", default="", help="nomes e termos do cliente (ajuda o Whisper)")
    ap.add_argument("--respiro", type=float, default=1.0, help="segundos depois da última palavra do vídeo")
    ap.add_argument("--pausa-max", type=float, default=0.5, help="pausa dentro do take que fica sem corte")
    ap.add_argument("--fundo-db", type=float, default=10.0, help="quanto mais baixo que a voz principal = fundo")
    ap.add_argument("--manter", default="", help="forçar trechos: arq:ini-fim,arq:ini-fim")
    ap.add_argument("--excluir", default="", help="forçar saída: arq:ini-fim,...")
    ap.add_argument("--sem-verbatim", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    forcar = lambda s: [(int(x.split(":")[0]), *map(float, x.split(":")[1].split("-"))) for x in s.split(",") if x.strip()]
    manter, excluir = forcar(a.manter), forcar(a.excluir)

    # ---------------------------------------------------------------- 1. frases pelo som + transcrição isolada
    arqs, F = [], []
    for k, v in enumerate(a.videos):
        x = N.carregar(v); e = N.envelope(x)
        fr, thr, pis = N.frases(e)
        arqs.append({"arq": k, "nome": os.path.basename(v), "dur": len(x) / N.SR, "piso": round(pis, 1)})
        for (i0, i1) in fr:
            ini, fim = N.limites(e, i0, i1, pis)
            ws = N.transcrever_isolado(x, ini, fim, a.prompt or None)
            F.append({"arq": k, "ini": round(ini, 3), "fim": round(fim, 3), "som": [round(i0, 2), round(i1, 2)],
                      "nivel": round(N.nivel_ativo(e, i0, i1), 1), "palavras": ws,
                      "texto": " ".join(w["w"] for w in ws), "tok": [p for w in ws for p in N.norm(w["w"])],
                      "prob": round(float(np.mean([w["p"] for w in ws])), 2) if ws else 0.0,
                      "voz": N.assinatura_voz(x, i0, i1)})
        print(f"arq{k} {os.path.basename(v)}: {sum(1 for f in F if f['arq'] == k)} frases", flush=True)
        arqs[-1]["_x"] = x

    # ---------------------------------------------------------------- 2. voz principal x voz de fundo
    com_fala = [f for f in F if f["tok"]]
    pesos = np.array([f["som"][1] - f["som"][0] for f in com_fala])
    niveis = np.array([f["nivel"] for f in com_fala])
    ordem = np.argsort(niveis)
    acum = np.cumsum(pesos[ordem]) / pesos.sum()
    ref_nivel = float(niveis[ordem][np.searchsorted(acum, 0.6)])      # nível típico da voz principal
    fortes = [f for f in com_fala if f["voz"] is not None and f["nivel"] >= ref_nivel - 6]
    ref_voz = None
    if fortes:
        ref_voz = np.mean([f["voz"] for f in fortes], 0)
        for _ in range(2):
            perto = [f["voz"] for f in fortes if float(f["voz"] @ ref_voz) / np.linalg.norm(ref_voz) >= 0.55]
            if perto:
                ref_voz = np.mean(perto, 0)
        ref_voz = ref_voz / np.linalg.norm(ref_voz)
    for f in F:
        f["sim_voz"] = round(float(f["voz"] @ ref_voz), 2) if (f["voz"] is not None and ref_voz is not None) else None
        mot = []
        if not f["tok"]:
            mot.append("sem fala (ruído/respiração)")
        if f["nivel"] < ref_nivel - a.fundo_db:
            mot.append(f"voz de fundo ({f['nivel']:.0f} dB, voz principal {ref_nivel:.0f} dB)")
        elif f["sim_voz"] is not None and f["sim_voz"] < 0.35:
            mot.append(f"outra voz (semelhança {f['sim_voz']:.2f})")
        if f["tok"] and N.marcas_erro(f["tok"]):
            mot.append("erro falado: " + ", ".join(N.marcas_erro(f["tok"])))
        f["sai"] = mot
    for f in F:   # forçados pelo usuário
        for k, i0, i1 in manter:
            if f["arq"] == k and f["ini"] < i1 and f["fim"] > i0:
                f["sai"] = []
        for k, i0, i1 in excluir:
            if f["arq"] == k and f["ini"] < i1 and f["fim"] > i0:
                f["sai"] = ["excluído a pedido"]

    # ---------------------------------------------------------------- 3. tentativas (blocos) por arquivo
    B = []
    for k in range(len(arqs)):
        cur = []
        for f in [f for f in F if f["arq"] == k]:
            if f["sai"]:
                if cur:   # uma frase que sai encerra a tentativa; se for "erro falado", a tentativa foi abortada
                    erro = next((m for m in f["sai"] if m.startswith("erro falado")), None)
                    B.append({"arq": k, "frases": cur, "quebrado": f"abortado ({erro})" if erro else None}); cur = []
                continue
            if cur and f["ini"] - cur[-1]["fim"] > 1.0:
                B.append({"arq": k, "frases": cur, "quebrado": None}); cur = []
            cur.append(f)
        if cur:
            B.append({"arq": k, "frases": cur, "quebrado": None})
    for i, b in enumerate(B):
        b["id"] = f"B{i + 1:02d}"
        b["tok"] = [p for f in b["frases"] for p in f["tok"]]
        b["texto"] = " ".join(f["texto"] for f in b["frases"])
        b["prob"] = round(float(np.mean([f["prob"] for f in b["frases"]])), 2)
        b["ini"], b["fim"] = b["frases"][0]["ini"], b["frases"][-1]["fim"]
        ult = b["texto"].strip()
        if b["tok"] and b["tok"][-1] in N.CONECT_FIM or ult.endswith("..."):
            b["quebrado"] = b["quebrado"] or "frase termina no meio"
        b["conteudo"] = [w for w in b["tok"] if w not in N.VAZIAS]

    # ---------------------------------------------------------------- 4. agrupar tentativas da mesma fala
    validos = [b for b in B]
    pai = list(range(len(validos)))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for i in range(len(validos)):
        for j in range(i + 1, len(validos)):
            s = N.mesma_fala(validos[i]["tok"], validos[j]["tok"])
            perto = (j - i) <= 2
            la, lb = len(validos[i]["conteudo"]), len(validos[j]["conteudo"])
            parecido_tam = min(la, lb) / max(1, max(la, lb)) >= 0.6
            if (perto and s >= 0.6) or (s >= 0.85 and parecido_tam):
                pai[raiz(j)] = raiz(i)
    grupos = {}
    for i, b in enumerate(validos):
        grupos.setdefault(raiz(i), []).append(b)
    escolhidos = []
    for gi, (r, g) in enumerate(sorted(grupos.items(), key=lambda kv: kv[0])):
        for b in g:
            b["grupo"] = f"G{gi + 1}"
        completos = [b for b in g if not b["quebrado"]]
        pool = completos or g
        maxc = max(len(b["conteudo"]) for b in pool)
        finalistas = [b for b in pool if len(b["conteudo"]) >= 0.85 * maxc]
        limpos = [b for b in finalistas if b["prob"] >= 0.6] or finalistas
        best = limpos[-1]                       # a última tentativa completa e limpa (jump-cut)
        # fragmento solto: 1-3 palavras sem par, pouca confiança ou sem fechar a ideia
        if len(g) == 1 and len(best["tok"]) <= 3 and (best["prob"] < 0.8 or not best["texto"].rstrip().endswith((".", "!"))):
            best["sai"] = "fragmento solto (1–3 palavras sem continuação)"
            continue
        if not completos:
            best["aviso"] = "nenhuma tentativa completa: usei a menos ruim — recomendo regravar"
        best["fica"] = True
        for b in g:
            if b is not best and not b.get("sai"):
                b["sai"] = b["quebrado"] and f"take quebrado ({b['quebrado']})" or \
                    f"retake de {best['id']} (fica a {'última completa' if b in completos else 'completa'})"
        escolhidos.append(best)
    for b in B:
        if b["quebrado"] and not b.get("sai") and not b.get("fica"):
            b["sai"] = f"take quebrado ({b['quebrado']})"
    escolhidos.sort(key=lambda b: (b["arq"], b["ini"]))

    # ---------------------------------------------------------------- 5. repetição dentro do take (verbatim)
    for b in escolhidos:
        b["pular"] = []
        if a.sem_verbatim:
            continue
        x = arqs[b["arq"]]["_x"]
        vw = []
        for f in b["frases"]:
            vw += N.verbatim(x, f["ini"], f["fim"])
        b["verbatim"] = " ".join(w["w"] for w in vw)
        for r in N.repeticoes(vw):
            n_ = len(r["texto"].split())
            if n_ <= 6:   # recomeço curto: corta da 1ª tentativa até o recomeço
                b["pular"].append([round(r["ini"] - 0.03, 3), round(r["recomeco"] - 0.03, 3), r["texto"]])

    # ---------------------------------------------------------------- 6. clipes exatos
    clipes, avisos = [], []
    for n, b in enumerate(escolhidos):
        pedacos = []
        for f in b["frases"]:
            if pedacos and f["ini"] - pedacos[-1][1] <= a.pausa_max:
                pedacos[-1][1] = f["fim"]
            else:
                if pedacos:
                    avisos.append(f"{b['id']}: pausa de {f['ini'] - pedacos[-1][1]:.2f}s dentro do take em arq{b['arq']} "
                                  f"{t(pedacos[-1][1])} → corte interno (cubra com B-roll/transição)")
                pedacos.append([f["ini"], f["fim"]])
        for p0, p1, txt in b["pular"]:
            novo = []
            for c0, c1 in pedacos:
                if c0 < p0 < c1:
                    novo += [[c0, p0], [p1, c1]]
                else:
                    novo.append([c0, c1])
            pedacos = novo
            avisos.append(f"{b['id']}: repetição \"{txt}\" removida ({t(p0)}–{t(p1)})")
        for i, (c0, c1) in enumerate(pedacos):
            clipes.append({"arq": b["arq"], "ini": round(c0, 3), "fim": round(c1, 3), "exato": True,
                           "nota": f"{b['id']} {b['grupo']}: {b['texto'][:70]}"})
    if clipes:   # respiro final: usa o resto real do clipe (o editar.py congela se faltar)
        ult = clipes[-1]; dur = arqs[ult["arq"]]["dur"]
        ult["fim"] = round(min(dur, ult["fim"] + a.respiro), 3)
        fala_fim = escolhidos[-1]["frases"][-1]["som"][1]
        falta = a.respiro - (ult["fim"] - fala_fim)
        if falta > 0.05:
            avisos.append(f"respiro final: o take acaba {falta:.2f}s antes de 1 s → congelar o último quadro {falta:.2f}s")

    # ---------------------------------------------------------------- 7. saída
    json.dump({"config": {"formato": "vertical"}, "clipes": clipes, "respiro_congelar": max(0.0, round(
        a.respiro - (clipes[-1]["fim"] - escolhidos[-1]["frases"][-1]["som"][1]), 2)) if clipes else 0},
        open(os.path.join(a.saida, "cortes.json"), "w"), ensure_ascii=False, indent=1)
    for f in F:
        f.pop("voz", None)
    for x in arqs:
        x.pop("_x", None)
    json.dump({"arquivos": arqs, "voz_principal_db": ref_nivel, "frases": F,
               "blocos": [{k: v for k, v in b.items() if k not in ("frases",)} | {"frases": [(f["ini"], f["fim"]) for f in b["frases"]]}
                          for b in B]},
              open(os.path.join(a.saida, "analise.json"), "w"), ensure_ascii=False, indent=1, default=str)
    L = ["# Decupagem automática", "",
         f"Arquivos: {len(arqs)} | voz principal ≈ {ref_nivel:.0f} dB | final ≈ {sum(c['fim'] - c['ini'] for c in clipes):.1f}s em {len(clipes)} clipes", "",
         "## FICA (na ordem do vídeo)", "| bloco | arq | tempo | texto |", "|---|---|---|---|"]
    for b in escolhidos:
        L.append(f"| {b['id']} {b['grupo']} | arq{b['arq']} | {t(b['ini'])}–{t(b['fim'])} | {b['texto']} |"
                 + (f" ⚠️ {b['aviso']}" if b.get("aviso") else ""))
    L += ["", "## SAI", "| o quê | arq | tempo | texto | motivo |", "|---|---|---|---|---|"]
    for f in F:
        if f["sai"] and f["tok"]:
            L.append(f"| frase | arq{f['arq']} | {t(f['ini'])}–{t(f['fim'])} | {f['texto']} | {'; '.join(f['sai'])} |")
    for b in B:
        if b.get("sai"):
            L.append(f"| {b['id']} {b.get('grupo', '')} | arq{b['arq']} | {t(b['ini'])}–{t(b['fim'])} | {b['texto']} | {b['sai']} |")
    L += ["", "## Avisos"] + [f"- {x}" for x in avisos] + (["- nenhum"] if not avisos else [])
    open(os.path.join(a.saida, "decupagem.md"), "w").write("\n".join(L) + "\n")
    json.dump({"clipes_palavras": [
        {"arq": c["arq"], "ini": c["ini"], "fim": c["fim"],
         "palavras": [w for f in F if f["arq"] == c["arq"] for w in f["palavras"]
                      if c["ini"] - 0.05 <= (w["ini"] + w["fim"]) / 2 <= c["fim"] + 0.05]} for c in clipes]},
        open(os.path.join(a.saida, "palavras_clipes.json"), "w"), ensure_ascii=False, indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
