import sys,json,glob,os
from faster_whisper import WhisperModel
os.chdir(os.environ.get("PROJ",os.path.expanduser("~/projetos/video2")))
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=2)
res={}
for f in [f for f in sorted(glob.glob("rawwav/*.wav")) if f>="rawwav/IMG_3906"]:
    seg,_=m.transcribe(f,language="pt",word_timestamps=True)
    n=os.path.basename(f)[:-4]; res[n]=[]
    for s in seg:
        res[n].append([round(s.start,2),round(s.end,2),s.text,[[round(w.start,2),round(w.end,2),w.word] for w in s.words]])
        print(n,f"{s.start:6.2f}-{s.end:6.2f}",s.text,flush=True)
json.dump(res,open("raw_tr.json","w"),ensure_ascii=False)
