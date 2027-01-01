set -e; cd /root/projetos/noite-da-honra/motor8
PYTHONPATH=/root/np2 python3 letras.py filme "$(cat ../v8/lb.txt)" ../v8/base8.mp4 4253
cp ../v8/base8.mp4 ../rm/public/base8.mp4; rm -f ../v8/base8.mp4.*.mp4; cd ../rm; rm -rf build8; npx remotion bundle src/Root8.tsx --out-dir build8 --log=error
node stills8.mjs 9.1 9.3 17 20.9 22.93 24 32.5 36.5 43 44.3 81.5 84.5 85.24 85.6 86.5 87.2 88 89 90 91.6 93 102 108 115 118.6 119.5 120.6 121.6 122.64 124 127 129 131.9 133 135.5 137 140
echo PRONTO
