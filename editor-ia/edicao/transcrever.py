"""Transcrição palavra a palavra (faster-whisper), SEM limpar hesitação/repetição (essencial para decupar)."""
import os
import time

from .util import gravar_json, ler_json, ler_wav

PROMPT_FALA_CRUA = ("Ãh, então, é... tipo, tá, deixa eu, deixa eu falar de novo. Hum, pera. "
                    "Então hoje, então hoje a gente vai, a gente vai ver isso.")


def transcrever(wav16k, destino, modelo="large-v3-turbo"):
    j = ler_json(destino)
    if j:
        return j
    from faster_whisper import WhisperModel
    try:
        import ctranslate2
        gpu = ctranslate2.get_cuda_device_count() > 0
    except Exception:  # noqa: BLE001
        gpu = False
    m = WhisperModel(modelo, device="cuda" if gpu else "cpu", compute_type="float16" if gpu else "int8",
                     cpu_threads=os.cpu_count() or 4)
    x, _ = ler_wav(wav16k)
    t0 = time.time()
    segs, _ = m.transcribe(x, language="pt", word_timestamps=True, vad_filter=False,
                           condition_on_previous_text=False, initial_prompt=PROMPT_FALA_CRUA,
                           beam_size=5, temperature=[0.0, 0.2, 0.4])
    palavras = []
    for s in segs:
        for w in s.words or []:
            if w.word.strip():
                palavras.append({"w": w.word.strip(), "ini": round(w.start, 3), "fim": round(w.end, 3),
                                 "prob": round(w.probability, 3)})
        print(f"  [{s.start:7.1f}] {s.text.strip()[:90]}", flush=True)
    j = {"audio": wav16k, "modelo": modelo, "segundos": round(time.time() - t0), "palavras": palavras}
    gravar_json(destino, j)
    return j
