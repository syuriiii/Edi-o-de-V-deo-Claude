"""Onde há FALA de verdade no áudio (não volume): base do conserto automático e da revisão final.

Volume engana: respiração tem volume e parece fala; "s", "f" e vogal final sussurrada têm pouco volume e parecem silêncio.
Aqui a âncora é a VOZ (vibração das cordas vocais, 70–400 Hz); a partir dela o trecho cresce para pegar as consoantes
e o final sussurrado grudados na voz. O que sobra solto (respiração, estalo, silêncio) não é fala.
"""
import subprocess

import numpy as np

SR, HOP = 16000, 160   # 10 ms


def carregar(f):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def buracos(arq):
    """furos no áudio do arquivo (carimbo de tempo que pula): o som falha e o resto sai fora da boca → [(tempo, segundos)]"""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", arq],
                       capture_output=True, text=True).stdout
    t = np.array([float(x.strip(",")) for x in r.split() if x.strip(",") not in ("", "N/A")])
    d = np.diff(t)
    return [(float(t[i]), float(d[i] - np.median(d))) for i in np.nonzero(d > np.median(d) + 0.012)[0] if i > 0] if len(d) > 4 else []


class Fala:
    cache = {}

    @classmethod
    def de(cls, f):
        if f not in cls.cache:
            cls.cache[f] = cls(carregar(f))
        return cls.cache[f]

    def __init__(self, x):
        n = len(x) // HOP
        self.dur = n * HOP / SR
        jan = 640   # 40 ms
        pad = np.pad(x, (jan // 2, jan))
        idx = np.arange(n)[:, None] * HOP + np.arange(jan)[None]
        voz, db, hf = np.zeros(n), np.zeros(n), np.zeros(n)
        win = np.hanning(jan)
        for a in range(0, n, 4000):
            q = pad[idx[a:a + 4000]]
            q = q - q.mean(1, keepdims=True)
            db[a:a + 4000] = 10 * np.log10((q[:, 160:480] ** 2).mean(1) + 1e-10)
            S = np.abs(np.fft.rfft(q * win, 1280, axis=1)) ** 2
            hf[a:a + 4000] = 10 * np.log10(S[:, 240:].mean(1) + 1e-10)        # > 3 kHz: s, x, f, t
            S[:, 80:] = 0                                                      # < 1 kHz: a vibração da voz
            ac = np.fft.irfft(S, axis=1)
            voz[a:a + 4000] = ac[:, 40:230].max(1) / (ac[:, 0] + 1e-9)
        self.db, self.hf = db, hf
        self.nf, self.hnf = np.percentile(db, 8), np.percentile(hf, 8)
        self.sp = np.percentile(db, 95)
        self.voz = (voz > 0.45) & (db > max(self.nf + 8, self.sp - 32))
        self.ativo = (db > max(self.nf + 7, self.sp - 38)) | (hf > max(self.hnf + 9, np.percentile(hf, 97) - 30))

    def ilhas(self, t0=0.0, t1=None):
        """[(ini, fim)] de fala em [t0, t1], já com consoantes e final sussurrado, sem respiração solta."""
        i0, i1 = max(0, int(t0 * 100)), min(len(self.voz), int((t1 if t1 is not None else self.dur) * 100))
        runs, i = [], i0
        while i < i1:
            if self.voz[i]:
                j = i
                while j < i1 and self.voz[j]:
                    j += 1
                if j - i >= 4:
                    runs.append([i, j])
                i = j
            else:
                i += 1
        for r in runs:
            r[0] = self._cresce(r[0], -1, 22, 7)    # consoante de ataque: até 0,22 s, com oclusão de até 70 ms
            r[1] = self._cresce(r[1], +1, 38, 11)   # "-tos", "-da", "s": até 0,38 s, com oclusão de até 110 ms
        out = []
        for r in runs:
            if out and r[0] <= out[-1][1] + 1:
                out[-1][1] = max(out[-1][1], r[1])
            else:
                out.append(r)
        return [(max(t0, a / 100), b / 100) for a, b in out]

    def _cresce(self, i, d, maximo, oclusao):
        """anda a partir da borda da voz enquanto houver som grudado; pára na 1ª pausa maior que a oclusão."""
        ult, k, vazio = i, i, 0
        for _ in range(maximo):
            k += d
            if not 0 <= k < len(self.ativo):
                break
            if self.ativo[k]:
                ult, vazio = k, 0
            else:
                vazio += 1
                if vazio > oclusao:
                    break
        return ult + (1 if d > 0 else 0) if ult != i else i
