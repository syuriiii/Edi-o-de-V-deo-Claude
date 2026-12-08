BR=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
for id in $(python3 -c "import json;print(' '.join(str(s['id']) for s in json.load(open('spec_base.json'))))"); do
  npx remotion render src/index.ts card-$id out/card-$id.mp4 --codec=h264 --crf=12 --concurrency=4 --browser-executable=$BR > out/log-$id.txt 2>&1 && echo "ok $id" || echo "FAIL $id"
done
echo ALLDONE
