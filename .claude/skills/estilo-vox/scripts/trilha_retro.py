"""Virada retrô curta (synth-pop anos 80: baixo em oitavas, bateria, metais de synth). uso: trilha_retro.py saida.wav dur [bpm=118]"""
import sys, subprocess, mido
sai, dur, bpm = sys.argv[1], float(sys.argv[2]), float(sys.argv[3] if len(sys.argv) > 3 else 118); m = mido.MidiFile(ticks_per_beat=480); ev = []; fim = int(dur*bpm/60)
def n(ch, p, t, d, v): ev.append((t, 1, ch, p, v)); ev.append((t+d, 0, ch, p, 0))
PROG = {0: 38, 1: 62, 2: 81, 3: 89, 4: 5}   # baixo synth, metais synth, lead, pad, e-piano
AC = [((62, 66, 69), 38), ((59, 62, 66), 35), ((55, 59, 62), 43), ((57, 61, 64), 45)]
MEL = [(0, 86), (.5, 81), (1, 83), (1.5, 86), (2, 90), (3, 88), (3.5, 86)]
for b in range(fim):
    ac, bx = AC[(b//2) % 4]
    for k in range(4): n(0, bx+(12 if k % 2 else 0), b+k*.25, .22, 108 if k == 0 else 84)
    n(9, 36, b, .1, 120); n(9, 42, b, .1, 58); n(9, 46, b+.5, .1, 74)
    if b % 2: n(9, 38, b, .1, 116); n(9, 39, b, .1, 96)
    if b % 2 == 0:
        for k in ac: n(3, k, b, 2, 74); n(1, k+12, b, .3, 100); n(1, k+12, b+.75, .22, 88); n(1, k+12, b+1.5, .3, 94)
    for k in range(2): n(4, ac[(b+k) % 3]+12, b+k*.5+.25, .3, 78)
for t, p in MEL+[(t+4, p-3 if p > 85 else p) for t, p in MEL]:
    if t < fim-.5: n(2, p-12, t, .42, 80)
n(9, 49, 0, 1, 112)
for p in (38, 50, 62, 66, 69, 74): n(1, p, fim, .9, 112)
n(9, 49, fim, 1, 116); n(9, 36, fim, .1, 122); n(0, 38, fim, .8, 112)
tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
for ch, p in PROG.items(): tr.append(mido.Message('program_change', channel=ch, program=p))
a = 0
for t, on, ch, p, v in sorted(ev, key=lambda e: (e[0], e[1])): k = int(t*480); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p, velocity=v, time=k-a)); a = k
m.save(sai+'.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.7', '-r', '48000', '-F', sai, '/usr/share/sounds/sf2/FluidR3_GM.sf2', sai+'.mid'], check=True)
