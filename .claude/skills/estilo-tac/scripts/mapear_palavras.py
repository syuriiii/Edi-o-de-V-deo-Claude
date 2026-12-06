#!/usr/bin/env python3
"""Mapeia as palavras da gravação original para a base decupada e calcula as janelas de B-roll/motion
pela regra TAC (MANUAL §6): ENTRA no corte (esconde o jump cut) e SAI DENTRO de uma take, numa fronteira
entre palavras, com >= 0,5 s depois do último corte e >= 0,9 s antes do próximo.

Por que remapear: a transcrição do vídeo final atrasa até 0,8 s no fim; os tempos da gravação original,
levados pelos cortes, são exatos. Cada palavra entra UMA vez, no trecho com que mais se sobrepõe.

Uso:
  python3 mapear_palavras.py final/base_relatorio.json --trabalho trabalho/ --video final/base.mp4 \
      --saida final/palavras.json [--corrigir "o ataque=a TAC" --corrigir "Bill.=bio."] \
      [--janela B1 "presentes" "saúde?"] [--janela M1 "faixa" "proposta." --apos 15]
  --trabalho: pasta com as transcrições do transcrever.py (IMG_xxxx.json, mesma ordem = índice "arq").
  --janela NOME PRIMEIRA ÚLTIMA: imprime from/to em frames (30 fps) para o Edit.tsx.
  --corrigir troca UMA palavra; correção de várias palavras ("o ataque" -> "a TAC"): edite o palavras.json.
  As transcrições de trabalho/ têm que estar completas (o Whisper pula trechos: MANUAL §3).
"""
import argparse
import glob
import json
import os
import subprocess

FPS_OUT = 30


def frames(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries",
                        "stream=nb_read_packets,r_frame_rate", "-of", "json", video], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return int(s["nb_read_packets"]), float(n) / float(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("relatorio")
    ap.add_argument("--trabalho", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--corrigir", action="append", default=[], help='"errado=certo" (texto exato da palavra)')
    ap.add_argument("--janela", nargs=3, action="append", default=[], metavar=("NOME", "PRIMEIRA", "ULTIMA"))
    ap.add_argument("--apos", type=float, default=0.0, help="procura a 1ª palavra das janelas depois deste tempo (s)")
    a = ap.parse_args()

    R = json.load(open(a.relatorio))
    rel = R["segmentos_detalhe"]
    arqs = sorted(p for p in glob.glob(os.path.join(a.trabalho, "*.json"))
                  if "palavras" in json.load(open(p)))
    nfr, fps_src = frames(a.video)
    if "@" in R.get("formato", ""):                 # fps nominal da decupagem (o do contêiner pode vir torto)
        fps_src = float(R["formato"].split("@")[1])
        if abs(fps_src - 29.97) < 0.01:
            fps_src = 30000 / 1001
    fr = [round((s["fim"] - s["ini"]) * fps_src) for s in rel]
    k = nfr / sum(fr)                       # corrige para o total de frames real do arquivo
    starts, c = [], 0
    for f in fr:
        starts.append(c * k / fps_src); c += f
    END = nfr / fps_src
    fix = dict(x.split("=", 1) for x in a.corrigir)

    by_arq = {}
    for i, s in enumerate(rel):
        by_arq.setdefault(s["arq"], []).append(i)
    words = []
    for arq, idxs in by_arq.items():
        for p in json.load(open(arqs[arq]))["palavras"]:
            best = max(idxs, key=lambda i: min(p["fim"], rel[i]["fim"]) - max(p["ini"], rel[i]["ini"]))
            s = rel[best]
            if min(p["fim"], s["fim"]) - max(p["ini"], s["ini"]) <= 0:
                continue
            d = s["fim"] - s["ini"]
            ini = starts[best] + max(0.0, p["ini"] - s["ini"])
            fim = starts[best] + min(d, p["fim"] - s["ini"])
            w = fix.get(p["w"].strip(), p["w"].strip())
            words.append({"w": w, "ini": round(ini, 3), "fim": round(max(fim, ini + 0.08), 3)})
    words.sort(key=lambda w: w["ini"])
    json.dump(words, open(a.saida, "w"), ensure_ascii=False, indent=0)
    cortes = starts[1:]
    print(f"{len(words)} palavras -> {a.saida} | base {nfr} frames ({END:.2f} s)")
    print("cortes:", [round(x, 2) for x in cortes])

    def acha(txt, depois):
        n = lambda x: x.lower().strip(",.?!")
        for w in words:
            if n(w["w"]) == n(txt) and w["ini"] >= depois:
                return w
        raise SystemExit(f"palavra '{txt}' não encontrada depois de {depois:.2f}s: a transcrição pode ter pulado o "
                         "trecho (MANUAL §3, retranscrever a janela e corrigir o .json de trabalho/)")

    for nome, w1, w2 in a.janela:
        p1 = acha(w1, a.apos); p2 = acha(w2, p1["ini"])
        s0 = p1["ini"] - 0.10
        pb = max([0.0] + [x for x in cortes if x <= s0 + 0.15])
        ini = pb if s0 - pb < 0.8 else s0                      # entra no corte se estiver perto
        fim = None
        for i, w in enumerate(words):                          # sai numa fronteira entre palavras, longe de corte
            if w["ini"] <= p2["fim"] + 0.05 or i == 0:
                continue
            t = w["ini"] - 0.03
            ant = max([0.0] + [x for x in cortes if x <= t])
            prox = min([x for x in cortes if x > t] + [END])
            if t - ant >= 0.5 and prox - t >= 0.9:
                fim = t; break
        if fim is None:
            fim = p2["fim"] + 0.12
            print(f"  ! {nome}: nenhuma fronteira longe de corte; conferir à mão")
        F = lambda x: int(round(x * FPS_OUT))
        print(f"  {nome}: {{ from: {F(ini)}, to: {F(fim)} }}   // {ini:.2f}s–{fim:.2f}s  '{w1}' … '{w2}'")


if __name__ == "__main__":
    main()
