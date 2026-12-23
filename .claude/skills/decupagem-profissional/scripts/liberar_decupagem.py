#!/usr/bin/env python3
"""TRAVA DA DECUPAGEM — nenhum vídeo é finalizado com erro de decupagem sem correção ou justificativa.

  liberar_decupagem.py <projeto>            → sai com código 0 (liberado) ou 1 (bloqueado, com a lista do que falta)
  liberar_decupagem.py <projeto> --modelo   → escreve trabalho/justificativas.json com os alertas abertos, para preencher

O editar.py finalizar (RB, Serenari, Ingrid) e o legendar.py da TAC chamam esta trava antes do render final.

Como liberar:
  1. CORRIJA o que der (cortes.json → editar.py decupar). A conferência roda de novo sozinha.
  2. O que estiver certo assim, JUSTIFIQUE em <projeto>/trabalho/justificativas.json:
       {"folha": "olhei a folha: sem pessoa/bagunça no fundo, todos retos, zoom proporcional",
        "FIM: SOM BAIXO DEPOIS DO CORTE|take7|8.2": "corte de retake proposital, a fala medida termina em 8,14 s, antes do corte",
        "SILÊNCIO/RESPIRO LONGO|take3|12.4": "respiro mantido: tirar corta a respiração no meio e fica pior"}
     A chave é o "id" do alerta (está no conferencia_decupagem.json e na mensagem de bloqueio).
     Justificativa de verdade: diga o que você conferiu (mediu, olhou). "ok", "proposital" sozinho não vale.
  3. "folha" é obrigatória: confirma que a folha de contato (folha_decupagem.jpg) foi OLHADA —
     pessoa/bagunça no fundo não dá para medir.

Se a decupagem mudou depois da última conferência, a conferência roda de novo antes de decidir.
"""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FRACAS = {"ok", "certo", "proposital", "intencional", "normal", "sim", "justificado", "pode", "ignorar", "ignora"}


def valida(txt):
    t = (txt or "").strip().lower().rstrip(".!")
    return len(t) >= 15 and t not in FRACAS


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    P = os.path.abspath(os.path.expanduser(sys.argv[1]))
    dec = os.path.join(P, "final", "decupado.mp4")
    cj = os.path.join(P, "conferencia_decupagem.json")
    if not os.path.exists(dec):
        sys.exit(f"TRAVA: {dec} não existe — rode editar.py decupar primeiro.")
    # conferência velha (ou só de fala) → roda de novo, completa
    c = json.load(open(cj)) if os.path.exists(cj) else None
    if not c or c.get("so_fala") or abs(c.get("video_mtime", 0) - os.path.getmtime(dec)) > 1 \
            or os.path.realpath(c.get("video", "")) != os.path.realpath(dec):
        print("TRAVA: decupagem mudou desde a última conferência — conferindo de novo...", flush=True)
        subprocess.run(["python3", os.path.join(AQUI, "conferir_decupagem.py"), P], check=True)
        c = json.load(open(cj))
    jf = os.path.join(P, "trabalho", "justificativas.json")
    J = json.load(open(jf)) if os.path.exists(jf) else {}
    abertos = [x for x in c["alertas"] if not valida(J.get(x["id"]))]
    if "--modelo" in sys.argv:
        for x in abertos:
            J.setdefault(x["id"], "")
        J.setdefault("folha", "")
        json.dump(J, open(jf, "w"), ensure_ascii=False, indent=1)
        print(f"modelo: {jf} — preencha só o que estiver CERTO assim; o resto, corrija.")
    falta_folha = not valida(J.get("folha"))
    if not abertos and not falta_folha:
        open(os.path.join(P, "final", "decupagem_liberada.ok"), "w").write(json.dumps(
            {"video_mtime": os.path.getmtime(dec), "alertas_justificados": len(c["alertas"])}))
        print(f"DECUPAGEM LIBERADA ({len(c['alertas'])} alerta(s), todos justificados; folha conferida).")
        return 0
    print("\n" + "=" * 78)
    print("TRAVA DA DECUPAGEM: o vídeo NÃO pode ser finalizado ainda.")
    print("=" * 78)
    for x in abertos:
        print(f"  {x['tempo']:7.2f}s  {x['tipo']}: {x['detalhe']}")
        print(f"           id: \"{x['id']}\"" + (f"   fala: {x['fala']}" if x.get("fala") else ""))
    if falta_folha:
        print(f"  folha de contato não conferida: OLHE {c.get('folha')} e escreva \"folha\" em {jf}")
    print(f"\nCorrija (cortes.json → editar.py decupar) ou justifique cada id em {jf}")
    print("(justificativa = o que você mediu/olhou; 'ok'/'proposital' sozinho não vale).")
    print(f"Modelo para preencher: python3 {os.path.abspath(__file__)} {P} --modelo")
    return 1


if __name__ == "__main__":
    sys.exit(main())
