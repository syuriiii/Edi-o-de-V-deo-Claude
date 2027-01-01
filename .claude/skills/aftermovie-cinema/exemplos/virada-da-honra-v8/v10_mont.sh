cd /root/projetos/noite-da-honra/motor8; export PYTHONPATH=/root/np2
python3 -c "
import plano as p,json,math
c=sorted({0,94,140,164,176,187,199,211,222,258}|{math.ceil(x['t0']*30-1e-6) for x in p.T}|{math.ceil(x['t1']*30-1e-6) for x in p.T}); json.dump(c,open('/root/projetos/noite-da-honra/v8/cortes.json','w'))"
V=/root/projetos/noite-da-honra; L="$V/rm/public/base.mp4:0:258,$V/v9/b/257.mp4:1:342,$V/v9/b/600.mp4:0:300,$V/v9/b/900.mp4:0:330,$V/v9/b/1230.mp4:0:306,$V/rm/public/base.mp4:843:876,$V/v9/b/2411.mp4:1:288,$V/v9/b/2700.mp4:0:290,$V/v9/b/2990.mp4:0:290,$V/v9/b/3280.mp4:0:284,$V/v8/b/preto.mp4:0:116,$V/v8/b/3680.mp4:0:282,$V/v8/b/preto.mp4:0:92,$V/v9/b/4054.mp4:0:326,$V/v9/b/4380.mp4:0:330,$V/v8/b/preto.mp4:0:198"
python3 letras.py filme "$L" ../v8/base8.mp4 4908; rm -f ../v8/base8.mp4.*.mp4; cd ..; cp v8/base8.mp4 rm/public/base8.mp4
g(){ ffmpeg -v error -y -ss $(python3 -c "print(max(0,$1/30-1))") -i v8/base8.mp4 -vf "select=eq(n\,$3)" -frames:v 1 -q:v 1 rm/public/corte8/$2.jpg; }
g 281 igreja 30; g 4055 ato 30; g 2605 ouvir 30; g 2558 honrar 30; g 3563 fim 30
mkdir -p rm/public/corte8/volta; ffmpeg -v error -y -ss 48 -i v8/base8.mp4 -vf "trim=start_frame=26:end_frame=95" -fps_mode passthrough -start_number 0 -q:v 2 rm/public/corte8/volta/%d.jpg
ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 v8/base8.mp4; echo MONT
