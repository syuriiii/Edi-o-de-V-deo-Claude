# confere legenda x áudio do vídeo pronto. Uso: python3 conferir.py final.mp4
import sys,subprocess,os
from faster_whisper import WhisperModel
import json,re,difflib,unicodedata,glob
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=3)
d=json.load(open('rm/src/dados.json'))
n=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower().replace('-',' ')).encode('ascii','ignore').decode()).split()
A=[(x,w['t']) for b in d['blocos'] for w in b['ws'] for x in n(w['w'])]
B=[]
dur=d['total']/30
for o in range(0,int(dur),60):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(o),'-t','63','-i',sys.argv[1],'-vn','-ac','1','-ar','16000',f'trabalho/ck_{o}.wav'],check=True)
    for s in m.transcribe(f'trabalho/ck_{o}.wav',language='pt',word_timestamps=True,condition_on_previous_text=False)[0]:
        for w in s.words:
            t=w.start+o
            if (o==0 or t>=o+1.5) and t<o+61.5: B+=[(x,t) for x in n(w.word)]
json.dump(B,open('trabalho/ck.json','w'))
sm=difflib.SequenceMatcher(None,[a[0] for a in A],[b[0] for b in B],autojunk=False);dl=[]
for g,i,j,k,l in sm.get_opcodes():
    if g=='equal': dl+=[(B[k+q][1]-A[i+q][1],A[i+q]) for q in range(j-i)]
    else: print(round(A[min(i,len(A)-1)][1],1),'LEG:',' '.join(a[0] for a in A[i:j]),'| OUV:',' '.join(b[0] for b in B[k:l]))
v=sorted(x[0] for x in dl);print('desvio med',v[len(v)//2],'p5',v[len(v)//20],'p95',v[-len(v)//20]);print([x for x in dl if abs(x[0])>.45])
