import sys, json, wave
import numpy as np
from faster_whisper import WhisperModel
audio, out = sys.argv[1], sys.argv[2]
size = sys.argv[3] if len(sys.argv) > 3 else "small"
lang = sys.argv[4] if len(sys.argv) > 4 else "pt"  # "auto" detecta (referência em inglês: use en ou auto)
m = WhisperModel(size, device="cpu", compute_type="int8")
def load(p):  # 16k mono wav -> float32 (avoids PyAV)
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    return x.astype(np.float32) / 32768.0
segs, info = m.transcribe(load(audio), language=None if lang == "auto" else lang, word_timestamps=True, vad_filter=True)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
json.dump({"language": info.language, "words": words}, open(out, "w"), ensure_ascii=False, indent=1)
print(" ".join(f"{x['w']}[{x['s']}]" for x in words))
