# Estuda uma referencia (link publico ou arquivo): baixa, mede ritmo, som e curtidas, e monta as folhas para olhar.
# uso: python3 referencia.py <link|arquivo.mp4> [mais links...]   (ate 3 por vez; link em sequencia rapida o Instagram bloqueia)
# grava ref/<id>/: video.mp4, medidas.json, folha.jpg (2 quadros/s) e grandes.jpg (6 quadros grandes, para letra/tamanho/posicao)
import sys,os,re,json,subprocess,shutil,time,numpy as np
def sh(*a): return subprocess.run(a,capture_output=True,text=True)
def batida(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','11025','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if len(x)<11025*4: return None
    n=len(x)//110; e=np.log1p(1e3*(x[:n*110].reshape(n,110)**2).mean(1)); d=np.maximum(np.diff(e),0); d=d-d.mean(); a=np.correlate(d,d,'full')[len(d)-1:]
    L=np.arange(30,120); k=L[np.argmax(a[30:120])]; return dict(bpm=round(6000/k*1.00227,1),batida_s=round(k*110/11025,3),confianca=round(float(a[k]/a[0]),2))
def um(u):
    link=u.startswith('http'); i=re.sub(r'\W+','_',[p for p in u.split('?')[0].split('/') if p][-1].rsplit('.',1)[0]) ; d=f'ref/{i}'; os.makedirs(d,exist_ok=True); v=f'{d}/video.mp4'; M={'origem':u}
    if link:
        r=sh('yt-dlp','--no-warnings','-q','--no-playlist','--write-info-json','-f','bestvideo+bestaudio/mp4/best','--merge-output-format','mp4','-o',f'{d}/video.%(ext)s',u)
        if not os.path.exists(v): print('NAO BAIXOU',u,'->',r.stderr.strip()[-200:],'\n  peca o video ao usuario (gravacao de tela serve)'); return
        j=f'{d}/video.info.json'
        if os.path.exists(j): J=json.load(open(j)); M.update({k:J.get(k) for k in('uploader','upload_date','like_count','comment_count','view_count')},legenda=(J.get('description') or '')[:300])
    else: shutil.copy(u,v)
    p=json.loads(sh('ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height','-of','json',v).stdout); D=float(p['format']['duration']); s=next(s for s in p['streams'] if s['codec_type']=='video')
    c=[round(float(t),2) for t in re.findall(r'pts_time:([\d.]+)',sh('ffmpeg','-hide_banner','-i',v,'-vf',"select='gt(scene,0.28)',showinfo",'-an','-f','null','-').stderr)]
    P=[0]+c+[D]; dur=np.diff(P); L=re.findall(r'I:\s+(\S+) LUFS',sh('ffmpeg','-hide_banner','-i',v,'-af','ebur128','-f','null','-').stderr) if any(x['codec_type']=='audio' for x in p['streams']) else []
    M.update(duracao=round(D,2),tamanho=[s['width'],s['height']],cortes=c,plano_medio_s=round(float(dur.mean()),2),plano_mais_longo_s=round(float(dur.max()),2),lufs=L[-1] if L else None,musica=batida(v) if L else None)
    json.dump(M,open(f'{d}/medidas.json','w'),ensure_ascii=False,indent=1)
    n=min(48,int(D*2)); sh('ffmpeg','-v','error','-y','-i',v,'-vf',f'fps={n/D:.4f},scale=170:-2,tile=12x{max(1,-(-n//12))}','-frames:v','1',f'{d}/folha.jpg')
    sh('ffmpeg','-v','error','-y','-i',v,'-vf',f'fps={6/D:.5f},scale=540:-2,tile=3x2','-frames:v','1',f'{d}/grandes.jpg'); print(json.dumps(M,ensure_ascii=False)); print('  ->',d)
for k,u in enumerate(sys.argv[1:]):
    if k and u.startswith('http'): time.sleep(6)
    um(u)
