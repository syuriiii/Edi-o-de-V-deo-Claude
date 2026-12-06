#!/usr/bin/env python3
"""Gera a assinatura TAC (final de ~2,7 s) a partir de assets/assinatura_tac.png.
O quadro foi tirado do vídeo de referência aprovado (logo roxo sobre fundo lilás). Ele entra com um
flash de luz branco-lilás curto e um assentamento leve de zoom, como na referência.
O vídeo NÃO fica no Git: gere em cada projeto.

Uso: python3 gerar_assinatura.py public/outro.mp4
"""
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(AQUI, "..", "assets", "assinatura_tac.png")
dest = sys.argv[1] if len(sys.argv) > 1 else "outro.mp4"
N = 81  # 2,7 s a 30 fps
# flash: caixa lilás clara cobrindo tudo que some em 0,3 s (blend com fade)
cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", PNG, "-filter_complex",
       f"[0]scale=1188:2112,zoompan=z='1.035-0.035*min(on/18\\,1)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
       f":d={N}:s=1080x1920:fps=30[v];"
       f"color=c=0xF6F1FB:s=1080x1920:r=30:d={N/30},format=rgba,fade=t=out:st=0.05:d=0.30:alpha=1[f];"
       "[v][f]overlay=format=auto,format=yuv420p[o]",
       "-map", "[o]", "-frames:v", str(N), "-c:v", "libx264", "-preset", "slow", "-crf", "14",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dest]
subprocess.run(cmd, check=True)
print("PRONTO:", dest)
