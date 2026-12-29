import json,difflib,re,soundfile as sf,librosa
from faster_whisper import WhisperModel
x,s=sf.read('voz.wav',dtype='float32'); y=librosa.resample(x,orig_sr=s,target_sr=16000); m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
n=lambda t:re.sub(r'[^\w ]','',t.lower()).split()
for r in json.load(open('rel.json')):
    g,_=m.transcribe(y[int(r['ini']*16000):int((r['fim']+.05)*16000)],language='pt',beam_size=2,condition_on_previous_text=False); t=' '.join(q.text.strip() for q in g)
    k=difflib.SequenceMatcher(None,n(r['txt']),n(t)).ratio(); print(f"{r['ini']:.1f} {k:.2f}",'' if k>.95 else r['txt']+'  ||  '+t,flush=True)
