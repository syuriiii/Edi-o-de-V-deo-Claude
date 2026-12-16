"""Núcleo da decupagem: áudio, envelope, frases pelo som real, transcrição isolada (Whisper),
verbatim acústico (wav2vec2), identidade de voz (ECAPA) e comparação de textos.

Reúne: motor da skill estilo-fenix (frases por energia + transcrição isolada + verbatim), o que aprendemos no
Serenari (limites pelo som com folga, voz de fundo, take quebrado) e ideias de projetos abertos (jump-cut: tentativas
e "última completa"; herk-edit-kit cut-mistakes: candidatos com motivo para revisão). Ver ../SKILL.md."""
import difflib
import os
import re
import subprocess
import unicodedata

import numpy as np

SR = 16000
FR = 0.01            # envelope de 10 ms
MODELOS = os.environ.get("DECUP_MODELOS", "/home/user/models")


# ------------------------------------------------------------------ áudio
def carregar(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True).stdout
    return np.frombuffer(r, np.float32).copy()


def envelope(x):
    """dB por quadro de 10 ms, depois de um passa-alta simples (tira ronco/vento)."""
    y = np.concatenate([[0], np.diff(x)]) * 0.5 + x * 0.5      # leve ênfase nos agudos
    h = int(SR * FR); n = len(y) // h
    r = np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r)


def piso(e):
    return float(np.percentile(e, 8))


def frases(e, gap=0.25, minimo=0.08):
    """Trechos com voz pelo SOM (não pelo Whisper). Pausas <= gap ficam dentro da frase."""
    f = piso(e); topo = float(np.percentile(e, 99))
    thr = max(f + 10, topo - 38, -55)
    on = e >= thr
    segs, i, n = [], 0, len(e)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            segs.append([i, j]); i = j
        else:
            i += 1
    out = []
    for a, b in segs:
        if out and (a - out[-1][1]) * FR <= gap:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [(a * FR, b * FR) for a, b in out if (b - a) * FR >= minimo], thr, f


def limites(e, a, b, f, pre=0.04, pos=0.08):
    """Início ~0,04 s antes do 1º som e fim ~0,08 s depois do último (segue a cauda do 's' que some devagar)."""
    seg = e[int(a / FR):int(b / FR)]
    pico = float(np.percentile(seg, 95)) if len(seg) else f + 30
    nivel = max(f + 8, pico - 40)          # cauda audível da voz (não o chiado do piso)
    i = int(a / FR)
    k = i
    while k > 0 and i - k < 10 and e[k - 1] >= nivel:
        k -= 1
    j = int(b / FR)
    m = j
    while m < len(e) and m - j < 30 and e[m] >= nivel:
        m += 1
    return max(0.0, k * FR - pre), min(len(e) * FR, m * FR + pos)


def nivel_ativo(e, a, b):
    seg = e[int(a / FR):int(b / FR)]
    return float(np.percentile(seg, 90)) if len(seg) else -99.0


# ------------------------------------------------------------------ texto
def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", t)


def sim_pal(a, b):
    return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()


def lcs_fuzzy(A, B, lim=0.7):
    """maior subsequência comum aceitando palavra parecida (cumbras ~ compras)."""
    n, m = len(A), len(B)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            D[i + 1][j + 1] = D[i][j] + 1 if sim_pal(A[i], B[j]) >= lim else max(D[i][j + 1], D[i + 1][j])
    return D[n][m]


VAZIAS = {"e", "o", "a", "os", "as", "de", "do", "da", "um", "uma", "que", "no", "na", "em", "pra", "para", "com",
          "se", "eu", "voce", "ja", "e", "isso", "ai", "ne", "tipo", "entao"}


def mesma_fala(A, B):
    """A e B são tentativas da mesma fala? (compara o conteúdo, aceita começo diferente e palavra mal ouvida)"""
    ca = [w for w in A if w not in VAZIAS]; cb = [w for w in B if w not in VAZIAS]
    if not ca or not cb:
        return 0.0
    curto = min(len(ca), len(cb))
    return lcs_fuzzy(ca, cb) / curto if curto >= 2 else (1.0 if ca[0] == cb[0] and len(A) <= 2 else 0.0)


MARCAS_ERRO = [r"\bah nao\b", r"\bnao nao\b", r"\bpera\b", r"\bperai\b", r"\bde novo\b", r"\berrei\b", r"\bdesculpa\b",
               r"\bcorta\b", r"\besquece\b", r"\bcalma\b", r"\bta gravando\b", r"\bgravando\b", r"\bdeixa eu\b",
               r"\bvou repetir\b", r"\bmais uma vez\b", r"\bum dois tres\b", r"\bnossa senhora\b", r"\bai meu deus\b",
               r"\bxi\b", r"\bopa\b", r"\bfoi mal\b", r"\bdenovo\b"]
CONECT_FIM = {"e", "o", "a", "de", "do", "da", "um", "uma", "que", "com", "no", "na", "em", "pra", "para", "por",
              "mas", "porque", "os", "as", "nosso", "nossa", "seu", "sua"}


def marcas_erro(tokens):
    s = " ".join(tokens)
    return [m.replace(r"\b", "") for m in MARCAS_ERRO if re.search(m, s)]


