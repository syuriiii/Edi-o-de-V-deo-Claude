"""Find sound design in a reference: music bed level + non-speech events (whoosh / hit / click / riser).
usage: sfx_detect.py audio16.wav words.json [cuts.txt]
Speech is masked using whisper word times; onsets in the residual are reported with a rough type, and
whether they land on a cut (cut-synced SFX is a style trait to copy)."""
import sys, json, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
words = json.load(open(sys.argv[2]))["words"]; cuts = [float(c) for c in open(sys.argv[3]).read().split()] if len(sys.argv) > 3 else []
hop, n = 160, 1024; frames = (len(x) - n) // hop
win = np.hanning(n); S = np.abs(np.array([np.fft.rfft(x[i*hop:i*hop+n] * win) for i in range(frames)]))
t = np.arange(frames) * hop / sr; f = np.fft.rfftfreq(n, 1 / sr)
rms = 20 * np.log10(np.sqrt((S ** 2).mean(1)) + 1e-9)
speech = np.zeros(frames, bool)
for wd in words: speech[(t >= wd["s"] - 0.05) & (t <= wd["e"] + 0.05)] = True
print(f"speech level ~{np.median(rms[speech]):.1f} dB   gaps level ~{np.median(rms[~speech]):.1f} dB   (difference < 15 dB suggests a music bed / room tone)")
# music bed: tonal stability in gaps (low spectral flatness = tonal)
gap = S[~speech]; flat = np.exp(np.log(gap + 1e-9).mean(1)) / (gap.mean(1) + 1e-9)
print(f"gap spectral flatness {np.median(flat):.2f} (noise≈0.5+, music/tonal≈<0.2)")
flux = np.r_[0, np.maximum(np.diff(S, axis=0), 0).sum(1)]
thr = np.median(flux) + 6 * np.median(np.abs(flux - np.median(flux)))
ev = []; last = -1
for i in np.where((flux > thr) & ~speech)[0]:
    if t[i] - last < 0.25: continue
    last = t[i]; seg = S[i:i + 40]
    cen = (seg * f).sum(1).sum() / (seg.sum() + 1e-9); length = (rms[i:i + 100] > rms[i] - 12).sum() * hop / sr
    kind = "hit/boom" if cen < 600 else ("click/pop" if length < 0.12 else ("whoosh/swish" if cen > 2000 else "riser/impact"))
    near = min(cuts, key=lambda c: abs(c - t[i])) if cuts else None
    ev.append((t[i], kind, cen, length, near))
for tt, k, c, L, near in ev:
    sync = f"  ON CUT {near:.2f}" if near is not None and abs(near - tt) < 0.15 else ""
    print(f"{tt:6.2f}s  {k:12s} centroid {c:5.0f} Hz  len {L:.2f}s{sync}")
print(f"{len(ev)} non-speech events")
