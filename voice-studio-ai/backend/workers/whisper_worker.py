import os
import subprocess
import base


class Motor:
    def carregar(self, pasta, opcoes):
        from faster_whisper import WhisperModel
        self.m = WhisperModel(pasta, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
        return {"dispositivo": "cpu"}

    def transcrever(self, p):
        import numpy as np
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", p["audio"], "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1"], capture_output=True)
        if r.returncode:
            raise RuntimeError(r.stderr.decode(errors="replace")[-300:])
        segs, _ = self.m.transcribe(np.frombuffer(r.stdout, dtype="float32"), language="pt", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                                    vad_filter=False, temperature=0.0)
        palavras = [{"texto": w.word.strip(), "inicio": round(w.start, 3), "fim": round(w.end, 3)} for s in segs for w in s.words or []]
        return {"texto": " ".join(w["texto"] for w in palavras), "palavras": palavras}


base.servir(Motor())
