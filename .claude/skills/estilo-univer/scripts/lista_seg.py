# lista os trechos para o seg.sh: python3 lista_seg.py | xargs -P3 -L1 bash seg.sh
import json,os
os.makedirs('seg',exist_ok=True)
for i,s in enumerate(json.load(open('trabalho/plano.json'))['segs']):
    if 'ini' in s: print(f'{i:02d}',s['src'],'%.3f'%s['vini'],s['nf'],*s['cam'])
