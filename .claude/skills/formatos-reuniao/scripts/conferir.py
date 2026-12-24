# conferencia tecnica: tamanho, duracao, volume (alvo -14 a -15 LUFS), pico, tela preta, congelado
import subprocess,sys,json,re
f=sys.argv[1]
j=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,avg_frame_rate','-of','json',f],capture_output=True,text=True).stdout)['streams']
o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.0006:d=1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
print(f,[(s.get('width'),s.get('height'),s['avg_frame_rate'],s['duration']) for s in j],re.findall(r'I:\s+(\S+ LUFS)',o)[-1],re.findall(r'Peak:\s+(\S+)',o)[-1],re.findall(r'black_start:\S+ black_end:\S+',o),re.findall(r'freeze_\w+: \S+',o))
