cd /root/projetos/noite-da-honra; export PYTHONPATH=/root/np2
L="v9/r_0.mp4:0:264,v9/r_264.mp4:0:417,v9/r_681.mp4:0:420,v9/r_1101.mp4:0:435,v6/v0.mp4:843:15,v7/r2a.mp4:0:543,v7/r2b.mp4:0:317,v9/r_2411.mp4:0:337,v9/r_2748.mp4:0:413,v9/r_3161.mp4:0:400,v9/r_3561.mp4:0:340,v9/r_3901.mp4:0:154,v9/r_4055.mp4:0:326,v9/r_4381.mp4:0:329,v9/r_4710.mp4:0:198"
python3 rm/tela8.py "$L" v8/mudo.mp4 4908 && rm -f v8/mudo.mp4.*.mp4
python3 /home/user/Edi-o-de-V-deo-Claude/.claude/skills/efeitos-sonoros/scripts/cinema.py montar som8/cinema8.json --saida final9.mp4 > v9/mix.log 2>&1
ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration -of csv=p=0 final9.mp4; echo ACABOU
