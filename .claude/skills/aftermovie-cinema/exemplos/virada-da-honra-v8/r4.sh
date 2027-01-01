cd /root/projetos/noite-da-honra; until grep -q TUDO v8/r3.log; do sleep 4; done
L="v6/v0.mp4:0:185,v7/r1.mp4:0:73,v8/r_256.mp4:2:6,v8/r_264.mp4:0:417,v8/r_681.mp4:0:420,v8/r_1101.mp4:0:435,v6/v0.mp4:843:15,v7/r2a.mp4:0:543,v7/r2b.mp4:0:317,v8/r_2411.mp4:0:337,v8/r_2748.mp4:0:413,v8/r_3161.mp4:0:400,v8/r_3561.mp4:0:340,v8/r_3901.mp4:0:352"
PYTHONPATH=/root/np2 python3 rm/tela8.py "$L" v8/mudo.mp4 4253 && rm -f v8/mudo.mp4.*.mp4
PYTHONPATH=/root/np2 python3 /home/user/Edi-o-de-V-deo-Claude/.claude/skills/efeitos-sonoros/scripts/cinema.py montar som8/cinema8.json --saida final8.mp4 > v8/mix.log 2>&1
tail -3 v8/mix.log; ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration -of csv=p=0 final8.mp4; echo ACABOU
