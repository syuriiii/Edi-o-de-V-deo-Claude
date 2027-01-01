cd /root/projetos/noite-da-honra; export PYTHONPATH=/root/np2
L="v9/r_0.mp4:0:264,v9/r_264.mp4:0:417,v9/r_681.mp4:0:420,v9/r_1101.mp4:0:451,v7/r2a.mp4:1:542,v7/r2b.mp4:0:317,v9/r_2411.mp4:0:326,v9/r_2737.mp4:0:24,v9/r_2748.mp4:13:400,v9/r_3161.mp4:0:400,v9/r_3561.mp4:0:340,v9/r_3901.mp4:0:154,v9/r_4055.mp4:0:326,v9/r_4381.mp4:0:329,v9/r_4710.mp4:0:198"
python3 rm/tela8.py "$L" v8/mudo.mp4 4908 && rm -f v8/mudo.mp4.*.mp4; echo MUDO
