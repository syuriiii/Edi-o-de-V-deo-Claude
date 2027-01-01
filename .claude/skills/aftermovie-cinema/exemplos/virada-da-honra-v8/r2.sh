set -e; cd /root/projetos/noite-da-honra/motor8; export PYTHONPATH=/root/np2
python3 falas.py; python3 motor.py cache; python3 motor.py render 1230 1536 ../v8/b/1230.mp4
python3 -c "
import plano as p,json,math
c=sorted({0,94,140,164,176,187,199,211,222,257}|{math.ceil(x['t0']*30-1e-6) for x in p.T}|{math.ceil(x['t1']*30-1e-6) for x in p.T}); json.dump(c,open('/root/projetos/noite-da-honra/v8/cortes.json','w'))"
python3 letras.py filme "$(cat ../v8/lb.txt)" ../v8/base8.mp4 4253
cp ../v8/base8.mp4 ../rm/public/base8.mp4; rm -f ../v8/base8.mp4.*.mp4; cd ..
g(){ ffmpeg -v error -y -i v8/base8.mp4 -vf "select=eq(n\,$1)" -frames:v 1 -q:v 1 rm/public/corte8/$2.jpg; }
g 281 igreja & g 2558 honrar & wait; g 2605 ouvir & g 3563 fim & wait
cd rm; rm -rf build8 st8; npx remotion bundle src/Root8.tsx --out-dir build8 --log=error
node stills8.mjs 43.5 44.5 45 46.4 84.8 85.24 86.9 31.5 > /dev/null 2>&1; echo PRONTO
