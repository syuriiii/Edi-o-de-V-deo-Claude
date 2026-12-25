import json,subprocess,os
os.makedirs('rm/public',exist_ok=True)
P=json.load(open('trabalho/plano.json'))['segs'];L=''
for i,s in enumerate(P):
    f=f'seg/{i:02d}.mp4'
    if 'ini' not in s: subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=0x00172b:s=1080x1920:r=30','-frames:v',str(s['nf']),'-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-g','15',f],check=True)
    n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(',') or 0)
    if n!=s['nf']: print('FALHA','trecho',i,'tem',n,'quadros, precisa de',s['nf'],'-> refaça com seg.sh')
    L+=f"file '{i:02d}.mp4'\n"
open('seg/l.txt','w').write(L)
subprocess.run('ffmpeg -v error -y -f concat -i seg/l.txt -c copy rm/public/base.mp4',shell=True,check=True)
