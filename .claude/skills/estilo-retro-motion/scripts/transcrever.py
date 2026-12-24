"""Uso: transcrever.py voz.mp3 palavras.json [idioma=pt]  -> [{"p","i","f"}] com tempo de cada palavra."""
import sys, json
from faster_whisper import WhisperModel
voz, out = sys.argv[1:3]; lang = sys.argv[3] if len(sys.argv) > 3 else "pt"
m = WhisperModel("small", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(voz, language=lang, word_timestamps=True)
ps = [{"p": w.word.strip(), "i": round(w.start, 2), "f": round(w.end, 2)} for s in segs for w in s.words]
json.dump(ps, open(out, "w"), ensure_ascii=False, indent=0)
print(" ".join(f'{w["p"]}@{w["i"]}' for w in ps))