# ------------------------------------------------------------------ modelos (carregados uma vez)
_W = _V = _E = None


def whisper():
    global _W
    if _W is None:
        from faster_whisper import WhisperModel
        _W = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    return _W


def transcrever_isolado(x, a, b, prompt=None):
    """Transcreve SÓ o trecho (com 0,25 s de silêncio dos lados): falso começo e 'ah, não' não são alisados.
    Se o texto sair parecido com o prompt (o Whisper 'repete' o prompt em trecho fraco), transcreve de novo sem ele."""
    ws = _transcrever(x, a, b, prompt)
    if prompt and ws:
        pt = set(norm(prompt)); tk = [p for w in ws for p in norm(w["w"])]
        if tk and sum(p in pt for p in tk) >= 0.5 * len(tk):
            ws = _transcrever(x, a, b, None)
    return ws


def _transcrever(x, a, b, prompt):
    seg = x[int(max(0, a) * SR):int(b * SR)]
    pad = np.zeros(int(0.25 * SR), np.float32)
    ss, _ = whisper().transcribe(np.concatenate([pad, seg, pad]), language="pt", beam_size=5, vad_filter=False,
                                 condition_on_previous_text=False, word_timestamps=True, temperature=0,
                                 initial_prompt=prompt)
    ws = []
    for s in ss:
        for w in s.words:
            t = w.word.strip()
            if t:
                ws.append({"w": t, "ini": round(max(a, a + w.start - 0.25), 3), "fim": round(min(b, a + w.end - 0.25), 3),
                           "p": round(w.probability, 2)})
    return ws


def verbatim(x, a, b):
    """wav2vec2 (CTC): transcreve exatamente o que foi dito, com repetição e gaguejo."""
    global _V
    import torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    if _V is None:
        mid = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"
        _V = (Wav2Vec2Processor.from_pretrained(mid, cache_dir=MODELOS),
              Wav2Vec2ForCTC.from_pretrained(mid, cache_dir=MODELOS).eval())
    proc, model = _V
    seg = x[int(max(0, a) * SR):int(b * SR)]
    if len(seg) < 3200:
        return []
    with torch.no_grad():
        ids = model(proc(seg, sampling_rate=SR, return_tensors="pt").input_values).logits[0].argmax(-1).numpy()
    tok = proc.tokenizer; blank = tok.pad_token_id
    stride = len(seg) / SR / len(ids)
    out, cur, cs, ce, prev = [], "", 0, 0, None
    for i, t in enumerate(ids):
        if t == prev:
            if t != blank and cur:
                ce = i
            continue
        prev = t
        if t == blank:
            continue
        ch = tok.convert_ids_to_tokens(int(t))
        if ch == "|":
            if cur:
                out.append({"w": cur, "ini": round(a + cs * stride, 3), "fim": round(a + (ce + 1) * stride, 3)}); cur = ""
            continue
        if not cur:
            cs = i
        cur += ch; ce = i
    if cur:
        out.append({"w": cur, "ini": round(a + cs * stride, 3), "fim": round(a + (ce + 1) * stride, 3)})
    return out


def repeticoes(ws, janela=3.0):
    """'foi usando, foi usando': mesma palavra/sequência repetida a menos de 3 s (lógica da Fênix)."""
    achados = []
    nn = [norm(w["w"]) for w in ws]
    nn = [x[0] if x else "" for x in nn]
    for i in range(len(ws)):
        for L in (3, 2, 1):
            for j in range(i + L, min(len(ws) - L + 1, i + L + 4)):
                A, B = nn[i:i + L], nn[j:j + L]
                if L == 1 and (A[0] in VAZIAS or len(A[0]) < 4 or j != i + 1):
                    continue          # palavra solta só conta se repetida colada ("compras compras")
                if all(c in VAZIAS for c in A):
                    continue          # "de que", "que a"... repetem naturalmente
                parecidas = all(sim_pal(p, q) >= 0.8 and min(len(p), len(q)) >= 0.75 * max(len(p), len(q))
                                for p, q in zip(A, B))   # "natal" x "tal" NÃO é repetição
                iguais = sum(p == q for p, q in zip(A, B))
                if parecidas and iguais >= max(1, L - 1) and ws[j]["ini"] - ws[i]["ini"] < janela:
                    achados.append({"ini": ws[i]["ini"], "recomeco": ws[j]["ini"], "texto": " ".join(w["w"] for w in ws[i:j + L])})
                    break
            else:
                continue
            break
    return achados


def voz():
    global _E
    if _E is None:
        from speechbrain.inference.speaker import EncoderClassifier
        _E = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb",
                                            savedir=os.path.join(MODELOS, "ecapa"), run_opts={"device": "cpu"})
    return _E


def assinatura_voz(x, a, b):
    import torch
    seg = x[int(max(0, a) * SR):int(b * SR)]
    if len(seg) < int(0.5 * SR):
        return None
    seg = seg / (np.abs(seg).max() + 1e-6) * 0.5
    with torch.no_grad():
        v = voz().encode_batch(torch.from_numpy(seg)[None]).squeeze().numpy()
    return v / (np.linalg.norm(v) + 1e-9)
