"""Render a clean clip from an EDL: frame-accurate pieces, 12 ms audio fades, varied smooth
transitions on jump cuts, alternating framing, then surgical click repair."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, subprocess, os, tempfile, shutil
sys.path.insert(0, SKILL)
src, edl, out = sys.argv[1:4]
first_tr = sys.argv[4] if len(sys.argv) > 4 else ''   # transition on the very first piece (clip boundary)
keep = json.load(open(edl))
CYCLE = ['blur', 'snap', 'flash', 'zoomin', 'blur', 'snap', 'push']

def vf_for(tr, z, d=1.0):
    base = 'crop=1080:1920:(iw-1080)/2:(ih-1920)*0.35'
    if tr == 'zoomin':    # slow continuous push-in across the whole shot
        Z = f"({z}*(1+0.08*min(t/{d:.3f},1)))"
        return f"scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,{base}"
    if tr == 'zoomout':   # shot opens tight and pulls back smoothly
        Z = f"({z}*(1+0.16*pow(1-min(t/0.65,1),2)))"
        return f"scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,{base}"
    if tr == 'snap':      # dry zoom: hard cut straight into a tighter frame, no animation
        Z = 1.18 if z <= 1.0 else 1.0
        return f"scale={int(1080*Z)//2*2}:{int(1920*Z)//2*2}:flags=lanczos,{base}"
    if tr == 'blur':      # soft blur-in like the text animation: blurred -> sharp over ~0.3 s
        Z = f"({z}*(1+0.025*pow(1-min(t/0.35,1),2)))"
        st = [(16, 0.00, 0.06), (11, 0.06, 0.12), (7, 0.12, 0.18), (4, 0.18, 0.24), (2, 0.24, 0.30)]
        blurs = ','.join(f"boxblur={r}:2:enable='between(t,{a},{b})'" for r, a, b in st)
        return f"scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,{base},{blurs}"
    if tr == 'push':      # incoming shot settles from 110% smoothly (ease-out cubic, 0.4 s)
        Z = f"({z}*(1+0.10*pow(1-min(t/0.40,1),3)))"
        return f"scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,{base}"
    if tr == 'slide':     # lateral glide with brief motion blur
        Z = z * 1.06
        return (f"scale={int(1080*Z)//2*2}:{int(1920*Z)//2*2}:flags=bicubic,"
                f"crop=1080:1920:x='(iw-1080)/2+90*pow(1-min(t/0.28,1),3)':y='(ih-1920)*0.35',"
                f"tmix=frames=3:enable='lt(t,0.14)'")
    if tr == 'flash':     # white flash: opens bright white, fades to picture in ~0.18 s
        Z = f"({z}*(1+0.04*pow(1-min(t/0.30,1),2)))"
        return (f"scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,{base},"
                f"eq=brightness='0.55*pow(max(0,1-t/0.18),2)':contrast='1-0.4*pow(max(0,1-t/0.18),2)':eval=frame")
    if tr == 'focus':     # rack focus: blurred -> sharp
        Z = f"({z}*(1+0.03*pow(1-min(t/0.30,1),2)))"
        return (f"scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,{base},"
                f"boxblur=12:2:enable='lt(t,0.05)',boxblur=6:1:enable='between(t,0.05,0.10)',boxblur=2:1:enable='between(t,0.10,0.15)'")
    Z = z
    return f"scale={int(1080*Z)//2*2}:{int(1920*Z)//2*2}:flags=lanczos,{base}"

tmp = tempfile.mkdtemp(dir=PROJ + '/tmp'); lst = []; z = 1.0; prev_end = None
import zlib; ti = zlib.crc32(src.encode()) % len(CYCLE); fi = zlib.crc32(src.encode()) % 3
for i, (a, b) in enumerate(keep):
    tr = ''
    if prev_end is None:
        tr = first_tr
    elif a - prev_end >= 0.12:           # every cut gets a varied transition + new framing
        z = 1.0 if z > 1 else 1.10
        tr = CYCLE[ti % len(CYCLE)]; ti += 1
    prev_end = b
    d = b - a; f = min(0.012, d / 4)
    p = f'{tmp}/{i:03d}.mov'
    vf = vf_for(tr, z, d) + ',setsar=1,fps=30000/1001'
    vargs = ['-vf', vf]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.4f}', '-t', f'{d:.4f}', '-i', src, *vargs, '-t', f'{d:.4f}',
                    '-af', f'afade=t=in:d={f},afade=t=out:st={d-f:.4f}:d={f}',
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', '48000', p], check=True)
    lst.append(p)
open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in lst))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', out], check=True)
shutil.rmtree(tmp)
from declick import fix
for _ in range(2): fix(out)
