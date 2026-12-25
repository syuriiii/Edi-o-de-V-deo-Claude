cd PROJETO_AQUI/render; mkdir -p l; I=/home/user/entregas/RETRO_2026_FJU_BRASILANDIA_v2.mp4; O=/home/user/entregas/RETRO_2026_FJU_BRASILANDIA_FINAL.mp4
# antes: a passada 1 (mesmos ajustes, -pass 1 -an -f null /dev/null)
ffmpeg -nostdin -y -v error -stats -i $I -map 0:v -map 0:a -c:v libx264 -preset slow -b:v 2130k -maxrate 14M -bufsize 28M -passlogfile /tmp/hq2p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -pass 2 -c:a copy -movflags +faststart l/hq400.mp4 && mv l/hq400.mp4 $O && echo HQ-OK || echo HQ-ERRO
ls -la $O
