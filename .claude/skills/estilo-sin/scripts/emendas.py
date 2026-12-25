#!/usr/bin/env python3
"""Transição x corte: a onda tem que estar cobrindo a tela no quadro em que a imagem troca, senão aparece um flash do outro take ("travadinha").
Encosta o começo/fim de cada motion de tela cheia no corte da base. Uso: emendas.py <projeto> [--so-ver]   (sai com erro se sobrar flash)"""
import json, sys
P = sys.argv[1].rstrip("/"); f = P + "/edit/src/roteiro.json"; R = json.load(open(f)); fps = R.get("fps", 24); C = {"lista", "numero", "comparar", "passos", "protecao", "barras", "predio", "celular", "cta", "fotos"}
t, cut = 0., []
for s in json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"]: t += s["fim"] - s["ini"]; cut.append(t)
I = R["itens"]; ruim = 0
for i in I:
    if i["t"] not in C: continue
    for c in cut[:-1]:
        if .3 / fps < i["de"] - c < .6: print(f"{i['t']} entra {i['de']:.2f}s, imagem trocou em {c:.2f}s"); ruim += 1; i["de"] = round(c, 3)
        if .3 / fps < c - i["ate"] < .6: print(f"{i['t']} sai {i['ate']:.2f}s, imagem só troca em {c:.2f}s"); ruim += 1; i["ate"] = round(c, 3)
for a in I:      # nada por cima do motion
    for b in I:
        if a is not b and a["t"] not in C | {"zoom", "corte"} and b["t"] in C:
            if a["de"] < b["de"] < a["ate"] + .02: a["ate"] = round(b["de"] - .02, 3)
            if b["de"] <= a["de"] < b["ate"]: a["de"] = round(b["ate"] + .02, 3)
if "--so-ver" in sys.argv: print("FLASH NA TRANSIÇÃO:", ruim); sys.exit(1 if ruim else 0)
json.dump(R, open(f, "w"), ensure_ascii=False, indent=1); print("transições encostadas no corte:", ruim)
