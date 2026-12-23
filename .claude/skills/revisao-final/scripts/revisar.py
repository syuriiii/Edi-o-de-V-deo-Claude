#!/usr/bin/env python3
"""REVISÃO FINAL — última barreira antes de entregar. Roda sozinha no fim do editar.py finalizar e do legendar.py da TAC.

  revisar.py <video.mp4> --projeto ~/projetos/x [--base edit/public/base.mp4] [--offset 0] [--nome NOME]
      revisa TUDO (corte + edição + arquivo) e só copia para /home/user/entregas/ se não houver erro aberto
  revisar.py <video.mp4>
      revisa um vídeo pronto qualquer, sem projeto (feito em outra conversa/editor): só aponta, com o tempo de cada erro

Bloqueado: CORRIJA. Só o que você mediu/olhou e está certo vai em <projeto>/trabalho/justificativas.json {"id": "motivo"}.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(os.path.dirname(AQUI))
DEC = os.path.join(SKILLS, "decupagem-profissional", "scripts")
sys.path.insert(0, DEC)
from liberar_decupagem import valida  # noqa: E402

ENTREGAS = "/home/user/entregas"


def novo(f, v):
    """relatório f existe e é deste vídeo, desta versão?"""
    if not os.path.exists(f):
        return None
    d = json.load(open(f))
    return d if os.path.realpath(d["video"]) == os.path.realpath(v) and abs(d["video_mtime"] - os.path.getmtime(v)) < 1 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--projeto"); ap.add_argument("--base"); ap.add_argument("--nome")
    ap.add_argument("--offset", default="0")
    a = ap.parse_args()
    V = os.path.abspath(os.path.expanduser(a.video))
    if not a.projeto:
        sys.exit(subprocess.run([sys.executable, os.path.join(AQUI, "revisar_avulso.py"), V]).returncode)
    P = os.path.abspath(os.path.expanduser(a.projeto))
    r1 = subprocess.run([sys.executable, os.path.join(DEC, "liberar_decupagem.py"), P]).returncode
    # as duas conferências do vídeo pronto não dependem uma da outra: rodam juntas
    cf, cg = os.path.join(P, "conferencia_final.json"), os.path.join(P, "conferencia.json")
    procs = []
    if not novo(cf, V):
        procs.append(subprocess.Popen([sys.executable, os.path.join(AQUI, "conferir_final.py"), P, "--video", V, "--offset", a.offset]
                                      + (["--base", a.base] if a.base else [])))
    if not novo(cg, V):
        procs.append(subprocess.Popen([sys.executable, os.path.join(SKILLS, "fluxo-rapido", "scripts", "editar.py"), "conferir",
                                       "--projeto", P, "--video", V, "--offset", a.offset]))
    for x in procs:
        x.wait()
    f, g = novo(cf, V), novo(cg, V)
    if not f or not g:
        print("REVISÃO FINAL: uma das conferências não rodou (erro acima) — sem ela o vídeo não é liberado."); return 1
    jf = os.path.join(P, "trabalho", "justificativas.json")
    J = json.load(open(jf)) if os.path.exists(jf) else {}
    ab = [(x["tempo"], x["tipo"], x["detalhe"], x["id"]) for x in f["alertas"] if not valida(J.get(x["id"]))]
    ab += [(0, "ARQUIVO/FALA", x[2:], "GERAL " + x[2:].split(":")[0]) for x in g["itens"] if not valida(J.get("GERAL " + x[2:].split(":")[0]))]
    if not valida(J.get("folha_final")):
        ab.append((0, "FOLHA FINAL NÃO OLHADA", f"OLHE {f['folha']}: texto cortado em card, legenda no rosto, B-roll que não combina "
                   "com a fala, pessoa/bagunça, erro de português", "folha_final"))
    if r1 or ab:
        print("\n" + "=" * 78 + f"\nREVISÃO FINAL: NÃO ENTREGAR — {len(ab)} item(ns) no vídeo final"
              + (" + decupagem bloqueada (acima)" if r1 else "") + "\n" + "=" * 78)
        for t, tp, d, i in ab:
            print(f"  {t:6.2f}s  {tp}: {d}\n           id: \"{i}\"")
        print(f"\nCorrija e renderize de novo, ou justifique em {jf} o que estiver certo.\nDepois: python3 {os.path.abspath(__file__)} {V} --projeto {P}")
        return 1
    nome = a.nome or os.path.splitext(os.path.basename(V))[0]
    dst = os.path.join(ENTREGAS, os.path.basename(P)); os.makedirs(dst, exist_ok=True)
    shutil.copy(V, os.path.join(dst, nome + ".mp4"))
    srt = os.path.splitext(V)[0] + ".srt"
    if os.path.exists(srt):
        shutil.copy(srt, os.path.join(dst, nome + ".srt"))
    print(f"\nREVISÃO FINAL: LIBERADO ✅  {dst}/{nome}.mp4")
    return 0


if __name__ == "__main__":
    sys.exit(main())
