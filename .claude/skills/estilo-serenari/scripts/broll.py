#!/usr/bin/env python3
"""B-roll com classe: fotos ou vídeos em tela cheia por cima da fala, com movimento suave (Ken Burns com
"assentamento": entra levemente maior e assenta devagar) e fusão rápida de entrada/saída. O áudio do
vídeo base fica intacto. Itens colados (um começa onde o outro termina) viram uma sequência com fusão
cruzada, sem piscar o vídeo de baixo.

Aplicar ANTES do legendar.py (no decupado_cauda.mp4): legenda, destaques, logo e light leak ficam por cima.

Uso:
  python3 broll.py final/decupado_cauda.mp4 --saida final/decupado_broll.mp4 \
      --item fotos/oleo.jpg:13.0:1.6 --item fotos/massagem.jpg:14.6:1.7 \
      --item clipes/pes.mp4:15.9:2.6:4.0          # vídeo: caminho:início:duração:ponto_do_clipe
  opções do item (depois de @): @x=0.6 (enquadramento horizontal 0..1, padrão 0.5), @y=0.4
Regra: b-roll só no trecho em que a fala cita aquilo que a imagem mostra; 1,2–2,6 s por imagem.

REGRA FIXA (cliente Serenari): o b-roll nunca deixa aparecer um pedacinho de take. Com --cortes (instantes dos
cortes do decupado, do decupado_relatorio.json) o fim do b-roll é ESTICADO até o próximo corte se faltar menos de
1,2 s, e o início RECUA até o corte anterior se estiver a menos de 1,2 s dele. Nesses lados não há fade: troca seca
no corte (a transição do pacote cobre). Assim a imagem do b-roll vai até o fim da fala e o próximo take entra limpo.
"""
import argparse
import subprocess

W, H, FPS, FADE = 1080, 1920, 30, 0.2
VID = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}


def parse(s):
    opts = {}
    if "@" in s:
        s, extra = s.split("@", 1)
        for kv in extra.split("@"):
            k, v = kv.split("=")
            opts[k] = float(v)
    p = s.split(":")
    it = {"path": p[0], "ini": float(p[1]), "dur": float(p[2]), "src": float(p[3]) if len(p) > 3 else 0.0}
    it.update(opts)
    it["video"] = any(it["path"].lower().endswith(e) for e in VID)
    return it


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--item", action="append", required=True)
    ap.add_argument("--zoom", type=float, default=0.07, help="quanto a imagem 'assenta' (0.07 = 7%%)")
    ap.add_argument("--fade", action="store_true",
                    help="fusão de entrada/saída (padrão: corte seco — a cliente não quer fade no b-roll)")
    ap.add_argument("--cortes", default="", help="instantes dos cortes entre takes (s), ex.: 5.58,9.50")
    ap.add_argument("--encosta", type=float, default=1.2, help="distância máx. (s) para grudar no corte")
    a = ap.parse_args()
    its = sorted((parse(s) for s in a.item), key=lambda i: i["ini"])
    cortes = sorted(float(x) for x in a.cortes.split(",") if x.strip())
    for it in its:
        it["fade_in"] = True
        fim = it["ini"] + it["dur"]
        ant = [c for c in cortes if it["ini"] - a.encosta <= c <= it["ini"] + 0.02]
        if ant:
            it["ini"] = ant[-1]; it["fade_in"] = False
        prox = [c for c in cortes if fim - 0.02 <= c <= fim + a.encosta]
        if prox:
            fim = prox[0]; it["corte_fim"] = True
        it["dur"] = fim - it["ini"]
    # sequência: o item anterior fica por baixo até o próximo terminar de entrar
    for k, it in enumerate(its):
        nxt = its[k + 1] if k + 1 < len(its) else None
        if not a.fade:
            it["fade_out"], it["vis"] = False, it["dur"]
            continue
        it["fade_out"] = not it.get("corte_fim") and not (nxt and abs(nxt["ini"] - (it["ini"] + it["dur"])) < 0.06)
        it["vis"] = it["dur"] + (0 if it["fade_out"] or it.get("corte_fim") else FADE)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.base]
    fc, last = [f"[0:v]fps={FPS},setpts=N/{FPS}/TB[base]"], "[base]"
    for k, it in enumerate(its):
        n = int(round(it["vis"] * FPS)) + 1
        if it["video"]:
            cmd += ["-ss", f"{it['src']:.3f}", "-t", f"{it['vis'] + 0.5:.3f}", "-i", it["path"]]
            pre = "fps=30,"
        else:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{it['vis'] + 0.1:.3f}", "-i", it["path"]]
            pre = ""
        x, y = it.get("x", 0.5), it.get("y", 0.5)
        z0 = 1 + a.zoom
        # ease-out: começa em z0 e assenta em 1.0 (alterna com leve aproximação para não ficar repetitivo)
        if k % 2 == 0:
            zexp = f"{z0}-{a.zoom}*(1-pow(1-min(on/{n},1),2))"
        else:
            zexp = f"1+{a.zoom}*(1-pow(1-min(on/{n},1),2))*0.7"
        fo = f",fade=t=out:st={it['dur'] - FADE:.3f}:d={FADE}:alpha=1" if it["fade_out"] else ""
        fc.append(
            f"[{k + 1}:v]{pre}scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={2 * W}:{2 * H}:(iw-{2 * W})*{x}:(ih-{2 * H})*{y},setsar=1,"
            f"zoompan=z='{zexp}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},"
            f"format=yuva420p,trim=duration={it['vis']:.3f},"
            f"{f'fade=t=in:st=0:d={FADE}:alpha=1,' if a.fade and it['fade_in'] else ''}{fo.lstrip(',') + ',' if fo else ''}setpts=PTS-STARTPTS+{it['ini']:.3f}/TB[b{k}]")
        fc.append(f"{last}[b{k}]overlay=eof_action=pass:enable='between(t,{it['ini']:.3f},"
                  f"{it['ini'] + it['vis']:.3f})'[o{k}]")
        last = f"[o{k}]"
    fc.append(f"{last}format=yuv420p[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "16",
            "-preset", "medium", "-c:a", "copy", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-movflags", "+faststart", a.saida]
    subprocess.run(cmd, check=True)
    for it in its:
        print(f"b-roll {it['ini']:.2f}–{it['ini'] + it['dur']:.2f}s  {it['path'].split('/')[-1]}"
              + ("  (entra no corte)" if not it["fade_in"] else "") + ("  (vai até o corte)" if it.get("corte_fim") else ""))
    print("PRONTO:", a.saida)


if __name__ == "__main__":
    main()
