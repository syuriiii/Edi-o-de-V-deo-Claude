cd ~/projetos/foto2037; O=/tmp/claude-0/s/991898812036/scratchpad/entrega; mkdir -p $O
ffmpeg -v error -y -framerate 30 -i ~/projetos/fju/fin/f%03d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 18 -preset fast -colorspace bt709 -color_primaries bt709 -color_trc bt709 s3.mp4
printf "file s1.mp4\nfile s2.mp4\nfile s3.mp4\n" > c.txt
# som da finalização no mesmo nível, com a cauda da música por baixo da emenda
python3 - <<'P'
import subprocess,numpy as np,re
SR=48000
def le(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
a=le('mix.wav'); f=le('/root/projetos/fju/fin.wav'); r=lambda x:np.sqrt((x**2).mean()); f*=min(r(a)*.95/r(f),.85/abs(f).max()); f[:480]*=np.linspace(0,1,480)[:,None]
o=np.zeros((int((48.6+3.5)*SR),2),'f4'); o[:len(a)]=a; i=int(48.6*SR); f=f[:len(o)-i]; o[i:i+len(f)]+=f
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','48000','-i','-','-c:a','pcm_s16le','tudo.wav'],input=np.clip(o,-.89,.89).astype('f4').tobytes(),check=True)
P
ffmpeg -v error -y -f concat -i c.txt -i tudo.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart -t 52.1 $O/Luau_FJU_A_foto_de_2037_9x16.mp4
