cd /root/projetos/noite-da-honra/motor8; export PYTHONPATH=/root/np2
printf '%s\n' "2411 2700" "2990 3280" "3280 3564" | xargs -P 3 -L1 sh -c 'python3 motor.py render $0 $1 ../v8/b/$0.mp4'
python3 letras.py filme "$(cat ../v8/lb.txt)" ../v8/base8.mp4 4253; rm -f ../v8/base8.mp4.*.mp4
while pgrep -f "video8.mjs" >/dev/null; do sleep 2; done   # o build8 le a base antiga
cd ..; cp v8/base8.mp4 rm/public/base8.mp4; ffmpeg -v error -y -i v8/base8.mp4 -vf "select=eq(n\,3563)" -frames:v 1 -q:v 1 rm/public/corte8/fim.jpg
cd rm; rm -rf build8 build9; npx remotion bundle src/Root8.tsx --out-dir build9 --log=error > /dev/null 2>&1
printf '%s\n' "2411 2747" "2748 3160" "3161 3560" "3561 3900" "3901 4252" | xargs -P 2 -L1 sh -c 'node video9.mjs $0 $1 ../v8/r_$0.mp4 2>&1 | grep "FIM\|rror" >> ../v8/r3.log'
echo TUDO >> ../v8/r3.log; bash ../v8/r4.sh
