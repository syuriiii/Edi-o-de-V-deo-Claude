import sys
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[2] if len(sys.argv)>2 else 'small',device='cpu',compute_type='int8',cpu_threads=3)
for s in m.transcribe(sys.argv[1],language='pt',condition_on_previous_text=False,vad_filter=True)[0]:print(f'{s.start:.1f}-{s.end:.1f}',s.text,flush=True)
