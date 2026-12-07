import sys,json
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4)
seg,_=m.transcribe(sys.argv[1],language="pt",word_timestamps=True,vad_filter=False)
out=[]
for s in seg:
    for w in s.words: out.append([round(w.start,2),round(w.end,2),w.word])
    print(f"{s.start:7.2f}-{s.end:7.2f} {s.text}",flush=True)
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False)
