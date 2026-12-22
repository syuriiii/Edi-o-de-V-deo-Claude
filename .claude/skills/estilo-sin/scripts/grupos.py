#!/usr/bin/env python3
"""Mostra os grupos da legenda de fala como vão aparecer (↓ = posição baixa; *0.30* = pisca rápido, juntar ao destaque). Uso: grupos.py <projeto>"""
import json, os, sys, importlib.util as u
P = sys.argv[1].rstrip("/") + "/"; s = u.spec_from_file_location("l", os.path.join(os.path.dirname(os.path.abspath(__file__)), "legendar.py")); m = u.module_from_spec(s); s.loader.exec_module(m)
sys.argv = ["x", "a", "--saida", "b", "--edicao", P + "edit/src/roteiro.json"]; C = m.ler_args()
L = m.Legendas(json.load(open(P + "trabalho/final/palavras.json"))["palavras"], [tuple(x) for x in C["sem_legenda"]], {}, C["baixo"])
print(" / ".join(f"{g['ini']:.1f}{'↓' if g['baixo'] else ''} " + " ".join(w["txt"] for w in g["ws"]) + (f" *{g['fim'] - g['ini']:.2f}*" if g["fim"] - g["ini"] < .35 else "") for g in L.grupos))
