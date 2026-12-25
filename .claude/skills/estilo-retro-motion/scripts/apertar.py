"""Tira as pausas longas da locução sem cortar fala. Uso: apertar.py voz.mp3 saida.wav [pausa_max=0.24]"""
import sys, re, subprocess
e, s = sys.argv[1:3]; P = float(sys.argv[3]) if len(sys.argv) > 3 else .24
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", e, "-af", f"silencedetect=n=-38dB:d={P+.04}", "-f", "null", "-"], capture_output=True, text=True).stderr
ini = [float(x) for x in re.findall(r"silence_start: ([\d.-]+)", r)]; fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
cond = "+".join(f"between(t,{max(0,a)+P*.6:.3f},{b-P*.4:.3f})" for a, b in zip(ini, fim)) or "0"
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", e, "-af", f"aresample=48000,asetnsamples=240,aselect='not({cond})',asetpts=N/SR/TB", s])
print(f"{len(ini)} pausas encurtadas")
