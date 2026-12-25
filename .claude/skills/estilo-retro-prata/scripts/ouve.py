import sys
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=2)
s,_=m.transcribe(sys.argv[1],language='pt',vad_filter=True,condition_on_previous_text=False)
for x in s: print(round(x.start,1),x.text.strip(),round(x.avg_logprob,2))
