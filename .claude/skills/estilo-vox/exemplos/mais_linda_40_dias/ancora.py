# casa cada palavra da voz nova com a da antiga (whisper + início real do som)
import json,re,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='cpu',compute_type='int8')
def ouve(f):
    ws=[w for s in m.transcribe(f,language='pt',word_timestamps=True)[0] for w in s.words]
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-36dB:d=0.06','-f','null','-'],capture_output=True,text=True).stderr
    on=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]; r=[]
    for w in ws:
        c=[o for o in on if -.12<=o-w.start<=.42 and o<w.end]; r.append((w.word.strip(),round(min(c,key=lambda o:abs(o-w.start)) if c else w.start,3),bool(c),w.end))
    return r
v=ouve('voz48.wav'); n=ouve('voz_nova_orig.wav')
# "da Nanda" saiu emendado na antiga: uma palavra a menos
i=[k for k,w in enumerate(v) if 'anda' in w[0]][0]
if v[i-1][0]!='da': v.insert(i,('da',v[i][1],v[i][2],v[i][3])); v[i+1]=('Nanda',v[i+1][1]+.18,False,v[i+1][3])
assert len(v)==len(n),(len(v),len(n))
for a,b in zip(v,n): print(f'{a[0]:12s}{a[1]:7.2f}{"*" if a[2] else " "} {b[0]:12s}{b[1]:7.2f}{"*" if b[2] else " "}')
json.dump([(a[0],a[1],b[1]) for a,b in zip(v,n)],open('ancoras.json','w'))
