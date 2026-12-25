# tempo de cada palavra das narracoes: python3 narr.py  (le narr/00.mp3, 01.mp3... e grava narr/palavras.json; imprime para achar os segundos das cenas)
import json,glob,os
from faster_whisper import WhisperModel
P='PROJETO_AQUI/'; J=P+'narr/palavras.json'; W=json.load(open(J)) if os.path.exists(J) else {}; m=None
for f in sorted(glob.glob(P+'narr/[0-9][0-9].mp3')):
    n=str(int(os.path.basename(f)[:2]))
    if n in W and os.path.getmtime(f)<os.path.getmtime(J): continue
    m=m or WhisperModel('large-v3-turbo',compute_type='int8',cpu_threads=4); s,_=m.transcribe(f,language='pt',word_timestamps=True,beam_size=5)
    W[n]=[[round(x.start,2),round(x.end,2),x.word.strip()] for g in s for x in g.words]; print(n,' '.join(f'{a}|{t}' for a,b,t in W[n]),flush=True)
json.dump(W,open(J,'w'),ensure_ascii=False)
