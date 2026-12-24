T=/home/user/Edi-o-de-V-deo-Claude/.claude/skills/tratamento-voz/scripts
python3 -W ignore - <<'P'
import json,soundfile as sf,numpy as np
S=json.load(open('final/seg.json'))['segmentos_detalhe'];x,_=sf.read('final/voz_bruta.wav',dtype='float32')
for a in(0,1):
    s=[q for q in S if q['arq']==a];sf.write(f'audio/p{a}.wav',np.concatenate([x[round(q['t0']*48000):round((q['t0']+q['fim']-q['ini'])*48000)] for q in s]),48000,subtype='FLOAT');json.dump({'segmentos_detalhe':s},open(f'audio/p{a}.json','w'))
P
for a in ${1:-0 1}; do python3 -W ignore $T/tratar_voz.py audio/p$a.wav --cortes audio/p$a.json --saida audio/t$a.wav; done
python3 -W ignore - <<'P'
import json,soundfile as sf,numpy as np
S=json.load(open('final/seg.json'))['segmentos_detalhe'];o=np.zeros(max(round((q['t0']+q['fim']-q['ini'])*48000) for q in S));p=[0,0];Y=[sf.read(f'audio/t{a}.wav')[0] for a in(0,1)]
for q in S:
    n=round((q['fim']-q['ini'])*30)*1600;a=q['arq'];i=round(q['t0']*48000);o[i:i+n]=Y[a][p[a]:p[a]+n];p[a]+=n
sf.write('audio/voz_tratada.wav',o,48000,subtype='PCM_24');print('FIM')
P
