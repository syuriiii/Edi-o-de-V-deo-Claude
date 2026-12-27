cd ~/projetos/libras; rm -f dur?.json
for k in 0 1 2 3; do node gravar.js medir $k 4 > m$k.log 2>&1 & done; wait
python3 -c "
import json;d={}
for k in range(4):d.update(json.load(open(f'dur{k}.json')))
json.dump(d,open('dur.json','w'));print(len(d))"
for k in 0 1 2 3; do node gravar.js gravar $k 4 > r$k.log 2>&1 & done; wait; cat r?.log; ls q | wc -l; echo PRONTO
